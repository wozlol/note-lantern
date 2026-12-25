# Installing Note Lantern for a User

These steps are for an AI coding agent (Claude Code, Codex, Gemini CLI or similar) asked to install or change Note Lantern on a Mac.

## Rules

- Note Lantern only reads Apple Notes. Never write to Apple Notes or to the copy folder.
- Ask the user before using `--any-folder`. It turns off the checks that keep notes out of cloud drives and git projects.
- macOS shows permission dialogs that only the user can click. Tell the user to click Allow when asked to let Terminal or python3 control Notes.
- Apple Notes must be open. If setup says it is closed, ask the user to open it. Do not open it yourself.

## Install

```sh
git clone https://github.com/wozlol/note-lantern.git ~/.note-lantern
~/.note-lantern/note-lantern setup --yes --folder ~/apple-notes-copy --every 15
```

Use the folder and number of seconds the user asked for. `--every` is the seconds with no typing before a copy, 5 to 3600. If setup refuses a folder, tell the user the reason it printed and ask for another folder.

## Check

```sh
~/.note-lantern/note-lantern status
```

Exit code 0 means Working. Exit code 1 prints what needs attention.

## Change a Setting

Run setup again with the new `--folder` or `--every`. Settings live in `~/Library/Application Support/Note Lantern/settings.json`. Do not edit that file by hand. A new folder gets a fresh full copy, and the old folder is left in place for the user to delete.

## Stop

```sh
~/.note-lantern/note-lantern stop
```

## After Install

Tell the user to start their AI tool inside the copy folder, for example `cd ~/apple-notes-copy && claude`.
