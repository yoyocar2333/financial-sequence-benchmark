"""Validate real saved DOCX/PDF agreement, scientific text and native equation semantics."""
import argparse,hashlib,json,posixpath,re,subprocess,unicodedata,zipfile
from pathlib import Path
from lxml import etree as E
import fitz

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
A='http://schemas.openxmlformats.org/officeDocument/2006/extended-properties'
NS={'w':W,'m':M,'a':A}

def linear_math(e):
    tag=E.QName(e).localname
    if tag.endswith('Pr'):return ''
    if e.tag=='{'+M+'}t':return e.text or ''
    find=lambda name:e.find('{'+M+'}'+name)
    if tag=='d':
        p=find('dPr');b=p.find('{'+M+'}begChr')if p is not None else None;z=p.find('{'+M+'}endChr')if p is not None else None
        return (b.get('{'+M+'}val')if b is not None else '(')+','.join(linear_math(c)for c in e.findall('{'+M+'}e'))+(z.get('{'+M+'}val')if z is not None else ')')
    if tag=='f':return linear_math(find('num'))+'/'+linear_math(find('den'))
    if tag=='sSub':return linear_math(find('e'))+'_'+linear_math(find('sub'))
    return ''.join(linear_math(c)for c in e)

def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).replace('_','').replace('\u00ad','')

