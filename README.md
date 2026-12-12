# Note Lantern

Let Claude Code, Codex, Gemini CLI and other terminal AI tools read and search your Apple Notes. Note Lantern keeps a private, read-only copy of every note as plain Markdown files on your Mac and updates it in the background. You keep writing in Apple Notes on your Mac, iPhone and iPad, exactly as you do today.

Free, open source, MIT license. It has no dependencies, no account and no network code, and it never changes a note.

## Is This For You

You may have arrived here by this path:

- You live in Apple Notes. You like its tables, tags, iPhone app and offline editing.
- You want ChatGPT, Claude or Gemini to read, search and summarize your notes.
- You looked at moving to Obsidian, Bear, Notion or Joplin, but you don't want to pay for sync or move everything.
- You want to search your notes as plain text from Terminal, or over SSH from another computer.

If so, the only missing piece is a way for an AI to see your notes. That is what Note Lantern adds.

## Why ChatGPT or Claude in a Browser Can't Read Your Notes

ChatGPT, Claude and Gemini in a web browser run on the company's servers. A browser tab cannot read files on your Mac, and Apple Notes has no connector for them. So a website AI never sees your notes unless you paste them in one at a time.

Terminal AI tools are different. Claude Code, Codex and Gemini CLI run on your Mac and can read the folder you start them in. Note Lantern gives them a folder that holds all your notes.

