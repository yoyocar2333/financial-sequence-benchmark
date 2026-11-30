"""Repair Word layout ambiguities before real DOCX save/reopen/PDF export.

The intermediate has no asserted page count. Only the layout engine may compute it.
Publisher-template binaries must remain outside the public repository.
"""
import argparse,copy,json,zipfile
from pathlib import Path
from lxml import etree
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def auxiliary_layout(p):
    f=p.paragraph_format
    f.space_before=Pt(0);f.space_after=Pt(0);f.line_spacing=Pt(10)
    f.left_indent=Pt(0);f.right_indent=Pt(0);f.first_line_indent=Pt(0)
    f.keep_with_next=False;f.keep_together=False
    pr=p._p.get_or_add_pPr();flag=pr.find(qn('w:suppressLineNumbers'))
    if flag is None:flag=OxmlElement('w:suppressLineNumbers');pr.append(flag)
    flag.set(qn('w:val'),'1')

def repair(source,destination,report=None):
    source,destination=Path(source),Path(destination)
    assert source.resolve()!=destination.resolve(),'Preserve the previous document'
    doc=Document(source)
    content=lambda:'\n'.join(e.xml for e in doc.element.body if e.tag!=qn('w:sectPr'))
    body_xml=content()
    geometry=[(sec._sectPr.find(qn('w:pgSz')).xml,sec._sectPr.find(qn('w:pgMar')).xml)for sec in doc.sections]
    if doc.styles['Normal'].font.size is None:doc.styles['Normal'].font.size=Pt(11)
    added=[]
    for style in doc.styles:
        if style.type!=WD_STYLE_TYPE.PARAGRAPH:continue
        pr=style.element.get_or_add_rPr()
        if pr.find(qn('w:sz')) is None:
            cs=pr.find(qn('w:szCs'));size=int(cs.get(qn('w:val'))) if cs is not None else 22
            e=OxmlElement('w:sz');e.set(qn('w:val'),str(size));pr.append(e)
            added.append({'style':style.name,'Latin_half_points':size})
    for sec in doc.sections:
        for name in ['header','even_page_header']:
            h=getattr(sec,name);first=h.paragraphs[0]
            for extra in list(h.paragraphs)[1:]:
                border=extra._p.find('./'+qn('w:pPr')+'/'+qn('w:pBdr'))
                if border is not None:
                    pr=first._p.get_or_add_pPr();old=pr.find(qn('w:pBdr'))
                    if old is not None:pr.remove(old)
                    pr.append(copy.deepcopy(border))
                assert not extra.text.strip();extra._p.getparent().remove(extra._p)
            auxiliary_layout(first)
            for r in first.runs:r.font.size=Pt(8)
        for p in sec.first_page_header.paragraphs:auxiliary_layout(p)
        for name in ['footer','even_page_footer']:
            for p in getattr(sec,name).paragraphs:
                assert not p.text.strip();auxiliary_layout(p)
        footer=sec.first_page_footer
        if len(footer.paragraphs)>1:
            first,last=footer.paragraphs[0],footer.paragraphs[-1]
            border=first._p.find('./'+qn('w:pPr')+'/'+qn('w:pBdr'))
            if border is not None:last._p.get_or_add_pPr().append(copy.deepcopy(border))
            for p in list(footer.paragraphs)[:-1]:
                assert not p.text.strip();p._p.getparent().remove(p._p)
        for p in footer.paragraphs:
            auxiliary_layout(p)
            for r in p.runs:r.font.size=Pt(8)
    assert content()==body_xml,'Scientific body changed'
    assert geometry==[(sec._sectPr.find(qn('w:pgSz')).xml,sec._sectPr.find(qn('w:pgMar')).xml)for sec in doc.sections],'Page geometry changed'
    grids=0
    for sec in doc.sections:
        grid=sec._sectPr.find(qn('w:docGrid'))
        if grid is not None:grid.set(qn('w:type'),'default');grids+=1
    settings=doc.settings.element;updates=settings.findall(qn('w:updateFields'))
    if updates:
        updates[0].set(qn('w:val'),'true')
        for e in updates[1:]:settings.remove(e)
    destination.parent.mkdir(parents=True,exist_ok=True);doc.save(destination)
    # Invalidate inherited statistics; do not manually set Pages to a desired count.
    extended='http://schemas.openxmlformats.org/officeDocument/2006/extended-properties'
    stale=['Pages','Words','Characters','CharactersWithSpaces','Lines','Paragraphs','HeadingPairs','TitlesOfParts']
    temp=destination.with_suffix('.clean.docx')
    with zipfile.ZipFile(destination) as old,zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as new:
        for info in old.infolist():
            raw=old.read(info.filename)
            if info.filename=='docProps/app.xml':
                root=etree.fromstring(raw)
                for name in stale:
                    for e in root.findall('{'+extended+'}'+name):root.remove(e)
                raw=etree.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
            new.writestr(info,raw)
    temp.replace(destination)
    result=dict(scientific_body_unchanged=True,page_size_and_margins_unchanged=True,
        document_grids_disabled=grids,undefined_Latin_sizes_made_explicit=added,
        intended_body_font_points=doc.styles['Normal'].font.size.pt,defined_sizes_not_reduced=True,
        duplicate_updateFields_removed=max(0,len(updates)-1),stale_statistics_invalidated=True,
        page_count_asserted=False,requires_actual_save_reopen_export=True)
    if report:Path(report).write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path)
    a=p.parse_args();print(json.dumps(repair(a.input,a.output,a.report),indent=2))
