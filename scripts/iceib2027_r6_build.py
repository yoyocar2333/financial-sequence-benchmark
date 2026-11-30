"""Round 6 manuscript from authored source and frozen score tables; no fitting."""
import argparse,json,re
from pathlib import Path
from decimal import Decimal as D
from iceib2027_r4_build import rows,table

def main(repo,bundle):
    base=repo/'research/ICEIB2027/round2/tables/R2_SCORE_INTERPRETATION.csv'
    byid={r['comparison_id']:r for r in rows(base)}
    scaled=lambda v:f'{D(v)*1000:+.3f}'
    models=[('xgboost','XGBoost'),('lightgbm','LightGBM'),('lstm','LSTM'),('mamba','Mamba')]
    technical=[];fusion=[]
    for model,name in models:
        a=byid['technical_AAPL_'+model];t=byid['technical_TSLA_'+model]
        technical.append([name,scaled(a['delta_Brier']),f"{D(a['adjusted_p']):.4f}",scaled(t['delta_Brier']),f"{D(t['adjusted_p']):.4f}"])
    for model,name in [('logistic','Logistic')]+models:
        line=[name]
        for stock in ['AAPL','TSLA']:
            a=byid[f'fusion_{stock}_{model}_raw'];c=byid[f'fusion_{stock}_{model}_calibrated']
            line += [f"{D(c['reference_Brier']):.6f}",scaled(a['delta_Brier'])+'→'+scaled(c['delta_Brier'])]
        fusion.append(line)
    development=rows(repo/'research/E9b/tables/development_all12_contrasts.csv')
    matched=[]
    for model,name in [('logistic','Logistic'),('xgboost','XGBoost'),('lightgbm','LightGBM')]:
        line=[name]
        for contrast in ['C1','C2','C3']:
            r=next(r for r in development if r['model']==model and r['contrast']==contrast and r['block']=='60')
            line.append(scaled(r['difference']))
        matched.append(line)
    replacements={'TECHNICAL_TABLE':table(['Model','AAPL gain','AAPL p','TSLA gain','TSLA p'],technical),
        'ALL_FUSION_TABLE':table(['Price expert','AAPL ref.','AAPL raw→cal.','TSLA ref.','TSLA raw→cal.'],fusion),
        'MATCHED_TABLE':table(['Model','Vs zero values','Vs duplicated prices','Vs price-only'],matched)}
    text=(bundle/'PAPER_TEMPLATE.md').read_text()
    for k,v in replacements.items():text=text.replace('{{'+k+'}}',v)
    abstract=(bundle/'ABSTRACT.md').read_text().split('\n\n',1)[1].strip()
    refs=json.loads((bundle/'REFERENCES.json').read_text())
    printed={k:re.sub(r' doi:[^\s]+','',v) for k,v in refs.items()}
    text=text.replace('{{ABSTRACT}}',abstract).replace('{{REFERENCES}}','\n\n'.join(k+'. '+v for k,v in printed.items()))
    text=text.replace('{{EVIDENCE_COMMIT}}',json.loads((bundle/'EVIDENCE_VERSION.json').read_text())['commit'])
    assert '{{' not in text
    (bundle/'ICEIB2027_FULL_PAPER.md').write_text(text.rstrip()+'\n')
    count=lambda start,end:len(text.split(start+'\n\n')[1].split('\n'+end)[0].split())
    metadata=dict(stage='ICEIB2027_R6',abstract_words=len(abstract.split()),introduction_words=count('## 1. Introduction and Related Work','## 2.'),
       discussion_words=count('## 4. Discussion','## 5.'),conclusion_words=count('## 5. Conclusions','## Back Matter'),
       tables=2,figures=1,equations=8,references=16,new_fits=0,new_pvalues=0,new_2026_evaluations=0)
    (bundle/'audits/MANUSCRIPT_METADATA.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata,indent=2));print('Whitespace words',len(text.split()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--bundle',type=Path,required=True)
    a=p.parse_args();main(a.repo,a.bundle)
