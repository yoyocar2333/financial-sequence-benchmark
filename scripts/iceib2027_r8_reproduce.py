"""Round 8 offline source replay; no raw data or financial fitting."""
import argparse,json,shutil
from pathlib import Path
from iceib2027_r8_validate import validate
from iceib2027_r8_build import main as build

def main(repo,bundle,out):
    validate(repo,bundle)
    if out.exists():raise FileExistsError('Use a new output directory')
    (out/'audits').mkdir(parents=True)
    for name in ['PAPER_TEMPLATE.md','ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:shutil.copy2(bundle/name,out/name)
    shutil.copytree(bundle/'figures',out/'figures')
    for name in ['BASELINE_RECORD.json','NEWS_COMMON_COHORT.json']:shutil.copy2(bundle/'audits'/name,out/'audits'/name)
    build(repo,out)
    assert (bundle/'ICEIB2027_FULL_PAPER.md').read_bytes()==(out/'ICEIB2027_FULL_PAPER.md').read_bytes()
    result=dict(status='PASSED',scope='Offline aggregate manuscript replay',manuscript_byte_identical=True,new_financial_fits=0,new_inference=0,network=False)
    (out/'audits/REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle,a.out)
