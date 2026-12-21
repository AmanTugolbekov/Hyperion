"""Formatting engine for the project report.

Every setting here comes from Project_Report_Writing_Guide.pdf: A4 with 25.4 mm
margins, Times New Roman throughout and Consolas for code, 1.2 line spacing,
6 pt after body paragraphs, references double spaced with a hanging indent.
Keeping the rules in one file means the content file never has to think about
points and millimetres.
"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

BODY_FONT = 'Times New Roman'
CODE_FONT = 'Consolas'
BLACK = RGBColor(0, 0, 0)

LINE_SPACING = 1.2

# Typographic characters are normalised to plain ASCII on the way into the
# document, so the report uses only straight quotes and hyphens. The one
# exception is a letter that belongs to a person's name: "Schonherr" would be
# a misspelling, not a formatting choice.
PLAIN = {
    '\u2018': "'", '\u2019': "'",
    '\u201c': '"', '\u201d': '"',
    '\u2013': '-', '\u2014': '-', '\u2212': '-',
    '\u2026': '...', '\u2003': ' ', '\u2002': ' ', '\u00a0': ' ',
}


def plain(text):
    """Returns the text with typographic characters replaced by ASCII."""
    if not isinstance(text, str):
        return text
    for fancy, flat in PLAIN.items():
        text = text.replace(fancy, flat)
    return text


def _set_style_font(style, name, size, bold=False, italic=False, color=BLACK):
    font = style.font
    font.name = name
    font.size = Pt(size)
    font.bold = bold
    font.italic = italic
    font.color.rgb = color
    # python-docx sets only the Latin font; the East Asian slot has to be set
    # by hand or Word substitutes its own face for some characters.
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rfonts.set(qn(attr), name)


def _set_paragraph_format(style, *, before=0, after=6, spacing=LINE_SPACING,
                          align=WD_ALIGN_PARAGRAPH.LEFT, keep_with_next=False,
                          page_break_before=False, left_indent=0,
                          first_line_indent=0, hanging=None):
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    pf.alignment = align
    pf.keep_with_next = keep_with_next
    pf.page_break_before = page_break_before
    pf.left_indent = Cm(left_indent)
    if hanging is not None:
        pf.left_indent = Cm(hanging)
        pf.first_line_indent = Cm(-hanging)
    else:
        pf.first_line_indent = Cm(first_line_indent)


def build_document():
    """A blank document carrying every style the report needs."""
    doc = Document()

    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    for side in ('top', 'bottom', 'left', 'right'):
        setattr(section, f'{side}_margin', Mm(25.4))
    section.header_distance = Cm(1.27)
    section.footer_distance = Cm(1.27)
    # The cover carries no header, footer or visible page number, but still
    # counts as page 1.
    section.different_first_page_header_footer = True

    styles = doc.styles

    normal = styles['Normal']
    _set_style_font(normal, BODY_FONT, 12)
    _set_paragraph_format(normal)

    def add(name, base='Normal'):
        from docx.enum.style import WD_STYLE_TYPE
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = styles[base]
        return style

    body = add('RBody')
    _set_style_font(body, BODY_FONT, 12)
    _set_paragraph_format(body)

    h1 = add('RHeading1')
    _set_style_font(h1, BODY_FONT, 16, bold=True)
    _set_paragraph_format(h1, before=0, after=12, keep_with_next=True,
                          page_break_before=True)

    # Same as RHeading1 but without the page break, for the first heading on a
    # page that a break would otherwise leave blank.
    h1n = add('RHeading1NoBreak')
    _set_style_font(h1n, BODY_FONT, 16, bold=True)
    _set_paragraph_format(h1n, before=0, after=12, keep_with_next=True)

    h2 = add('RHeading2')
    _set_style_font(h2, BODY_FONT, 13, bold=True)
    _set_paragraph_format(h2, before=12, after=6, keep_with_next=True)

    h3 = add('RHeading3')
    _set_style_font(h3, BODY_FONT, 12, bold=True)
    _set_paragraph_format(h3, before=9, after=3, keep_with_next=True)

    caption = add('RCaption')
    _set_style_font(caption, BODY_FONT, 10.5, italic=True)
    _set_paragraph_format(caption, before=6, after=6)

    table_caption = add('RTableCaption')
    _set_style_font(table_caption, BODY_FONT, 10.5, italic=True)
    # The caption sits under its table, so it must not drag the next
    # paragraph onto its page.
    _set_paragraph_format(table_caption, before=4, after=10)

    code = add('RCode')
    _set_style_font(code, CODE_FONT, 10)
    _set_paragraph_format(code, before=0, after=0)

    code_last = add('RCodeLast')
    _set_style_font(code_last, CODE_FONT, 10)
    _set_paragraph_format(code_last, before=0, after=6)

    ref = add('RReference')
    _set_style_font(ref, BODY_FONT, 12)
    _set_paragraph_format(ref, before=0, after=0, spacing=2.0, hanging=1.27)

    toc = add('RToc')
    _set_style_font(toc, BODY_FONT, 11)
    _set_paragraph_format(toc, before=0, after=2)

    toc_sub = add('RTocSub')
    _set_style_font(toc_sub, BODY_FONT, 10.5)
    _set_paragraph_format(toc_sub, before=0, after=2, left_indent=0.6)

    cover_title = add('RCoverTitle')
    _set_style_font(cover_title, BODY_FONT, 20, bold=True)
    _set_paragraph_format(cover_title, after=12,
                          align=WD_ALIGN_PARAGRAPH.CENTER)

    cover_inst = add('RCoverInstitution')
    _set_style_font(cover_inst, BODY_FONT, 14, bold=True)
    _set_paragraph_format(cover_inst, after=6,
                          align=WD_ALIGN_PARAGRAPH.CENTER)

    cover_label = add('RCoverLabel')
    _set_style_font(cover_label, BODY_FONT, 16, bold=True)
    _set_paragraph_format(cover_label, after=10,
                          align=WD_ALIGN_PARAGRAPH.CENTER)

    cover_detail = add('RCoverDetail')
    _set_style_font(cover_detail, BODY_FONT, 12)
    _set_paragraph_format(cover_detail, before=0, after=0)

    listing = add('RList')
    _set_style_font(listing, BODY_FONT, 12)
    _set_paragraph_format(listing, before=0, after=6, hanging=0.63)

    return doc


# --- Page furniture --------------------------------------------------------

def _field(paragraph, instruction, size=9):
    """Inserts a Word field, used for the automatic page number."""
    run = paragraph.add_run()
    begin = OxmlElement('w:fldChar')
    begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = instruction
    end = OxmlElement('w:fldChar')
    end.set(qn('w:fldCharType'), 'end')
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    run.font.name = BODY_FONT
    run.font.size = Pt(size)
    return run


def add_header_footer(doc, header_left, header_right):
    """Running header on both sides of the page, page number lower right.

    The first page is the cover and keeps both empty.
    """
    section = doc.sections[0]

    header = section.header
    para = header.paragraphs[0]
    para.text = ''
    para.paragraph_format.line_spacing = 1.0
    para.paragraph_format.space_after = Pt(0)
    _set_tab_stops(para, section)
    run = para.add_run(f'{header_left}\t{header_right}')
    run.font.name = BODY_FONT
    run.font.size = Pt(9)
    _bottom_border(para)

    footer = section.footer
    fpara = footer.paragraphs[0]
    fpara.text = ''
    fpara.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fpara.paragraph_format.line_spacing = 1.0
    fpara.paragraph_format.space_before = Pt(0)
    _field(fpara, 'PAGE')

    # Cover: nothing in either.
    section.first_page_header.paragraphs[0].text = ''
    section.first_page_footer.paragraphs[0].text = ''


def _set_tab_stops(paragraph, section):
    from docx.enum.text import WD_TAB_ALIGNMENT
    width = section.page_width - section.left_margin - section.right_margin
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        width, WD_TAB_ALIGNMENT.RIGHT)


def _bottom_border(paragraph):
    ppr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '999999')
    borders.append(bottom)
    ppr.append(borders)


# --- Tables ----------------------------------------------------------------

def style_table(table, widths_cm=None):
    """Applies the guide's table rules: 10.5 pt, bold header, 2 mm padding."""
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    if widths_cm:
        _fixed_layout(table, widths_cm)
    _set_cell_margins(table, 2)
    _repeat_header(table.rows[0])

    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            if widths_cm:
                cell.width = Cm(widths_cm[c])
            for para in cell.paragraphs:
                pf = para.paragraph_format
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                pf.line_spacing = LINE_SPACING
                for run in para.runs:
                    run.font.name = BODY_FONT
                    run.font.size = Pt(10.5)
                    run.font.bold = (r == 0)
                    run.font.color.rgb = BLACK
    _table_borders(table)


