#!/usr/bin/env python3
"""Write a small made-up book with faulty bookmarks, for trying the skill: make_sample_book.py OUT.pdf

Correct cuts: CH0 = 1-4, CH1 = 5-8, CH2 = 9-11, CH3 = 12-15, CHX = 16-18.
Faults: chapter 1 has a hidden character in its bookmark, chapter 2 has no bookmark,
and the bookmark of chapter 3 points one page too early.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/split-book-pdf/scripts/vendor"))

from pypdf import PdfWriter  # noqa: E402
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject  # noqa: E402

PAGES = [
    ["A Short Book of Gardens", "A made-up book for testing"],
    ["Contents", "Preface iii", "Chapter 1. Soil 1", "Chapter 2. Water 5", "Chapter 3. Light 8",
     "Appendix A. Tables 12", "References 13", "Index 14"],
    ["Preface", "This book exists only to be split."],
    ["Preface", "Thanks to everyone who reads it."],
    ["CHAPTER 1", "Soil", "1.1 What soil is"], ["2  1. SOIL"], ["1.2 COMPOST  3"], ["4  1. SOIL", "Exercises"],
    ["CHAPTER 2", "Water", "2.1 Rain"], ["6  2. WATER"], ["2.2 WELLS  7", "Exercises for Chapter 2"],
    ["CHAPTER 3", "Light", "3.1 Shade"], ["3.1 SHADE  9"], ["10  3. LIGHT"], ["3.2 SEASONS  11", "Exercises"],
    ["APPENDIX A", "Tables"], ["References"], ["Index"],
]
BOOKMARKS = [("Contents", 2), ("1.\rSoil", 5), ("3. Light", 11), ("Appendix A. Tables", 16), ("References", 17), ("Index", 18)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    w = PdfWriter()
    font = w._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica")}))
    for lines in PAGES:
        page = w.add_blank_page(420, 595)
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        stream = DecodedStreamObject()
        stream.set_data(("BT /F1 16 Tf 50 520 Td 28 TL " + " ".join(f"({t}) Tj T*" for t in lines) + " ET").encode())
        page[NameObject("/Contents")] = w._add_object(stream)
    for title, page in BOOKMARKS:
        w.add_outline_item(title, page - 1)
    w.write(sys.argv[1])


if __name__ == "__main__":
    main()
