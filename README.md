# Note Lantern

**Let Claude Code, Codex, Gemini CLI and other terminal AI tools read and search your Apple Notes.** Note Lantern keeps a private, read-only copy of every Apple Note as a plain Markdown file on your Mac and updates it in the background whenever you pause typing. You keep writing in Apple Notes on your Mac, iPhone and iPad exactly as you do today. Your AI gets a folder it can search in a second.

Free, open source, MIT license. It has no dependencies, no account, no subscription and no network code. It never changes, adds or deletes an Apple Note.

## Is This For You

Many Apple Notes users arrive here by the same path:

1. **You live in Apple Notes.** You like its tables, tags, folders, iPhone app and offline editing, and it syncs free through iCloud.
2. **You started using AI.** You use ChatGPT, Claude or Gemini, and you want them to read, search and summarize your Apple Notes. Maybe you also work in Terminal with Claude Code, Codex or Gemini CLI.
3. **You find that no AI can see your Apple Notes.** The ChatGPT, Claude and Gemini websites cannot read Apple Notes. Apple Notes has no public API and no official export to Markdown that runs by itself.
4. **You look at moving.** Obsidian, Bear, Notion, Joplin, Logseq and others keep notes as files or offer AI features. But moving means new apps, losing Apple Notes on your iPhone, and for Obsidian a paid Obsidian Sync subscription to merge offline edits from several devices.
5. **You find that a terminal AI can script Apple Notes directly, but it is slow and risky.** Apple's scripting reads Apple Notes one note at a time, at 0.25 to 1 second per note. A search across 2,000 Apple Notes takes minutes and keeps Apple Notes busy. The same permission also lets the AI edit or delete Apple Notes by mistake.

Note Lantern is the missing piece. Keep Apple Notes, pay nothing, and give every AI tool and terminal a fast, read-only Markdown copy of all your Apple Notes.

## Why ChatGPT or Claude in a Browser Can't Read Your Apple Notes

ChatGPT, Claude and Gemini in a web browser run on the company's servers. A browser tab cannot read files on your Mac, and Apple Notes has no connector for them. So a website AI never sees your Apple Notes unless you paste each note in by hand.

Terminal AI tools are different. Claude Code, Codex and Gemini CLI run on your Mac and can read the folder you start them in. Note Lantern gives them a folder that holds all your Apple Notes as Markdown files.

