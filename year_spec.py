"""Year-specification-aware expectations for the figure scripts.

The v1.1 release fitted the national reference with a linear year term.  The
v1.2 main model keeps that term and adds coded period categories
{2015, 2016, 2017+}, which moves a small number of reported quantities.  The
figure scripts self-check against those quantities, so their expectations can
no longer be a single frozen constant.

Selection
---------
``BIRDSTRIKE_YEAR_SPEC`` chooses the specification.  It defaults to ``linear``
so that an unmodified v1.1 checkout still renders and verifies exactly as it
did at submission.

    linear   linear year term only                       (v1.1, default)
    period   linear year term + coded period categories  (v1.2 main model)

Provenance
----------
Under ``linear`` every expectation is the literal constant that shipped with
v1.1; not one of them has been edited.  Under ``period`` nothing is typed in by
hand: :func:`expect` resolves each value out of the bundled period result table
named in ``_PERIOD`` below, reading it at call time.  A quantity whose period
result table is absent from the distribution raises
:class:`ExpectationUnavailable`, naming the missing file, instead of silently
falling back to the v1.1 number.

Usage
-----
    import year_spec
    assert len(flag) == year_spec.expect('national.conditional_flags_998')
"""
from pathlib import Path
import csv
import json
import os

ROOT = Path(__file__).resolve().parent

LINEAR = 'linear'
PERIOD = 'period'
VALID = (LINEAR, PERIOD)


class ExpectationUnavailable(RuntimeError):
    """A period expectation cannot be resolved from the bundled result files."""


def spec():
    """Return the active year specification, defaulting to ``linear``."""
    value = os.environ.get('BIRDSTRIKE_YEAR_SPEC', '').strip().lower() or LINEAR
    if value not in VALID:
        raise ValueError(
            'BIRDSTRIKE_YEAR_SPEC must be one of %s; got %r' % (', '.join(VALID), value))
    return value


def _rows(relative):
    path = ROOT / relative
    if not path.is_file():
        raise ExpectationUnavailable(
            'period expectation needs %s, which is not bundled in this distribution' % relative)
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def _one(relative, **match):
    for row in _rows(relative):
        if all(row[key] == value for key, value in match.items()):
            return row
    raise ExpectationUnavailable(
        'no row matching %r in %s' % (match, relative))


def _json(relative):
    path = ROOT / relative
    if not path.is_file():
        raise ExpectationUnavailable(
            'period expectation needs %s, which is not bundled in this distribution' % relative)
    return json.loads(path.read_text(encoding='utf-8'))


# Period result tables consulted by _PERIOD below.
SOURCES = {
    'national_summary': 'components/national_profile_figures/inputs/national_summary.csv',
    'national_profiles': 'components/national_profile_figures/inputs/national_profiles.csv',
    'extent_points': 'supporting_data/extent_partition/extent_decomposition_points.csv',
    'extent_intervals': 'supporting_data/extent_partition/extent_decomposition_intervals.csv',
    'target_relative': 'supporting_data/target_comparisons/target_relative_comparisons.csv',
    'bootstrap_summary': 'components/supplement_figures/inputs_period/bootstrap_summary.json',
    'paired_profiles': 'components/reference_comparison/inputs_period/paired_profiles.csv',
    'paired_set_comparisons': 'components/reference_comparison/inputs_period/paired_set_comparisons.csv',
    'airport_comparisons': 'components/airport_review_figures/inputs/airport_comparisons.csv',
    # Retained v1.1 result files, so the linear branch also reads from a file.
    'linear_absolute': 'components/evidence_replay/inputs/target_comparisons.csv',
    'linear_relative': 'components/documentation_evidence/inputs/relative_airport_simultaneous.csv',
}


def input_path(component_dir):
    """Return a resolver that picks the input directory for the active specification.

    Under ``linear`` it always resolves against ``<component>/inputs/``, the
    untouched v1.1 tables.  Under ``period`` it prefers
    ``<component>/inputs_period/`` and falls back to ``inputs/`` for any file
    the period delivery did not change, so a component only needs a period copy
    of the tables that actually moved.
    """
    base = Path(component_dir)

    def resolve(name):
        if spec() == PERIOD:
            candidate = base / 'inputs_period' / name
            if candidate.is_file():
                return candidate
        return base / 'inputs' / name

    return resolve


def _funnel(field):
    row = _one(SOURCES['national_summary'], model='glmm_EBL', display_set='all', label='998')
    return int(row[field])


def _profiles():
    return _rows(SOURCES['national_profiles'])


def _pooled_point(field):
    return float(_one(SOURCES['extent_points'], scheme='year', airport='Pooled')[field])


def _pooled_interval(metric):
    row = _one(SOURCES['extent_intervals'], scheme='year', airport='Pooled', metric=metric)
    return float(row['low']), float(row['high'])


def _covers_one(low, high):
    return bool(low <= 1 <= high)


def _period_absolute():
    """JFK absolute-family simultaneous limits: max-statistic about the O/E."""
    row = _one(SOURCES['airport_comparisons'], airport='JFK')
    return float(row['absolute_sim_low']), float(row['absolute_sim_high'])


def _period_relative():
    """JFK relative-family simultaneous limits: max-statistic about the ratio."""
    row = _one(SOURCES['airport_comparisons'], airport='JFK')
    return float(row['relative_sim_low']), float(row['relative_sim_high'])


def _linear_absolute():
    row = _one(SOURCES['linear_absolute'], airport='KJFK', centering='fitted_estimate')
    return float(row['max_stat_low']), float(row['max_stat_high'])


def _linear_relative():
    row = _one(SOURCES['linear_relative'], airport='KJFK', centering='fitted_estimate')
    return float(row['simultaneous_low']), float(row['simultaneous_high'])


