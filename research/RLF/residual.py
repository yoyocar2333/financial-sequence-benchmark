"""Replay frozen forecasts after each close. Only the diagnostic files contain outcomes."""
import json
import time

import numpy as np
import pandas as pd

from base import C, FOLDS, RUN, digest, inputs, split

MODELS = ['Ridge','XGB','Mamba']
NAIVE = ['Zero','Expanding','Rolling']
RULE = C['correction']
METHODS = ['R0','R1','R2','E10','E60','R4','R6']


def event(days, minutes):
    return (days + pd.Timedelta(hours=17, minutes=minutes)).tz_localize('America/New_York')


def ledger(origins, due):
    assert origins.is_monotonic_increasing and due.is_monotonic_increasing
    assert origins.is_unique and due.is_unique and (origins < due).all()
    prediction = event(origins, 5)
    label, residual, update = [event(due, i) for i in (0,1,2)]
    assert ((prediction < label) & (label < residual) & (residual < update)).all()
    count = update.searchsorted(prediction, side='left')
    latest = pd.Series(update.take(np.maximum(0,count-1))).where(count > 0)
    assert (latest.isna() | (latest < prediction)).all()
    return pd.DataFrame(dict(origin=origins, target_date=due, prediction_time=prediction,
        label_available=label, residual_available=residual, update_time=update,
        history_count=count, last_update_used=latest))


def ridge(z, y, now):
    # Ridge with an unpenalized intercept, equivalent to StandardScaler + sklearn Ridge.
    center = z.mean(axis=0)
    scale = z.std(axis=0)
    scale[scale < 1e-14] = 1.
    x = (z-center)/scale
    penalty = RULE['ridge_alpha'] * np.eye(x.shape[1])
    coef = np.linalg.solve(x.T@x + penalty, x.T@(y-y.mean()))
    return y.mean() + ((now-center)/scale) @ coef


def corrections(base, errors, counts):
    """Synchronized matrices [stock, origin]. Each column gets its original features."""
    assert base.shape == errors.shape and base.shape[1] == len(counts)
    nstocks, ntime = base.shape
    out = {name: np.zeros_like(base, dtype=float) for name in METHODS}
    z = np.zeros((nstocks,ntime,3))
    z[:,:,0] = base
    for t, k in enumerate(counts):
        assert 0 <= k <= t
        matured = errors[:,:k]
        if k:
            z[:,t,1] = matured[:,-1]
            z[:,t,2] = matured[:,-RULE['rolling']:].mean(axis=1)
        if k < RULE['min_history']:
            continue
        out['R1'][:,t] = matured.mean()
        out['R2'][:,t] = matured.mean(axis=1)
        for half in RULE['half_lives']:
            weights = np.exp2(-np.arange(k-1,-1,-1)/half)
            out[f'E{half}'][:,t] = matured @ (weights/weights.sum())
        for s in range(nstocks):
            for name, size in [('R4',3),('R6',1)]:
                out[name][s,t] = ridge(z[s,:k,:size], matured[s], z[s,t,:size])
    return {name: value*RULE['lambda'] for name,value in out.items()}


def cohort(frames, fold, h, stock):
    f = frames[stock]
    a, _, t = split(f.index, fold, h)
    n = ledger(f.index[t], f.index[t+h])
    assert np.array_equal(n.history_count, np.maximum(np.arange(len(t))-h+1,0))
    p = f.Close
    n['p'] = p.values[t]
    n['future'] = p.values[t+h]
    n['actual'] = n.future/n.p-1
    # Indexed by realization date. No forecast after the current close is included.
    past = p/p.shift(h)-1
    past.loc[p.index.to_series().shift(h) < C['first']] = np.nan
    n['Expanding'] = past.expanding().mean().values[t]
    n['Rolling'] = past.rolling(60).mean().values[t]
    n['Zero'] = 0.
    q = frames['QQQ'].Close
    vol = np.log(q/q.shift()).rolling(20).std()
    n['high_vol'] = vol.loc[n.origin].values > vol.loc[f.index[a]].median()
    n['uptrend'] = (q/q.shift(20)).loc[n.origin].values > 1
    n['stock'], n['fold'], n['h'] = stock, int(fold['name']), h
    return n


def replay(model, target, stocks):
    first, second = stocks
    for col in ['origin','target_date','prediction_time','update_time','history_count']:
        assert first[col].equals(second[col])
    base = []
    for frame in stocks:
        key = f'{frame.stock[0]}_{frame.fold[0]}_{frame.h[0]}_{model}_{target}'
        if model in NAIVE:
            pred = frame[model].values
        else:
            dest = RUN/('gpu' if model == 'Mamba' else 'cpu')
            with np.load(dest/(key+'_forecast.npz')) as arrays:
                assert np.array_equal(frame.origin.values, arrays['origin'])
                pred = arrays['phat']/frame.p.values-1
        base.append(pred)
    base = np.array(base)
    err = np.stack([f.actual.values for f in stocks]) - base
    assert np.isfinite(err).all()
    if model in MODELS:
        updates = corrections(base, err, first.history_count.values)
    else:
        updates = {'R0':np.zeros_like(base)}
    for s, frame in enumerate(stocks):
        version = f'{C["version"]}_{frame.stock[0]}_{frame.fold[0]}_{frame.h[0]}_{model}_{target}'
        data = frame.drop(columns=NAIVE).assign(model=model, target=target, version=version,
            forecast=base[s], price_forecast=(1+base[s])*frame.p, error=err[s],
            price_error=err[s]*frame.p, rolling_bias=pd.Series(err[s]).rolling(60).mean(),
            rolling_var=pd.Series(err[s]).rolling(60).var())
        for method, adjustment in updates.items():
            data[method] = adjustment[s]
        yield data


def run():
    start = time.monotonic()
    plan_hash = digest(RUN/'plan.json')
    for queue in ('cpu','gpu'):
        assert (RUN/queue/'complete').read_text() == plan_hash
    frames, meta = inputs()
    assert meta == json.loads((RUN/'plan.json').read_text())['inputs']
    records = []
    for fold in FOLDS:
        for h in C['h']:
            stocks = [cohort(frames,fold,h,s) for s in C['stocks']]
            for model in NAIVE+MODELS:
                for target in (['native'] if model in NAIVE else C['targets']):
                    records.extend(replay(model,target,stocks))
    full = pd.concat(records, ignore_index=True)
    assert not full.duplicated(['version','origin']).any()
    assert np.isfinite(full.loc[full.model.isin(MODELS),METHODS]).all().all()
    for stock, group in full.groupby('stock'):
        group.to_csv(RUN/(stock+'_ledger.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
    print(len(full), 'ledger rows in', round(time.monotonic()-start,1), 'seconds')
    return full


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    run()