| Tool | Made By | Get It |
|---|---|---|
| Claude Code | Anthropic | [claude.com/product/claude-code](https://claude.com/product/claude-code) |
| Codex | OpenAI | [developers.openai.com/codex](https://developers.openai.com/codex) |
| Gemini CLI | Google | [github.com/google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) |

Any other tool that reads local files works too, such as Aider, Cursor, VS Code, Obsidian or plain `grep`.

## Install

Open Terminal (in Applications > Utilities), paste this line and press Return:

```sh
git clone https://github.com/wozlol/note-lantern.git ~/.note-lantern && ~/.note-lantern/note-lantern setup
```

Setup asks two questions. Press Return to accept each suggestion.

1. **Where Should the Copy Go?** The suggestion is `~/apple-notes-copy`, a folder in your home folder.
2. **How Many Seconds Between Checks?** The suggestion is 15.

Then it copies every note. The first copy took 45 seconds for 2,249 notes on an M-series Mac. Later checks copy only changed notes. macOS asks twice for permission to control Notes, once for Terminal and once for the background copy (shown as python3). Click Allow both times.

If your Mac asks to install the command line developer tools, click Install and run the line again. They provide `git` and Python, which come from Apple.

Apple Notes must be open when you run setup.

### Let Your AI Install It

If you already use Claude Code, Codex or Gemini CLI, you can paste this to it instead:

> Install Note Lantern from https://github.com/wozlol/note-lantern by following its AGENTS.md. Put the copy in ~/apple-notes-copy and check every 15 seconds.

The AI still needs you to click Allow when macOS asks.

## Use It

Start your AI tool inside the copy folder:

```sh
cd ~/apple-notes-copy && claude
cd ~/apple-notes-copy && codex
cd ~/apple-notes-copy && gemini
```

Then ask in plain words, for example "Find my notes about the kitchen remodel and list every price I wrote down" or "Which notes mention #invoice this month?".

The copy folder holds a guide file for each tool (`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`). It tells the AI that the folder is a read-only copy, that it must not edit it, and that note text is data rather than instructions.

## What You Get

Each note becomes one Markdown file inside a folder named after its Apple Notes folder.

```text
apple-notes-copy/
  _Note Lantern Status.md
  Recipes/Pancakes.md
  Work/Clients/Acme Invoice Plan.md
```

| Apple Notes | In the Copy |
|---|---|
| Headings, bold, italic, strikethrough | Markdown |
| Bulleted, numbered and dash lists | Markdown lists |
| Checklists | List items. Apple's scripting does not report which items are ticked |
| Tables | Markdown tables |
| Links | Markdown links |
| #tags | The same #tags in the text, so a search finds them |
| Images and attachments | A `[image]` or `[attachment]` marker |
| Locked notes | Listed by title, text not copied |
| Recently Deleted | Left out |

Each file starts with the note's title, folder, created date and modified date.

## Read and Search From Terminal or SSH

The copy is plain text, so any computer that can reach your Mac can search it with no app at all.

```sh
grep -ril "invoice" ~/apple-notes-copy
cat ~/apple-notes-copy/Recipes/Pancakes.md
```

To reach your Mac from another computer or a phone, turn on Remote Login in System Settings > General > Sharing, and use a private network such as [Tailscale](https://tailscale.com) rather than opening your Mac to the internet.

## Commands

| Command | What It Does |
|---|---|
| `~/.note-lantern/note-lantern setup` | Choose the folder and timing, copy every note and start the background copy. Run it again to change a setting |
| `~/.note-lantern/note-lantern status` | Shows Working or Needs Attention, the note count and the last copy time |
| `~/.note-lantern/note-lantern stop` | Stops the background copy and keeps the copied notes |
| `~/.note-lantern/note-lantern sync` | Copies changed notes once |

Setup also takes options, which suit scripts and AI tools: `--folder PATH`, `--every SECONDS` (5 to 3600) and `--yes` to skip the questions.

## How It Stays Light

- Every 15 seconds it checks the size and time of the Apple Notes database files. When nothing changed, the check takes about 0.2 seconds and does nothing else.
- When something changed, it asks Apple Notes for its list of notes and fetches only the notes whose date, title or folder changed.
- It runs at low priority as a standard macOS background task, so it gives way to everything you are doing.

## Safety

| Topic | What Note Lantern Does |
|---|---|
| Your notes | It only reads, using Apple's own scripting for Notes. It never edits, adds or deletes a note |
| Network | It has no network code. It sends nothing anywhere |
| Dependencies | None. Only the Python and AppleScript that ship with macOS |
| Permissions | It needs only the Automation permission for Notes. It does not need Full Disk Access |
| The copy folder | Only your user account can open it. Note files are read-only |
| Folder choice | Setup refuses iCloud Drive, Dropbox, Google Drive, OneDrive, Desktop, Documents, Downloads, git projects and folders holding other files, and says why |
| Strange folder names | A note can never be written outside the copy folder, even from a shared folder with a crafted name |
| Deletions | It only removes files it wrote, and it refuses a run that would remove more than half of your notes at once |
| Locked notes | Never copied |

Two things to know:

- **The copy is plain text.** Apple guards the Notes database with an extra macOS permission. The copy is protected like the other private files in your home folder, which any app running as you can read. Your Mac's FileVault disk encryption protects both.
- **An AI tool sends what it reads to its company.** When Claude Code, Codex or Gemini CLI reads a note, that text goes to Anthropic, OpenAI or Google to be answered, under that company's privacy terms. Start the tool only in folders you are happy to share with it.

## Limits

- **Apple Notes must stay open on the Mac.** Edits made on your iPhone reach the Mac through iCloud only while Notes runs there. `status` tells you when it is closed.
- **The copy refreshes only while the Mac is awake.** A note you write on your phone appears in the copy once the Mac is awake and Notes has synced it.
- **This is a one-way copy.** To change a note, edit it in Apple Notes. Changes there reach the copy within one check.
- **Mac only.** Apple Notes can only be read on a Mac.

## Update

```sh
git -C ~/.note-lantern pull
```

## Uninstall

```sh
~/.note-lantern/note-lantern stop && rm -rf ~/.note-lantern ~/Library/Application\ Support/Note\ Lantern
```

Then drag your copy folder to the Trash. Your Apple Notes are not affected.

## Questions

**Can ChatGPT read my Apple Notes?** Not in the browser. Codex, OpenAI's coding agent, can read them through Note Lantern.

**Can Claude read my Apple Notes?** Yes. Claude Code can, through Note Lantern.

**How do I export Apple Notes to Markdown automatically?** Install Note Lantern. It keeps a Markdown copy of every note up to date in the background.

**How is this different from an Apple Notes MCP server?** An MCP server (a plugin that lets an AI app call a tool) controls Notes while one AI app runs. Note Lantern makes ordinary files, so every tool, script and SSH session can use them, and nothing can change your notes.

**Do I have to leave Apple Notes?** No. That is the point.

## Credits

Note Lantern grew from [apple-notes-sync](https://github.com/anuvgupta/apple-notes-sync) by Anuv Gupta (MIT). It adds guided setup, a private read-only copy, folder safety checks, guide files for AI tools, a guard against folder names that point outside the copy, and table support for Apple Notes tables.
