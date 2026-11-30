"""Round6 evidence, citation, definition and aggregate source-replay checks."""
import argparse,contextlib,io,json,re,shutil,tempfile
from pathlib import Path
from decimal import Decimal as D
from iceib2027_r5_validate import validate as prior_validate
from iceib2027_r6_build import main as build
from iceib2027_r4_build import rows

def validate(repo,bundle):
    with contextlib.redirect_stdout(io.StringIO()):prior_validate(repo,repo/'research/ICEIB2027/round5')
    text=(bundle/'ICEIB2027_FULL_PAPER.md').read_text()
    meta=json.loads((bundle/'audits/MANUSCRIPT_METADATA.json').read_text())
    assert 180<=meta['abstract_words']<=200 and meta['introduction_words']>=400
    assert meta['discussion_words']>=150 and 100<=meta['conclusion_words']<=130
    assert meta['equations']==8 and meta['references']==16 and meta['figures']==1
    assert re.findall(r'` \((\d)\)',text)==list('12345678')
    assert '### 2.3. Development Controls and Statistical Evaluation' in text
    assert 'NSTC 114-2221-E-002-122-MY2' in text
    assert 'H.-H.H. (Hsieh Hao-Hsuan)' in text and 'J.-J.D. (Jian-Jiun Ding)' in text
    assert 'C.-H.L.' not in text and 'All authors have read and agreed' not in text
    assert 'No new data were created for this manuscript revision.' in text
    for phrase in ['equal-weight','38 prices','51 prices','two surviving stocks','architecture-specific','all four families']:
        assert phrase not in text,phrase
    first=[]
    for c in re.findall(r'\[([0-9]+(?:,[0-9]+)*)\]',text.split('## References')[0]):
        for v in map(int,c.split(',')):
            if v not in first:first.append(v)
    assert first==list(range(1,17)),first
    source=repo/'research/ICEIB2027/round2/tables/R2_SCORE_INTERPRETATION.csv'
    cells={r['comparison_id']:r for r in rows(source)}
    for model in ['xgboost','lightgbm','lstm','mamba']:
        for stock in ['AAPL','TSLA']:
            r=cells[f'technical_{stock}_{model}']
            assert f"{1000*D(r['delta_Brier']):+.3f}" in text
            assert f"{D(r['adjusted_p']):.4f}" in text
    for model in ['logistic','xgboost','lightgbm','lstm','mamba']:
        for stock in ['AAPL','TSLA']:
            a=cells[f'fusion_{stock}_{model}_raw'];b=cells[f'fusion_{stock}_{model}_calibrated']
            assert D(a['delta_Brier'])<0
            assert f"{1000*D(a['delta_Brier']):+.3f}→{1000*D(b['delta_Brier']):+.3f}" in text
            assert f"{D(b['reference_Brier']):.6f}" in text and D(b['adjusted_p'])==1
    dev=rows(repo/'research/E9b/tables/development_all12_contrasts.csv')
    for model in ['logistic','xgboost','lightgbm']:
        triple=[next(x for x in dev if x['model']==model and x['contrast']==c and x['block']=='60')['difference'] for c in ['C1','C2','C3']]
        rendered='/'.join(f'{1000*D(x):+.3f}' for x in triple).replace('-','−')
        # Leading minus signs, rather than added plus, are used for the all-negative LR row.
        assert rendered in text,rendered
    th=json.loads((bundle/'audits/NEWS_EVENT_DEFINITION.json').read_text())
    assert f"{th['past5_log_percent_q10']:.6f}".replace('-','−') in text
    assert f"{th['past5_log_percent_q90']:.6f}" in text
    schema=json.loads((bundle/'FEATURE_SCHEMA_AND_CONFIG.json').read_text())
    assert len(schema['price_based_38'])==38 and len(schema['technical_13'])==13
    assert len(rows(bundle/'FUNDAMENTAL_FEATURE_DEFINITIONS.csv'))==7
    for value in ['0.000980','0.001198','0.1512','0.8564','0.028','0.1894/0.3714','0.256489','0.259011','0.0240','0.0480','0.0744','0.583474','0.573053','0.549749','−0.159789']:
        assert value in text,value
    event=cells['news_lr_T_vs_lr_S']
    assert f"{abs(D(event['delta_Brier'])):.6f}" in text and event['adjusted_p']=='0.3445'
    weights=json.loads((repo/'research/E6/config/fusion_weights.json').read_text())
    assert all(weights['TSLA_'+m]['F_weight']==1 for m in ['logistic','lightgbm','mamba'])
    assert 'Identical TSLA rows select accounting alone (w=1)' in text
    with tempfile.TemporaryDirectory(prefix='iceib_r6_') as tmp:
        out=Path(tmp);(out/'audits').mkdir()
        for n in ['PAPER_TEMPLATE.md','ABSTRACT.md','REFERENCES.json','EVIDENCE_VERSION.json']:shutil.copy2(bundle/n,out/n)
        with contextlib.redirect_stdout(io.StringIO()):build(repo,out)
        assert (out/'ICEIB2027_FULL_PAPER.md').read_bytes()==(bundle/'ICEIB2027_FULL_PAPER.md').read_bytes()
    return dict(status='PASSED',abstract_words=meta['abstract_words'],introduction_words=meta['introduction_words'],discussion_words=meta['discussion_words'],conclusion_words=meta['conclusion_words'],technical_contrasts=8,fusion_raw_and_calibrated_settings=10,matched_value_contrasts=9,equations=8,references=16,feature_definitions_verified=True,user_updated_funding=True,final_author_approval_not_asserted=True,byte_identical_replay=True,new_fits=0,new_pvalues=0,new_2026_financial_evaluation=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--report',type=Path)
    a=p.parse_args();v=validate(a.repo,a.bundle)
    if a.report:a.report.write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(v,indent=2))
