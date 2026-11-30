"""Optional local frozen-prediction alignment check. Outputs hashes, never daily data."""
import argparse,hashlib,json
from pathlib import Path

def main(source,out):
    import pandas as pd
    df=pd.read_csv(source);assert pd.to_datetime(df['date']).max().year<=2025
    df=df[(df.timing=='next_session')&(df.partition=='test')&(df.event==True)]
    names=['lr_P','lr_D','lr_S','lr_T','hier_P','hier_S','hier_T','global','event'];calendars=[]
    for name in names:
        one=df[df.method==name].sort_values('date')
        assert len(one)==65 and not one.date.duplicated().any()
        calendars.append(one[['date','target']].to_csv(index=False))
    assert len(set(calendars))==1,'Dates or labels differ between models'
    dates=df.date.sort_values()
    result=dict(status='PASSED',methods=names,same_test_event_dates_and_labels=True,n=65,date_min=dates.min(),date_max=dates.max(),
        calendar_SHA256=hashlib.sha256(calendars[0].encode()).hexdigest(),
        calendar_hash_definition='UTF-8 pandas to_csv(index=False): sorted date,target, LF; complete 65 rows',
        source_SHA256=hashlib.sha256(source.read_bytes()).hexdigest(),source_scope='Frozen E4c daily mean predictions only; no new prediction or inference')
    out.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--predictions',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.predictions,a.out)
