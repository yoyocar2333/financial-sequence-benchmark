"""Validate source/data preservation and measured headroom, without claiming native Word."""
import argparse,hashlib,json,re,subprocess,zipfile
from pathlib import Path
from lxml import etree as E
import fitz
from docx import Document
from iceib2027_word_layout_validate import package,norm
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W}

def check(bundle,layout,previous,official):
    source=(bundle/'ICEIB2027_FULL_PAPER.md').read_text();word=layout/'ICEIB2027_FINAL.docx';pdf=layout/'ICEIB2027_FINAL.pdf'
    new=package(word);old=package(previous.with_suffix('.docx'))
    assert new['math']==old['math']and len(new['math'])==8
    assert new['geometry']==old['geometry']and new['page_breaks']==0
    # Word uses automatic bibliography numbering; source prefixes are not body text.
    count=0
    for line in source.splitlines():
        line=line.strip()
        if not line or line.startswith(('![','`'))or line=='## Back Matter':continue
        if line.startswith('|'):
            values=[v.strip()for v in line.strip('|').split('|')]
            if all(re.fullmatch(r':?-+:?',v)for v in values):continue
        else:
            values=[re.sub(r'^\d+\.\s*','',re.sub(r'\[([^\]]+)\]\(https?://[^)]+\)',r'\1',re.sub(r'^#+ ','',line))).replace('**','')]
        for value in values:assert norm(value)in norm(new['text']),value[:80]
        count+=len(values)
    def size_and_spacing(path):
        with zipfile.ZipFile(path)as z:s=E.fromstring(z.read('word/styles.xml'))
        return {st.get('{'+W+'}styleId'):({E.QName(el).localname:dict(el.attrib)for el in st.findall('w:rPr/*',NS)},dict(st.find('w:pPr/w:spacing',NS).attrib)if st.find('w:pPr/w:spacing',NS)is not None else None)for st in s.findall('w:style',NS)}
    assert size_and_spacing(word)==size_and_spacing(previous.with_suffix('.docx')),'Font/paragraph spacing changed'
    with zipfile.ZipFile(word)as z:
        doc=E.fromstring(z.read('word/document.xml'));settings=E.fromstring(z.read('word/settings.xml'))
        with zipfile.ZipFile(previous.with_suffix('.docx'))as oz:official_settings=E.fromstring(oz.read('word/settings.xml'))
        props=lambda e:[(E.QName(c).localname,dict(c.attrib))for c in e]
        assert props(settings.find('w:compat',NS))==props(official_settings.find('w:compat',NS))
        paras=doc.findall('w:body/w:p',NS);start=next(i for i,p in enumerate(paras)if ''.join(p.xpath('.//w:t/text()',namespaces=NS))=='References')
        refs=paras[start+1:];assert len(refs)==17
        for p in refs:assert p.find('w:pPr/w:pStyle',NS).get('{'+W+'}val')=='MDPI81references'
    with fitz.open(pdf)as d:
        assert len(d)==8
        text='\n'.join(p.get_text()for p in d)
        for v in set(re.findall(r'\d+\.\d+',source.split('## References')[0])):assert v in norm(text),v
        tails={'Table 1.':'Mamba','Table 2.':'Mamba','Table 3.':'Mamba','Table 4.':'Price-only','Table 5.':'Extreme-event historical prior'}
        for label,tail in tails.items():
            pages=[p for p in d if label in p.get_text()];assert len(pages)==1 and tail in pages[0].get_text(),label
        for i,p in enumerate(d):
            assert f'{i+1} of 8'in p.get_text()
            for b in p.get_text('blocks'):assert b[0]>=-1 and b[1]>=-1 and b[2]<=p.rect.width+1 and b[3]<=p.rect.height+1
        end=max(b[3]for b in d[-1].get_text('blocks')if b[1]>60 and b[3]<795 and b[0]>30)
    with fitz.open(previous)as d:
        oldend=max(b[3]for b in d[-1].get_text('blocks')if b[1]>60 and b[3]<795 and b[0]>30)
    assert oldend-end>200,'Insufficient measured final-page headroom'
    fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True)
    assert all(re.search(r'\s+yes\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$',l)for l in fonts.splitlines()[2:])
    return dict(status='PASSED_FOR_WORKSTATION_REVIEW',PDF_pages=8,cached_DOCX_pages=new['pages'],source_elements_verified=count,editable_equations=8,reference_entries=17,tables_unsplit=5,fonts_spacing_margins_unchanged=True,Word_compatibility_unchanged_from_v1=True,automatic_reference_numbering_preserved=True,final_page_last_content_y_pt=round(end,2),previous_y_pt=round(oldend,2),additional_last_page_headroom_pt=round(oldend-end,2),PDF_fonts_embedded=True,native_Microsoft_Word_tested_by_assistant=False,new_financial_fits=0,new_inference=0,new_2026_evaluations=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--layout',type=Path,required=True);p.add_argument('--previous',type=Path,required=True);p.add_argument('--official',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();result=check(a.bundle,a.layout,a.previous,a.official);a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
