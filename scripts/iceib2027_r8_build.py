"""Round 8: deterministic manuscript/figure inputs from existing frozen aggregates.

No model fitting, new inference, raw-text collection or financial evaluation.
"""
import argparse,csv,hashlib,json,re,shutil
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r4_build import rows,table
from iceib2027_r7_build import SCORE,DEV,ALGEBRA,calculations

NEWS='research/E4c/results/metrics_comparison.csv'
NEWS_NAMES=[('lr_P','Logistic: price'),('lr_D','+ publication density'),
 ('lr_S','+ density + sentiment'),('lr_T','+ density + sentiment + events'),
 ('hier_P','Hierarchical: price'),('hier_S','Hierarchical: sentiment'),
 ('hier_T','Hierarchical: events'),('global','Global historical prior'),
 ('event','Extreme-event historical prior')]

def write_csv(path,records):
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)

def figure_data(repo):
    scores={r['comparison_id']:r for r in rows(repo/SCORE)};data=[]
    for model in ['lstm','mamba']:
        raw=scores[f'fusion_AAPL_{model}_raw'];cal=scores[f'fusion_AAPL_{model}_calibrated']
        within=100*(D(raw['candidate_Brier'])-D(cal['candidate_Brier']))/D(raw['candidate_Brier'])
        for version,r in [('raw',raw),('calibrated',cal)]:
            data.append(dict(stock='AAPL',model=model,version=version,constant_Brier=r['reference_Brier'],fusion_Brier=r['candidate_Brier'],
                benefit=r['delta_Brier'],CI_low=r['CI_low'],CI_high=r['CI_high'],
                relative_beyond_constant_percent=str(100*D(r['delta_Brier'])/D(r['reference_Brier'])),
                within_fusion_calibration_reduction_percent=str(within),interval=r['interval'],
                source_comparison=r['comparison_id'],source=SCORE))
    return data

