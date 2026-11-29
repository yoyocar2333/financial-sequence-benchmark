"""Restore the source-declared repository URI after LibreOffice PDF export.
Only link annotations change; text, coordinates, fonts, page count and science are preserved.
"""
import argparse,json,re
from pathlib import Path
import fitz

def main(bundle,layout):
    source=(bundle/'ICEIB2027_FULL_PAPER.md').read_text()
    uri=re.search(r'\[research repository\]\((https://github\.com/[^)]+)\)',source).group(1)
    path=layout/'ICEIB2027_FULL_PAPER.pdf'
    with fitz.open(path) as doc:
        before=[p.get_text() for p in doc];count=0
        for page in doc:
            if 'Data Availability Statement:' not in page.get_text():continue
            if any(x.get('uri')==uri for x in page.get_links()):continue
            for rect in page.search_for('research repository'):
                page.insert_link({'kind':fitz.LINK_URI,'from':rect,'uri':uri});count+=1
        if count:
            temp=path.with_name('linked.pdf');doc.save(temp,garbage=4,deflate=True)
    if count:temp.replace(path)
    with fitz.open(path) as doc:
        assert [p.get_text() for p in doc]==before
        assert any(x.get('uri')==uri for p in doc for x in p.get_links())
    result=dict(status='PASSED',link_from_authored_source=uri,inserted=count,page_text_unchanged=True)
    (layout/'checks/PDF_LINK_REPAIR.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--layout',type=Path,required=True)
    a=p.parse_args();main(a.bundle,a.layout)