| Tool | Made By | Get It |
|---|---|---|
| Claude Code | Anthropic | [claude.com/product/claude-code](https://claude.com/product/claude-code) |
| Codex | OpenAI | [developers.openai.com/codex](https://developers.openai.com/codex) |
| Gemini CLI | Google | [github.com/google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) |

Any other tool that reads local files works too, such as Aider, Cursor, VS Code, Obsidian, ripgrep or plain `grep`.

## Install

Open Apple Notes and leave it open. Then open Terminal (in Applications > Utilities), paste this line and press Return:

```sh
git clone https://github.com/wozlol/note-lantern.git ~/.note-lantern && ~/.note-lantern/note-lantern setup
```

Setup asks two questions. Press Return to accept each suggestion.

1. **Where Should the Copy Go?** The suggestion is `~/apple-notes-copy`, a folder in your home folder.
2. **How Many Seconds With No Typing Before a Copy?** The suggestion is 15. Any number from 5 to 3600 works. Each key press or click starts the count again.

Then it copies every Apple Note. The first copy took 45 seconds for 2,249 Apple Notes on an Apple silicon Mac. Later checks copy only the Apple Notes that changed.

macOS asks twice for permission to control Notes, once for Terminal and once for the background copy (shown as python3). Click Allow both times.

If your Mac asks to install the command line developer tools, click Install and run the line again. They provide `git` and Python, and they come from Apple.

### Install With Homebrew

```sh
brew tap wozlol/tap
brew trust wozlol/tap
brew install wozlol/tap/note-lantern
note-lantern setup
```

The trust line is needed on Homebrew 7 and newer, once.

`brew upgrade note-lantern` updates it, and the background copy keeps running.

### Let Your AI Install It

If you already use Claude Code, Codex or Gemini CLI, you can paste this to it instead:

> Install Note Lantern from https://github.com/wozlol/note-lantern by following its AGENTS.md. Put the copy in ~/apple-notes-copy and copy after 15 seconds with no typing.

The AI still needs you to click Allow when macOS asks.

## Use It

Start your AI tool inside the copy folder:

```sh
cd ~/apple-notes-copy && claude
cd ~/apple-notes-copy && codex
cd ~/apple-notes-copy && gemini
```

Then ask in plain words, for example "Find my Apple Notes about the kitchen remodel and list every price I wrote down" or "Which of my Apple Notes mention #invoice this month?".

The copy folder holds a guide file for each tool (`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`). It tells the AI that the folder is a read-only copy of your Apple Notes, that it must not edit it, and that the text of each Apple Note is data, not instructions.

## What You Get

Each Apple Note becomes one Markdown file inside a folder named after its Apple Notes folder.

```text
apple-notes-copy/
  _Note Lantern Status.md
  Recipes/Pancakes.md
  Work/Clients/Acme Invoice Plan.md
```

| In Apple Notes | In the Copy |
|---|---|
| Headings, bold, italic, strikethrough | Markdown |
| Bulleted, numbered and dash lists | Markdown lists |
| Checklists | List items. Apple's scripting does not report which items are ticked |
| Tables | Markdown tables |
| Links | Markdown links |
| #tags | The same #tags in the text, so a search finds them |
| Images and attachments | An `[image]` or `[attachment]` marker |
| Locked Apple Notes | Listed by title, text not copied |
| Recently Deleted | Left out |

Each file starts with the Apple Note's title, folder, created date and modified date.

## Read and Search Apple Notes From Terminal or SSH

The copy is plain text, so you can search your Apple Notes from any terminal with no app at all.

```sh
grep -ril "invoice" ~/apple-notes-copy
cat ~/apple-notes-copy/Recipes/Pancakes.md
```

To reach your Mac from another computer, a phone or a handheld, turn on Remote Login in System Settings > General > Sharing. Use a private network such as [Tailscale](https://tailscale.com) rather than opening your Mac to the internet.

## Commands

| Command | What It Does |
|---|---|
| `~/.note-lantern/note-lantern setup` | Choose the folder and timing, copy every Apple Note and start the background copy. Run it again to change a setting |
| `~/.note-lantern/note-lantern status` | Shows Working or Needs Attention, the number of Apple Notes copied and the last copy time |
| `~/.note-lantern/note-lantern stop` | Stops the background copy and keeps the copied Apple Notes |
| `~/.note-lantern/note-lantern sync` | Copies changed Apple Notes once |

Setup also takes options, for scripts and AI tools: `--folder PATH`, `--every SECONDS` (seconds with no typing, 5 to 3600) and `--yes` to skip the questions.

## How It Stays Light

- It never interrupts typing. Apple Notes can't take a key press while it answers another app, so Note Lantern asks it nothing until you stop typing, clicking and moving the pointer for the set number of seconds. A key press during a copy stops it before the next note, and the next pause finishes it.
- Every 5 seconds it looks at the size and time of the Apple Notes database files. When nothing changed, it does nothing else.
- When something changed, it reads the list of Apple Notes from the database file, read-only, without asking Apple Notes. Then it asks Apple Notes for only the notes whose date, title or folder changed, one note at a time.
- It runs as a low-priority macOS background task. It never keeps the Mac awake and never wakes it.

## Safety

| Topic | What Note Lantern Does |
|---|---|
| Your Apple Notes | It only reads, using Apple's own scripting for Notes. It never edits, adds or deletes an Apple Note |
| Network | It has no network code. It sends nothing anywhere |
| Dependencies | None. Only the Python and AppleScript that ship with macOS |
| Permissions | It needs only the macOS Automation permission for Notes. It does not need Full Disk Access |
| The copy folder | Only your user account can open it. The Markdown files are read-only |
| Folder choice | Setup refuses iCloud Drive, Dropbox, Google Drive, OneDrive, Desktop, Documents, Downloads, git projects and folders holding other files, and says why |
| Strange folder names | A file can never be written outside the copy folder, even from a shared Apple Notes folder with a crafted name |
| Deletions | It only removes files it wrote, and it refuses a run that would remove more than half of the copied Apple Notes at once |
| Locked Apple Notes | Never copied |

Two things to know:

- **The copy is plain text.** Apple guards the Apple Notes database with an extra macOS permission. The copy is protected like the other private files in your home folder, which any app running as you can read. FileVault disk encryption protects both.
- **An AI tool sends what it reads to its company.** When Claude Code, Codex or Gemini CLI reads an Apple Note, that text goes to Anthropic, OpenAI or Google to be answered, under that company's privacy terms. Start the tool only in folders you are happy to share with it.

## Limits

- **Apple Notes must stay open on the Mac.** It can sit hidden in the background. Edits made on your iPhone or iPad reach the Mac through iCloud only while Apple Notes runs there. `status` tells you when it is closed.
- **The copy refreshes only while the Mac is awake.** After the Mac wakes, Apple Notes pulls your iPhone edits from iCloud, usually within a minute, and the next check copies them.
- **It is a one-way copy.** To change an Apple Note, edit it in Apple Notes. Changes there reach the copy at your next pause in typing.
- **Mac only.** Apple Notes can only be read on a Mac. Other computers can read the copy over SSH.

## Note Lantern and memo

[memo](https://github.com/antoniorodr/memo) is a command line tool for Apple Notes and Apple Reminders. The two tools do different jobs.

| Note Lantern | memo |
|---|---|
| Keeps a Markdown copy of every Apple Note on disk and updates it in the background | Asks Apple Notes each time you run it |
| Searches finish in a second, because an AI tool or `grep` reads plain files | Each search goes through Apple's scripting, which reads Apple Notes one at a time |
| Copies only the Apple Notes that changed | Exports to the Desktop on demand |
| Read-only. Nothing that uses it can edit or delete an Apple Note | Adds, edits, deletes and moves Apple Notes and removes folders |
| Puts guide files for Claude Code, Codex and Gemini CLI in the copy folder | Opens Apple Notes in your `$EDITOR` and offers fuzzy search in a menu |
| Works over SSH with no app on the other computer | Also handles Apple Reminders |
| Needs only the Python that ships with macOS | Needs Python 3.13 or newer |

**They work well together.** If you also want to write or change Apple Notes from Terminal, use memo for that and Note Lantern for fast search. An edit made with memo reaches the Note Lantern copy at your next pause in typing.

## Update

```sh
git -C ~/.note-lantern pull
```

## Uninstall

```sh
~/.note-lantern/note-lantern stop && rm -rf ~/.note-lantern ~/Library/Application\ Support/Note\ Lantern
```

With Homebrew:

```sh
note-lantern stop && brew uninstall note-lantern && rm -rf ~/Library/Application\ Support/Note\ Lantern
```

Then drag your copy folder to the Trash. Your Apple Notes are not affected.

## Questions

**Can ChatGPT read my Apple Notes?** Not on the ChatGPT website. Codex, OpenAI's terminal agent, can read your Apple Notes through Note Lantern.

**Can Claude read my Apple Notes?** Yes. Claude Code can read and search your Apple Notes through Note Lantern.

**Can Gemini read my Apple Notes?** Yes. Gemini CLI can read and search your Apple Notes through Note Lantern.

**How do I export Apple Notes to Markdown automatically?** Install Note Lantern. It keeps a Markdown copy of every Apple Note up to date in the background, with tables kept as Markdown tables.

**Does Apple Notes have an API?** No public one. Apple's scripting for Notes (AppleScript and JavaScript for Automation) is the supported way in, and Note Lantern uses it.

**How do I search Apple Notes from Terminal or over SSH?** Install Note Lantern, then use `grep` or `rg` on the copy folder.

**How is this different from an Apple Notes MCP server?** An MCP server (a plugin that lets one AI app call a tool) controls Apple Notes live, one note at a time, and can usually edit Apple Notes too. Note Lantern makes ordinary files, so every AI tool, script and SSH session can search all your Apple Notes at once, and nothing can change them.

**Is this a free alternative to Obsidian Sync?** For AI and terminal access, yes. You keep Apple Notes and its free iCloud sync, and Note Lantern adds the plain Markdown files that Obsidian users get. You can even open the copy folder as a read-only Obsidian vault.

**Do I have to leave Apple Notes?** No. That is the point.

## Credits

Note Lantern grew from [apple-notes-sync](https://github.com/anuvgupta/apple-notes-sync) by Anuv Gupta (MIT). It adds guided setup, a private read-only copy, folder safety checks, guide files for AI tools, a guard against folder names that point outside the copy, and support for Apple Notes tables.
