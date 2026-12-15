---
name: split-book-pdf
description: Split a textbook or other long book PDF into one file per chapter, judging the chapter boundaries from the book itself rather than trusting its bookmarks. Use whenever the user wants a book PDF split, cut up or broken into chapters (「拆這本」「把這本書切成一章一份」「拆 PDF」, "split this book by chapter"), or asks for a PDFsam / bookmark regex for a book, even if they do not name this skill. Not for pulling out a few given pages or for merging PDFs.
---

# Split a book PDF by chapter

You decide where the cuts go; `scripts/bookpdf.py` only gathers evidence and carries out the plan. It has no notion of what a chapter is, on purpose: every book breaks a fixed rule somewhere, so read the evidence and think.

## Default layout

A new folder beside the original, named after a short code for the book: `GML/GML-CH0.pdf`, `GML/GML-CH1.pdf`, … `GML/GML-CHX.pdf`.

- **CH0**: everything before chapter 1 (cover, preface, contents), as one file. A real Chapter 0 goes in here too; mention it when it happens.
- **CH1…CHn**: one file per chapter, numbered as the book numbers them
- **CHX**: from the first appendix to the last page, as one file. Without an appendix, it starts at the first back matter, such as References.

This is only a default. If the user wants other names, separate appendices or whole Parts, or has said so before, do that instead. Either way every page lands in some file, and the original is never changed.

## Steps

The script is in this skill's folder. Run it with any Python 3.9+ (`python3`, or `py` on Windows), giving its full path:

```bash
python3 "<this skill's folder>/scripts/bookpdf.py" inspect BOOK.pdf
```

It installs nothing and uses no network. Below, `B` stands for that command up to the script's name.

1. **Gather.** `B inspect BOOK.pdf` gives the page count, whether there is a text layer, page labels, and bookmarks with hidden characters made visible.
2. **Understand the book.** Read its contents pages (`B pages`, or `B excerpt` to see them) and compare them with the bookmarks. Settle: what are the chapters, what comes before and after, which are missing or at an odd level? Where the two disagree, the pages themselves decide.
3. **Look at every cut.** `B excerpt BOOK.pdf 47-50,175-177 OUT.pdf` copies up to 10 pages into a small PDF in a temporary folder; then read that PDF so that you see the pages, not only their text. The command prints which excerpt page is which book page. See the opening page of each chapter and the page before it. Bookmarks are often a page off, and a wrong one looks perfectly normal in a list.
4. **Write the plan** as JSON in the temporary folder (format in the script's docstring) and run `B check BOOK.pdf PLAN.json`.
5. **Show the cut table and wait for the user's OK**: file name, PDF page range, page count, content. Below it, say in a line each what you had to judge: a bookmark you overruled, a chapter without one, anything you are unsure of. Propose the short code if they gave none.
6. **Split** after the OK: `B split BOOK.pdf PLAN.json OUTDIR`. It refuses an existing folder, so nothing can be overwritten. If that happens, ask for another name; do not delete the folder. Report the verified counts.

## How books go wrong

Examples of how books differ, not a checklist to match against:

- **A bookmark a page early**, landing on the last exercises of the previous chapter.
- **A chapter with no bookmark**, which only the contents page shows.
- **Hidden characters in titles**, such as a carriage return in "1.␍Introduction". These break a bookmark regex, so allow for them if the user wants one.
- **Chapters at level 2, under Parts.** Put a Part's title page with the chapter after it, since it introduces what follows.
- **No bookmarks.** Work from the contents page. Printed page numbers differ from PDF pages, so find the offset at one chapter and test it at others; it can shift at plates or blank pages. `B grep` finds leads, but running headers match too.
- **No text layer (a scan).** Use `excerpt` for the contents and the openings. Splitting does not need OCR.
- **A chapter that starts mid-page.** Cutting there would take the end of the previous chapter away from it. Set `"shares_first_page": true` so that both files hold the page, and say so under the table.
- **Not a plain book** (proceedings, several volumes in one file, solutions at the end). Work out what unit the user would want to read, and propose that.

If the evidence stays unclear, show the pages in question and ask. A wrong cut costs the user more than a question.
