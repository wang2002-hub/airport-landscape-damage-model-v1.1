"""Build Supplementary Table S22, 'Year specification sensitivity'.

The table contrasts the three year specifications considered for the national
reference:

    linear       linear year term only                       (v1.1 main model)
    period       linear year term + coded period categories
                 {2015, 2016, 2017+}                         (v1.2 main model)
    categorical  one indicator per incident year

Every value is read out of a bundled result file; none is recomputed, rounded
from a printed figure, or carried over from a different specification.  A cell
whose result file is not in the distribution is written as ``not retained`` and
the ``*_source`` column records which file would supply it, so the gap is
visible in the table itself rather than inferred from a blank.

Coverage in this distribution
-----------------------------
period       complete
linear       the retained v1.1 projections under components/evidence_replay/
             and components/documentation_evidence/ carry the target-level and
             flag-count quantities; the v1.1 national_performance.csv was not
             retained, so Brier / log loss / AUC / national O/E are absent
categorical  not fitted in this release; no result file exists
Annual 2015-2017 calibration gaps are not retained for any specification: no
bundled table reports a national damage gap by incident year.
"""
from pathlib import Path
import argparse
import csv

ROOT = Path(__file__).resolve().parent
ABSENT = 'not retained'

PERIOD_SOURCES = {
    'performance': 'supporting_data/national_performance/national_performance.csv',
    'points': 'supporting_data/extent_partition/extent_decomposition_points.csv',
    'intervals': 'supporting_data/extent_partition/extent_decomposition_intervals.csv',
    'airports': 'components/airport_review_figures/inputs/airport_comparisons.csv',
    'summary': 'components/national_profile_figures/inputs/national_summary.csv',
}
LINEAR_SOURCES = {
    'performance': None,  # v1.1 national_performance.csv not retained
    'pooled': 'components/evidence_replay/inputs/pooled_targets.csv',
    'targets': 'components/evidence_replay/inputs/target_comparisons.csv',
    'summary': 'components/evidence_replay/inputs/national_profile_summary.csv',
}
ANNUAL_GAP_SOURCE = ('no bundled table reports a national damage calibration '
                     'gap by incident year')

FIELDS = [
    'specification', 'evaluation', 'brier', 'log_loss', 'auc', 'national_oe',
    'gap_2015_pp', 'gap_2016_pp', 'gap_2017_pp',
    'pooled_target_oe', 'jfk_oe', 'jfk_simultaneous_95',
    'national_conditional_flags_998',
    'performance_source', 'target_source', 'flag_source', 'annual_gap_source',
]


def rows_of(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def one(relative, **match):
    for row in rows_of(relative):
        if all(row[k] == v for k, v in match.items()):
            return row
    raise KeyError('%r not found in %s' % (match, relative))


def num(value, digits):
    return format(float(value), '.%df' % digits)


def period_block():
    perf = {}
    for evaluation in ['Geographic', 'Temporal']:
        r = one(PERIOD_SOURCES['performance'], Evaluation=evaluation,
                Family='Hierarchical', Block='EBL')
        perf[evaluation] = dict(brier=num(r['Brier'], 6), log_loss=num(r['Log loss'], 6),
                                auc=num(r['AUC'], 6), national_oe=num(r['O/E'], 6))
    pool = one(PERIOD_SOURCES['points'], scheme='year', airport='Pooled')
    pint = one(PERIOD_SOURCES['intervals'], scheme='year', airport='Pooled', metric='OE')
    jfk = one(PERIOD_SOURCES['airports'], airport='JFK')
    flags = one(PERIOD_SOURCES['summary'], model='glmm_EBL', display_set='all', label='998')
    shared = dict(
        pooled_target_oe='%s [%s, %s]' % (num(pool['OE'], 4), num(pint['low'], 4), num(pint['high'], 4)),
        jfk_oe=num(jfk['absolute'], 4),
        jfk_simultaneous_95='%s-%s' % (num(jfk['absolute_sim_low'], 4), num(jfk['absolute_sim_high'], 4)),
        national_conditional_flags_998=str(int(flags['conditional_flags'])),
        performance_source=PERIOD_SOURCES['performance'],
        target_source='%s; %s' % (PERIOD_SOURCES['points'], PERIOD_SOURCES['airports']),
        flag_source=PERIOD_SOURCES['summary'],
        annual_gap_source=ANNUAL_GAP_SOURCE,
    )
    return perf, shared


def linear_block():
    pool = rows_of(LINEAR_SOURCES['pooled'])[0]
    jfk = one(LINEAR_SOURCES['targets'], airport='KJFK', centering='fitted_estimate')
    flags = one(LINEAR_SOURCES['summary'], model='glmm_EBL', display_set='all', label='998')
    shared = dict(
        pooled_target_oe='%s [%s, %s]' % (num(pool['OE'], 4), num(pool['low'], 4), num(pool['high'], 4)),
        jfk_oe=num(jfk['OE'], 4),
        jfk_simultaneous_95='%s-%s' % (num(jfk['max_stat_low'], 4), num(jfk['max_stat_high'], 4)),
        national_conditional_flags_998=str(int(flags['conditional_flags'])),
        performance_source='v1.1 national_performance.csv not retained in this distribution',
        target_source='%s; %s' % (LINEAR_SOURCES['pooled'], LINEAR_SOURCES['targets']),
        flag_source=LINEAR_SOURCES['summary'],
        annual_gap_source=ANNUAL_GAP_SOURCE,
    )
    perf = {e: dict(brier=ABSENT, log_loss=ABSENT, auc=ABSENT, national_oe=ABSENT)
            for e in ['Geographic', 'Temporal']}
    return perf, shared


def categorical_block():
    absent = dict(brier=ABSENT, log_loss=ABSENT, auc=ABSENT, national_oe=ABSENT)
    shared = dict(
        pooled_target_oe=ABSENT, jfk_oe=ABSENT, jfk_simultaneous_95=ABSENT,
        national_conditional_flags_998=ABSENT,
        performance_source='specification not fitted in this release',
        target_source='specification not fitted in this release',
        flag_source='specification not fitted in this release',
        annual_gap_source=ANNUAL_GAP_SOURCE,
    )
    return {e: dict(absent) for e in ['Geographic', 'Temporal']}, shared


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()

    blocks = [('linear', linear_block()), ('period', period_block()),
              ('categorical', categorical_block())]
    out = []
    for name, (perf, shared) in blocks:
        for evaluation in ['Geographic', 'Temporal']:
            row = dict(specification=name, evaluation=evaluation.lower())
            row.update(perf[evaluation])
            row.update(gap_2015_pp=ABSENT, gap_2016_pp=ABSENT, gap_2017_pp=ABSENT)
            row.update(shared)
            out.append(row)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)

    filled = sum(1 for r in out for f in FIELDS[2:13] if r[f] != ABSENT)
    total = len(out) * 11
    print('Wrote %s' % args.output)
    print('  %d rows; %d of %d quantity cells populated, %d marked %r'
          % (len(out), filled, total, total - filled, ABSENT))
    for r in out:
        print('  %-12s %-11s brier=%-12s oe=%-10s pooled=%-26s jfk=%-8s flags=%s'
              % (r['specification'], r['evaluation'], r['brier'], r['national_oe'],
                 r['pooled_target_oe'], r['jfk_oe'], r['national_conditional_flags_998']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
