"""Build a public author manuscript from owned Markdown, without a publisher template.

Requires python-docx. The journal-formatted review documents are separate artifacts.
"""
import argparse,json,re
from pathlib import Path
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm,Pt,Cm
from iceib2027_r7_docx import add_inline,add_field

def main(bundle,out):
    out.mkdir(parents=True,exist_ok=True);(out/'checks').mkdir(exist_ok=True)
    doc=Document();sec=doc.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297)
    sec.top_margin=sec.bottom_margin=Mm(24);sec.left_margin=sec.right_margin=Mm(25)
    sec.header_distance=sec.footer_distance=Mm(10)
    for name,size,bold,after in [('Normal',11,False,6),('Title',17,True,12),('Heading 1',13,True,8),('Heading 2',12,True,6)]:
        s=doc.styles[name];s.font.name='Liberation Serif';s.font.size=Pt(size);s.font.bold=bold
        s.paragraph_format.space_before=Pt(0);s.paragraph_format.space_after=Pt(after);s.paragraph_format.line_spacing=1.15
    for name,size in [('AuthorMetadata',10),('AuthorCaption',10),('AuthorTable',10.5),('AuthorReference',10),('AuthorStatement',10)]:
        s=doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);s.base_style=doc.styles['Normal'];s.font.name='Liberation Serif';s.font.size=Pt(size)
        s.paragraph_format.space_after=Pt(4);s.paragraph_format.line_spacing=1.05
    sec.header.paragraphs[0].text='Author manuscript · Round 8 · 2026-11-30'
    sec.header.paragraphs[0].style=doc.styles['AuthorMetadata']
    footer=sec.footer.paragraphs[0];footer.style=doc.styles['AuthorMetadata'];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    add_field(footer,'PAGE');footer.add_run(' / ');add_field(footer,'NUMPAGES')
    doc.core_properties.title='Diagnosing apparent predictive gains in financial machine learning'
    doc.core_properties.author='Hsieh Hao-Hsuan; Jian-Jiun Ding'
    doc.core_properties.subject='Public author manuscript; independent layout; source Round 8'
    lines=(bundle/'ICEIB2027_FULL_PAPER.md').read_text().splitlines();i=0;mode='front';counts=dict(tables=0,figures=0,equations=0)
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line:continue
        if line.startswith('# '):doc.add_paragraph(line[2:],'Title');continue
        if line.startswith('Hsieh Hao-Hsuan and Jian-Jiun Ding'):
            p=doc.add_paragraph();p.add_run(line).bold=True;continue
        if line.startswith(('Graduate Institute','* correspondence:','† ')):
            doc.add_paragraph(line,'AuthorMetadata');continue
        if line.startswith('## '):
            label=line[3:]
            if label=='Back Matter':mode='back';continue
            mode='references'if label=='References'else'abstract'if label=='Abstract'else'body'
            doc.add_paragraph(label,'Heading 1');continue
        if line.startswith('### '):doc.add_paragraph(line[4:],'Heading 2');continue
        if line.startswith('!['):
            image=bundle/re.search(r'\]\(([^)]+)\)',line).group(1)
            p=doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.add_run().add_picture(str(image),width=Cm(15.8));counts['figures']+=1;continue
        if re.match(r'^(Table|Figure) [0-9]+\.',line):
            p=doc.add_paragraph(line,'AuthorCaption');p.paragraph_format.keep_with_next=line.startswith('Table');continue
        if line.startswith('|'):
            block=[line]
            while i<len(lines)and lines[i].strip().startswith('|'):block.append(lines[i].strip());i+=1
            rows=[[x.strip()for x in t.strip('|').split('|')]for t in block];rows=[r for r in rows if not all(re.fullmatch(r':?-+:?',x)for x in r)]
            n=len(rows[0]);table=doc.add_table(rows=0,cols=n);table.autofit=False
            widths=([2.4,13.6]if n==2 else [2.8,2.2,2.2,2.2,2.2,2.2,2.2]if n==7 else [3.6,3.1,3.1,3.1,3.1]if n==5 else [9.4,2.2,2.2,2.2]if counts['tables']==4 else [5.5,3.5,3.5,3.5])
            widths=[16*w/sum(widths)for w in widths]
            for c,w in zip(table.columns,widths):c.width=Cm(w)
            for rid,row in enumerate(rows):
                tr=table.add_row()
                for j,(cell,value)in enumerate(zip(tr.cells,row)):
                    cell.width=Cm(widths[j]);p=cell.paragraphs[0];p.style=doc.styles['AuthorTable'];p.text=value
                    p.paragraph_format.keep_with_next=rid<len(rows)-1
                    if rid==0:
                        for run in p.runs:run.bold=True
                tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'));counts['tables']+=1;continue
        if line.startswith('`'):
            expr=line.split('` (',1)[0].strip('`');number=line.rsplit('(',1)[1].strip(')')
            t=doc.add_table(rows=1,cols=2);t.columns[0].width=Cm(14.5);t.columns[1].width=Cm(1.5)
            p=t.cell(0,0).paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            math=OxmlElement('m:oMath');r=OxmlElement('m:r');txt=OxmlElement('m:t');txt.text=expr;r.append(txt);math.append(r);p._p.append(math)
            p=t.cell(0,1).paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;p.text='('+number+')'
            counts['equations']+=1;continue
        style='AuthorReference'if mode=='references'else'AuthorStatement'if mode=='back'else'Normal'
        p=doc.add_paragraph(style=style);add_inline(p,line)
        p.paragraph_format.widow_control=True
    for p in doc.paragraphs:
        if p.style.name.startswith('Heading'):p.paragraph_format.keep_with_next=True
    for s in doc.styles:
        if s.name in ['Normal','Title','Heading 1','Heading 2']or s.name.startswith('Author'):
            fonts=s.element.get_or_add_rPr().get_or_add_rFonts()
            for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:fonts.attrib.pop(qn('w:'+key),None)
            for key in ['ascii','hAnsi','cs','eastAsia']:fonts.set(qn('w:'+key),'Liberation Serif')
    doc.save(out/'ICEIB2027_FULL_PAPER.docx')
    result=dict(source='research/ICEIB2027/round8/ICEIB2027_FULL_PAPER.md',publisher_template_loaded=False,publisher_logos=False,independent_author_layout=True,font='Liberation Serif',body_points=11,**counts)
    (out/'checks/AUTHOR_GENERATION.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.bundle,a.out)
