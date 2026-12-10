"""Current private DOCX builder; keeps the unmodified R7 generator as a baseline."""
import argparse,json,shutil
from pathlib import Path
from iceib2027_r8_raw_docx import main as original
from iceib2027_word_layout_repair import repair

def main(template,bundle,out):
    out=Path(out);raw=out/'source_before_word_repair'
    if raw.exists():raise FileExistsError('Use a new layout directory; preserve the previous sources')
    original(template,bundle,raw)
    (out/'checks').mkdir(exist_ok=True)
    for kind in ['FULL_PAPER','ABSTRACT','EXTENDED_ABSTRACT']:
        name='ICEIB2027_'+kind+'.docx'
        repair(raw/name,out/name,out/'checks'/('PREPARE_'+kind+'.json'))
    for p in raw.glob('*.txt'):shutil.copy2(p,out/p.name)
    record=dict(layout_policy='explicit_type_no_document_grid_save_reopen_v1',source_stage='ICEIB2027_R8',scientific_source_changed=True,body_points=11,page_size_and_margins_unchanged=True,expected_engine_computed_pages=None,requires_roundtrip=True)
    (out/'checks/word_layout_policy.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--template',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.template,a.bundle,a.out)
