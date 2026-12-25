"""Read the Apple Notes note list straight from its database, without asking Notes.

Asking Notes for its list of notes blocks Notes for about 2 seconds with 2,000
notes, and Notes can't take typing while it answers. The database file holds
the same titles, folders, dates and lock flags, so the list comes from there,
opened read-only. Note bodies still come from Notes, because the database
stores them in a compressed private format.
"""

from __future__ import annotations

import datetime as dt
import sqlite3
from pathlib import Path
from typing import Dict, Optional

from .notes import TRASH_FOLDERS, Listing, Note, NotesError

NOTESTORE = Path.home() / "Library/Group Containers/group.com.apple.notes/NoteStore.sqlite"
# Core Data stores dates as seconds since 2001-01-01 UTC.
EPOCH = dt.datetime(2001, 1, 1, tzinfo=dt.timezone.utc)
TRASH_TYPE = 1


def read_listing(path: Path = NOTESTORE) -> Listing:
    """The note list in the same form Notes gives it: ids, titles, folder paths, dates, locks."""
    try:
        con = sqlite3.connect("file:%s?mode=ro" % path, uri=True, timeout=5)
    except sqlite3.Error as exc:
        raise NotesError("can't open the Apple Notes database: %s" % exc) from exc
    try:
        return _read(con)
    except sqlite3.Error as exc:
        raise NotesError("can't read the Apple Notes database: %s" % exc) from exc
    finally:
        con.close()


def _read(con: sqlite3.Connection) -> Listing:
    store = con.execute("SELECT Z_UUID FROM Z_METADATA").fetchone()[0]
    entity = {name: ent for ent, name in con.execute("SELECT Z_ENT, Z_NAME FROM Z_PRIMARYKEY")}
    accounts = {
        pk: name for pk, name in con.execute(
            "SELECT Z_PK, ZNAME FROM ZICCLOUDSYNCINGOBJECT WHERE Z_ENT = ? AND IFNULL(ZMARKEDFORDELETION, 0) = 0",
            (entity["ICAccount"],),
        )
    } if "ICAccount" in entity else {}
    folders = {
        pk: (title or "", parent, kind, owner) for pk, title, parent, kind, owner in con.execute(
            "SELECT Z_PK, ZTITLE2, ZPARENT, ZFOLDERTYPE, ZOWNER FROM ZICCLOUDSYNCINGOBJECT"
            " WHERE Z_ENT = ? AND IFNULL(ZMARKEDFORDELETION, 0) = 0",
            (entity["ICFolder"],),
        )
    }
    multi = len(accounts) > 1
    paths: Dict[int, str] = {}

    def path_of(pk: int, seen: frozenset = frozenset()) -> str:
        if pk in paths:
            return paths[pk]
        title, parent, _, owner = folders[pk]
        parts = [title]
        if parent in folders and parent not in seen:
            parts.insert(0, path_of(parent, seen | {pk}))
        elif multi:
            parts.insert(0, accounts.get(owner, ""))
        paths[pk] = "/".join(parts)
        return paths[pk]

    def trashed(pk: int) -> bool:
        title, parent, kind, _ = folders[pk]
        return kind == TRASH_TYPE or (title in TRASH_FOLDERS and parent not in folders)

    listing = Listing()
    for pk, title, folder, created, modified, locked in con.execute(
        "SELECT Z_PK, ZTITLE1, ZFOLDER, ZCREATIONDATE3, ZMODIFICATIONDATE1, ZISPASSWORDPROTECTED"
        " FROM ZICCLOUDSYNCINGOBJECT WHERE Z_ENT = ? AND IFNULL(ZMARKEDFORDELETION, 0) = 0",
        (entity["ICNote"],),
    ):
        if folder not in folders or trashed(folder):
            continue
        note_id = "x-coredata://%s/ICNote/p%d" % (store, pk)
        listing.notes[note_id] = Note(note_id, title or "", path_of(folder), _date(created), _date(modified), bool(locked))
    return listing


def _date(seconds: Optional[float]) -> str:
    # Notes' scripting reports whole seconds, so match it to keep old copies unchanged.
    if seconds is None:
        return ""
    return (EPOCH + dt.timedelta(seconds=int(seconds))).strftime("%Y-%m-%dT%H:%M:%S.000Z")
