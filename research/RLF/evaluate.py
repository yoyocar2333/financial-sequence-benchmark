"""Paired development evaluation. Positive gains favor the named candidate."""
import os
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from base import C, RUN, digest, inputs
from residual import MODELS, METHODS, RULE
from e9b_core import inference, holm

KEY = ['stock','h','model','target']
TABLES = Path(os.environ.get('RLF_TABLES',RUN/'tables'))


def save(name, rows):
    TABLES.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(rows).to_csv(TABLES/(name+'.csv'),index=False,float_format='%.12g')


def read():
    rows = []
    for s in C['stocks']:
        f = pd.read_csv(RUN/(s+'_ledger.csv.gz'), parse_dates=['origin','target_date'],
                        float_precision='round_trip')
        assert (f.stock == s).all()
        for col in ('prediction_time','label_available','residual_available','update_time','last_update_used'):
            f[col] = pd.to_datetime(f[col],utc=True)
        rows.append(f)
    full = pd.concat(rows,ignore_index=True)
    full['thin'] = full.groupby('version').cumcount().mod(full.h).eq(0)
    return full


def audit(full):
    plan = json.loads((RUN/'plan.json').read_text())
    masks = pd.read_csv(RUN/'masks.csv',parse_dates=['origin','target_date'])
    assert digest(RUN/'masks.csv') == plan['mask_sha256']
    rows = []
    for group, m in masks.groupby(['stock','fold','h']):
        s,f,h = group
        fit, stop, test = [m[m.part.eq(part)] for part in ['fit','stop','eval']]
        assert fit.target_date.max() < stop.origin.min()
        assert stop.target_date.max() < test.origin.min()
        data = full[(full.stock == s)&(full.fold == f)&(full.h == h)]
        assert data.version.nunique() == len(MODELS)*4+3
        for _, v in data.groupby('version'):
            for col in ('origin','target_date'):
                assert np.array_equal(v[col],test[col])
            assert (v.prediction_time < v.label_available).all()
            assert (v.label_available < v.residual_available).all()
            assert (v.residual_available < v.update_time).all()
            cnt = v.update_time.searchsorted(v.prediction_time, side='left')
            assert np.array_equal(cnt,v.history_count)
            used = cnt > 0
            assert np.array_equal(v.last_update_used[used].values,v.update_time.values[cnt[used]-1])
            assert (v.last_update_used[used] < v.prediction_time[used]).all()
            assert (v.loc[cnt < RULE['min_history'],METHODS].fillna(0) == 0).all().all()
        rows.append(dict(stock=s,fold=f,h=h,fit=len(fit),stop=len(stop),evaluation=len(test),
            ledger=len(data),last_fit_label=fit.target_date.max(),first_stop=stop.origin.min(),
            last_stop_label=stop.target_date.max(),first_eval=test.origin.min(),
            last_label=test.target_date.max(),violations=0))
    assert full.target_date.max() <= pd.Timestamp(C['last'])
    save('availability_audit',rows)


def metric(g, method):
    y, e, d = (g[k].values for k in ['actual','error',method])
    err = e-d
    price = err*g.p.values
    loss, zero = np.mean(err**2), np.mean(y**2)
    align, penalty = np.mean(2*e*d), np.mean(d*d)
    gain = np.mean(e**2)-loss
    np.testing.assert_allclose(gain,align-penalty,atol=1e-12)
    return dict(n=len(g),method=method,msfe=loss,mae=np.abs(err).mean(),rmse=np.sqrt(loss),
        price_mae=np.abs(price).mean(),price_rmse=np.sqrt(np.mean(price**2)),
        r2=1-loss/zero if zero else np.nan,bias=-err.mean(),
        direction=(np.sign(y)==np.sign(g.forecast.values+d)).mean(),
        alignment=align,penalty=penalty,gain=gain,improved=int(gain>0))


def moments(g):
    e = g.error.values
    return dict(n=len(g),mean=e.mean(),median=np.median(e),sd=e.std(ddof=1),
        mae=np.abs(e).mean(),rmse=np.sqrt(np.mean(e**2)),
        q05=np.quantile(e,.05),q95=np.quantile(e,.95),
        rolling_bias_abs=g.rolling_bias.abs().mean(),rolling_var=g.rolling_var.mean())


