"""Project the period result tables onto the figure components' input schemas.

Several component input tables are projections of the study-level result tables
in ``supporting_data/``: the same numbers, reshaped into the column layout the
plotting script reads.  The v1.2 recomputation refreshed the study-level tables
but not every projection, so this script rebuilds the projections that lag.

Nothing here fits a model, resamples, or rounds: every value is copied out of a
bundled period result file.  The projection rules were verified against the
shipped v1.1 inputs first -- rebuilding them from the v1.1 study-level tables
in ``components/documentation_evidence/inputs/`` reproduces the shipped files
exactly (``--selftest``), which is what licenses applying the same rules to the
period tables.

Outputs go to ``<component>/inputs_period/`` next to the untouched v1.1
``inputs/``, plus a hash-checked ``*_inputs.period.json`` config for each
entry point.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parent
ORDER8 = ['KDEN', 'KJFK', 'KMIA', 'KMSP', 'KBOS', 'KSFO', 'KSAT', 'KSTL']

PERIOD = {
    'points': 'supporting_data/extent_partition/extent_decomposition_points.csv',
    'intervals': 'supporting_data/extent_partition/extent_decomposition_intervals.csv',
    'simultaneous': 'supporting_data/extent_partition/extent_simultaneous_intervals.csv',
    'dispersion': 'supporting_data/national_endpoints/national_extent_dispersion.csv',
    'funnel': 'components/national_profile_figures/inputs/national_summary.csv',
    'airport_comparisons': 'components/airport_review_figures/inputs/airport_comparisons.csv',
}
LINEAR_SELFTEST = {
    'points': 'components/documentation_evidence/inputs/extent_decomposition_points.csv',
    'intervals': 'components/documentation_evidence/inputs/extent_decomposition_intervals.csv',
    'simultaneous': 'components/documentation_evidence/inputs/extent_simultaneous_intervals.csv',
}


def read(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def write(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fmt(value):
    """Round-trip a float through repr so no precision is lost or invented."""
    text = repr(float(value))
    return text


def index(rows, *keys):
    return {tuple(r[k] for k in keys): r for r in rows}


def damage_extent(points, intervals, simultaneous):
    """Fig. 6 / Fig. 7 input: the three extent tables, one row per airport-subtype."""
    pts = index([r for r in points if r['scheme'] == 'year'], 'airport')
    ivl = index([r for r in intervals if r['scheme'] == 'year'], 'airport', 'metric')
    sim = index(simultaneous, 'airport', 'metric')
    out = []
    for airport in ORDER8 + ['Pooled']:
        row = pts[(airport,)]
        for subtype in ['undetermined', 'documented']:
            metric = 'OE_' + subtype
            point = ivl[(airport, metric)]
            joint = sim.get((airport, metric))
            out.append({
                'airport': airport[1:] if airport != 'Pooled' else 'Pooled',
                'subtype': subtype,
                'n': str(int(float(row['n']))),
                'observed': str(int(float(row['O_' + subtype]))),
                'expected': fmt(row['E_' + subtype]),
                'ratio': fmt(row['OE_' + subtype]),
                'point_low': fmt(point['low']),
                'point_high': fmt(point['high']),
                'sim_low': fmt(joint['simultaneous_low']) if joint else '',
                'sim_high': fmt(joint['simultaneous_high']) if joint else '',
                'count_difference': fmt(row['difference_' + subtype]),
            })
    fields = ['airport', 'subtype', 'n', 'observed', 'expected', 'ratio',
              'point_low', 'point_high', 'sim_low', 'sim_high', 'count_difference']
    return fields, out


def pooled_comparison(points, intervals):
    """Fig. 4 input: the pooled diamond and its pointwise interval."""
    row = next(r for r in points if r['scheme'] == 'year' and r['airport'] == 'Pooled')
    interval = next(r for r in intervals
                    if r['scheme'] == 'year' and r['airport'] == 'Pooled' and r['metric'] == 'OE')
    fields = ['n', 'O', 'E', 'OE', 'low', 'high']
    return fields, [{
        'n': str(int(float(row['n']))), 'O': str(int(float(row['O']))),
        'E': fmt(row['E']), 'OE': fmt(row['OE']),
        'low': fmt(interval['low']), 'high': fmt(interval['high']),
    }]


def selftest():
    """Rebuild the v1.1 inputs from the v1.1 study tables and compare value by value."""
    points = read(LINEAR_SELFTEST['points'])
    intervals = read(LINEAR_SELFTEST['intervals'])
    simultaneous = read(LINEAR_SELFTEST['simultaneous'])
    failures = []
    for name, (fields, rows), shipped in [
        ('damage_extent.csv', damage_extent(points, intervals, simultaneous),
         'components/airport_review_figures/inputs/damage_extent.csv'),
        ('pooled_comparison.csv', pooled_comparison(points, intervals),
         'components/airport_review_figures/inputs/pooled_comparison.csv'),
    ]:
        want = read(shipped)
        if len(want) != len(rows):
            failures.append('%s: %d rows rebuilt, %d shipped' % (name, len(rows), len(want)))
            continue
        for got, ref in zip(rows, want):
            for field in fields:
                a, b = got[field], ref[field]
                same = (a == b) or (a != '' and b != '' and abs(float(a) - float(b)) <= 1e-12)
                if not same:
                    failures.append('%s %s/%s: %s != %s'
                                    % (name, got.get('airport', ''), field, a, b))
        print('  selftest %-24s %d rows reproduced' % (name, len(rows)))
    if failures:
        raise SystemExit('projection selftest FAILED:\n  ' + '\n  '.join(failures[:20]))
    print('  selftest PASSED: projection rules reproduce the v1.1 inputs exactly')


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--selftest', action='store_true',
                        help='verify the projection rules against the v1.1 inputs and exit')
    args = parser.parse_args()

    print('Projection selftest against the v1.1 inputs:')
    selftest()
    if args.selftest:
        return 0

    points = read(PERIOD['points'])
    intervals = read(PERIOD['intervals'])
    simultaneous = read(PERIOD['simultaneous'])

    written = {}
    air = ROOT / 'components/airport_review_figures/inputs_period'
    written['damage_extent'] = write(air / 'damage_extent.csv', *damage_extent(points, intervals, simultaneous))
    written['pooled_comparison'] = write(air / 'pooled_comparison.csv', *pooled_comparison(points, intervals))
    # Already period in the distribution; copied so one directory holds the whole set.
    written['airport_comparisons'] = write(
        air / 'airport_comparisons.csv',
        list(read(PERIOD['airport_comparisons'])[0]), read(PERIOD['airport_comparisons']))

    ga = ROOT / 'components/graphical_abstract/inputs_period'
    for role, source in [('points', 'points'), ('intervals', 'intervals'),
                         ('dispersion', 'dispersion'), ('funnel', 'funnel')]:
        rows = read(PERIOD[source])
        written[role] = write(ga / (role + '.csv'), list(rows[0]), rows)

    configs = {
        'components/airport_review_figures/airport_inputs.period.json':
            ['airport_comparisons', 'pooled_comparison', 'damage_extent'],
        'components/airport_review_figures/workflow_inputs.period.json':
            ['airport_comparisons', 'damage_extent'],
        'components/graphical_abstract/inputs.period.json':
            ['points', 'intervals', 'dispersion', 'funnel'],
    }
    for relative, roles in configs.items():
        path = ROOT / relative
        payload = {'inputs': {}}
        for role in roles:
            target = written[role]
            payload['inputs'][role] = {
                'path': str(target.relative_to(path.parent)).replace('\\', '/'),
                'sha256': sha256(target),
            }
        path.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
        print('  wrote %s' % relative)

    print('\nPeriod inputs written:')
    for role, path in sorted(written.items()):
        print('  %-22s %s  %s' % (role, path.relative_to(ROOT), sha256(path)[:16]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