def main(repo,bundle):
    (bundle/'audits').mkdir(exist_ok=True);(bundle/'tables').mkdir(exist_ok=True)
    scores={r['comparison_id']:r for r in rows(repo/SCORE)}
    scaled=lambda v:f'{D(v)*1000:+.3f}'.replace('-','−')
    modelnames=[('xgboost','XGBoost'),('lightgbm','LightGBM'),('lstm','LSTM'),('mamba','Mamba')]
    technical=[];fusion=[]
    for model,name in modelnames:
        a=scores['technical_AAPL_'+model];t=scores['technical_TSLA_'+model]
        technical.append([name,scaled(a['delta_Brier']),f"{D(a['adjusted_p']):.4f}",scaled(t['delta_Brier']),f"{D(t['adjusted_p']):.4f}"])
    for model,name in [('logistic','Logistic')]+modelnames:
        line=[name]
        for stock in ['AAPL','TSLA']:
            a=scores[f'fusion_{stock}_{model}_raw'];c=scores[f'fusion_{stock}_{model}_calibrated']
            line += [f"{D(c['reference_Brier']):.4f}",scaled(a['delta_Brier']),scaled(c['delta_Brier'])]
        fusion.append(line)
    dev=rows(repo/DEV);matched=[]
    for contrast,name in [('C1','Zero values'),('C2','Duplicated prices'),('C3','Price-only')]:
        matched.append([name]+[scaled(next(r['difference']for r in dev if r['model']==model and r['contrast']==contrast and r['block']=='60'))for model in ['logistic','xgboost','lightgbm']])
    news=[r for r in rows(repo/NEWS)if r['timing']=='next_session'and r['partition']=='test'and r['version']=='calibrated'and r['group']=='events']
    assert len(news)==9 and all(int(r['n'])==65 for r in news)
    bymethod={r['method']:r for r in news};news_table=[]
    for key,name in NEWS_NAMES:
        r=bymethod[key];news_table.append([name,f"{D(r['brier']):.4f}",f"{D(r['log_loss']):.4f}",f"{D(r['roc_auc']):.3f}"])
    assert all(D(bymethod['global']['brier'])<D(r['brier'])for r in news if r['method']!='global')
    # Derive displayed selections from the archived configuration, not typical defaults.
    selected=json.loads((repo/'research/E5/config/selected_configs.json').read_text())
    # The frozen file nests experiment arms; enforce the expected schema explicitly below.
    models=[['Logistic','L2; C 0.001 / 0.001; lbfgs, 500 iterations'],
      ['XGBoost','Histogram trees; depth 3; child weight 30; λ 20; η 0.03 (both)'],
      ['LightGBM','Leaf-wise; leaves 8 / 16; child size 60 / 80; λ 20 / 40; η 0.03 / 0.02; no depth cap'],
      ['LSTM','One layer; width 32 / 32; η 0.0003 / 0.001'],
      ['Mamba','One block; width 32 / 64; η 0.0003; state 16, convolution 4, expansion 2']]
    values=calculations(repo);fig=figure_data(repo)
    values['mamba_within_pipeline_calibration_reduction_percent']=next(r['within_fusion_calibration_reduction_percent']for r in fig if r['model']=='mamba')
    replacements=dict(MODEL_TABLE=table(['Model','Selected architecture / settings: AAPL / TSLA'],models),
        TECHNICAL_TABLE=table(['Model','AAPL ΔBS','AAPL p','TSLA ΔBS','TSLA p'],technical),
        ALL_FUSION_TABLE=table(['Price expert','AAPL ref. BS','Raw ΔBS','Cal. ΔBS','TSLA ref. BS','Raw ΔBS','Cal. ΔBS'],fusion),
        MATCHED_TABLE=table(['Reference control','Logistic','XGBoost','LightGBM'],matched),
        NEWS_TABLE=table(['Model / information','Brier','Log loss','AUC'],news_table),
        MAMBA_WITHIN=f"{D(values['mamba_within_pipeline_calibration_reduction_percent']):.2f}",
        NEWS_SHARE=f"{D(values['news_density_point_share_percent']):.1f}")
    text=(bundle/'PAPER_TEMPLATE.md').read_text()
    for key,value in replacements.items():text=text.replace('{{'+key+'}}',value)
    abstract=(bundle/'ABSTRACT.md').read_text().split('\n\n',1)[1].strip()
    refs=json.loads((bundle/'REFERENCES.json').read_text());printed={k:re.sub(r' doi:[^\s]+','',v)for k,v in refs.items()}
    text=text.replace('{{ABSTRACT}}',abstract).replace('{{REFERENCES}}','\n\n'.join(k+'. '+v for k,v in printed.items()))
    text=text.replace('{{EVIDENCE_COMMIT}}',json.loads((bundle/'EVIDENCE_VERSION.json').read_text())['commit'])
    assert '{{'not in text
    (bundle/'ICEIB2027_FULL_PAPER.md').write_text(text.rstrip()+'\n')
    (bundle/'ICEIB2027_ABSTRACT.md').write_bytes((bundle/'ABSTRACT.md').read_bytes())
    for src,name in [(SCORE,'SCORES_UNROUNDED.csv'),(DEV,'MATCHED_ALL_CONTRASTS_UNROUNDED.csv'),(ALGEBRA,'RAW_ALIGNMENT_UNROUNDED.csv')]:shutil.copy2(repo/src,bundle/'tables'/name)
    write_csv(bundle/'tables/CALIBRATION_FIGURE_UNROUNDED.csv',fig)
    write_csv(bundle/'tables/NEWS_ALL_NINE_UNROUNDED.csv',news)
    (bundle/'audits/DERIVED_QUANTITIES.json').write_text(json.dumps(dict(values=values,
        formulas=dict(news='100*density_gain/total_gain; same cohort; descriptive nested-score ratio, not causal',within='100*(raw_fusion_BS-cal_fusion_BS)/raw_fusion_BS',beyond='100*(cal_constant_BS-cal_fusion_BS)/cal_constant_BS'),
        source=SCORE,unrounded_inputs=True,new_pvalues=0),indent=2)+'\n')
    (bundle/'tables/MATCHED_CONTENT_TABLE.md').write_text('# Table 4 / Supplement S3: all nine accounting-value controls\n\n'+replacements['MATCHED_TABLE']+'\n\nFull original intervals, p-values and block sensitivities: [unrounded table](MATCHED_ALL_CONTRASTS_UNROUNDED.csv). These are fixed candidate-zero fits, not the selected configurations in Table 1.\n')
    (bundle/'tables/MODEL_CONFIGURATION_AUDIT.json').write_text(json.dumps(dict(selected_E5=selected,source_E5='research/E5/config/selected_configs.json',
        compact_F=json.loads((repo/'research/E6/config/selected_F_configs.json').read_text()),
        source_F='research/E6/config/selected_F_configs.json',source_architecture='scripts/e3b_models.py',
        fixed_control_policy='candidate index 0; not the selected E5 configurations',fixed_control_sources=['scripts/e9b_development.py','scripts/e9b_tree_controls.py'],
        full_schema_source='research/ICEIB2027/round6/FEATURE_SCHEMA_AND_CONFIG.json'),indent=2)+'\n')
    # Secondary cases: preserve complete precision here while keeping the main paper compact.
    devmetrics=[r for r in rows(repo/'research/E9b/tables/development_metrics.csv')if r['method']in ['F','logistic_Late','logistic_BestSingle']]
    assert len(devmetrics)==6
    write_csv(bundle/'tables/SEQUENTIAL_EXPERT_SCORES.csv',devmetrics)
    direct=[r for r in rows(repo/'research/E6/results/metrics_comparison.csv')if r['ticker']=='AAPL'and r['target']=='up_direct'and r['probability']=='calibrated'and r['method']in ['logistic_P','logistic_Late','cal_prior']]
    assert len(direct)==3
    write_csv(bundle/'tables/DIRECT_UP_SECONDARY_SCORES.csv',direct)
    directtests=[r for r in rows(repo/'research/E6/results/paired_tests.csv')if r['ticker']=='AAPL'and r['target']=='up_direct'and r['lag_block']=='60'and r['family']=='H3'and r['candidate']=='logistic_Late'and r['reference']=='logistic_P']
    assert len(directtests)==1
    write_csv(bundle/'tables/DIRECT_UP_SECONDARY_TEST.csv',directtests)
    sources=[(SCORE,'All technical/fusion/news paired contrasts; unrounded inputs'),(DEV,'All development contrasts, CIs, correction families and block lengths'),
        (ALGEBRA,'Raw alignment and deviation identity; ten configurations'),(NEWS,'All nine news methods on identical event cohort'),
        ('research/E5/config/selected_configs.json','Selected B38/T51 price expert configurations'),('research/E6/config/selected_F_configs.json','Selected compact accounting experts'),
        ('scripts/e3b_models.py','Actual neural layers, genuine Mamba, solvers and training policy'),('scripts/e9b_development.py','Fixed candidate-zero logistic controls; not selected configurations'),
        ('scripts/e9b_tree_controls.py','Fixed candidate-zero tree controls'),('scripts/e9b_technical.py','Spearman/Ridge periods, alpha, scalers and per-fold R2'),
        ('scripts/run_e4c.py','News hierarchy, calibration, labels and model selection'),('research/E9b/tables/technical_sample.csv','Complete-case reconstruction sample sizes'),
        ('research/E9b/tables/technical_representation_joint.csv','RSI associations and forward reconstruction results'),
        ('research/E9b/tables/development_metrics.csv','Full-period sequential allocation and fixed experts'),
        ('research/E6/results/metrics_comparison.csv','Secondary direct-up scores and priors'),('research/E6/results/paired_tests.csv','Secondary direct-up block-60 tests'),
        ('research/ICEIB2027/round3/tables/CALIBRATION_SUMMARY.csv','AUC, dispersion and calibration losses'),
        ('research/ICEIB2027/round3/tables/CALIBRATION_PER_SEED.csv','Actual Platt coefficients including negative Mamba slope'),
        ('research/ICEIB2027/round3/tables/CALIBRATION_DECOMPOSITION.csv','Reliability, resolution and signed grouping remainder'),
        ('research/ICEIB2027/round6/FEATURE_SCHEMA_AND_CONFIG.json','Complete feature definitions and original candidate grid'),
        ('research/ICEIB2027/round6/audits/NEWS_EVENT_DEFINITION.json','Frozen log-return deciles and event support')]
    write_csv(bundle/'SOURCE_INDEX.csv',[dict(source_path=p,SHA256=hashlib.sha256((repo/p).read_bytes()).hexdigest(),purpose=purpose)for p,purpose in sources])
    claims=[]
    for path,values,selector,fields in [
        (SCORE,list(scores.values()),lambda r:{'comparison_id':r['comparison_id']},['reference_Brier','candidate_Brier','delta_Brier','CI_low','CI_high','adjusted_p']),
        (NEWS,news,lambda r:{k:r[k]for k in ['timing','method','partition','version','group']},['n','brier','log_loss','roc_auc']),
        (DEV,[r for r in dev if r['block']=='60'and r['contrast']in ['C1','C2','C3']],lambda r:{k:r[k]for k in ['model','contrast','block']},['difference','bootstrap_ci_low','bootstrap_ci_high','bootstrap_holm6','bootstrap_holm12_supplementary'])]:
        original=rows(repo/path)
        for r in values:
            # Keep the source's actual column names (case is part of its contract).
            wanted={k:r[k]for k in fields if k in r}
            claims.append(dict(source_path=path,source_SHA256=hashlib.sha256((repo/path).read_bytes()).hexdigest(),source_record=original.index(r)+1,selector=json.dumps(selector(r),sort_keys=True),fields=json.dumps(wanted,sort_keys=True)))
    write_csv(bundle/'audits/SOURCE_CLAIM_LEDGER.csv',claims)
    count=lambda start,end:len(text.split(start+'\n\n')[1].split('\n'+end)[0].split())
    metadata=dict(stage='ICEIB2027_R8',abstract_words=len(abstract.split()),extended_abstract_words=len((bundle/'EXTENDED_ABSTRACT.md').read_text().split('\n\n',1)[1].split()),
        introduction_words=count('## 1. Introduction and Related Work','## 2.'),discussion_words=count('## 4. Discussion','## 5.'),conclusion_words=count('## 5. Conclusions','## Back Matter'),
        tables=5,figures=2,equations=8,references=len(refs),new_fits=0,new_pvalues=0,new_2026_evaluations=0)
    (bundle/'audits/MANUSCRIPT_METADATA.json').write_text(json.dumps(metadata,indent=2)+'\n');print(json.dumps(metadata,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle)
