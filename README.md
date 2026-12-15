# split-book-pdf

A Claude skill that splits a textbook PDF into one file per chapter.

Bookmarks in book PDFs are often wrong: a page early, missing a chapter, or not there at all. So Claude reads the contents page, looks at the page on each side of every cut, and shows you a table to approve. A small script then splits the file and checks that every page is there.

```
BOOK/BOOK-CH0.pdf   everything before chapter 1
BOOK/BOOK-CH1.pdf   one file per chapter
BOOK/BOOK-CHX.pdf   appendices, references, index
```

## Examples

- "Split `~/Downloads/analysis.pdf` by chapter, and call it MRA."
- "This scanned book has no bookmarks. Can you cut it into chapters?"
- "Split this textbook, but give each appendix its own file."

Claude shows the cut table first and splits only after you agree. You can ask for other names or another layout at that point.

## Install

```
/plugin marketplace add alxtz/split-book-pdf
/plugin install split-book-pdf@split-book-pdf
```

Or copy the folder `skills/split-book-pdf` into `~/.claude/skills/`.

You need Python 3.9 or newer. Nothing else is installed.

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
- **Python is not found**: install it from python.org, then try again.

Questions and bugs: https://github.com/alxtz/split-book-pdf/issues

## License

MIT. The packages in `vendor` have their own licenses, which are included there.
