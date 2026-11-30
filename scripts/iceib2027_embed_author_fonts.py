"""Embed licensed, unmodified Liberation Serif fonts in the independent author DOCX.

OOXML embedding preserves document text/styles. It is not native Word layout testing.
"""
import argparse,hashlib,json,struct,uuid,zipfile
from pathlib import Path
from lxml import etree as E

W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'

def obfuscate(raw,key):
    data=bytearray(raw);mask=uuid.UUID(key).bytes[::-1]
    for i in range(32):data[i]^=mask[i%16]
    return bytes(data)

def embedding_bits(raw):
    n=struct.unpack_from('>H',raw,4)[0]
    for i in range(n):
        tag,_,offset,_=struct.unpack_from('>4sIII',raw,12+16*i)
        if tag==b'OS/2':return struct.unpack_from('>H',raw,offset+8)[0]
    raise ValueError('Missing OS/2 embedding-rights field')

def main(source,out,fontdir,report):
    with zipfile.ZipFile(source)as z:parts={n:z.read(n)for n in z.namelist()}
    assert b'MDPI'not in parts['word/styles.xml'],'Use only the independent author layout'
    fonttable=E.fromstring(parts['word/fontTable.xml']);font=fonttable.find('{'+W+'}font[@{'+W+'}name="Liberation Serif"]')
    if font is None:font=E.SubElement(fonttable,'{'+W+'}font',{'{'+W+'}name':'Liberation Serif'})
    rp='word/_rels/fontTable.xml.rels'
    rels=E.fromstring(parts[rp])if rp in parts else E.Element('{'+PKG+'}Relationships',nsmap={None:PKG})
    proof=[]
    for kind,suffix in [('Regular','Regular'),('Bold','Bold'),('Italic','Italic'),('BoldItalic','BoldItalic')]:
        raw=(fontdir/('LiberationSerif-'+suffix+'.ttf')).read_bytes();assert embedding_bits(raw)==0,'Restricted font embedding'
        digest=hashlib.sha256(raw).hexdigest();key='{'+str(uuid.uuid5(uuid.NAMESPACE_URL,digest)).upper()+'}'
        target='fonts/author_'+suffix.lower()+'.odttf';id='authorFont'+kind
        encoded=obfuscate(raw,key);assert obfuscate(encoded,key)==raw
        parts['word/'+target]=encoded
        rel=E.SubElement(rels,'{'+PKG+'}Relationship',Id=id,Type=R+'/font',Target=target)
        child=font.find('{'+W+'}embed'+kind)
        if child is None:child=E.SubElement(font,'{'+W+'}embed'+kind)
        child.set('{'+R+'}id',id);child.set('{'+W+'}fontKey',key);child.set('{'+W+'}subsetted','false')
        proof.append(dict(style=kind,unmodified_font_sha256=digest,embedding_rights_bits=0,full_font=True))
    settings=E.fromstring(parts['word/settings.xml'])
    for name,val in [('embedTrueTypeFonts','true'),('saveSubsetFonts','false')]:
        el=settings.find('{'+W+'}'+name)
        if el is None:el=E.SubElement(settings,'{'+W+'}'+name)
        el.set('{'+W+'}val',val)
    types=E.fromstring(parts['[Content_Types].xml'])
    if types.find('{'+CT+'}Default[@Extension="odttf"]')is None:E.SubElement(types,'{'+CT+'}Default',Extension='odttf',ContentType='application/vnd.openxmlformats-officedocument.obfuscatedFont')
    for name,tree in [('word/fontTable.xml',fonttable),(rp,rels),('word/settings.xml',settings),('[Content_Types].xml',types)]:parts[name]=E.tostring(tree,xml_declaration=True,encoding='UTF-8',standalone=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED)as z:
        for name,data in parts.items():z.writestr(name,data)
    with zipfile.ZipFile(out)as z:assert z.read('word/document.xml')==parts['word/document.xml']
    result=dict(status='PASSED',fonts=proof,document_XML_and_styles_unchanged=True,native_Word_tested=False)
    report.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--fontdir',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();main(a.source,a.out,a.fontdir,a.report)
