"""Build Supplementary Table S31, 'Year specification sensitivity'.

The table contrasts the three year specifications considered for the national
reference:

    linear       linear year term only                       (v1.1 main model)
    period       linear year term + coded period categories
                 {2015, 2016, 2017+}                         (v1.2 main model)
    categorical  one indicator per incident year

Every cell is computed here from the calibrated predictions of the hierarchical
EBL reference under each specification; none is copied from a printed figure or
carried across specifications.  The predictions are event-level and are external
dependencies of this release, registered by role and checksum rather than
redistributed, so the script takes their directories as arguments and records
the SHA-256 of every file it reads.

A specification that was not fitted for a given evaluation is written as
``not fitted`` rather than left blank, so the gap is visible in the table.

Usage:
    python build_table_s31.py --events EVENTS.parquet --output OUT.csv \
        --linear DIR --linear-temporal DIR --period DIR --categorical DIR \
        [--categorical-temporal DIR]
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, log_loss, brier_score_loss

GEO = 'spatial_*_glmm_EBL_predictions.parquet'
TMP = 'temporal_0_glmm_EBL_predictions.parquet'
NOT_FITTED = 'not fitted'


def read_predictions(directory, pattern, sources):
    files = sorted(Path(directory).glob(pattern))
    if not files:
        return None
    frames = []
    for f in files:
        sources.append({'filename': f.name, 'sha256': hashlib.sha256(f.read_bytes()).hexdigest()})
        frames.append(pd.read_parquet(f))
    return pd.concat(frames, ignore_index=True)


def joined(predictions, cohort):
    drop = [c for c in ('damage_binary', 'year', 'airport_id') if c in predictions.columns]
    return predictions.drop(columns=drop).merge(
        cohort[['event_id', 'damage_binary', 'year', 'airport_id']], on='event_id', how='inner')


def national_block(frame):
    d = frame[frame.dataset == 'national'] if 'dataset' in frame.columns else frame
    y = d.damage_binary.astype(int).to_numpy()
    p = d.p_calibrated.to_numpy()
    gaps = d.groupby('year').apply(
        lambda x: (x.damage_binary.mean() - x.p_calibrated.mean()) * 100, include_groups=False)
    early = gaps.loc[[y_ for y_ in gaps.index if 2015 <= int(y_) <= 2017]]
    return {
        'national_reports': len(d), 'national_observed': int(y.sum()),
        'national_expected': round(float(p.sum()), 6), 'national_oe': round(float(y.sum() / p.sum()), 6),
        'brier': round(float(brier_score_loss(y, p)), 6),
        'log_loss': round(float(log_loss(y, p)), 6),
        'auc': round(float(roc_auc_score(y, p)), 6),
        'gap_2015_pp': round(float(gaps.get(2015, np.nan)), 3),
        'gap_2016_pp': round(float(gaps.get(2016, np.nan)), 3),
        'gap_2017_pp': round(float(gaps.get(2017, np.nan)), 3),
        'early_years_gap_over_half_pp': int((early.abs() > 0.5).sum()),
    }


def target_block(frame):
    if 'dataset' not in frame.columns or not (frame.dataset == 'target').any():
        return {k: NOT_FITTED for k in ('target_reports', 'target_observed', 'pooled_target_oe', 'jfk_oe')}
    t = frame[frame.dataset == 'target']
    jfk = t[t.airport_id == 'KJFK']
    return {
        'target_reports': len(t), 'target_observed': int(t.damage_binary.sum()),
        'pooled_target_oe': round(float(t.damage_binary.sum() / t.p_calibrated.sum()), 6),
        'jfk_oe': round(float(jfk.damage_binary.sum() / jfk.p_calibrated.sum()), 6) if len(jfk) else NOT_FITTED,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--events', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--linear', required=True)
    ap.add_argument('--linear-temporal')
    ap.add_argument('--period', required=True)
    ap.add_argument('--period-temporal')
    ap.add_argument('--categorical')
    ap.add_argument('--categorical-temporal')
    a = ap.parse_args(argv)

    sources = []
    sources.append({'filename': Path(a.events).name,
                    'sha256': hashlib.sha256(Path(a.events).read_bytes()).hexdigest()})
    cohort = pd.read_parquet(a.events, columns=['event_id', 'airport_id', 'damage_binary', 'year'])

    plan = [
        ('linear', a.linear, a.linear_temporal or a.linear),
        ('period', a.period, a.period_temporal or a.period),
        ('categorical', a.categorical, a.categorical_temporal or a.categorical),
    ]
    rows = []
    for name, geo_dir, tmp_dir in plan:
        row = {'specification': name}
        geo = read_predictions(geo_dir, GEO, sources) if geo_dir else None
        if geo is None:
            row.update({k: NOT_FITTED for k in (
                'national_reports', 'national_observed', 'national_expected', 'national_oe',
                'brier', 'log_loss', 'auc', 'gap_2015_pp', 'gap_2016_pp', 'gap_2017_pp',
                'early_years_gap_over_half_pp')})
        else:
            row.update(national_block(joined(geo, cohort)))
        tmp = read_predictions(tmp_dir, TMP, sources) if tmp_dir else None
        if tmp is None:
            row.update({k: NOT_FITTED for k in (
                'temporal_reports', 'temporal_observed', 'temporal_oe',
                'target_reports', 'target_observed', 'pooled_target_oe', 'jfk_oe')})
        else:
            frame = joined(tmp, cohort)
            nat = frame[frame.dataset == 'national'] if 'dataset' in frame.columns else frame
            row.update({'temporal_reports': len(nat), 'temporal_observed': int(nat.damage_binary.sum()),
                        'temporal_oe': round(float(nat.damage_binary.sum() / nat.p_calibrated.sum()), 6)})
            row.update(target_block(frame))
        rows.append(row)

    table = pd.DataFrame(rows)
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False, lineterminator='\r\n')
    (out.with_suffix('.sources.json')).write_text(
        json.dumps({'output': out.name, 'inputs': sources}, indent=2) + '\n')
    print(table.to_string(index=False))
    print(f'\nwrote {out} from {len(sources)} input files')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
