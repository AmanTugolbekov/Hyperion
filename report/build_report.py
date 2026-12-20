# -*- coding: utf-8 -*-
"""Builds CSC_24_0000.docx from content.py using the styles in docx_style.py.

Run twice: the first pass writes the document with blank page numbers in the
table of contents, fill_toc.py reads the real numbers out of the exported PDF
into toc_pages.json, and the second pass writes them in. See README_build.md.
"""

import json
import os

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import content as C
import docx_style as S

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'figures')
OUT = os.path.join(HERE, 'CSC_24_0000.docx')
TOC_PAGES = os.path.join(HERE, 'toc_pages.json')

# Table of contents: heading text, level, and the width the entry reserves.
TOC = [
    ('Abstract', 1), ('Table of Contents', 1), ('List of Figures', 1),
    ('List of Tables', 1),
    ('1. Introduction', 1),
    ('1.1 Background', 2), ('1.2 Report Structure', 2),
    ('2. Problem Statement and Objectives', 1),
    ('2.1 Problem Statement', 2), ('2.2 Objectives', 2),
    ('2.3 Scope, Assumptions and Limitations', 2),
    ('3. Requirements and Constraints', 1),
    ('3.1 Requirements', 2), ('3.2 Constraints', 2),
    ('4. System Design', 1),
    ('4.1 Architecture', 2), ('4.2 Hardware Design', 2),
    ('4.3 Software Design', 2),
    ('5. Development Process', 1),
    ('5.1 Development Log', 2), ('5.2 Prototype Versions', 2),
    ('6. Implementation', 1),
    ('6.1 Development Environment', 2), ('6.2 Build and Integration', 2),
    ('6.3 Core Logic', 2),
    ('7. Testing and Results', 1),
    ('7.1 Test Setup', 2), ('7.2 Test Plan', 2), ('7.3 Test Results', 2),
    ('7.4 Summary of Results', 2),
    ('8. Discussion', 1),
    ('8.1 Objective Assessment', 2), ('8.2 Findings and Limitations', 2),
    ('9. Conclusion and Future Work', 1),
    ('9.1 Conclusion', 2), ('9.2 Future Work', 2),
    ('References', 1),
    ('Appendix A. Source Code and Reproduction', 1),
    ('A.1 Repositories and Versions', 2),
    ('A.2 Installation and Reproduction', 2),
    ('A.3 Demonstration Links', 2),
    ('Appendix B. Test Records and Evidence', 1),
    ('B.1 Evidence Log', 2), ('B.2 Figures', 2),
]

FIGURES = [
    (1, 'System architecture: the ground station, the aircraft and the three '
        'links between them', 'fig_architecture.png', 14.0),
    (2, 'The modelled replacement airframe, exploded view',
        'fig_frame_exploded.png', 13.0),
    (3, 'The cardboard airframe assembled with the donor aircraft\u2019s flight '
        'board, motors and propellers', 'fig_assembly_bench.jpg', 9.5),
    (4, 'The ground station flight screen', 'fig_app_flight_screen.jpg', 15.0),
    (5, 'The browser flight trainer', 'fig_simulator.jpg', 15.0),
    (6, 'Still captured through the application from the aircraft camera, '
        '320 x 240 px (T-04)', 'fig_camera_capture.jpg', 8.47),
    (7, 'The cardboard airframe during construction, from the build '
        'recording', 'fig_build_video_still.jpg', 7.0),
    (8, 'The flight trainer driven by the Arduino stick controller, from the '
        'demonstration recording', 'fig_sim_video_still.jpg', 7.0),
]

TABLES = [
    (1, 'Project objectives and their acceptance criteria'),
    (2, 'Functional and non-functional requirements'),
    (3, 'Development log'),
    (4, 'Test plan'),
    (5, 'Test results'),
    (6, 'Repositories and the versions the results were produced from'),
    (7, 'Evidence log'),
]


def pages():
    if os.path.exists(TOC_PAGES):
        return json.load(open(TOC_PAGES))
    return {}


# --- small helpers ---------------------------------------------------------

