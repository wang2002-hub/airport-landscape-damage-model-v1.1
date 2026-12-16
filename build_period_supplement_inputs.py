"""Stage the period outputs as figure-component inputs, reconstructing four tables.

The second delivery of period results (``period_outputs/``) supplies the audit,
reference-comparison and bootstrap outputs that the first distribution lacked.
Most files only need to be placed where a component expects them, sometimes
under the name that component uses:

    target_funnel_limit_audit.csv -> target_control_ranges.csv   (Fig. 4B)

Four tables that ``draw_local_uncertainty.py`` loads were not delivered. Three
of them are deterministic functions of the delivered
``temporal_0_glmm_EBL_predictions.parquet``, and the fourth is a row subset of a
delivered table, so all four are reconstructed here using the formulas the
script itself documents:

    primary_joint_intervals.csv    = local_absolute_intervals.csv rows with
                                     scope == 'joint_iid_year'
    local_annual_predictions.csv   per airport-year: reports, damage,
                                     100*mean(p_calibrated), 100*mean(damage_binary)
    leave_one_year_out.csv         per airport and omitted year, over the
                                     retained rows: n, damage, 100*(E-O)/n, O/E
    leave_one_year_out_summary.csv per airport: min/max of bias_pp and oe

IMPORTANT -- these four are reconstructions, not delivered results. The script
re-derives the same quantities and asserts agreement to 1e-10, so for these four
tables that check compares a value against itself and proves nothing. The
numbers are still exact (the formulas have no free parameters), but the
independent cross-check that the delivered files would have provided is absent.
This is recorded in figure_rebuild_report.md.
"""
from pathlib import Path
import argparse
import json
import shutil

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ORDER = ['KDEN', 'KJFK', 'KMIA', 'KMSP', 'KBOS', 'KSFO', 'KSAT', 'KSTL']

# delivered file -> (component inputs_period dir, name the component reads)
PLACE = [
    ('out_audit/target_funnel_limit_audit.csv', 'national_profile_figures', 'target_control_ranges.csv'),
    ('out_audit/national_funnel_limit_audit.csv', 'supplement_figures', 'national_funnel_limit_audit.csv'),
    ('out_audit/national_funnel_width_sensitivity.csv', 'supplement_figures', 'national_funnel_width_sensitivity.csv'),
    ('out_audit/funnel_dispersion_factors.csv', 'supplement_figures', 'funnel_dispersion_factors.csv'),
    ('out_audit/reference_flag_overlap_sensitivity.csv', 'supplement_figures', 'reference_flag_overlap_sensitivity.csv'),
    ('out_refcmp/paired_profiles.csv', 'reference_comparison', 'paired_profiles.csv'),
    ('out_refcmp/paired_set_comparisons.csv', 'reference_comparison', 'paired_set_comparisons.csv'),
    ('out_intervals/local_absolute_intervals.csv', 'supplement_figures', 'local_absolute_intervals.csv'),
    ('out_intervals/local_bootstrap_values.parquet', 'supplement_figures', 'local_bootstrap_values.parquet'),
    ('out_intervals/bootstrap_summary.json', 'supplement_figures', 'bootstrap_summary.json'),
    ('predictions/temporal_0_glmm_EBL_predictions.parquet', 'supplement_figures',
     'temporal_0_glmm_EBL_predictions.parquet'),
]

RECONSTRUCTED = ['primary_joint_intervals.csv', 'local_annual_predictions.csv',
                 'leave_one_year_out.csv', 'leave_one_year_out_summary.csv']


def target_rows(predictions):
    pred = predictions[predictions.dataset == 'target'].copy()
    if len(pred) != 5936 or int(pred.damage_binary.sum()) != 309:
        raise SystemExit('target predictions are not the expected 5,936 rows / 309 damage')
    if set(pred.airport_id) != set(ORDER):
        raise SystemExit('target predictions do not cover exactly the eight airports')
    return pred


def primary_joint_intervals(intervals):
    out = intervals[intervals.scope == 'joint_iid_year'].copy()
    return out[['airport', 'measure', 'estimate', 'low', 'high', 'draws', 'development_fits']]


def annual_predictions(pred):
    rows = []
    for airport in ORDER:
        q0 = pred[pred.airport_id == airport]
        for year in sorted(q0.year.unique()):
            q = q0[q0.year == year]
            rows.append(dict(airport=airport[1:], year=int(year), reports=len(q),
                             damage=int(q.damage_binary.sum()),
                             predicted_pct=100 * q.p_calibrated.mean(),
                             observed_pct=100 * q.damage_binary.mean()))
    return pd.DataFrame(rows)


