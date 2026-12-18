"""Offline public checks. No raw prices, fitted parameters, private paths or GPU needed."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
T = ROOT/'tables'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_scope():
    headers = {'headline','article_id','api_key','password','prompt','article_text',
               'close','open','low','high','volume','future','actual','forecast','origin',
               'target_date','price_forecast','prediction_time','price_error','error'}
    allowed = {'.md','.py','.csv','.json','.png','.docx','.pdf'}
    secret = re.compile(rb'gh[pousr]_[a-zA-Z0-9]{25,}|github_pat_[a-zA-Z0-9_]{25,}|'
                        rb'AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----')
    for path in ROOT.rglob('*'):
        if '__pycache__' in path.parts or path.is_dir():
            continue
        assert not path.is_symlink() and path.stat().st_size < 2_000_000, path
        assert path.suffix in allowed, path
        content = path.read_bytes()
        if path.suffix == '.docx':
            with zipfile.ZipFile(io.BytesIO(content)) as z:
                assert all('vbaProject' not in name for name in z.namelist())
                content = b' '.join(z.read(name) for name in z.namelist())
                assert b'TargetMode="External"' not in content
        assert not secret.search(content) and b'/'+b'ibmnas/' not in content, path
        if path.suffix == '.csv':
            assert path.parent == T and not headers.intersection(
                c.lower() for c in next(csv.reader(io.StringIO(content.decode())))), path
        if path.suffix == '.md':
            for link in re.findall(r'\]\(([^)]+)\)',content.decode()):
                if not link.startswith(('https://','#')):
                    assert (path.parent/link.split('#')[0]).exists(), (path,link)


def close(x,y):
    np.testing.assert_allclose(x,y,rtol=1e-8,atol=1e-11)


def check():
    reg = json.loads((ROOT/'EXPERIMENT_REGISTRY.json').read_text())
    for path, value in reg['analysis_sha256'].items():
        assert sha(ROOT/path) == value,path
    for path, value in reg['files'].items():
        assert sha(ROOT.parents[1]/path) == value,path
    audit = pd.read_csv(T/'availability_audit.csv')
    assert len(audit)==12 and audit.violations.eq(0).all()
    assert (audit.last_fit_label<audit.first_stop).all()
    assert (audit.last_stop_label<audit.first_eval).all()
    assert audit.last_label.max() <= '2022-12-30'
    assert audit.ledger.sum()==90060
    train = pd.read_csv(T/'training.csv')
    assert len(train)==144 and train.seed.eq(42).all()
    assert train.groupby(['stock','h','fold','model']).target.nunique().eq(4).all()
    raw = pd.read_csv(T/'metrics.csv')
    close(raw.gain,raw.alignment-raw.penalty)
    close(raw.msfe,raw.rmse**2)
    x = raw[~raw.thin & raw.fold.eq('all')].copy()
    assert len(x)==348
    for (s,h), f in x.groupby(['stock','h']):
        assert f.n.eq(1507 if h==1 else 1495).all()
        close(f.r2,1-f.msfe/f.loc[f.model.eq('Zero'),'msfe'].item())
        models = f[f.target.ne('native')]
        for _, g in models.groupby(['model','target']):
            assert set(g.method)=={'R0','R1','R2','E10','E60','R4','R6'}
            close(g.gain,g.loc[g.method.eq('R0'),'msfe'].item()-g.msfe)
    keys = ['h','model','target','method']
    cols = ['msfe','rmse','r2','bias','mae','alignment','penalty','gain']
    average = x.groupby(keys)[cols].mean().sort_index()
    equal = pd.read_csv(T/'equal_stock.csv')
    equal = equal[~equal.thin].set_index(keys).sort_index()
    assert average.index.equals(equal.index)
    close(average.values,equal[cols].values)
    paired = pd.read_csv(T/'paired.csv')
    assert paired.groupby(['block','family']).size().tolist()==[60,192,60,192]
    assert paired.bootstrap_valid_fraction.eq(1).all()
    for p in paired.itertuples():
        if p.reference=='Zero':
            ref = (p.h,'Zero','native','R0')
        elif '_' in p.reference:
            ref = (p.h,p.model,*p.reference.split('_'))
        else:
            ref = (p.h,p.model,p.target,p.reference)
        test = (p.h,p.model,p.target,p.candidate)
        close(p.difference,average.loc[ref,'msfe']-average.loc[test,'msfe'])
    for _, f in paired.groupby(['block','family']):
        for test in ['hac','bootstrap']:
            z = f.sort_values(test+'_p')
            corrected = np.maximum.accumulate(z[test+'_p'].values*np.arange(len(z),0,-1))
            close(np.minimum(1,corrected),z[test+'_holm'])
    for h in [1,5]:
        g = equal.loc[h]
        base = g[g.index.get_level_values('method')=='R0']
        fitted = base[base.index.get_level_values('target')!='native']
        print(f'h={h}    lower MSFE than zero    {sum(fitted.msfe<base.loc[("Zero","native","R0"),"msfe"])}/12')
        print(fitted.msfe.unstack('target').to_string(float_format=lambda x:f'{x:.8f}'))
    print('Verified 144 fits, 90,060 ledger entries in aggregate, 504 paired estimates and Holm families.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    public_scope()
    check()
