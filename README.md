# split-book-pdf

English | [繁體中文](README.zh-TW.md)

A Claude skill that splits a textbook PDF into one file per chapter.

Bookmarks in book PDFs are often wrong: a page early, missing a chapter, or not there at all. So Claude reads the contents page, looks at the page on each side of every cut, and shows you a table to approve. A small script then splits the file and checks that every page is there.

```
BOOK/BOOK-CH0.pdf   everything before chapter 1
BOOK/BOOK-CH1.pdf   one file per chapter
BOOK/BOOK-CHX.pdf   appendices, references, index
```

## Install

There is nothing to `pip install`, ever. The PDF library is already inside the plugin. Pick the way that matches where you use Claude.

### In the Claude app (claude.ai, desktop app)

1. Open **Customize > Plugins** ([claude.ai/customize/plugins](https://claude.ai/customize/plugins)).
2. Select **Add > Add marketplace** and enter `alxtz/split-book-pdf` (or `https://github.com/alxtz/split-book-pdf`).
3. Find **split-book-pdf** in the list and select **Add**.

The plugin is saved to your account, so it also shows up in Claude Code the next time you sign in there with the same account (run `/reload-plugins` if a session is already open).

Code execution must be on for your account, because Claude runs a small script.

### In Claude Code (terminal)

Inside a Claude Code session, run:

```
/plugin marketplace add alxtz/split-book-pdf
/plugin install split-book-pdf@split-book-pdf
```

Or, without the plugin system, copy the folder `skills/split-book-pdf` into `~/.claude/skills/`.

To get a newer version later, run `/plugin marketplace update split-book-pdf`.

## Requirements: where the script runs

Claude runs the script wherever its own commands run, so you need Python 3.9 or newer there:

| Where you use Claude | Where the script runs | What you need |
|---|---|---|
| Claude app (web, desktop, mobile) | Claude's cloud workspace | Nothing. Python is already there. |
| Claude Code | Your own computer | `python3` 3.9+ (macOS and most Linux already have it; on Windows, install Python from [python.org](https://www.python.org/downloads/) once) |

You never run the script yourself. Claude does.

## Giving Claude your book

- **Claude Code**: just name the file, e.g. `~/Downloads/book.pdf`. The chapters are written next to it.
- **Claude desktop app**: let Claude reach the folder that holds the book (use **Add folder**, or approve when Claude asks for access). Claude copies the book into its workspace, splits it there and writes the chapters back into that folder.
- **claude.ai in a browser**: attach the PDF to your message. You get the chapter files back in the chat to download. Very large books may be over the upload limit; use the desktop app for those.

## Use it

Ask in your own words, or type `/split-book-pdf` in the message box:

- "Split `~/Downloads/analysis.pdf` by chapter, and call it MRA."
- "This scanned book has no bookmarks. Can you cut it into chapters?"
- "Split this textbook, but give each appendix its own file."

Claude shows the cut table first and splits only after you agree. You can ask for other names or another layout at that point.

## What it runs, reads and writes

- It runs one Python script, `skills/split-book-pdf/scripts/bookpdf.py`. The pypdf library that it uses is included as source in the `vendor` folder beside it.
- The script works where Claude runs its commands. It uses no network, sends nothing anywhere and keeps no data.
- Claude reads text and some pages of your book in order to choose the cuts, so that content becomes part of your conversation with Claude.
- It writes the new folder with the chapters, plus a few small working files in a temporary folder. It never changes the original PDF and never overwrites an existing folder.

Only split books that you have the right to copy.

## Try it on a sample

This writes a small made-up book with faulty bookmarks. The correct cuts are listed at the top of the script.

```
python3 tests/make_sample_book.py sample.pdf
```

## If something goes wrong

- **"already exists; nothing written"**: there is already a folder with that name. Choose another name.
- **"the PDF needs a password" or "AES encryption"**: save a copy without encryption first.
- **A cut is wrong**: tell Claude the right page. The original is untouched, so you can split again into a new folder.
- **Python is not found** (Claude Code only): install it from python.org, then try again.
- **Claude doesn't use the skill**: check that the plugin is turned on in **Customize > Plugins** (or `/plugin` in Claude Code), or type `/split-book-pdf` to pick it yourself.
- **Adding the marketplace fails**: make sure you typed `alxtz/split-book-pdf` exactly. On a Team or Enterprise plan, an Owner may have to allow adding your own marketplaces.

Questions and bugs: https://github.com/alxtz/split-book-pdf/issues

## License

MIT. The packages in `vendor` have their own licenses, which are included there.