def para(doc, text, style='RBody'):
    return doc.add_paragraph(text, style=style)


def body(doc, paragraphs):
    for text in paragraphs:
        para(doc, text)


def h1(doc, text, first=False):
    return doc.add_paragraph(
        text, style='RHeading1NoBreak' if first else 'RHeading1')


def h2(doc, text):
    return doc.add_paragraph(text, style='RHeading2')


def h3(doc, text):
    return doc.add_paragraph(text, style='RHeading3')


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style='RList')
        p.add_run('\u2013\u2003' + item)


def figure(doc, number, page_pos=None):
    num, caption, filename, width = next(f for f in FIGURES if f[0] == number)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    # Without this the image and its caption can land on different pages.
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(FIG, filename), width=Cm(width))
    cap = doc.add_paragraph(style='RCaption')
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run(f'Figure {num}. {caption}')


def table_caption(doc, number):
    num, caption = next(t for t in TABLES if t[0] == number)
    doc.add_paragraph(f'Table {num}. {caption}', style='RTableCaption')


def table(doc, header, rows, widths):
    t = doc.add_table(rows=1, cols=len(header))
    for cell, text in zip(t.rows[0].cells, header):
        cell.paragraphs[0].add_run(text)
    for row in rows:
        cells = t.add_row().cells
        for cell, text in zip(cells, row):
            cell.paragraphs[0].add_run(str(text))
    S.style_table(t, widths)
    doc.add_paragraph(style='RBody')
    return t


# --- front matter ----------------------------------------------------------

def cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(os.path.join(FIG, 'logo_alatoo.png'), width=Cm(3.2))

    doc.add_paragraph('ALA-TOO INTERNATIONAL UNIVERSITY',
                      style='RCoverInstitution')
    doc.add_paragraph('IT and Business College', style='RCoverInstitution')

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(36)

    doc.add_paragraph('PROJECT REPORT', style='RCoverLabel')
    doc.add_paragraph(C.COVER['title'], style='RCoverTitle')
    sub = doc.add_paragraph(C.COVER['subtitle'], style='RCoverDetail')
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_after = Pt(36)

    rows = [
        ('Team', C.COVER['team_name']),
        ('Team ID', C.COVER['team_id']),
        ('Team members', C.COVER['members'][0]),
    ]
    for label, value in rows:
        p = doc.add_paragraph(style='RCoverDetail')
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)
    for member in C.COVER['members'][1:]:
        p = doc.add_paragraph(style='RCoverDetail')
        p.paragraph_format.left_indent = Cm(3.4)
        p.add_run(member)

    for label, value in [('Instructor', C.COVER['instructor']),
                         ('Class', C.COVER['class_group']),
                         ('Term', C.COVER['semester']),
                         ('Date', C.COVER['date'])]:
        p = doc.add_paragraph(style='RCoverDetail')
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)


def toc(doc, page_map):
    h1(doc, 'Table of Contents')
    section = doc.sections[0]
    width = section.page_width - section.left_margin - section.right_margin
    from docx.enum.text import WD_TAB_ALIGNMENT
    for text, level in TOC:
        p = doc.add_paragraph(style='RToc' if level == 1 else 'RTocSub')
        stops = p.paragraph_format.tab_stops
        stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT,
                           leader_from_string('dot'))
        run = p.add_run(text)
        run.bold = (level == 1)
        p.add_run('\t' + str(page_map.get(text, '')))


def leader_from_string(name):
    from docx.enum.text import WD_TAB_LEADER
    return {'dot': WD_TAB_LEADER.DOTS}[name]


def list_of_figures(doc, page_map):
    h1(doc, 'List of Figures')
    section = doc.sections[0]
    width = section.page_width - section.left_margin - section.right_margin
    from docx.enum.text import WD_TAB_ALIGNMENT
    for num, caption, _f, _w in FIGURES:
        p = doc.add_paragraph(style='RToc')
        p.paragraph_format.tab_stops.add_tab_stop(
            width, WD_TAB_ALIGNMENT.RIGHT, leader_from_string('dot'))
        p.add_run(f'Figure {num}. {caption}')
        p.add_run('\t' + str(page_map.get(f'Figure {num}', '')))

    h1(doc, 'List of Tables')
    for num, caption in TABLES:
        p = doc.add_paragraph(style='RToc')
        p.paragraph_format.tab_stops.add_tab_stop(
            width, WD_TAB_ALIGNMENT.RIGHT, leader_from_string('dot'))
        p.add_run(f'Table {num}. {caption}')
        p.add_run('\t' + str(page_map.get(f'Table {num}', '')))


