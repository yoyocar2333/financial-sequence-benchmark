"""Make the independent author-layout brief from the phase summary (python-docx 1.2)."""
import argparse
from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Mm, RGBColor

ROOT = Path(__file__).resolve().parent
INK = '153950'
TEAL = '116A64'


def paragraph(doc, text, size=11, color=INK, bold=False, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.19
    p.paragraph_format.widow_control = True
    text = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', text).replace('**','').replace('`','')
    r = p.add_run(text)
    r.font.name = 'Liberation Sans'
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor.from_string(color)
    r.bold = bold
    r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Serif TC')
    return p


def table(doc, rows):
    values = [[x.strip() for x in line.strip('|').split('|')] for line in rows if '---' not in line]
    tbl = doc.add_table(rows=len(values),cols=len(values[0]))
    tbl.autofit = False
    for i, row in enumerate(values):
        for j, text in enumerate(row):
            cell = tbl.cell(i,j)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.line_spacing = 1.08
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(text)
            r.font.name='Liberation Sans'
            r.font.size=Pt(9.5)
            r.bold=not i
            r.font.color.rgb=RGBColor.from_string('FFFFFF' if i==0 else INK)
            r._element.rPr.rFonts.set(qn('w:eastAsia'),'Noto Serif TC')
            shade = OxmlElement('w:shd')
            shade.set(qn('w:fill'),INK if not i else ('EAF3F1' if i%2 else 'F5F8FA'))
            cell._tc.get_or_add_tcPr().append(shade)
    paragraph(doc,'',size=3,after=1)


def build(out):
    doc = Document()
    doc.core_properties.author = 'RLF research project'
    doc.core_properties.title = 'Residual Learning and Forecast Representation | Phase 1'
    doc.core_properties.comments = ''
    s = doc.sections[0]
    s.page_height,s.page_width = Mm(297),Mm(210)
    s.top_margin,s.bottom_margin = Mm(21),Mm(19)
    s.left_margin,s.right_margin = Mm(19),Mm(19)
    s.header_distance,s.footer_distance = Mm(9),Mm(9)
    for area,text in [(s.header,'RLF    /    FINANCIAL SEQUENCE BENCHMARK                                        DEVELOPMENT STUDY    ·    01'),
                      (s.footer,'AUTHOR REPORT    /    v1    /    2026-12-18                                    AAPL + TSLA    /    2017–2022                 ')]:
        p=area.paragraphs[0]
        r=p.add_run(text)
        r.font.name='Liberation Sans'
        r.font.size=Pt(8)
        r.bold=True
        r.font.color.rgb=RGBColor.from_string(TEAL)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    p._p.append(field)
    chapters = (ROOT/'PHASE1_SUMMARY.md').read_text().split('\n## ')[1:]
    for i, chapter in enumerate(chapters):
        if i:
            doc.add_page_break()
        else:
            paragraph(doc,'Residual Learning and Forecast Representation',20,INK,True)
            paragraph(doc,'Target-aware stock-specific residual learning for financial time-series forecasting',11,TEAL,True,14)
        title, *lines = chapter.strip().splitlines()
        paragraph(doc,title,16,TEAL,True,10)
        pending=[]
        for line in [*lines,'']:
            if line.startswith('|'):
                pending.append(line)
                continue
            if pending:
                table(doc,pending)
                pending=[]
            if line.startswith('!['):
                image = line.split('](')[-1].rstrip(')')
                doc.add_picture(str(ROOT/image),width=Mm(171))
            elif line.startswith('### '):
                paragraph(doc,line[4:],12,TEAL,True,4)
            elif line.strip():
                paragraph(doc,line)
    doc.save(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    build(parser.parse_args().out)
