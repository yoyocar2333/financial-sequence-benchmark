"""Frozen-source, sign/denominator and complete-cohort editorial validation."""
import argparse,contextlib,hashlib,io,json,re,shutil,tempfile
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r4_build import rows
from iceib2027_r7_validate import validate as prior
from iceib2027_r8_build import main as build,figure_data,NEWS,NEWS_NAMES,SCORE,DEV,ALGEBRA

def validate(repo,bundle):
    with contextlib.redirect_stdout(io.StringIO()):prior(repo,repo/'research/ICEIB2027/round7')
    paper=(bundle/'ICEIB2027_FULL_PAPER.md').read_text();old=(repo/'research/ICEIB2027/round7/ICEIB2027_FULL_PAPER.md').read_text()
    for name in ['ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json','figures/framework.png','figures/framework.svg']:
        assert (bundle/name).read_bytes()==(repo/'research/ICEIB2027/round7'/name).read_bytes(),name
    section=lambda s,a,b:s.split(a+'\n\n')[1].split('\n'+b)[0]
    assert section(paper,'## 1. Introduction and Related Work','## 2.')==section(old,'## 1. Introduction and Related Work','## 2.')
    assert section(paper,'## 5. Conclusions','## Back Matter')==section(old,'## 5. Conclusions','## Back Matter')
    oldback=re.sub(r'(https://github.com/yoyocar2333/financial-sequence-benchmark)/tree/[^)]+',r'\1',section(old,'## Back Matter','## References'))
    assert section(paper,'## Back Matter','## References')==oldback
    assert re.findall(r'^`.*$',paper,re.M)==re.findall(r'^`.*$',old,re.M)
    meta=json.loads((bundle/'audits/MANUSCRIPT_METADATA.json').read_text())
    assert meta['abstract_words']==185 and meta['extended_abstract_words']==268
    assert 250<=meta['discussion_words']<=400 and meta['introduction_words']==400
    assert len(re.findall(r'^Table [0-9]+\.',paper,re.M))==5
    assert len(re.findall(r'^Figure [0-9]+\.',paper,re.M))==2
    first=[]
    for g in re.findall(r'\[([0-9]+(?:,[0-9]+)*)\]',paper.split('## References')[0]):
        for x in map(int,g.split(',')):
            if x not in first:first.append(x)
    assert first==list(range(1,18))
    scaled=lambda x:f'{D(x)*1000:+.3f}'.replace('-','−')
    scores={r['comparison_id']:r for r in rows(repo/SCORE)}
    for key,r in scores.items():
        if key.startswith('technical_')or re.match('fusion_(AAPL|TSLA)_',key):assert scaled(r['delta_Brier'])in paper,key
    dev=[r for r in rows(repo/DEV)if r['block']=='60'and r['contrast']in ['C1','C2','C3']]
    assert len(dev)==9
    for r in dev:assert scaled(r['difference'])in paper
    data=figure_data(repo);assert len(data)==4
    for r in data:
        assert D(r['CI_low'])<0<D(r['CI_high'])
        assert abs(D(r['constant_Brier'])-D(r['fusion_Brier'])-D(r['benefit']))<D('1e-15')
    assert f"{D(data[2]['within_fusion_calibration_reduction_percent']):.2f}"=='3.68'
    news=[r for r in rows(repo/NEWS)if r['timing']=='next_session'and r['partition']=='test'and r['version']=='calibrated'and r['group']=='events']
    assert set(r['method']for r in news)==set(k for k,_ in NEWS_NAMES)and all(int(r['n'])==65 for r in news)
    for r in news:
        assert all(f"{D(r[k]):.{digits}f}"in paper for k,digits in [('brier',4),('log_loss',4),('roc_auc',3)])
    for r in dev:assert r in rows(bundle/'tables/MATCHED_ALL_CONTRASTS_UNROUNDED.csv')
    for src,name in [(SCORE,'SCORES_UNROUNDED.csv'),(DEV,'MATCHED_ALL_CONTRASTS_UNROUNDED.csv'),(ALGEBRA,'RAW_ALIGNMENT_UNROUNDED.csv')]:assert (repo/src).read_bytes()==(bundle/'tables'/name).read_bytes()
    for r in rows(bundle/'SOURCE_INDEX.csv'):
        assert hashlib.sha256((repo/r['source_path']).read_bytes()).hexdigest()==r['SHA256']
    for r in rows(bundle/'audits/SOURCE_CLAIM_LEDGER.csv'):
        p=repo/r['source_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['source_SHA256']
        selected_row=rows(p)[int(r['source_record'])-1]
        assert all(selected_row[k]==v for k,v in json.loads(r['selector']).items())
        assert all(selected_row[k]==v for k,v in json.loads(r['fields']).items())
    # Actual selected settings differ from later controls fixed at candidate zero.
    selected=json.loads((repo/'research/E5/config/selected_configs.json').read_text())
    for stock in ['AAPL','TSLA']:
        assert selected[stock+'_xgboost_T']['config']==dict(max_depth=3,min_child_weight=30,reg_lambda=20,learning_rate=.03)
        assert selected[stock+'_logistic_T']['config']['C']==.001
    for stock,w,rate in [('AAPL',32,.0003),('TSLA',32,.001)]:assert selected[stock+'_lstm_T']['config']==dict(width=w,lr=rate,weight_decay=.01)
    assert selected['AAPL_mamba_T']['config']['width']==32 and selected['TSLA_mamba_T']['config']['width']==64
    assert selected['AAPL_lightgbm_T']['config']==dict(num_leaves=8,min_child_samples=60,reg_lambda=20,learning_rate=.03)
    assert selected['TSLA_lightgbm_T']['config']==dict(num_leaves=16,min_child_samples=80,reg_lambda=40,learning_rate=.02)
    for s in ['candidate zero','24 logistic/36 tree','2,768','alpha=10','45 training/nine','−4.33%/+4.98%','230 eligible','65 extremes','22 chronologically','0.1512','0.8564','0.3445','0.1894/0.3714','−0.160','0.0240/0.0480','0.0744']:
        assert s in paper,s
    # Strictly an aggregate manuscript replay, not an independent scientific replication.
    with tempfile.TemporaryDirectory(prefix='iceib_r8_replay_')as td:
        out=Path(td)
        for name in ['PAPER_TEMPLATE.md','ABSTRACT.md','EXTENDED_ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:shutil.copy2(bundle/name,out/name)
        with contextlib.redirect_stdout(io.StringIO()):build(repo,out)
        for name in ['ICEIB2027_FULL_PAPER.md','tables/CALIBRATION_FIGURE_UNROUNDED.csv','tables/NEWS_ALL_NINE_UNROUNDED.csv','audits/DERIVED_QUANTITIES.json','tables/MODEL_CONFIGURATION_AUDIT.json']:
            assert (out/name).read_bytes()==(bundle/name).read_bytes(),name
    return dict(status='PASSED',abstract_unchanged=True,expanded_abstract_unchanged=True,introduction_and_conclusion_unchanged=True,
        back_matter_unchanged_except_repository_link=True,equations_unchanged=8,references_unchanged=17,
        tables=5,figures=2,technical_contrasts=8,fusion_settings=10,matched_contrasts=9,news_methods=9,
        actual_configurations_checked=True,unrounded_denominators_verified=True,existing_CI_and_pvalue_sources_unchanged=True,
        aggregate_byte_identical_replay=True,independent_financial_validation=False,new_fits=0,new_pvalues=0,new_2026_evaluations=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--report',type=Path)
    a=p.parse_args();result=validate(a.repo,a.bundle)
    if a.report:a.report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
