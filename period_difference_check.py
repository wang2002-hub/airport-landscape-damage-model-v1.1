"""Bootstrap interval for the pooled O/E difference between coding periods.

The round-4 annual calibration check (annual_calibration_check.py) resamples
airports within each incident year and reports per-year intervals only. The
manuscript additionally quotes the difference between the pooled 2015-2016 and
2017-2021 observed-to-expected ratios, which that script does not produce. This
module computes it under the same airport-cluster scheme with predictions held
fixed, so the quoted interval has a retained generator.

Usage : python period_difference_check.py --geo DIR_WITH_FIVE_FILES --output NEW_DIR
"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--geo', type=Path, required=True)
ap.add_argument('--output', type=Path, required=True)
ap.add_argument('--model', default='EBL'); ap.add_argument('--family', default='glmm')
ap.add_argument('--boot', type=int, default=2000); ap.add_argument('--seed', type=int, default=20261112)
ap.add_argument('--first', default='2015-2016'); ap.add_argument('--second', default='2017-2021')
a = ap.parse_args()
if a.output.exists(): ap.error('choose a new output directory')
a.output.mkdir(parents=True)

span = lambda t: tuple(int(x) for x in t.split('-'))
f0, f1 = span(a.first); s0, s1 = span(a.second)

d = pd.concat([pd.read_parquet(f) for f in sorted(a.geo.glob('geographic_predictions_*.parquet'))], ignore_index=True)
d = d[d.dataset == 'national']
if 'model' in d: d = d[d.model == a.model]
if 'family' in d: d = d[d.family == a.family]
assert not d.event_id.duplicated().any(), 'duplicate events: check model/family filters'

m1 = d.year.between(f0, f1); m2 = d.year.between(s0, s1)
by = d.assign(_a=m1, _b=m2).groupby('airport_id').apply(
    lambda g: pd.Series({'O1': g.damage_binary[g._a].sum(), 'E1': g.p_calibrated[g._a].sum(),
                         'O2': g.damage_binary[g._b].sum(), 'E2': g.p_calibrated[g._b].sum()}),
    include_groups=False)
point = by.O1.sum() / by.E1.sum() - by.O2.sum() / by.E2.sum()

rng = np.random.default_rng(a.seed)
idx = rng.integers(0, len(by), size=(a.boot, len(by)))
S = by[['O1', 'E1', 'O2', 'E2']].to_numpy(float)[idx].sum(axis=1)
draws = S[:, 0] / S[:, 1] - S[:, 2] / S[:, 3]
low, high = (float(x) for x in np.quantile(draws, [.025, .975]))

out = dict(first=a.first, second=a.second, estimate=float(point), low=low, high=high,
           excludes_zero=bool(high < 0 or low > 0), replicates=a.boot, seed=a.seed,
           airports=int(len(by)), reports=int(len(d)),
           scheme='airport-cluster resampling, predictions held fixed')
pd.DataFrame([out]).to_csv(a.output / 'period_difference.csv', index=False)
(a.output / 'period_difference_summary.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
