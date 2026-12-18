"""Record run-level provenance and retain hashes of private forecast ledgers."""
import importlib.metadata
import json
import sys
from base import C, HERE, RUN, ROOT, digest

if __name__ == "__main__":
    plan = json.loads((RUN/'plan.json').read_text())
    artifacts = [*sorted((RUN/'tables').glob('*.csv')),
                 *[HERE/file for file in ['residual.py','evaluate.py','test_rlf.py','figures.py']]]
    versions = ['numpy','pandas','scipy','scikit-learn','xgboost-cpu','torch','mamba-ssm','causal-conv1d']
    plan['files']['scripts/e9b_core.py'] = digest(ROOT/'scripts/e9b_core.py')
    record = dict(version=C['version'],status='development completed',stages=['RLF0','RLF1','RLF2'],
        development_through=C['last'],independent_confirmation=False,
        config='config.json',protocol='EXPERIMENT_PROTOCOL.md',
        plan_sha256=digest(RUN/'plan.json'),fits=len(plan['jobs'])*3,
        python=sys.version.split()[0],packages={p:importlib.metadata.version(p) for p in versions},
        gpu='RTX 4090',guard='own_safety_v1',seed=C['seed'],
        private_ledger_sha256={s:digest(RUN/(s+'_ledger.csv.gz')) for s in C['stocks']},
        analysis_sha256={str(p.relative_to(RUN) if p.is_relative_to(RUN) else p.relative_to(HERE)):
                         digest(p) for p in artifacts})
    for k in ('files','inputs','mask_sha256'):
        record[k] = plan[k]
    (RUN/'EXPERIMENT_REGISTRY.json').write_text(json.dumps(record,indent=2)+'\n')
