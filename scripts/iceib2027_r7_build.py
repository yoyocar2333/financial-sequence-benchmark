"""Round 7 narrative and numeric presentation from frozen aggregates; no fitting."""
import argparse,csv,hashlib,json,re,shutil
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r4_build import rows,table

SCORE='research/ICEIB2027/round2/tables/R2_SCORE_INTERPRETATION.csv'
DEV='research/E9b/tables/development_all12_contrasts.csv'
ALGEBRA='research/E9b/tables/fusion_raw_identities.csv'

def calculations(repo):
    scores={r['comparison_id']:r for r in rows(repo/SCORE)}
    total=scores['news_lr_S_vs_lr_P'];density=scores['news_lr_D_vs_lr_P']
    lstm=scores['fusion_AAPL_lstm_calibrated'];raw=scores['fusion_AAPL_lstm_raw']
    return dict(news_density_point_share_percent=str(100*D(density['delta_Brier'])/D(total['delta_Brier'])),
        lstm_within_pipeline_calibration_reduction_percent=str(100*(D(raw['candidate_Brier'])-D(lstm['candidate_Brier']))/D(raw['candidate_Brier'])),
        lstm_beyond_calibrated_constant_percent=str(100*D(lstm['delta_Brier'])/D(lstm['reference_Brier'])),
        mamba_beyond_calibrated_constant_percent=scores['fusion_AAPL_mamba_calibrated']['relative_percent'])

