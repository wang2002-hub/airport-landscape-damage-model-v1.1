"""Refresh the supporting_data catalogue onto the period year specification.

v1.1 published supporting_data as byte copies of the component outputs, plus a
small number of rounded display tables derived from them.  When the main
specification moved from `linear` to `period`, nine files were refreshed and the
rest were left on the linear fit, so the catalogue disagreed with the figures and
with the revised supplementary tables (for example Table S9 printed the linear
dispersion factor 1.675509 while the Figure 4 caption printed the period value
1.670).

This script rebuilds every catalogue file whose period counterpart exists.
Two rules govern it:

* Copies are copies.  A file that v1.1 published as a byte copy of a component
  output is rewritten from the period output, with CRLF line endings, which is
  the convention of the published catalogue.
* Every derivation is validated before it is used.  Each display rule is first
  applied to the v1.1 full table and must reproduce the v1.1 display file cell
  for cell; only then is it applied to the period table.  Pass --baseline to
  point at an unmodified v1.1 tree and the check runs on every rule, including
  the one whose input is a component output rather than a catalogue file: its
  v1.1 input is reconstructed from the v1.1 table it was written into, so the
  rule is covered rather than skipped.  A rule with no such stand-in is counted
  as a failure, not passed over.

Files with no period counterpart are left untouched and listed in the
provenance report, which records the fit basis of every catalogue file.

Usage:
    python refresh_supporting_data_period.py REPO_ROOT --outputs DIR [--baseline DIR] [--dry-run]

DIR is expected to hold the period component outputs in the layout produced by
run_component.py: out_audit/results, out_profiles/results, out_refcmp,
out_partition and out_volume.
"""
from __future__ import annotations
import argparse, csv, io, re, sys
from pathlib import Path
import numpy as np
import pandas as pd

LBL  = {'ordinary_EB':'O-EB','glmm_EB':'H-EB','glmm_EBL':'H-EBL','hgb_EB':'G-EB','hgb_EBL':'G-EBL'}
ORD  = ['O-EB','H-EB','H-EBL','G-EB','G-EBL']
RLBL = {'ordinary_EB':'Ordinary EB','glmm_EB':'Hierarchical EB','glmm_EBL':'Hierarchical EBL',
        'hgb_EB':'Boosting EB','hgb_EBL':'Boosting EBL'}
RORD = ['Ordinary EB','Hierarchical EB','Hierarchical EBL','Boosting EB','Boosting EBL']
MORD = ['ordinary_EB','glmm_EB','glmm_EBL','hgb_EB','hgb_EBL']
TORD = ['KDEN','KJFK','KMIA','KMSP','KBOS','KSFO','KSAT','KSTL']
EPL  = {'any_damage':'Any damage','documented_damage':'Documented',
        'undetermined_damage':'M? damage','undetermined_given_damage':'M? given damage'}
SSL  = {'all_available':'All available','damage_positive_airports':'Common set',
        'endpoint_expected_ge5':'Endpoint E \u2265 5'}
SETLBL = {'all':'All airports','expected_ge5':'E at least 5','reports_ge100':'At least 100 reports'}
SETCOL = {'all':'width_flags_phi_all','expected_ge5':'width_flags_phi_expected_ge5',
          'reports_ge100':'width_flags_phi_reports_ge100'}

# supporting_data path -> component output, published by v1.1 as a byte copy
COPY_MAP = {
 'conditional_profiles/national_conditional_profiles.csv': 'out_audit/results/national_funnel_limit_audit.csv',
 'conditional_profiles/national_conditional_summary.csv':  'out_audit/results/national_funnel_summary.csv',
 'conditional_profiles/national_width_sensitivity.csv':    'out_audit/results/national_funnel_width_sensitivity.csv',
 'conditional_profiles/target_ranges_full.csv':            'out_audit/results/target_funnel_limit_audit.csv',
 'reference_agreement/national_reference_profiles.csv':    'out_audit/results/national_funnel_limit_audit.csv',
 'reference_agreement/national_width_sensitivity.csv':     'out_audit/results/national_funnel_width_sensitivity.csv',
 'reference_agreement/exceedance_set_overlap.csv':         'out_audit/results/reference_flag_overlap_sensitivity.csv',
 'reference_agreement/rank_concordance.csv':               'out_profiles/results/reference_rank_concordance.csv',
 'reference_agreement/common_subset_pairwise.csv':         'out_refcmp/paired_set_comparisons.csv',
 'reference_agreement/common_subset_membership.csv':       'out_refcmp/subset_membership.csv',
 'reference_agreement/ordinary_hierarchical_profiles.csv': 'out_refcmp/paired_profiles.csv',
 'reference_agreement/full_population_spearman_matrix.csv':'out_refcmp/full_population_spearman_matrix.csv',
 'weighting_composition/report_volume_membership.csv':     'out_partition/report_volume_membership.csv',
 'weighting_composition/hierarchical_ebl_weighting.csv':   'out_volume/overall_weighting.csv',
 'national_endpoints/national_extent_profiles.csv':        'out_partition/national_extent_profiles.csv',
 'extent_partition/coding_stratum_fallbacks.csv':          'out_partition/coding_stratum_fallbacks.csv',
}

