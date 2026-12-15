#!/usr/bin/env python3
"""Evidence and execution for splitting a book PDF. Makes no decision about what a chapter is.

  inspect BOOK.pdf                 facts, page labels, every bookmark at every level
  pages   BOOK.pdf 1-20,45         the first lines of text on those PDF pages
  grep    BOOK.pdf REGEX           PDF pages whose top lines match (a lead, not an answer)
  excerpt BOOK.pdf 47-50,175 OUT.pdf  copy up to 10 pages to a small PDF, to look at them
  check   BOOK.pdf PLAN.json       validate a plan and show the text on both sides of each cut
  split   BOOK.pdf PLAN.json OUT   validate, write OUT/<name>.pdf for each part, verify

All page numbers are 1-based PDF pages, never the numbers printed in the book.
PLAN.json: {"parts": [{"name": "GML-CH0", "start": 1, "end": 22, "title": "Front matter"}, ...]}
A part that starts mid-page may set "shares_first_page": true to repeat the previous part's last page.

Needs Python 3.9+ and nothing else: pypdf is bundled in vendor/. Installs nothing, uses no network.
"""
import argparse
import json
import logging
import re
import shutil
import sys
import tempfile
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("ERROR: Python 3.9 or newer is needed")
sys.dont_write_bytecode = True  # leave no cache files in the skill's folder
sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))

from pypdf import PdfReader, PdfWriter  # noqa: E402
from pypdf.errors import DependencyError  # noqa: E402

logging.getLogger("pypdf").setLevel(logging.CRITICAL)  # font warnings would bury the evidence


def die(msg):
    sys.exit(f"ERROR: {msg}")


def open_pdf(path):
    try:
        reader = PdfReader(path)
        if reader.is_encrypted and not reader.decrypt(""):
            die("the PDF needs a password")
    except DependencyError:
        die("this PDF uses AES encryption, which is not supported; ask the user for an unencrypted copy")
    return reader


def visible(s):
    """Escape characters that cannot be seen, so odd titles show up as odd."""
    out = "".join(c if c == " " or (c.isprintable() and not c.isspace()) else f"\\u{ord(c):04x}" for c in str(s))
    return re.sub(r"(\\u[0-9a-f]{4})\1{2,}", lambda m: f"{m[1]}(x{len(m[0]) // 6})", out)


def top_text(reader, page, lines):
    try:
        text = reader.pages[page - 1].extract_text() or ""
    except Exception as e:  # a broken page must not hide the others
        return f"<text extraction failed: {e}>"
    rows = [r.strip() for r in text.splitlines() if r.strip()]
    return " | ".join(visible(r)[:100] for r in rows[:lines]) or "<no text: look at the page itself>"


def parse_pages(spec, total):
    out = []
    for chunk in spec.split(","):
        a, _, b = chunk.partition("-")
        out += range(int(a), int(b or a) + 1)
    bad = [p for p in out if not 1 <= p <= total]
    if bad:
        die(f"pages outside 1-{total}: {bad[:5]}")
    return out


def cmd_inspect(a):
    r = open_pdf(a.pdf)
    n = len(r.pages)
    sample = sorted({max(1, round(n * i / 10)) for i in range(1, 10)})
    with_text = sum(not top_text(r, p, 1).startswith("<") for p in sample)
    print(f"pages: {n}\ntext layer: {with_text}/{len(sample)} sampled pages have text")
    try:
        labels = r.page_labels
        print("page labels (PDF page=label):", ", ".join(f"{p}={labels[p - 1]}" for p in [1, *sample, n]))
    except Exception as e:
        print(f"page labels: unreadable ({e})")

    rows = []

    def walk(items, level):
        for it in items:
            if isinstance(it, list):
                walk(it, level + 1)
                continue
            try:
                p = r.get_destination_page_number(it)
            except Exception:
                p = None
            rows.append((level, None if p is None or p < 0 else p + 1, visible(it.title)))

    try:
        walk(r.outline, 1)
    except Exception as e:
        print(f"bookmarks: unreadable ({e})")
    print(f"bookmarks: {len(rows)}")
    for level, p, title in rows:
        if level <= a.depth:
            print(f"  L{level} p{p if p else '?'}\t{'  ' * (level - 1)}{title}")


def cmd_pages(a):
    r = open_pdf(a.pdf)
    for p in parse_pages(a.pages, len(r.pages)):
        print(f"p{p}: {top_text(r, p, a.lines)}")