def summaries(full):
    metrics, diagnostics, acf, cross = [],[],[],[]
    for key, g in full.groupby(KEY):
        meta = dict(zip(KEY,key))
        methods = METHODS if key[2] in MODELS else ['R0']
        for fold, group in [('all',g),*g.groupby('fold')]:
            for thin, f in [(False,group),(True,group[group.thin])]:
                if thin and key[1]==1:
                    continue
                header = dict(**meta,fold=fold,thin=thin)
                for method in methods:
                    metrics.append({**header,**metric(f,method)})
                diagnostics.append(dict(**header,state='all',**moments(f)))
                if fold != 'all':
                    for lag in range(1,21):
                        acf.append(dict(**header,lag=lag,acf=f.error.autocorr(lag)))
                if not thin:
                    for state in ['high_vol','uptrend']:
                        for flag, v in f.groupby(state):
                            diagnostics.append(dict(**header,state=f'{state}_{flag}',**moments(v)))
    for key, g in full.groupby(['fold','h','model','target']):
        wide = g.pivot(index='origin',columns='stock',values='error')
        assert wide.notna().all().all()
        cross.append(dict(zip(['fold','h','model','target'],key),
                          correlation=wide.corr().iloc[0,1]))
    save('cross_stock',cross)
    save('diagnostics',diagnostics)
    save('acf',acf)
    rolling = (full[full.model.isin(MODELS)].assign(quarter=full.origin.dt.to_period('Q'))
               .groupby(KEY+['quarter']).rolling_bias.agg(['mean','count']).reset_index())
    save('rolling',rolling[rolling['count'] >= 10])
    save('metrics',metrics)
    d = pd.DataFrame(metrics)
    by = ['h','model','target','method','thin']
    equal = d[d.fold.eq('all')].groupby(by)
    cols = ['msfe','rmse','mae','r2','alignment','penalty','gain','improved','direction','bias']
    eq = equal[cols].mean().join(equal.msfe.agg(['median','min','max']))
    eq['worst_stock'] = equal.msfe.idxmax().map(d.stock)
    eq['fraction_beating_zero'] = equal.r2.apply(lambda x:(x>0).mean())
    save('equal_stock',eq.reset_index())


def contrasts(h):
    main = [('R0','Zero'),('R2','R0'),('E10','R2'),('R4','R2'),('R4','R6')]
    other = [('R1','R0'),('R2','R1'),('E60','R2'),('R4','Zero')]
    for model in MODELS:
        for target in C['targets']:
            for candidate, ref in main+other:
                primary = h == 5 and (candidate,ref) in main
                yield dict(h=h,model=model,target=target,candidate=candidate,
                           reference=ref,family='primary' if primary else 'secondary')
        for ref, candidate in itertools.combinations(C['targets'],2):
            yield dict(h=h,model=model,target=candidate,candidate='R0',
                       reference=ref+'_R0',family='secondary')


def paired(full, calendar):
    rows = []
    assert C['bootstrap_reps'] == 4999  # E9b helper
    for h in C['h']:
        cols = list(contrasts(h))
        arrays, masks = [], []
        for stock in C['stocks']:
            losses = {}
            g = full[full.h.eq(h)&full.stock.eq(stock)]
            for (model,target), frame in g.groupby(['model','target']):
                f = frame.set_index('origin').sort_index()
                if model == 'Zero':
                    losses['Zero'] = f.actual**2
                if model in MODELS:
                    for method in METHODS:
                        losses[model,target,method] = (f.error-f[method])**2
            diffs = []
            for item in cols:
                m,t,ref = (item[k] for k in ('model','target','reference'))
                ref_key = ('Zero' if ref == 'Zero' else (m,*ref.split('_'))
                           if '_' in ref else (m,t,ref))
                diffs.append(losses[ref_key]-losses[m,t,item['candidate']])
            matrix = pd.concat(diffs,axis=1).reindex(calendar)
            assert matrix.isna().nunique(axis=1).eq(1).all()
            masks.append(matrix.iloc[:,0].notna().values)
            arrays.append(matrix.fillna(0).values)
        assert np.array_equal(*masks)
        for block in C['blocks']:
            result = inference(np.array(arrays),np.array(masks),block,C['bootstrap_seed']+block)
            for item, stats in zip(cols,result):
                rows.append(dict(**item,block=block,**stats))
    out = pd.DataFrame(rows)
    assert out.groupby(['block','family']).size().tolist() == [60,192,60,192]
    for test in ['hac','bootstrap']:
        out[test+'_holm'] = out.groupby(['block','family'])[test+'_p'].transform(holm)
    save('paired',out)


def training():
    records, curves = [], []
    for queue in ['cpu','gpu']:
        for line in (RUN/queue/'training.jsonl').read_text().splitlines():
            info = json.loads(line)
            scores = info.pop('stop_rmse')
            key = info.pop('key').split('_')
            fields = dict(zip(['stock','fold','h','model','target'],key))
            records.append(dict(**fields,**info,steps=len(scores),best_rmse=min(scores)))
            curves.extend(dict(**fields,step=i+1,stop_rmse=x) for i,x in enumerate(scores))
    assert len(records)==144
    save('training',records)
    save('stopping_paths',curves)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    full = read()
    audit(full)
    training()
    summaries(full)
    paired(full,inputs()[0]['QQQ'].loc['2017':].index)