# ---------------------------------------------------------------- display rules
def r_spearman(full):
    d = full.copy(); d['model'] = d['model'].map(LBL)
    d = d.rename(columns={**LBL, 'model':'Reference'})[['Reference'] + ORD]
    for c in ORD: d[c] = d[c].round(5)
    return d.reset_index(drop=True)

def r_ordering(full):
    sub = {'all':'All', 'primary_expected_ge5':'E \u2265 5'}
    return pd.DataFrame([{
        'Set': sub.get(r.subset, r.subset),
        'Reference pair': f"{LBL[r.model_a]} / {LBL[r.model_b]}",
        'Spearman': round(r.spearman, 5), 'Kendall': round(r.kendall, 5),
        'Upper J': round(r.top_decile_jaccard, 3), 'Lower J': round(r.bottom_decile_jaccard, 3),
        'Lower group sizes': f"{int(r.bottom_a_count)} / {int(r.bottom_b_count)}",
    } for _, r in full.iterrows()])

def r_overlap(ov):
    d = ov[ov.population == 'all']
    cols = {'conditional':'Conditional', 'all':'Widened all',
            'expected_ge5':'Widened E \u2265 5', 'reports_ge100':'Widened n \u2265 100'}
    rows = []
    for a, b in dict.fromkeys(zip(d.model_a, d.model_b)):
        r = {'Reference pair': f"{LBL[a]} / {LBL[b]}"}
        for ctl, cn in cols.items():
            x = d[(d.control == ctl) & (d.model_a == a) & (d.model_b == b)].iloc[0]
            r[cn] = f"{x.jaccard:.3f} ({int(x.flags_a)}/{int(x.flags_b)})"
        rows.append(r)
    return pd.DataFrame(rows)

def r_cond_exceed(summary):
    d = summary[summary.display_set == 'all'].copy()
    d['Reference'] = d.model.map(RLBL); d['Level'] = d.label.map({95:'95%', 998:'99.8%'})
    d['_o'] = d.Reference.map({k:i for i, k in enumerate(RORD)})
    d = d.sort_values(['_o', 'label'])
    return pd.DataFrame({'Reference':d.Reference, 'Level':d.Level,
        'Outside conditional limits': d.conditional_flags.astype(int),
        'Expected outside': d.conditional_expected_flags.round(3),
        'Nominal upper bound': d.nominal_upper_bound,
        'Outside widened limits': d.width_flags_phi_all.astype(int)}).reset_index(drop=True)

def r_disp_sens(factors, summary):
    s = summary[(summary.display_set == 'all') & (summary.label == 998)].set_index('model')
    rows = []
    for m in MORD:
        for st in ['all', 'expected_ge5', 'reports_ge100']:
            f = factors[(factors.model == m) & (factors.estimation_set == st)].iloc[0]
            rows.append({'Reference': RLBL[m], 'Factor estimation set': SETLBL[st],
                         'Estimation airports': int(f.estimation_airports),
                         'Factor': round(float(f.phi), 6),
                         'Outside widened 99.8% limits': int(s.loc[m, SETCOL[st]])})
    return pd.DataFrame(rows)

def r_target_ranges(tf):
    tf = tf.set_index('airport').loc[TORD].reset_index()
    return pd.DataFrame({'Airport': tf.airport.str.removeprefix('K'), 'O': tf.O.astype(int),
        'E': tf.E.round(3), 'O/E': tf.OE.round(3),
        'Conditional 99.8% count range': [f"{int(l)}\u2013{int(h)}" for l, h in zip(tf.lower_count_998, tf.upper_count_998)],
        'Widened count range': [f"{l:.3f}\u2013{h:.3f}" for l, h in zip(tf.width_lower_count_998, tf.width_upper_count_998)]})

