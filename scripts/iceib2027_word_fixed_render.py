"""Finalize DOCX files before exporting their corresponding PDFs; no stale statistics."""
import argparse,json,shutil
from pathlib import Path
from iceib2027_word_roundtrip import main as roundtrip

def main(out,program,registry):
    out=Path(out);records={}
    for kind in ['FULL_PAPER','ABSTRACT','EXTENDED_ABSTRACT']:
        stage=out/'roundtrip'/kind;stage.mkdir(parents=True,exist_ok=True)
        shutil.copy2(out/('ICEIB2027_'+kind+'.docx'),stage/'ICEIB2027_FULL_PAPER.docx')
        roundtrip(stage,program,registry)
        for suffix in ['docx','pdf']:
            shutil.copy2(stage/('ICEIB2027_FINAL.'+suffix),out/('ICEIB2027_'+kind+'.'+suffix))
        records[kind]=json.loads((stage/'checks/render_result.json').read_text())
    (out/'checks/WORD_ROUNDTRIP.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--program',type=Path,required=True);p.add_argument('--registry',type=Path)
    a=p.parse_args();main(a.out,a.program,a.registry)
