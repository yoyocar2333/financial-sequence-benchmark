"""Prepare an immutable CPU plan, then run the two independent fit queues."""
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from e3b_protocol import FOLDS, windows
from e3b_models import neural_model

C = json.loads((HERE / 'config.json').read_text())
RUN = Path(os.environ['RLF_RUN']).resolve()
HOME = Path(os.environ.get('RLF_HOME', ROOT))
INPUT = Path(os.environ['RLF_DATA'])
FEATURES = 'Open High Low Close Volume MA5 MA20 SD10 RV5 RV20 change'.split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    frames, manifest = {}, {}
    for name, expected in C['input_sha256'].items():
        path = INPUT / f'{name}_adjusted_through2025.csv'
        if digest(path) != expected:
            raise ValueError(f'{name} development file hash mismatch')
        f = pd.read_csv(path, index_col='Date', parse_dates=True, float_precision='round_trip')
        assert f.index.is_unique and f.index.is_monotonic_increasing
        assert str(f.index[-1].date()) == C['last']
        assert np.isfinite(f.values).all() and (f > 0).all().all()
        assert (f.High + 1e-5 >= f[['Open','Close','Low']].max(axis=1)).all()
        assert (f.Low - 1e-5 <= f[['Open','Close','High']].min(axis=1)).all()
        manifest[name] = dict(rows=len(f), start=str(f.index[0].date()),
                              end=C['last'], sha256=expected)
        frames[name] = f
    for name in C['stocks']:
        dates = frames[name].index
        assert dates.equals(frames['QQQ'].loc[dates[0]:].index)
    return frames, manifest


def features(f):
    p = f.Close
    r = np.log(p / p.shift())
    return f.assign(MA5=p.rolling(5).mean(), MA20=p.rolling(20).mean(),
                    SD10=p.rolling(10).std(), RV5=r.rolling(5).std()*np.sqrt(252),
                    RV20=r.rolling(20).std()*np.sqrt(252), change=r)[FEATURES]


def labels(p, q):
    return dict(price=q, diff=q-p, **{'return': q/p-1}, log=np.log(q/p))


def decode(name, y, p):
    return {'price': lambda: y, 'diff': lambda: p+y, 'return': lambda: p*(1+y),
            'log': lambda: p*np.exp(y)}[name]()


def split(dates, fold, h):
    blocks = [(C['first'], fold['fit_end']), (fold['stop_start'], fold['stop_end']),
              (fold['eval_start'], fold['eval_end'])]
    ids = []
    for start, end in blocks:
        idx = np.flatnonzero((dates >= start) & (dates <= end))
        assert len(idx) > 60 and idx[0] >= 59
        ids.append(idx[:-h])
        assert dates[ids[-1][-1]+h] <= pd.Timestamp(end)
    assert ids[0][-1]+h < ids[1][0] and ids[1][-1]+h < ids[2][0]
    return ids


def prepare():
    assert not RUN.exists()
    frames, manifest = inputs()
    assert C['window'] == 60 and [int(x['name']) for x in FOLDS] == C['folds']
    masks, jobs = [], []
    for stock in C['stocks']:
        f = frames[stock]
        for fold in FOLDS:
            for h in C['h']:
                ids = split(f.index, fold, h)
                for part, idx in zip(['fit','stop','eval'], ids):
                    masks.append(pd.DataFrame(dict(stock=stock, fold=fold['name'], h=h,
                        part=part, origin=f.index[idx], target_date=f.index[idx+h])))
                for target in C['targets']:
                    jobs.append([stock, fold['name'], h, target])
    mask = pd.concat(masks)
    assert mask.groupby(['fold','h','part','origin','target_date']).size().eq(2).all()
    RUN.mkdir(parents=True)
    mask.to_csv(RUN/'masks.csv', index=False)
    hashes = {str(p.relative_to(ROOT)):digest(p) for p in [
        HERE/'config.json', HERE/'EXPERIMENT_PROTOCOL.md', HERE/'base.py',
        *[ROOT/'scripts'/x for x in ('e3b_protocol.py','e3b_models.py',
                                      'mamba_resource_guard_own_safety.py','mamba_resource_guard.py')]]}
    plan = dict(files=hashes, inputs=manifest, jobs=jobs, mask_sha256=digest(RUN/'masks.csv'))
    (RUN/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
    print(digest(RUN/'plan.json'), len(jobs))


def mamba(x, y, guard, path):
    import torch
    cfg = C['mamba']
    seed = C['seed']
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    model = neural_model('mamba', len(FEATURES), cfg).cuda()
    opt = torch.optim.AdamW(model.parameters(), lr=cfg['lr'], weight_decay=cfg['weight_decay'])
    train, stop, test = [torch.as_tensor(a, device='cuda') for a in x]
    labels_train = torch.as_tensor(y[0], dtype=torch.float32, device='cuda')
    gen = torch.Generator().manual_seed(seed)
    scores, best = [], np.inf

    def predict(a):
        model.eval()
        with torch.no_grad():
            return torch.cat([model(b) for b in a.split(cfg['batch'])]).cpu().numpy()

    for epoch in range(cfg['epochs']):
        model.train()
        order = torch.randperm(len(train), generator=gen).cuda()
        for batch in order.split(cfg['batch']):
            start = time.monotonic()
            opt.zero_grad(set_to_none=True)
            loss = (model(train[batch]) - labels_train[batch]).square().mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg['clip'], error_if_nonfinite=True)
            opt.step()
            guard.paced_sync(start)
        start = time.monotonic()
        score = float(np.sqrt(np.mean((predict(stop)-y[1])**2)))
        guard.paced_sync(start)
        assert np.isfinite(score)
        scores.append(score)
        if score < best:
            best = score
            torch.save(model.state_dict(), path)
    model.load_state_dict(torch.load(path, weights_only=True))
    start = time.monotonic()
    result = predict(test)
    guard.paced_sync(start)
    return result, scores, sum(p.numel() for p in model.parameters())


