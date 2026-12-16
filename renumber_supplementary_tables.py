"""Shift supplementary tables S22-S30 up by one and insert the new Table S22.

The new Table S22 ('Year specification sensitivity') takes the S22 slot, so
every table from the old S22 onwards moves up one place: S22->S23 ... S30->S31.

Substitutions run from the highest number down, so no table is ever renumbered
onto a slot that has not been vacated yet.

Only manuscript table references are touched:
  * the ``current_label`` field of components in record_index.json
  * prose references of the form ``Table S<n>`` / ``Tables S<n>``

SRC-S identifiers are source-record locators, not table numbers -- the
distribution says so in every reference_namespace.json -- and are left alone,
as are bare section labels such as ``S4`` and ``S10``.
"""
from pathlib import Path
import argparse
import json
import re

ROOT = Path(__file__).resolve().parent
FIRST, LAST = 22, 30          # old labels that move
SHIFT = 1

NEW_ENTRY = {
    'key': 'supp_results.year_specification',
    'source_label': 'new in v1.2',
    'current_label': 'S22',
    'title': 'Year specification sensitivity',
}

INDEX = 'supporting_data/table_reference_index/record_index.json'


def prose_targets():
    """Files carrying manuscript-numbered prose references in the shifted range."""
    found = []
    pattern = re.compile(rb'Tables?\s+S(\d{1,2})\b')
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or path.suffix.lower() not in {'.json', '.md', '.csv', '.txt'}:
            continue
        rel = str(path.relative_to(ROOT)).replace('\\', '/')
        if rel == INDEX or rel.startswith(('out/', 'figure_assets', 'supporting_tables_v1.2/')):
            continue
        blob = path.read_bytes()
        if any(FIRST <= int(m.group(1)) <= LAST for m in pattern.finditer(blob)):
            found.append(path)
    return found


def shift_prose(blob):
    """Rewrite Table S<n> references, highest number first."""
    changes = []
    for old in range(LAST, FIRST - 1, -1):
        pattern = re.compile((r'(Tables?\s+)S%d\b' % old).encode())
        blob, count = pattern.subn((r'\g<1>S%d' % (old + SHIFT)).encode(), blob)
        if count:
            changes.append('S%d->S%d x%d' % (old, old + SHIFT, count))
    return blob, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()

    index_path = ROOT / INDEX
    registry = json.loads(index_path.read_text(encoding='utf-8'))
    table_map = registry['current_table_map']

    moved = []
    for old in range(LAST, FIRST - 1, -1):
        label = 'S%d' % old
        for entry in table_map:
            if entry['current_label'] == label:
                entry['current_label'] = 'S%d' % (old + SHIFT)
                moved.append('%s: %s -> %s' % (entry['key'], label, entry['current_label']))

    if any(e['current_label'] == NEW_ENTRY['current_label'] for e in table_map):
        raise SystemExit('S22 is still occupied; the shift did not vacate the slot')
    insert_at = next(i for i, e in enumerate(table_map)
                     if int(e['current_label'][1:]) > FIRST)
    table_map.insert(insert_at, dict(NEW_ENTRY))

    labels = [int(e['current_label'][1:]) for e in table_map]
    if labels != list(range(1, len(labels) + 1)):
        raise SystemExit('renumbering left a gap or duplicate: %s' % labels)

    print('record_index.json: %d entries shifted, new S22 inserted at position %d'
          % (len(moved), insert_at + 1))
    for line in reversed(moved):
        print('   ' + line)

    edited = []
    for path in prose_targets():
        blob = path.read_bytes()
        new_blob, changes = shift_prose(blob)
        if new_blob != blob:
            edited.append((str(path.relative_to(ROOT)), changes))
            if not args.dry_run:
                path.write_bytes(new_blob)
    print('\nprose references rewritten in %d files:' % len(edited))
    for rel, changes in edited:
        print('   %-70s %s' % (rel, ', '.join(changes)))

    if not args.dry_run:
        index_path.write_text(json.dumps(registry, indent=2) + '\n', encoding='utf-8')
        print('\nwrote %s (%d tables, S1-S%d)' % (INDEX, len(table_map), len(table_map)))
    else:
        print('\n[dry run] nothing written')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
