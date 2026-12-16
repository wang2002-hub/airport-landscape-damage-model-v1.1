"""Renumber figure output stems and cross-references to the R8 main-text order.

Moving the coding-breakdown section to 4.1 reordered first mention of the main
figures, so the R8 numbering is:

    1  study design              (unchanged)
    2  reporting signals         (unchanged)
    3  damage extent             was 5
    4  national profiles         was 2
    5  airport comparisons       was 3
    6  paired profiles & overlap was 4
    7  review protocol           was 6

Supplementary figures keep S1-S11, but the scripts still emitted the v1.0 stems
(figS04 for S3, figS05 for S4, and so on), which is why the v1.1 assets had to
be renamed by hand after every run. Those stems are corrected here too, so a
run now writes the shipped filename directly.

The main-figure map is a permutation with cycles (3->5 and 5->3 live in the same
file), so a sequential pass in any order would overwrite a stem before it had
been read. Every file is therefore rewritten in ONE simultaneous pass: a single
alternation matches all old stems at once and each match is mapped
independently, so no intermediate state exists in which two figures share a
name. The old->new pairs are printed highest-source-number first.

Two stems that are no longer figures are retired rather than renumbered: the
v1.0 report-volume calibration panel (its number is now S3) and the v1.0 coding
diagnostics panel (its number is now S9).
"""
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parent

STEMS = {
    # main text
    'fig05_damage_extent': 'fig03_damage_extent',
    'fig02_national_profiles': 'fig04_national_profiles',
    'fig03_airport_comparisons': 'fig05_airport_comparisons',
    'fig04_paired_profiles_and_overlap': 'fig06_paired_profiles_and_overlap',
    'fig06_review_protocol': 'fig07_review_protocol',
    # supplement
    'figS04_complete_national_profiles': 'figS03_complete_national_profiles',
    'figS05_conditional_airport_ranks': 'figS04_conditional_airport_ranks',
    'figS06_local_uncertainty_sources': 'figS05_local_uncertainty_sources',
    'figS07_annual_deletion_influence': 'figS06_annual_deletion_influence',
    'figS08_reference_limit_overlap': 'figS07_reference_limit_overlap',
    'figS10_annual_reporting': 'figS09_annual_reporting',
    'figS11_national_landscape': 'figS10_national_landscape',
    'figS12_additional_landscape': 'figS11_additional_landscape',
    # retired panels whose v1.0 numbers now belong to other figures
    'figS03_report_volume_calibration': 'retired_v1_0_report_volume_calibration',
    'figS09_coding_diagnostics': 'retired_v1_0_coding_diagnostics',
}

# Prose inside the scripts that names a figure by number.
PROSE = {
    'components/national_profile_figures/plot_national_profiles.py': [
        ("print('Exported Figure 2 and Figure S4 without modifying inferential inputs.')",
         "print('Exported Figure 4 and Figure S3 without modifying inferential inputs.')"),
    ],
    'components/reference_comparison/plot_reference_comparison.py': [
        ("print('Figure 4 exported with all 144 paired profiles and ten reference pairs.')",
         "print('Figure 6 exported with all 144 paired profiles and ten reference pairs.')"),
    ],
    'components/supplement_figures/draw_profile_diagnostics.py': [
        ("'figure_numbers':[2,3,4]", "'figure_numbers':['S2','S4']"),
    ],
    'components/supplement_figures/draw_local_uncertainty.py': [
        ("'figure_numbers':[5,6]", "'figure_numbers':['S5','S6']"),
    ],
}

TARGET_SUFFIXES = {'.py', '.json', '.csv', '.md'}
SKIP_PREFIXES = ('out/', 'regress/', 'figure_assets/', 'figure_assets_v1.2/', 'newinputs/',
                 'verification/')
# Retained v1.1 records: they pair a v1.0/v1.1 stem with the SHA-256 of the file
# that was actually produced then. Renaming inside them would make
# verify_manifest.py fail and would falsify the record. The authoritative map for
# the current release is the root figure_correspondence.csv.
SKIP_NAMES = {'manifest_sha256.csv', 'figure_mapping.json', Path(__file__).name}


def targets():
    pattern = re.compile('|'.join(re.escape(k) for k in STEMS).encode())
    found = []
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or path.suffix.lower() not in TARGET_SUFFIXES:
            continue
        rel = str(path.relative_to(ROOT)).replace('\\', '/')
        if rel.startswith(SKIP_PREFIXES) or path.name in SKIP_NAMES:
            continue
        if pattern.search(path.read_bytes()):
            found.append(path)
    return found


def rewrite(blob):
    """One simultaneous pass: every old stem is mapped from the original text."""
    pattern = re.compile('|'.join(re.escape(k) for k in sorted(STEMS, key=len, reverse=True)).encode())
    seen = {}

    def repl(match):
        old = match.group(0).decode()
        seen[old] = seen.get(old, 0) + 1
        return STEMS[old].encode()

    return pattern.sub(repl, blob), seen


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()

    def sort_key(item):
        digits = re.search(r'\d+', item[0].replace('figS', 'S'))
        return (item[0].startswith('figS'), -int(digits.group()) if digits else 0)

    print('stem map (highest source number first):')
    for old, new in sorted(STEMS.items(), key=sort_key):
        print('   %-38s -> %s' % (old, new))

    edited = []
    for path in targets():
        blob = path.read_bytes()
        new_blob, seen = rewrite(blob)
        if new_blob != blob:
            edited.append((str(path.relative_to(ROOT)), seen))
            if not args.dry_run:
                path.write_bytes(new_blob)

    prose_edited = []
    for rel, pairs in PROSE.items():
        path = ROOT / rel
        blob = path.read_bytes()
        changed = []
        for old, new in pairs:
            ob, nb = old.encode(), new.encode()
            count = blob.count(ob)
            if count == 1:
                blob = blob.replace(ob, nb, 1)
                changed.append(old.split("'")[1] if "'" in old else old)
            elif count == 0 and blob.count(nb):
                changed.append('(already applied)')
            else:
                raise SystemExit('prose anchor matched %d times in %s: %r' % (count, rel, old[:60]))
        if changed:
            prose_edited.append((rel, changed))
            if not args.dry_run:
                path.write_bytes(blob)

    print('\nstems rewritten in %d files:' % len(edited))
    for rel, seen in edited:
        print('   %-62s %s' % (rel, ', '.join('%s x%d' % (k, v) for k, v in sorted(seen.items()))))
    print('\nprose renumbered in %d files:' % len(prose_edited))
    for rel, changed in prose_edited:
        print('   %-62s %s' % (rel, '; '.join(c[:58] for c in changed)))
    if args.dry_run:
        print('\n[dry run] nothing written')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