def fit(model, x, y, guard, path):
    if model == 'Mamba':
        return mamba(x, y, guard, path.with_suffix('.pt'))
    train, stop, test = [a.reshape(len(a), -1).astype(float) for a in x]
    if model == 'Ridge':
        est = Ridge(alpha=C['ridge_alpha'], solver='cholesky').fit(train, y[0])
        scores = [float(np.sqrt(np.mean((est.predict(stop)-y[1])**2)))]
        np.savez(path, coef=est.coef_, intercept=est.intercept_)
        size = train.shape[1]+1
    else:
        from xgboost import XGBRegressor
        est = XGBRegressor(**C['xgb'], random_state=C['seed'])
        est.fit(train, y[0], eval_set=[(stop,y[1])], verbose=False)
        scores = est.evals_result()['validation_0']['rmse']
        est.save_model(path.with_suffix('.ubj'))
        size = None
    return est.predict(test), scores, size


def execute(queue, sha):
    assert digest(RUN/'plan.json') == sha
    plan = json.loads((RUN/'plan.json').read_text())
    assert all(digest(ROOT/k) == v for k,v in plan['files'].items())
    assert digest(RUN/'masks.csv') == plan['mask_sha256']
    frames, manifest = inputs()
    assert manifest == plan['inputs']
    dest = RUN/queue
    dest.mkdir()
    guard = None
    if queue == 'gpu':
        from mamba_resource_guard_own_safety import ResourceGuard
        (HOME/'logs').mkdir(exist_ok=True)
        guard = ResourceGuard(HOME, dest, C['mamba']['fraction'], C['mamba']['duty'])
        guard.torch.set_num_threads(2)
    for stock, year, h, target in plan['jobs']:
        fold = next(f for f in FOLDS if f['name'] == year)
        frame = frames[stock]
        ids = split(frame.index, fold, h)
        a,b,t = ids
        p = frame.Close.to_numpy()
        f = features(frame).values
        scaler = StandardScaler().fit(f[a])
        scaled = scaler.transform(f)
        x = [windows(scaled, i) for i in ids]
        assert all(np.isfinite(z).all() for z in x)
        native = [labels(p[i],p[i+h])[target] for i in (a,b)]
        mu, sd = native[0].mean(), native[0].std()
        y = [(z-mu)/sd for z in native]
        for model in (['Mamba'] if guard else ['Ridge','XGB']):
            key = f'{stock}_{year}_{h}_{model}_{target}'
            start = time.monotonic()
            raw, scores, size = fit(model, x, y, guard, dest/key)
            seconds = time.monotonic()-start
            output = raw.astype(float)*sd+mu
            phat = decode(target,output,p[t])
            assert np.isfinite(phat).all()
            np.savez(dest/(key+'_forecast.npz'), origin=frame.index[t].values,
                     phat=phat, native=output, xmean=scaler.mean_, xsd=scaler.scale_,
                     ymean=mu, ysd=sd)
            log = dict(key=key, seed=C['seed'], nfit=len(a), nstop=len(b), neval=len(t),
                       stop_rmse=scores, best=int(np.argmin(scores))+1, params=size, seconds=seconds)
            with (dest/'training.jsonl').open('a') as out:
                print(json.dumps(log, allow_nan=False),file=out)
            print(key, round(seconds,2), flush=True)
    (dest/'complete').write_text(sha)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    if sys.argv[1:] == ['plan']:
        prepare()
    elif sys.argv[1] in ('cpu','gpu'):
        execute(*sys.argv[1:])
    else:
        raise ValueError('plan | cpu SHA | gpu SHA')
