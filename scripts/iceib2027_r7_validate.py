"""Validate frozen evidence, display units and editorial replay without financial fits."""
import argparse,contextlib,hashlib,io,json,re,shutil,tempfile
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r6_validate import validate as previous
from iceib2027_r7_build import main as build,calculations,SCORE,DEV,ALGEBRA
from iceib2027_r4_build import rows

def validate(repo,bundle):
    with contextlib.redirect_stdout(io.StringIO()):previous(repo,repo/'research/ICEIB2027/round6')
    source=(bundle/'ICEIB2027_FULL_PAPER.md').read_text()
    old=(repo/'research/ICEIB2027/round6/ICEIB2027_FULL_PAPER.md').read_text()
    meta=json.loads((bundle/'audits/MANUSCRIPT_METADATA.json').read_text())
    assert 180<=meta['abstract_words']<=200 and 250<=meta['extended_abstract_words']<=300
    assert meta['introduction_words']>=400 and 95<=meta['conclusion_words']<=110
    assert re.findall(r'` \((\d)\)',source)==list('12345678')
    intro=lambda t:t.split('## 1. Introduction and Related Work\n\n')[1].split('\n## 2.')[0]
    assert intro(source)==intro(old)
    back=lambda t:t.split('## Back Matter\n\n')[1].split('\n## References')[0]
    assert back(source).replace('/round7','/round6')==back(old)
    assert 'All authors have read and agreed' not in source
    refs=json.loads((bundle/'REFERENCES.json').read_text());oldrefs=json.loads((repo/'research/ICEIB2027/round6/REFERENCES.json').read_text())
    assert all(refs[k]==v for k,v in oldrefs.items()) and len(refs)==17
    first=[]
    for group in re.findall(r'\[([0-9]+(?:,[0-9]+)*)\]',source.split('## References')[0]):
        for x in map(int,group.split(',')):
            if x not in first:first.append(x)
    assert first==list(range(1,18)),first
    scores={r['comparison_id']:r for r in rows(repo/SCORE)}
    scaled=lambda x:f'{D(x)*1000:+.3f}'.replace('-','−')
    for stock in ['AAPL','TSLA']:
        for model in ['xgboost','lightgbm','lstm','mamba']:
            r=scores[f'technical_{stock}_{model}'];assert scaled(r['delta_Brier']) in source
            assert f"{D(r['adjusted_p']):.4f}" in source
        for model in ['logistic','xgboost','lightgbm','lstm','mamba']:
            a=scores[f'fusion_{stock}_{model}_raw'];c=scores[f'fusion_{stock}_{model}_calibrated']
            assert D(a['delta_Brier'])<0 and scaled(a['delta_Brier']) in source and scaled(c['delta_Brier']) in source
            assert f"{D(c['reference_Brier']):.4f}" in source
    for src,name in [(SCORE,'SCORES_UNROUNDED.csv'),(DEV,'MATCHED_ALL_CONTRASTS_UNROUNDED.csv'),(ALGEBRA,'RAW_ALIGNMENT_UNROUNDED.csv')]:
        assert (repo/src).read_bytes()==(bundle/'tables'/name).read_bytes(),src
    algebra=rows(repo/ALGEBRA);assert len(algebra)==10
    for r in algebra:
        assert D(r['alignment_term'])<D(r['deviation_penalty'])
        residual=D(r['alignment_term'])-D(r['deviation_penalty'])-D(r['net_raw_F_beyond_constant'])
        assert abs(residual)<D('1e-14')
        assert abs(D(r['archived_raw_gain'])-D(r['net_raw_F_beyond_constant']))<D('3e-8')
    supplement=(bundle/'tables/MATCHED_CONTENT_TABLE.md').read_text()
    dev=rows(repo/DEV)
    for r in dev:
        if r['contrast'] in ['C1','C2','C3'] and r['block']=='60':assert scaled(r['difference']) in supplement
    values=calculations(repo)
    assert f"{D(values['news_density_point_share_percent']):.1f}%" in source
    assert f"{D(values['lstm_within_pipeline_calibration_reduction_percent']):.2f}%" in source
    assert f"{D(values['lstm_beyond_calibrated_constant_percent']):.2f}%" in source
    for v in ['0.0240','0.0480','0.0744','0.1512','0.8564','0.3445','0.1894/0.3714','−0.160','0.2565','0.2590','[−1.351,3.419]','[−0.735,3.321]']:
        assert v in source,v
    assert 'ȳₖ' in source and 'UNC=ȳ(1−ȳ)' in source and '(π−μₖ)' in source
    assert 'q₀' in source and 'c=(1+Σᵢyᵢ)/(n+2)' in source
    assert 'clipping-induced ties' in source and 'C=1' in source and '2023 H2' in source
    assert '24 logistic/36 tree fits, without re-search' in source
    assert '2017–2018/2019–2020/2021–2022' in source
    svg=(bundle/'figures/framework.svg').read_text()
    for value in ['482 dates / stock','1,450 dates / stock','2023 H2 calibrate','65 extremes; 22 thinned','No repeated search']:
        assert value in svg,value
    with tempfile.TemporaryDirectory(prefix='iceib_r7_') as tmp:
        out=Path(tmp)
        for n in ['PAPER_TEMPLATE.md','ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:shutil.copy2(bundle/n,out/n)
        with contextlib.redirect_stdout(io.StringIO()):build(repo,out)
        for n in ['ICEIB2027_FULL_PAPER.md','tables/MATCHED_CONTENT_TABLE.md','audits/DERIVED_QUANTITIES.json']:
            assert (out/n).read_bytes()==(bundle/n).read_bytes(),n
    return dict(status='PASSED',abstract_words=meta['abstract_words'],extended_abstract_words=meta['extended_abstract_words'],introduction_preserved=True,professor_metadata_and_declarations_preserved=True,original_16_references_preserved=True,references=17,equations=8,technical_contrasts=8,fusion_settings=10,raw_alignment_diagnostics=10,matched_content_contrasts=9,source_CI_and_pvalues_byte_identical=True,unrounded_ratios_verified=True,byte_identical_replay=True,new_fits=0,new_pvalues=0,new_2026_financial_evaluations=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--report',type=Path)
    a=p.parse_args();v=validate(a.repo,a.bundle)
    if a.report:a.report.write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(v,indent=2))