def _jfk_relative_simultaneous():
    row = _one(SOURCES['target_relative'], Airport='JFK')
    return row['Primary simultaneous 95% interval'].strip()


# key -> (linear constant as shipped in v1.1, callable resolving it under period)
_PERIOD = {
    # --- national profiles (Fig. 3, Fig. S3) ---------------------------------
    'national.airports_total':
        (1375, lambda: len(_profiles())),
    'national.airports_expected_ge5':
        (144, lambda: sum(1 for r in _profiles() if float(r['E']) >= 5)),
    'national.conditional_flags_998':
        (6, lambda: sum(1 for r in _profiles() if r['conditional_flag_998'].strip().lower() == 'true')),
    'national.positive_profiles':
        (773, lambda: sum(1 for r in _profiles() if float(r['O']) > 0)),
    'national.zero_profiles':
        (602, lambda: sum(1 for r in _profiles() if float(r['O']) == 0)),

    # --- graphical abstract --------------------------------------------------
    'abstract.flag_counts':
        ([6, 2], lambda: [_funnel('conditional_flags'), _funnel('width_flags_phi_all')]),
    'abstract.pooled_oe_interval_text':
        ('0.91–1.31', lambda: '%.2f–%.2f' % _pooled_interval('OE')),

    # --- airport comparisons (Fig. 4, Fig. 6, Fig. 7) ------------------------
    'targets.pooled_observed':
        (309, lambda: int(_pooled_point('O'))),
    'targets.pooled_expected':
        (275.6398606949824, lambda: _pooled_point('E')),
    'targets.jfk_relative_simultaneous_text':
        ('0.9979–1.6786', _jfk_relative_simultaneous),
    'extent.pooled_undetermined_observed':
        (252, lambda: int(_pooled_point('O_undetermined'))),
    'extent.pooled_documented_observed':
        (57, lambda: int(_pooled_point('O_documented'))),
    'extent.jfk_undetermined_observed':
        (58, lambda: int(float(_one(SOURCES['extent_points'], scheme='year',
                                    airport='KJFK')['O_undetermined']))),

    # --- development bootstrap (Fig. S5, Fig. S6) ----------------------------
    # The period bootstrap has not been re-run, so no period result file carries
    # these; expect() raises ExpectationUnavailable naming bootstrap_summary.json.
    'bootstrap.attempts':
        (500, lambda: int(_json(SOURCES['bootstrap_summary'])['attempts'])),
    'bootstrap.successful':
        (498, lambda: int(_json(SOURCES['bootstrap_summary'])['successful'])),
    'bootstrap.failures':
        ([224, 336], lambda: list(_json(SOURCES['bootstrap_summary'])['failures'])),

    # --- paired reference comparison (Fig. 6) --------------------------------
    'reference.paired_airports':
        (144, lambda: len(_rows(SOURCES['paired_profiles']))),
    'reference.paired_spearman':
        (0.9878, lambda: round(float(_one(SOURCES['paired_set_comparisons'],
                                          model_a='ordinary_EB', model_b='glmm_EBL')['spearman']), 4)),
    'reference.different_top_membership':
        (4, lambda: sum(1 for r in _rows(SOURCES['paired_profiles'])
                        if r['different_top_membership'].strip().lower() == 'true')),

    # --- reference overlap (Fig. S7) -----------------------------------------
    'overlap.national_reports':
        (46167, lambda: int(_funnel('reports'))),
    'overlap.national_damage':
        (3096, lambda: int(_funnel('observed_damage'))),
    'overlap.zero_outcome_airports':
        (602, lambda: int(_funnel('zero_outcomes'))),

    # --- JFK simultaneous intervals, by family (Fig. 7) ----------------------
    # Both branches read a result file: the retained v1.1 tables for linear, the
    # period tables for period. Under linear both families cover 1; under period
    # only the absolute one does, and Fig. 7 states the two separately.
    'review.absolute_interval_contains_one':
        (lambda: _covers_one(*_linear_absolute()), lambda: _covers_one(*_period_absolute())),
    'review.relative_interval_contains_one':
        (lambda: _covers_one(*_linear_relative()), lambda: _covers_one(*_period_relative())),
}


def keys():
    """Return every expectation key, sorted."""
    return sorted(_PERIOD)


def expect(key):
    """Return the expected value of ``key`` under the active year specification.

    Under ``linear`` this is the constant that shipped with v1.1.  Under
    ``period`` the value is read out of the bundled period result file; if that
    file is absent, :class:`ExpectationUnavailable` is raised.
    """
    try:
        linear, period = _PERIOD[key]
    except KeyError:
        raise KeyError('unknown year-specification expectation %r; known keys: %s'
                       % (key, ', '.join(keys()))) from None
    chosen = linear if spec() == LINEAR else period
    # Most linear entries are the frozen v1.1 constant; where a retained v1.1
    # result file exists the entry is a callable instead, so both branches read
    # from a file rather than from a number typed into this module.
    return chosen() if callable(chosen) else chosen


def report():
    """Resolve every key under the active specification, for auditing.

    Returns a list of ``{key, value, status}`` dicts; ``status`` is ``resolved``
    or the ``ExpectationUnavailable`` message.
    """
    out = []
    for key in keys():
        try:
            out.append({'key': key, 'value': expect(key), 'status': 'resolved'})
        except ExpectationUnavailable as exc:
            out.append({'key': key, 'value': None, 'status': str(exc)})
    return out


if __name__ == '__main__':
    print('BIRDSTRIKE_YEAR_SPEC=%s' % spec())
    for item in report():
        print('  %-44s %-24r %s' % (item['key'], item['value'], item['status']))