def main(repo,bundle):
    (bundle/'audits').mkdir(exist_ok=True);(bundle/'tables').mkdir(exist_ok=True)
    scores=rows(repo/SCORE);byid={r['comparison_id']:r for r in scores}
    scaled=lambda v:f'{D(v)*1000:+.3f}'.replace('-','−')
    models=[('xgboost','XGBoost'),('lightgbm','LightGBM'),('lstm','LSTM'),('mamba','Mamba')]
    technical=[];fusion=[]
    for model,name in models:
        a=byid['technical_AAPL_'+model];t=byid['technical_TSLA_'+model]
        technical.append([name,scaled(a['delta_Brier']),f"{D(a['adjusted_p']):.4f}",scaled(t['delta_Brier']),f"{D(t['adjusted_p']):.4f}"])
    for model,name in [('logistic','Logistic')]+models:
        line=[name]
        for stock in ['AAPL','TSLA']:
            a=byid[f'fusion_{stock}_{model}_raw'];c=byid[f'fusion_{stock}_{model}_calibrated']
            line += [f"{D(c['reference_Brier']):.4f}",scaled(a['delta_Brier']),scaled(c['delta_Brier'])]
        fusion.append(line)
    development=rows(repo/DEV)
    matched=[]
    for contrast,name in [('C1','Zero values'),('C2','Duplicated prices'),('C3','Price-only')]:
        matched.append([name]+[scaled(next(r['difference'] for r in development if r['model']==model and r['contrast']==contrast and r['block']=='60')) for model in ['logistic','xgboost','lightgbm']])
    cohort=[['Technical features','AAPL, TSLA','2012–2022 fit; 2023 H1 stop/H2 calibrate','2024–2025; 482/stock','Existing representation'],
        ['Accounting fusion','AAPL, TSLA','Same market calendar','2024–2025; 482/stock','Same-weight constant'],
        ['Matched accounting','AAPL, TSLA','Fixed-config expanding fits; no new search','2017–2022; 1,450/stock','Zero/duplicated values'],
        ['News','AAPL','2023 fit; 2024 select/calibrate','2025; 230 dates, 65 extremes, 22 thinned','Density; historical prior']]
    (bundle/'tables/COHORT_OVERVIEW.md').write_text('# Four-cohort overview\n\n'+table(['Experiment','Stocks','Training/development','Evaluation/sample','Critical control'],cohort)+'\n\nMarket features/fusion: 2012–2022 fit,2023 H1 stopping,2023 H2 calibration. Development folds: fit through2016/2018/2020 H1; respective H2 stopping; forward evaluation2017–2018/2019–2020/2021–2022. Original candidate selection uses these folds; later content controls inherit fixed configurations (24 logistic/36 tree fits). News:2023 training224 eligible/28 extreme dates;2024 selection/calibration232/36;2025 evaluation230/65, plus22 dates after fixed chronological thinning. Thinning does not certify independence.\n')
    values=calculations(repo)
    replacements={'COHORT_TABLE':table(['Experiment','Stocks','Training/development','Evaluation/sample','Critical control'],cohort),
        'TECHNICAL_TABLE':table(['Model','AAPL ΔBS','AAPL p','TSLA ΔBS','TSLA p'],technical),
        'ALL_FUSION_TABLE':table(['Price expert','AAPL ref. BS','Raw ΔBS','Cal. ΔBS','TSLA ref. BS','Raw ΔBS','Cal. ΔBS'],fusion),
        'NEWS_SHARE':f"{D(values['news_density_point_share_percent']):.1f}"}
    text=(bundle/'PAPER_TEMPLATE.md').read_text()
    for k,v in replacements.items():text=text.replace('{{'+k+'}}',v)
    abstract=(bundle/'ABSTRACT.md').read_text().split('\n\n',1)[1].strip()
    refs=json.loads((bundle/'REFERENCES.json').read_text())
    printed={k:re.sub(r' doi:[^\s]+','',v) for k,v in refs.items()}
    text=text.replace('{{ABSTRACT}}',abstract).replace('{{REFERENCES}}','\n\n'.join(k+'. '+v for k,v in printed.items()))
    text=text.replace('{{EVIDENCE_COMMIT}}',json.loads((bundle/'EVIDENCE_VERSION.json').read_text())['commit'])
    assert '{{' not in text
    (bundle/'ICEIB2027_FULL_PAPER.md').write_text(text.rstrip()+'\n')
    for src,name in [(SCORE,'SCORES_UNROUNDED.csv'),(DEV,'MATCHED_ALL_CONTRASTS_UNROUNDED.csv'),(ALGEBRA,'RAW_ALIGNMENT_UNROUNDED.csv')]:shutil.copy2(repo/src,bundle/'tables'/name)
    (bundle/'tables/MATCHED_CONTENT_TABLE.md').write_text('# Supplement Table S3: accounting-content controls\n\nΔBS in 10⁻³ Brier units; positive favors accounting values. Fixed-configuration development dates only.\n\n'+table(['Reference control','Logistic','XGBoost','LightGBM'],matched)+'\n\nFull original CIs, Holm-six/combined families and block lengths: [unrounded contrasts](MATCHED_ALL_CONTRASTS_UNROUNDED.csv). No corrected positive content gain is established.\n')
    (bundle/'audits/DERIVED_QUANTITIES.json').write_text(json.dumps(dict(values=values,formulas=dict(news='100*density_gain/total_gain; same news cohort; descriptive nested score ratio, not causal',within='100*(raw_fusion_BS-cal_fusion_BS)/raw_fusion_BS',beyond='100*(cal_constant_BS-cal_fusion_BS)/cal_constant_BS'),source=SCORE,unrounded_inputs=True,new_pvalues=0),indent=2)+'\n')
    count=lambda start,end:len(text.split(start+'\n\n')[1].split('\n'+end)[0].split())
    metadata=dict(stage='ICEIB2027_R7',abstract_words=len(abstract.split()),extended_abstract_words=len((bundle/'EXTENDED_ABSTRACT.md').read_text().split('\n\n',1)[1].split()),introduction_words=count('## 1. Introduction and Related Work','## 2.'),discussion_words=count('## 4. Discussion','## 5.'),conclusion_words=count('## 5. Conclusions','## Back Matter'),tables=2,figures=1,equations=8,references=len(refs),new_fits=0,new_pvalues=0,new_2026_evaluations=0)
    (bundle/'audits/MANUSCRIPT_METADATA.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata,indent=2));print('Whitespace words',len(text.split()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle)