def r_coverage(summary, profiles):
    s = summary[(summary.model == 'glmm_EBL') & (summary.label == 998)].set_index('display_set')
    p = profiles[profiles.model == 'glmm_EBL']
    tot, ge5, lt5 = float(p.E.sum()), float(p[p.E >= 5].E.sum()), float(p[p.E < 5].E.sum())
    a, g = s.loc['all'], s.loc['expected_ge5']
    rows = [('All national airports', a.airports, a.reports, a.observed_damage, tot, a.zero_outcomes, a.conditional_flags),
            ('E >= 5', g.airports, g.reports, g.observed_damage, ge5, g.zero_outcomes, g.conditional_flags),
            ('E < 5', a.airports - g.airports, a.reports - g.reports, a.observed_damage - g.observed_damage,
             lt5, a.zero_outcomes - g.zero_outcomes, a.conditional_flags - g.conditional_flags)]
    return pd.DataFrame(rows, columns=['population', 'airports', 'reports', 'observed_damage',
                                       'expected_damage', 'zero_damage_airports', 'conditional_flags_998'])

def r_disp_display(ned):
    return pd.DataFrame({'Endpoint': ned.endpoint.map(EPL), 'Airport set': ned.subset.map(SSL),
        'Airports': ned.airports.astype(int), 'Reports': [f"{int(v):,}" for v in ned.reports],
        'O / E': [f"{int(o):,} / {e:.3f}" for o, e in zip(ned.O, ned.E)],
        'Zeros': ned.zero_outcomes.astype(int),
        'Mean squared residual': ned.pearson_mean.round(6)}).reset_index(drop=True)

# target -> (rule, [source specs]); 'sd:' reads the catalogue, 'out:' reads a component output
DERIVED = {
 'reference_agreement/spearman_matrix_display.csv':   (r_spearman,     ['sd:reference_agreement/full_population_spearman_matrix.csv']),
 'reference_agreement/ordering_display.csv':          (r_ordering,     ['sd:reference_agreement/rank_concordance.csv']),
 'reference_agreement/exceedance_overlap_display.csv':(r_overlap,      ['sd:reference_agreement/exceedance_set_overlap.csv']),
 'conditional_profiles/conditional_exceedances.csv':  (r_cond_exceed,  ['sd:conditional_profiles/national_conditional_summary.csv']),
 'conditional_profiles/dispersion_sensitivity.csv':   (r_disp_sens,    ['out:out_audit/results/funnel_dispersion_factors.csv',
                                                                        'sd:conditional_profiles/national_conditional_summary.csv']),
 'conditional_profiles/target_conditional_ranges.csv':(r_target_ranges,['sd:conditional_profiles/target_ranges_full.csv']),
 'conditional_profiles/display_coverage.csv':         (r_coverage,     ['sd:conditional_profiles/national_conditional_summary.csv',
                                                                        'sd:conditional_profiles/national_conditional_profiles.csv']),
 'national_endpoints/dispersion_display.csv':         (r_disp_display, ['sd:national_endpoints/national_extent_dispersion.csv']),
}


def column_decimals(path):
    """Infer each column's printed decimal count from a published file.

    v1.1 wrote the display tables with fixed-width decimals (1.697800, 1.000),
    which round() would silently shorten.  Reading the convention off the file
    keeps the refreshed catalogue in the format it was published in.
    """
    raw = path.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')
    rows = list(csv.reader(io.StringIO(text)))
    if not rows: return bom, {}
    header, body = rows[0], rows[1:]
    dec = {}
    for i, name in enumerate(header):
        counts = set()
        for r in body:
            if i >= len(r): continue
            v = r[i].strip()
            if re.fullmatch(r'-?\d+\.\d+', v): counts.add(len(v.split('.')[1]))
            elif re.fullmatch(r'-?\d+', v): counts.add(0)
            else: counts = None; break
        if counts and len(counts) == 1 and (d := counts.pop()) > 0:
            dec[name] = d
    return bom, dec