def leave_one_year_out(pred):
    rows = []
    for airport in ORDER:
        q0 = pred[pred.airport_id == airport]
        for year in sorted(q0.year.unique()):
            q = q0[q0.year != year]
            n = len(q); o = int(q.damage_binary.sum()); e = q.p_calibrated.sum()
            rows.append(dict(airport=airport[1:], omitted_year=int(year), retained_n=n,
                             retained_damage=o, bias_pp=100 * (e - o) / n, oe=o / e))
    return pd.DataFrame(rows)


def deletion_summary(deletion):
    rows = []
    for airport in ORDER:
        g = deletion[deletion.airport == airport[1:]]
        rows.append(dict(airport=airport[1:], bias_min_pp=g.bias_pp.min(), bias_max_pp=g.bias_pp.max(),
                         oe_min=g.oe.min(), oe_max=g.oe.max()))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--period-outputs', type=Path, required=True)
    args = parser.parse_args()
    src = args.period_outputs.resolve()

    placed = []
    for rel, component, name in PLACE:
        source = src / rel
        if not source.is_file():
            raise SystemExit('missing delivered file: %s' % source)
        dest_dir = ROOT / 'components' / component / 'inputs_period'
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest_dir / name)
        placed.append((rel, 'components/%s/inputs_period/%s' % (component, name)))

    sup = ROOT / 'components/supplement_figures/inputs_period'
    intervals = pd.read_csv(sup / 'local_absolute_intervals.csv')
    pred = target_rows(pd.read_parquet(sup / 'temporal_0_glmm_EBL_predictions.parquet'))

    primary = primary_joint_intervals(intervals)
    annual = annual_predictions(pred)
    deletion = leave_one_year_out(pred)
    summary = deletion_summary(deletion)

    for frame, name, expected in [(primary, 'primary_joint_intervals.csv', 32),
                                  (annual, 'local_annual_predictions.csv', 88),
                                  (deletion, 'leave_one_year_out.csv', 88),
                                  (summary, 'leave_one_year_out_summary.csv', 8)]:
        if len(frame) != expected:
            raise SystemExit('%s has %d rows, expected %d' % (name, len(frame), expected))
        frame.to_csv(sup / name, index=False)

    # Sanity: the eleven annual slices must repartition the 5,936 target reports.
    if int(annual.reports.sum()) != 5936 or int(annual.damage.sum()) != 309:
        raise SystemExit('annual predictions do not repartition the target population')

    local_binding = {'paths': {
        'local_absolute_intervals': 'inputs_period/local_absolute_intervals.csv',
        'local_bootstrap_values': 'inputs_period/local_bootstrap_values.parquet',
        'bootstrap_summary': 'inputs_period/bootstrap_summary.json',
        'primary_joint_intervals': 'inputs_period/primary_joint_intervals.csv',
        'leave_one_year_out': 'inputs_period/leave_one_year_out.csv',
        'leave_one_year_out_summary': 'inputs_period/leave_one_year_out_summary.csv',
        'local_annual_predictions': 'inputs_period/local_annual_predictions.csv',
        'temporal_0_glmm_EBL_predictions': 'inputs_period/temporal_0_glmm_EBL_predictions.parquet',
    }}
    overlap_binding = {'paths': {
        'national_funnel_limit_audit': 'inputs_period/national_funnel_limit_audit.csv',
        'national_funnel_width_sensitivity': 'inputs_period/national_funnel_width_sensitivity.csv',
        'funnel_dispersion_factors': 'inputs_period/funnel_dispersion_factors.csv',
        'reference_flag_overlap_sensitivity': 'inputs_period/reference_flag_overlap_sensitivity.csv',
    }}
    base = ROOT / 'components/supplement_figures'
    (base / 'local_uncertainty_inputs.period.json').write_text(
        json.dumps(local_binding, indent=1) + '\n', encoding='utf-8')
    (base / 'reference_overlap_inputs.period.json').write_text(
        json.dumps(overlap_binding, indent=1) + '\n', encoding='utf-8')

    print('placed %d delivered files:' % len(placed))
    for rel, dest in placed:
        print('   %-56s -> %s' % (rel, dest))
    print('\nreconstructed 4 tables in components/supplement_figures/inputs_period/:')
    for name, frame in [('primary_joint_intervals.csv', primary), ('local_annual_predictions.csv', annual),
                        ('leave_one_year_out.csv', deletion), ('leave_one_year_out_summary.csv', summary)]:
        print('   %-34s %3d rows' % (name, len(frame)))
    print('\nwrote components/supplement_figures/{local_uncertainty,reference_overlap}_inputs.period.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