# --- body ------------------------------------------------------------------

def build():
    doc = S.build_document()
    S.add_header_footer(doc, 'Hyperion \u2014 Project Report',
                        C.COVER['team_id'])
    page_map = pages()

    cover(doc)

    h1(doc, 'Abstract')
    para(doc, C.ABSTRACT)
    p = doc.add_paragraph(style='RBody')
    p.add_run('Keywords: ').bold = True
    p.add_run('drone, Wi-Fi control protocol, reverse engineering, Flutter, '
              'ground station, protocol conformance testing, parametric '
              'airframe design.')

    toc(doc, page_map)
    list_of_figures(doc, page_map)

    # 1
    h1(doc, '1. Introduction')
    body(doc, C.CH1_INTRO)
    h2(doc, '1.1 Background')
    body(doc, C.CH1_BACKGROUND)
    h2(doc, '1.2 Report Structure')
    para(doc,
         'Chapter 2 states the problem and the objectives it was broken into. '
         'Chapter 3 records the requirements and the constraints that shaped '
         'them. Chapter 4 describes the design of the system, Chapter 5 how '
         'it was developed and Chapter 6 how it was implemented. Chapter 7 '
         'reports the tests and their results, Chapter 8 assesses the '
         'objectives against them, and Chapter 9 concludes and sets out what '
         'should follow. Appendix A lists the sources and how to reproduce '
         'the results; Appendix B holds the test records and evidence.')

    # 2
    h1(doc, '2. Problem Statement and Objectives')
    h2(doc, '2.1 Problem Statement')
    body(doc, C.CH2_PROBLEM)
    h2(doc, '2.2 Objectives')
    para(doc,
         'The problem was broken into six objectives, each with a criterion '
         'fixed before testing and a test that establishes whether it was '
         'reached. Chapter 8 assesses each against its criterion.')
    table_caption(doc, 1)
    table(doc, ['ID', 'Objective', 'Acceptance criterion', 'Test'],
          C.OBJECTIVES, [1.3, 4.9, 7.4, 2.4])
    h2(doc, '2.3 Scope, Assumptions and Limitations')
    body(doc, C.CH2_SCOPE)

    # 3
    h1(doc, '3. Requirements and Constraints')
    h2(doc, '3.1 Requirements')
    para(doc,
         'Requirements FR-01 to FR-07 are functional and NFR-01 to NFR-05 '
         'are non-functional. Each carries the measure used to decide whether '
         'it was satisfied and the test that applied it.')
    table_caption(doc, 2)
    table(doc, ['ID', 'Requirement', 'Measure and test'],
          C.REQUIREMENTS, [1.5, 7.3, 7.2])
    h2(doc, '3.2 Constraints')
    body(doc, C.CH3_CONSTRAINTS)

    # 4
    h1(doc, '4. System Design')
    h2(doc, '4.1 Architecture')
    body(doc, C.CH4_ARCHITECTURE)
    figure(doc, 1)
    h2(doc, '4.2 Hardware Design')
    body(doc, C.CH4_HARDWARE)
    figure(doc, 2)
    figure(doc, 3)
    h2(doc, '4.3 Software Design')
    body(doc, C.CH4_SOFTWARE)
    figure(doc, 4)
    figure(doc, 5)

    # 5
    h1(doc, '5. Development Process')
    h2(doc, '5.1 Development Log')
    para(doc,
         'The log below records the dated milestones of the project, the '
         'observation each produced and the decision taken from it. Evidence '
         'identifiers refer to Appendix B.1.')
    table_caption(doc, 3)
    table(doc, ['Date', 'Milestone', 'Observation', 'Decision'],
          C.DEV_LOG, [2.3, 4.4, 4.6, 4.7])
    h2(doc, '5.2 Prototype Versions')
    body(doc, C.CH5_PROTOTYPE)

    # 6
    h1(doc, '6. Implementation')
    h2(doc, '6.1 Development Environment')
    body(doc, C.CH6_ENVIRONMENT)
    h2(doc, '6.2 Build and Integration')
    body(doc, C.CH6_BUILD)
    h2(doc, '6.3 Core Logic')
    body(doc, C.CH6_LOGIC)
    lines = C.CODE_LISTING.split('\n')
    for i, line in enumerate(lines):
        style = 'RCodeLast' if i == len(lines) - 1 else 'RCode'
        doc.add_paragraph(line, style=style)
    body(doc, C.CH6_LOGIC_AFTER)

    # 7
    h1(doc, '7. Testing and Results')
    h2(doc, '7.1 Test Setup')
    body(doc, C.CH7_SETUP)
    h2(doc, '7.2 Test Plan')
    table_caption(doc, 4)
    table(doc, ['ID', 'Requirement', 'Procedure', 'Expected result'],
          C.TEST_PLAN, [1.3, 2.8, 5.8, 6.1])
    h2(doc, '7.3 Test Results')
    table_caption(doc, 5)
    table(doc, ['ID', 'Observed result', 'Evidence', 'Verdict'],
          C.TEST_RESULTS, [1.3, 9.9, 2.1, 2.7])
    h2(doc, '7.4 Summary of Results')
    body(doc, C.CH7_SUMMARY)

    # 8
    h1(doc, '8. Discussion')
    h2(doc, '8.1 Objective Assessment')
    body(doc, C.CH8_ASSESSMENT)
    h2(doc, '8.2 Findings and Limitations')
    body(doc, C.CH8_FINDINGS)

    # 9
    h1(doc, '9. Conclusion and Future Work')
    h2(doc, '9.1 Conclusion')
    body(doc, C.CH9_CONCLUSION)
    h2(doc, '9.2 Future Work')
    para(doc, 'The next steps follow in the order the work depends on them.')
    bullets(doc, C.CH9_FUTURE)

    # References
    h1(doc, 'References')
    for ref in C.REFERENCES:
        doc.add_paragraph(ref, style='RReference')

    # Appendix A
    h1(doc, 'Appendix A. Source Code and Reproduction')
    h2(doc, 'A.1 Repositories and Versions')
    body(doc, C.APPENDIX_A1)
    table_caption(doc, 6)
    table(doc, ['Component', 'Repository', 'Commit', 'Key files'],
          C.SOURCE_TABLE, [3.6, 5.6, 1.8, 5.0])
    h2(doc, 'A.2 Installation and Reproduction')
    body(doc, C.APPENDIX_A2_INTRO)
    for i, (title, steps) in enumerate(C.APPENDIX_A2_STEPS, start=1):
        h3(doc, f'{i}. {title}')
        bullets(doc, steps)
    h2(doc, 'A.3 Demonstration Links')
    for label, url in C.DEMO_LINKS:
        p = doc.add_paragraph(style='RList')
        p.add_run('\u2013\u2003' + label + ': ')
        p.add_run(url)

    # Appendix B
    h1(doc, 'Appendix B. Test Records and Evidence')
    h2(doc, 'B.1 Evidence Log')
    para(doc,
         'Each record below is referred to by its identifier in Table 3 and '
         'Table 5. Where no record was kept, the test is reported as not '
         'tested rather than inferred.')
    table_caption(doc, 7)
    table(doc, ['ID', 'Supports', 'Location', 'What it records'],
          C.EVIDENCE_LOG, [1.3, 2.6, 5.1, 7.0])
    h2(doc, 'B.2 Figures')
    body(doc, C.APPENDIX_B2)
    figure(doc, 6)
    figure(doc, 7)
    figure(doc, 8)

    doc.save(OUT)
    return OUT


if __name__ == '__main__':
    path = build()
    print('wrote', path, os.path.getsize(path), 'bytes')