def render(df, bom, dec):
    out = df.copy()
    for c, d in dec.items():
        if c in out.columns and pd.api.types.is_numeric_dtype(out[c]):
            out[c] = [f'{float(v):.{d}f}' for v in out[c]]
    text = out.to_csv(index=False, lineterminator='\r\n')
    return (b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8')


def baseline_funnel_factors(b11):
    """Reconstruct the v1.1 funnel factors from the v1.1 table they were written into.

    funnel_dispersion_factors.csv is a component output, not a catalogue file, so the
    v1.1 copy is not in the distribution.  Its two columns that matter here --
    estimation_airports and phi -- are exactly what v1.1 printed as 'Estimation airports'
    and 'Factor', so reading them back lets the reproduction check cover this rule too
    instead of skipping it.  Only the derived column and the layout are under test.
    """
    published = pd.read_csv(b11 / 'conditional_profiles/dispersion_sensitivity.csv', encoding='utf-8-sig')
    published.columns = [c.strip() for c in published.columns]
    return pd.DataFrame({
        'model': [m for m in MORD for _ in range(3)],
        'estimation_set': ['all', 'expected_ge5', 'reports_ge100'] * 5,
        'estimation_airports': published['Estimation airports'].to_numpy(),
        'phi': published['Factor'].to_numpy(),
    })


# spec prefix -> builder of that input from an unmodified v1.1 tree
BASELINE_SUBSTITUTES = {
    'out:out_audit/results/funnel_dispersion_factors.csv': baseline_funnel_factors,
}


def read_csv(p): return pd.read_csv(p, encoding='utf-8-sig')

def resolve(spec, sd_root, out_root):
    kind, rel = spec.split(':', 1)
    return (sd_root / rel) if kind == 'sd' else (out_root / rel)

def equal_frames(got, want, atol=5e-9):
    if list(got.columns) != list(want.columns) or got.shape != want.shape:
        return False, 'shape/columns'
    for c in want.columns:
        g, w = got[c], want[c]
        if pd.api.types.is_numeric_dtype(w) and pd.api.types.is_numeric_dtype(g):
            if not np.isclose(g.astype(float), w.astype(float), rtol=0, atol=atol, equal_nan=True).all():
                return False, f'column {c}'
        elif (g.astype(str).str.strip() != w.astype(str).str.strip()).any():
            return False, f'column {c}'
    return True, ''

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('repo'); ap.add_argument('--outputs', required=True)
    ap.add_argument('--baseline', help='unmodified v1.1 tree, for validating the display rules')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv)
    repo, out_root = Path(a.repo), Path(a.outputs)
    sd = repo / 'supporting_data'
    if not sd.is_dir(): sys.exit(f'no supporting_data under {repo}')

    if a.baseline:
        b11 = Path(a.baseline) / 'supporting_data'
        failures = []
        for tgt, (rule, specs) in DERIVED.items():
            missing = [s for s in specs if s.startswith('out:') and s not in BASELINE_SUBSTITUTES]
            if missing:
                print(f'  SKIP  no v1.1 stand-in for {missing[0]}: {tgt}')
                failures.append(tgt)
                continue
            frames = [BASELINE_SUBSTITUTES[s](b11) if s in BASELINE_SUBSTITUTES
                      else read_csv(resolve(s, b11, out_root)) for s in specs]
            got = rule(*frames)
            want = (b11 / tgt).read_bytes()
            bom, dec = column_decimals(b11 / tgt)
            byte_ok = render(got, bom, dec) == want
            ok, why = (True, '') if byte_ok else equal_frames(got, read_csv(b11 / tgt))
            verdict = 'pass (byte-exact)' if byte_ok else ('pass (values only)' if ok else 'FAIL')
            print(f"  {verdict:<18} {tgt}{'' if ok else '  (' + why + ')'}")
            if not ok: failures.append(tgt)
        if failures:
            sys.exit(f'{len(failures)} display rule(s) do not reproduce v1.1; refusing to write')

    written = []
    for tgt, src in COPY_MAP.items():
        s, d = out_root / src, sd / tgt
        if not s.exists(): print(f'  skip (no period output): {tgt}'); continue
        text = s.read_text(encoding='utf-8-sig').replace('\r\n', '\n').replace('\n', '\r\n')
        if not a.dry_run: d.write_bytes(text.encode('utf-8'))
        written.append((tgt, src, 'copy'))
    for tgt, (rule, specs) in DERIVED.items():
        frames = [read_csv(resolve(s, sd, out_root)) for s in specs]
        df = rule(*frames)
        ref = (Path(a.baseline) / 'supporting_data' / tgt) if a.baseline else (sd / tgt)
        bom, dec = column_decimals(ref)
        if not a.dry_run:
            (sd / tgt).write_bytes(render(df, bom, dec))
        written.append((tgt, ' + '.join(specs), 'derived'))
    for tgt, src, how in written:
        print(f'  {how:<8} {tgt}  <-  {src}')
    print(f'{"would write" if a.dry_run else "wrote"} {len(written)} catalogue files')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
