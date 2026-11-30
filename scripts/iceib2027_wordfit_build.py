"""Editorial Word-fit variant from the same frozen Round 8 aggregates; no financial fit."""
import argparse,json
from pathlib import Path
from iceib2027_r8_build import main as build

def main(repo,bundle):
    build(repo,bundle)
    p=bundle/'ICEIB2027_FULL_PAPER.md';text=p.read_text()
    profile=json.loads((bundle/'WORD_FIT_PROFILE.json').read_text())
    for old,new in profile['display_substitutions'].items():
        assert old in text,old
        text=text.replace(old,new)
    p.write_text(text)
    original=(repo/'research/ICEIB2027/round8/ICEIB2027_FULL_PAPER.md').read_text()
    equations=lambda s:[l for l in s.splitlines()if l.startswith('`')]
    assert equations(text)==equations(original)
    for name in ['ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:
        assert (bundle/name).read_bytes()==(repo/'research/ICEIB2027/round8'/name).read_bytes()
    meta=json.loads((bundle/'audits/MANUSCRIPT_METADATA.json').read_text())
    meta.update(layout_revision=profile['layout_revision'],
                user_reported_previous_native_Word_pages=9,
                previous_native_Word_last_page_starts_at_reference=8,
                original_equations_unchanged=8,body_points_unchanged=11)
    (bundle/'audits/MANUSCRIPT_METADATA.json').write_text(json.dumps(meta,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle)
