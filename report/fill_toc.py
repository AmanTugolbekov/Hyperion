# -*- coding: utf-8 -*-
"""Reads real page numbers out of the exported PDF into toc_pages.json.

The table of contents is static text, so it has to be filled from a first
pass: build, convert, run this, build again. Headings are located by their
type size rather than by searching for their text, because the contents page
and the two lists quote every heading and caption verbatim.
"""
import json
import sys

import pymupdf

from build_report import TOC, FIGURES, TABLES

PDF = sys.argv[1] if len(sys.argv) > 1 else 'CSC_24_0000.pdf'

HEADING1_PT = 16
HEADING2_PT = 13
CAPTION_PT = 10.5


def collect(doc):
    """Page number of every heading and caption, keyed by its text."""
    seen = {}
    for number, page in enumerate(doc, start=1):
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                text = ''.join(s['text'] for s in line['spans']).strip()
                if not text:
                    continue
                size = max(s['size'] for s in line['spans'])
                is_heading = abs(size - HEADING1_PT) < 0.6 or \
                    abs(size - HEADING2_PT) < 0.6
                is_caption = abs(size - CAPTION_PT) < 0.3 and (
                    text.startswith('Figure ') or text.startswith('Table '))
                if not (is_heading or is_caption):
                    continue
                if is_caption:
                    text = text.split('.')[0]
                seen.setdefault(text, number)
    return seen


doc = pymupdf.open(PDF)
seen = collect(doc)

wanted = [t for t, _ in TOC]
wanted += [f'Figure {n}' for n, *_ in FIGURES]
wanted += [f'Table {n}' for n, _ in TABLES]

found = {t: seen[t] for t in wanted if t in seen}
missing = [t for t in wanted if t not in seen]

json.dump(found, open('toc_pages.json', 'w'), indent=1, ensure_ascii=False)
print(len(found), 'entries; missing:', missing or 'none')