def package(path):
    with zipfile.ZipFile(path)as z:
        assert z.testzip() is None
        d=E.fromstring(z.read('word/document.xml'));settings=E.fromstring(z.read('word/settings.xml'));app=E.fromstring(z.read('docProps/app.xml'))
        text=''.join(d.xpath('//w:body//w:t/text()',namespaces=NS))
        math=[norm(linear_math(e))for e in d.findall('.//m:oMath',NS)]
        geometry={E.QName(e).localname:dict(e.attrib)for e in d.xpath('//w:sectPr/w:pgSz|//w:sectPr/w:pgMar',namespaces=NS)}
        media=set()
        # Abstract sources can retain an unused main-figure relationship. Compare
        # referenced graphics, not orphaned assets correctly pruned during saving.
        for part in z.namelist():
            if not re.fullmatch(r'word/(document|header[0-9]+|footer[0-9]+)\.xml',part):continue
            relfile=posixpath.dirname(part)+'/_rels/'+posixpath.basename(part)+'.rels'
            if relfile not in z.namelist():continue
            content=E.fromstring(z.read(part));ids=set(content.xpath('//@r:embed|//@r:id',namespaces={'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}))
            for rel in E.fromstring(z.read(relfile)):
                if rel.get('Id')not in ids or not rel.get('Type','').endswith('/image')or rel.get('TargetMode')=='External':continue
                target=rel.get('Target');target=target.lstrip('/')if target.startswith('/')else posixpath.normpath(posixpath.join(posixpath.dirname(part),target))
                media.add(hashlib.sha256(z.read(target)).hexdigest())
        return dict(text=text,math=math,geometry=geometry,media=media,unique_package_members=len(z.namelist())==len(set(z.namelist())),pages=int(app.findtext('a:Pages',namespaces=NS)or 0),update_fields=len(settings.findall('w:updateFields',NS)),grids=[e.get('{'+W+'}type')for e in d.findall('.//w:docGrid',NS)],page_breaks=len(d.xpath('//w:br[@w:type="page"]',namespaces=NS)))

def main(template,bundle,layout):
    baseline=layout/'source_before_word_repair';records=json.loads((layout/'checks/WORD_ROUNDTRIP.json').read_text());result={}
    for kind in ['FULL_PAPER','ABSTRACT','EXTENDED_ABSTRACT']:
        name='ICEIB2027_'+kind
        old=package(baseline/(name+'.docx'));new=package(layout/(name+'.docx'))
        assert old['text']==new['text'],'Scientific prose/numbers changed: '+kind
        assert old['math']==new['math'],'Native equation meaning changed: '+kind
        assert old['media']<=new['media'],'Figure/logo bytes changed: '+kind
        for prop in ['pgSz','pgMar']:
            for key,val in old['geometry'][prop].items():
                if E.QName(key).localname!='code':assert new['geometry'][prop].get(key)==val,(kind,prop,key)
        assert all(g!='lines'for g in new['grids'])
        assert new['page_breaks']==old['page_breaks']==0
        assert new['unique_package_members'],'Duplicate final DOCX ZIP parts'
        assert new['update_fields']<=1
        assert len(set(records[kind]['DOCX_save_reopen_page_counts']))==1
        with fitz.open(layout/(name+'.pdf'))as pdf:
            count=len(pdf);assert count==new['pages']==records[kind]['pages']
            assert records[kind]['exported_from_final_saved_DOCX']
            assert (4<=count<=8)if kind=='FULL_PAPER'else count==1
            text='\n'.join(p.get_text()for p in pdf);assert '\ufffd'not in text
            for number in set(re.findall(r'\d+\.\d+',old['text'])):assert number in norm(text),(kind,number)
            for i,p in enumerate(pdf):
                assert re.search(r'\b'+str(i+1)+' of '+str(count)+r'\b',p.get_text()),kind
                for b in p.get_text('blocks'):assert b[0]>=-1 and b[1]>=-1 and b[2]<=p.rect.width+1 and b[3]<=p.rect.height+1
            if kind=='FULL_PAPER':
                table_tails={'Table 1.':'Mamba','Table 2.':'Mamba'}
                meta=json.loads((bundle/'audits/MANUSCRIPT_METADATA.json').read_text())
                if meta.get('stage')=='ICEIB2027_R8':table_tails.update({'Table 3.':'Mamba','Table 4.':'Price-only','Table 5.':'Extreme-event historical prior'})
                for label,tail in table_tails.items():
                    pages=[p for p in pdf if re.search('(?m)^'+re.escape(label),p.get_text())]
                    assert len(pages)==1 and tail in pages[0].get_text(),'Split main table: '+label
                if meta.get('stage')=='ICEIB2027_R8':
                    assert len(re.findall(r'(?m)^Figure [12]\.',text))==2
                    # Catch a stale editable document even if its own PDF is consistent.
                    source=(bundle/'ICEIB2027_FULL_PAPER.md').read_text();checked=0
                    for line in source.splitlines():
                        line=line.strip()
                        if not line or line.startswith(('![','`'))or line=='## Back Matter':continue
                        if line.startswith('|'):
                            cells=[c.strip()for c in line.strip('|').split('|')]
                            if all(re.fullmatch(r':?-+:?',c)for c in cells):continue
                            values=cells
                        else:
                            value=re.sub(r'^#+ |^\d+\. (?=[A-Z])','',line)
                            value=re.sub(r'\[([^\]]+)\]\(https?://[^)]+\)',r'\1',value).replace('**','')
                            values=[value]
                        for value in values:assert norm(value)in norm(new['text']),'Stale DOCX vs Markdown: '+value[:80]
                        checked+=len(values)
                    assert (layout/'ICEIB2027_ABSTRACT.txt').read_text().strip()in source
                    assert (layout/'ICEIB2027_ABSTRACT.txt').read_text().strip()==(bundle/'ABSTRACT.md').read_text().split('\n\n',1)[1].strip()
                assert len(new['math'])==8
                assert 'jjding@ntu.edu.tw'in text and 'NSTC 114-2221-E-002-122-MY2'in text
                assert any('financial-sequence-benchmark'in link.get('uri','')for page in pdf for link in page.get_links())
            fonts=subprocess.check_output(['pdffonts',str(layout/(name+'.pdf'))],text=True)
            assert all(re.search(r'\s+yes\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$',line)for line in fonts.splitlines()[2:])
        result[kind]=dict(pages=count,cached_DOCX_pages=new['pages'],reopened_page_counts=records[kind]['DOCX_save_reopen_page_counts'],scientific_prose_and_numbers_SHA256=hashlib.sha256(new['text'].encode()).hexdigest(),scientific_text_exact=True,native_equations_unchanged=len(new['math']),original_images_preserved=True,page_dimensions_and_margins_unchanged=True,manual_page_breaks=0,duplicate_updateFields=False,fonts_embedded_in_PDF=True)
    result.update(status='PASSED',native_Microsoft_Word_runtime_tested=False,PDF_font_substitution='P052 for unavailable Palatino Linotype',new_financial_fits=0,new_2026_evaluation=0)
    (layout/'checks/WORD_LAYOUT_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--template',type=Path);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--layout',type=Path,required=True)
    a=p.parse_args();main(a.template,a.bundle,a.layout)