def _fixed_layout(table, widths_cm):
    """Word and LibreOffice ignore per-cell widths unless the table itself is
    declared fixed-layout with a grid, so both are written here."""
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tbl_pr.append(layout)

    total = OxmlElement('w:tblW')
    total.set(qn('w:w'), str(int(sum(widths_cm) * 567)))
    total.set(qn('w:type'), 'dxa')
    tbl_pr.append(total)

    grid = table._tbl.find(qn('w:tblGrid'))
    if grid is not None:
        for col, width in zip(grid.findall(qn('w:gridCol')), widths_cm):
            col.set(qn('w:w'), str(int(width * 567)))


def _set_cell_margins(table, mm):
    tbl_pr = table._tbl.tblPr
    margins = OxmlElement('w:tblCellMar')
    for side in ('top', 'left', 'bottom', 'right'):
        node = OxmlElement(f'w:{side}')
        node.set(qn('w:w'), str(int(mm * 56.7)))  # twentieths of a point
        node.set(qn('w:type'), 'dxa')
        margins.append(node)
    tbl_pr.append(margins)


def _repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement('w:tblHeader')
    tr_pr.append(header)


def _table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        node = OxmlElement(f'w:{edge}')
        node.set(qn('w:val'), 'single')
        node.set(qn('w:sz'), '4')
        node.set(qn('w:color'), '7F7F7F')
        borders.append(node)
    tbl_pr.append(borders)


def page_break(doc):
    para = doc.add_paragraph()
    para.add_run().add_break(WD_BREAK.PAGE)
    return para
