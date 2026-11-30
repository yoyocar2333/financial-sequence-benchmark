"""Reproduce authored manuscript/aggregate tables; not a raw-data or training replay."""
import argparse,json,shutil
from pathlib import Path
from iceib2027_r7_validate import validate
from iceib2027_r7_build import main as build

def main(repo,bundle,out):
    validate(repo,bundle)
    if out.exists():raise FileExistsError('Choose a new output directory')
    (out/'audits').mkdir(parents=True)
    for n in ['PAPER_TEMPLATE.md','ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:shutil.copy2(bundle/n,out/n)
    shutil.copytree(bundle/'figures',out/'figures')
    build(repo,out)
    assert (out/'ICEIB2027_FULL_PAPER.md').read_bytes()==(bundle/'ICEIB2027_FULL_PAPER.md').read_bytes()
    v=dict(status='PASSED',manuscript_byte_identical=True,scope='Aggregate manuscript replay only',new_fits=0,new_pvalues=0,network=False)
    (out/'audits/REPLAY.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle,a.out)
