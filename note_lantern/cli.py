"""Note Lantern: keep a private, read-only Markdown copy of Apple Notes for terminal AI tools."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import os
import re
import plistlib
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

from .notes import NotesApp
from .sync import DIR_MODE, PRIVATE_MODE, STATUS_FILE, State, _make_dirs, _write_atomic, sync

HOME = Path.home()
LABEL = "lol.woz.note-lantern"
SUPPORT = HOME / "Library/Application Support/Note Lantern"
SETTINGS = SUPPORT / "settings.json"
STATE = SUPPORT / "state.json"
PLIST = HOME / "Library/LaunchAgents" / (LABEL + ".plist")
LOG = HOME / "Library/Logs/Note Lantern.log"
PROGRAM = Path(__file__).resolve().parent.parent / "note-lantern"
# A Homebrew install lives in a folder named for its version, which an upgrade deletes.
# The background copy runs from Homebrew's opt link instead, which always points at the current version.
_brew = re.match(r"^(.*)/Cellar/([^/]+)/[^/]+/(.*)$", str(PROGRAM))
if _brew and Path(_brew.group(1), "opt", _brew.group(2), _brew.group(3)).exists():
    PROGRAM = Path(_brew.group(1), "opt", _brew.group(2), _brew.group(3))
PYTHON = "/usr/bin/python3"

DEFAULT_FOLDER = HOME / "apple-notes-copy"
DEFAULT_EVERY = 15
MIN_EVERY = 5
MAX_EVERY = 3600
# The background copy looks this often. A look reads only file times and the
# time since the last key press, so it costs Notes nothing.
TICK = 5

# Folders a copy of every note must not go into, and why.
CLOUD = "it would upload a copy of every note to a cloud service"
RISKY_PLACES = [
    (HOME / "Library/Mobile Documents", "it is iCloud Drive, so " + CLOUD),
    (HOME / "Library/CloudStorage", "it is a cloud drive (Dropbox, Google Drive, OneDrive or Box), so " + CLOUD),
    (HOME / "Dropbox", "it is Dropbox, so " + CLOUD),
    (HOME / "Google Drive", "it is Google Drive, so " + CLOUD),
    (HOME / "OneDrive", "it is OneDrive, so " + CLOUD),
    (HOME / "Desktop", "macOS blocks background tools from writing there, and it may sync to iCloud"),
    (HOME / "Documents", "macOS blocks background tools from writing there, and it may sync to iCloud"),
    (HOME / "Downloads", "macOS blocks background tools from writing there"),
]


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="note-lantern",
        description="Keep a private, read-only Markdown copy of your Apple Notes that terminal AI tools can read.",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")

    p_setup = sub.add_parser("setup", help="Choose the folder and timing, copy every Apple Note, start the background copy.")
    p_setup.add_argument("--folder", type=Path, help="Where the copy goes. Default: %s." % _show(DEFAULT_FOLDER))
    p_setup.add_argument("--every", type=int, help="Seconds with no typing before a copy, %d to %d. Default: %d." % (MIN_EVERY, MAX_EVERY, DEFAULT_EVERY))
    p_setup.add_argument("--yes", action="store_true", help="Ask no questions. Use the given or default values.")
    p_setup.add_argument("--any-folder", action="store_true", help="Allow a cloud, Desktop, Documents or git folder anyway.")

    sub.add_parser("status", help="Show whether the copy is up to date.")
    p_sync = sub.add_parser("sync", help="Copy changed Apple Notes once. The background copy runs this.")
    p_sync.add_argument("--full", action="store_true", help="Rewrite every note.")
    p_sync.add_argument("--background", action="store_true", help="Wait for a pause in typing first. The background copy uses this.")
    sub.add_parser("stop", help="Stop the background copy and keep the copied Apple Notes.")

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)

    if args.command == "setup":
        return setup(args)
    if args.command == "status":
        return status()
    if args.command == "stop":
        return stop()
    settings = load_settings()
    if settings is None:
        print("Note Lantern is not set up yet. Run: %s setup" % _show(PROGRAM))
        return 1
    # Background copies installed by 1.1 and older run plain "sync", so anything
    # not started from a terminal waits for a pause in typing too.
    background = args.background or not sys.stdin.isatty()
    quiet = int(settings.get("every", DEFAULT_EVERY)) if background else 0
    result = sync(NotesApp(), Path(settings["folder"]), STATE, full=args.full, quiet=quiet)
    if sys.stderr.isatty():
        print(result, file=sys.stderr)
    return 1 if result == "error" else 0


def setup(args) -> int:
    old = load_settings() or {}
    interactive = not args.yes and sys.stdin.isatty()

    print("Note Lantern copies your Apple Notes into a private folder of plain text files.")
    print("It only reads Apple Notes. It never changes, adds or deletes a note.\n")

    folder = args.folder or Path(old.get("folder", DEFAULT_FOLDER))
    if interactive and not args.folder:
        answer = input("Where should the copy go? Press Return for %s: " % _show(folder)).strip()
        if answer:
            folder = Path(answer)
    folder = Path(os.path.abspath(folder.expanduser()))
    problem = folder_problem(folder, Path(old["folder"]) if old.get("folder") else None)
    if problem and not args.any_folder:
        print("\nNot using %s because %s." % (_show(folder), problem))
        print("Pick another folder, or add --any-folder to use it anyway.")
        return 1

    every = args.every or int(old.get("every", DEFAULT_EVERY))
    if interactive and not args.every:
        answer = input("How many seconds with no typing before a copy? Press Return for %d: " % every).strip()
        if answer:
            try:
                every = int(answer)
            except ValueError:
                print("Please type a whole number of seconds.")
                return 1
    if not MIN_EVERY <= every <= MAX_EVERY:
        print("Seconds with no typing must be from %d to %d." % (MIN_EVERY, MAX_EVERY))
        return 1

    if not NotesApp().running():
        print("\nApple Notes is closed. Open Apple Notes, leave it open, then run setup again.")
        return 1

    if old.get("folder") and Path(old["folder"]) != folder:
        print("\nThe old copy in %s is left as it is. Drag it to the Trash if you no longer want it." % _show(Path(old["folder"])))
        STATE.unlink(missing_ok=True)

    _make_dirs(folder)
    os.chmod(folder, DIR_MODE)
    save_settings({"folder": str(folder), "every": every})

    print("\nCopying your Apple Notes into %s." % _show(folder))
    print("This can take a minute or two the first time. Later checks copy only changed Apple Notes.")
    print("If macOS asks to let Terminal control Notes, click Allow.\n")
    result = sync(NotesApp(), folder, STATE)
    if result == "error":
        print("The first copy failed: %s" % (State.load(STATE).last_error or "unknown error"))
        print("Fix that, then run setup again.")
        return 1

    install_agent()
    count = len(State.load(STATE).notes)
    print("Done. %s Apple Notes copied. Note Lantern copies changes after %d seconds with no typing." % (f"{count:,}", every))
    print("If macOS asks to let python3 control Notes, click Allow. That is the background copy.\n")
    print("Let a terminal AI read your Apple Notes by starting it in the copy folder:")
    for tool in ("claude", "codex", "gemini"):
        print("  cd %s && %s" % (_quote(folder), tool))
    print("\nCheck on it any time: %s status" % _quote(PROGRAM))
    return 0


def folder_problem(folder: Path, current: Optional[Path]) -> Optional[str]:
    """Why a folder is a poor home for the copy, or None if it is fine."""
    if folder == HOME or folder in HOME.parents or HOME not in folder.parents:
        return "the copy must go in its own folder inside your home folder"
    for place, why in RISKY_PLACES:
        if folder == place or place in folder.parents:
            return why
    for parent in [folder, *folder.parents]:
        if (parent / ".git").exists():
            return "it is inside a git project, so your Apple Notes could be committed and pushed by accident"
    if folder.exists() and folder != current:
        if not folder.is_dir():
            return "it is a file, not a folder"
        if any(folder.iterdir()) and not (folder / STATUS_FILE).exists():
            return "it already holds other files. Pick a new or empty folder"
    return None


def install_agent() -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    plist = {
        "Label": LABEL,
        "ProgramArguments": [PYTHON, "-I", str(PROGRAM), "sync", "--background"],
        "StartInterval": TICK,
        "ThrottleInterval": TICK,
        "RunAtLoad": True,
        "ProcessType": "Background",
        "LowPriorityIO": True,
        "Nice": 10,
        "StandardOutPath": str(LOG),
        "StandardErrorPath": str(LOG),
    }
    _bootout()
    with open(PLIST, "wb") as f:
        plistlib.dump(plist, f)
    subprocess.run(["launchctl", "bootstrap", _domain(), str(PLIST)], check=True)


def stop() -> int:
    _bootout()
    PLIST.unlink(missing_ok=True)
    settings = load_settings()
    print("The background copy is stopped. Nothing was deleted.")
    if settings:
        print("Your copied Apple Notes are still in %s. Drag that folder to the Trash if you no longer want them." % _show(Path(settings["folder"])))
    print("Run setup again to start it back up.")
    return 0


def status() -> int:
    settings = load_settings()
    if settings is None:
        print("Not set up. Run: %s setup" % _quote(PROGRAM))
        return 1
    state = State.load(STATE)
    running = _agent_loaded()
    problems = []
    if not running:
        problems.append("The background copy is stopped. Run setup to start it.")
    if state.notes_running is False:
        problems.append("Apple Notes is closed, so new edits are not being copied. Open Apple Notes and leave it open.")
    if state.last_error:
        problems.append("Last error: %s" % state.last_error)
    print("Note Lantern: %s" % ("Needs Attention" if problems else "Working"))
    for line in problems:
        print("  " + line)
    print("  Copy folder: %s" % _show(Path(settings["folder"])))
    print("  Apple Notes copied: %s" % f"{len(state.notes):,}")
    print("  Last copy: %s" % _ago(state.last_sync))
    print("  Copies after %d seconds with no typing" % settings["every"])
    print("  Log: %s" % _show(LOG))
    return 1 if problems else 0


def load_settings() -> Optional[dict]:
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def save_settings(settings: dict) -> None:
    _make_dirs(SUPPORT)
    _write_atomic(SETTINGS, json.dumps(settings, indent=1) + "\n", PRIVATE_MODE)


def _ago(stamp: Optional[str]) -> str:
    if not stamp:
        return "never"
    seconds = int((dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(stamp)).total_seconds())
    if seconds < 90:
        return "%d seconds ago" % seconds
    if seconds < 90 * 60:
        return "%d minutes ago" % round(seconds / 60)
    if seconds < 36 * 3600:
        return "%d hours ago" % round(seconds / 3600)
    return "%d days ago" % round(seconds / 86400)


def _show(path: Path) -> str:
    text = str(path)
    home = str(HOME)
    return "~" + text[len(home):] if text == home or text.startswith(home + "/") else text


def _quote(path: Path) -> str:
    text = _show(path)
    if " " in text and text.startswith("~/"):
        return '~/"%s"' % text[2:]
    return '"%s"' % text if " " in text else text


def _agent_loaded() -> bool:
    return subprocess.run(["launchctl", "print", "%s/%s" % (_domain(), LABEL)], capture_output=True).returncode == 0


def _domain() -> str:
    return "gui/%d" % os.getuid()


def _bootout() -> None:
    subprocess.run(["launchctl", "bootout", "%s/%s" % (_domain(), LABEL)], capture_output=True)