def cmd_grep(a):
    r = open_pdf(a.pdf)
    rx = re.compile(a.regex, re.I)
    for p in range(1, len(r.pages) + 1):
        t = top_text(r, p, a.lines)
        if rx.search(t):
            print(f"p{p}: {t}")


def cmd_excerpt(a):
    r = open_pdf(a.pdf)
    pages = parse_pages(a.pages, len(r.pages))
    if len(pages) > 10:
        die("at most 10 pages per excerpt; make several")
    if Path(a.out).exists():
        die(f"{a.out} already exists")
    w = PdfWriter()
    for p in pages:
        w.add_page(r.pages[p - 1])
    w.write(a.out)
    print(f"{a.out}: " + ", ".join(f"page {i} = book p{p}" for i, p in enumerate(pages, 1)))


def load_plan(path, total):
    parts = json.loads(Path(path).read_text(encoding="utf-8"))["parts"]
    if not parts:
        die("the plan has no parts")
    errors, names, prev_end = [], set(), 0
    for i, x in enumerate(parts):
        name, s, e = x["name"], x["start"], x["end"]
        if not name or name in names or "/" in name or name.startswith("."):
            errors.append(f"bad or repeated name: {name!r}")
        names.add(name)
        if not 1 <= s <= e <= total:
            errors.append(f"{name}: range {s}-{e} is not inside 1-{total}")
        want = prev_end if i and x.get("shares_first_page") else prev_end + 1
        if s != want:
            errors.append(f"{name}: starts at {s}, expected {want} (gap or overlap)")
        prev_end = e
    if prev_end != total:
        errors.append(f"the last part ends at {prev_end}, the book has {total} pages")
    if errors:
        die("invalid plan\n  " + "\n  ".join(errors))
    return parts


def cmd_check(a):
    r = open_pdf(a.pdf)
    parts = load_plan(a.plan, len(r.pages))
    for x in parts:
        print(f"\n{x['name']}  p{x['start']}-{x['end']}  ({x['end'] - x['start'] + 1} pages)  {x.get('title', '')}")
        if x["start"] > 1:
            print(f"  before p{x['start'] - 1}: {top_text(r, x['start'] - 1, a.lines)}")
        print(f"  first  p{x['start']}: {top_text(r, x['start'], a.lines)}")
    print(f"\nplan OK: {len(parts)} parts cover all {len(r.pages)} pages")


def cmd_split(a):
    r = open_pdf(a.pdf)
    parts = load_plan(a.plan, len(r.pages))
    out = Path(a.out).expanduser()
    if out.exists():
        die(f"{out} already exists; nothing written. Choose another folder.")
    out.parent.mkdir(parents=True, exist_ok=True)
    # Build beside the target and rename at the end, so a failure leaves no half-filled folder.
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}-", dir=out.parent))
    try:
        for x in parts:
            w = PdfWriter()
            w.append(r, pages=(x["start"] - 1, x["end"]), import_outline=True)
            f = tmp / f"{x['name']}.pdf"
            w.write(f)
            w.close()
            got = PdfReader(f)
            want = x["end"] - x["start"] + 1
            if len(got.pages) != want:
                die(f"{f.name}: {len(got.pages)} pages, expected {want}")
            for here, there in ((1, x["start"]), (want, x["end"])):
                if top_text(got, here, 5) != top_text(r, there, 5):
                    die(f"{f.name}: page {here} does not match page {there} of the book")
            print(f"{f.name}\t{want} pages\t{f.stat().st_size / 1e6:.1f} MB")
        tmp.chmod(0o755)
        tmp.rename(out)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    shared = sum(bool(x.get("shares_first_page")) for x in parts)
    print(f"verified: {len(parts)} files, {len(r.pages)} book pages"
          + (f" + {shared} shared" if shared else "") + f", in {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)

    def add(name, fn, *extra):
        p = sub.add_parser(name)
        p.add_argument("pdf")
        for e in extra:
            p.add_argument(e)
        p.set_defaults(fn=fn)
        return p

    add("inspect", cmd_inspect).add_argument("--depth", type=int, default=3)
    add("pages", cmd_pages, "pages").add_argument("--lines", type=int, default=4)
    add("grep", cmd_grep, "regex").add_argument("--lines", type=int, default=4)
    add("excerpt", cmd_excerpt, "pages", "out")
    add("check", cmd_check, "plan").add_argument("--lines", type=int, default=3)
    add("split", cmd_split, "plan", "out")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
