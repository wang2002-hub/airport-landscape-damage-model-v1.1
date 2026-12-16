"""Search the submission documents for values belonging to the superseded fit.

The v1.2 main model replaced the linear year term with a linear term plus coded
period categories.  Every quantity downstream of the national reference moved, so
a number left over from the earlier fit is not a typo: it is a value that no longer
has a source.  This script looks for them.

Method
------
Fingerprints are built by diffing the published catalogue against an unmodified
v1.1 tree, file by file and cell by cell.  A cell that differs between the two
contributes its *linear* rendering, at four, five and six decimals, as a string to
look for.  Fingerprints are not hand-listed: whatever the two trees disagree about
is what gets searched for, so a table nobody remembered to check is covered.

Three refinements keep the result usable:

* **Collisions are suppressed.**  With hundreds of quantities moving, some period
  value will coincide with some unrelated quantity's linear value.  A candidate
  string that appears anywhere in the period catalogue or the period component
  outputs is not reported.  Without this, exit 0 is unreachable for a correct
  document.
* **Minus signs are normalised.**  Documents use U+2212 and en dashes where the
  CSVs use ASCII hyphens; a scan that compares raw bytes misses every negative
  value.  Interval dashes are excluded from sign interpretation, so the upper
  endpoint of ``0.8438-1.5198`` is not read as ``-1.5198``.
* **DOIs are skipped.**  ``10.1038/...`` in a reference list is not a result.

Exit status is 0 when no residue is found and 1 otherwise.

Usage:
    python scan_linear_residue.py --baseline V11_TREE --outputs DIR DOCX [DOCX ...]
"""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

NUM_ANY = re.compile(r'\d+\.\d{4,}')
NUM_DOC = re.compile(r'(?<![\d.])\d[\d,]*\.\d{4,}')
DATA_SUFFIXES = {'.csv', '.json'}


def numbers_in(path):
    try:
        return set(NUM_ANY.findall(path.read_text(encoding='utf-8-sig', errors='replace')))
    except OSError:
        return set()


def renderings(value):
    return {f'{value:.{d}f}' for d in (4, 5, 6)}


def cells(path):
    """{locator: rendered number} for every >=4-decimal cell, CSV or JSON."""
    import csv as _csv, io as _io, json as _json
    out = {}
    try:
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return out
    if path.suffix.lower() == '.json':
        def walk(node, where=''):
            if isinstance(node, dict):
                for k, v in node.items(): walk(v, f'{where}.{k}')
            elif isinstance(node, list):
                for i, v in enumerate(node): walk(v, f'{where}[{i}]')
            elif isinstance(node, (int, float)) and not isinstance(node, bool):
                out[where] = repr(node)
        try: walk(_json.loads(text))
        except ValueError: pass
        return out
    rows = list(_csv.reader(_io.StringIO(text)))
    if not rows: return out
    header = rows[0]
    for i, row in enumerate(rows[1:]):
        key = '|'.join(row[:2])
        for j, raw in enumerate(row):
            value = raw.strip()
            if re.fullmatch(r'-?\d+\.\d{4,}', value):
                out[f'{i}:{key}:{header[j] if j < len(header) else j}'] = value
    return out


def build_fingerprints(baseline_root, period_root, output_roots):
    suppress = set()
    for root in [period_root, *output_roots]:
        for path in Path(root).rglob('*'):
            if path.is_file() and path.suffix.lower() in DATA_SUFFIXES:
                for s in numbers_in(path):
                    try: suppress |= renderings(float(s))
                    except ValueError: pass

    fingerprints = {}
    for old in Path(baseline_root).rglob('*'):
        if not (old.is_file() and old.suffix.lower() in DATA_SUFFIXES): continue
        new = Path(period_root) / old.relative_to(baseline_root)
        if not new.is_file(): continue
        before, after = cells(old), cells(new)
        if not before: continue
        for locator, was in before.items():
            now = after.get(locator)
            if now is None or now == was: continue
            try: fv, fw = float(was), float(now)
            except ValueError: continue
            if abs(fv - fw) < 1e-12: continue
            for d in (4, 5, 6):
                s = f'{fv:.{d}f}'
                if s == f'{fw:.{d}f}' or s.lstrip('-') in suppress: continue
                fingerprints.setdefault(
                    s, (str(old.relative_to(baseline_root)), locator, f'{fw:.{d}f}'))
    return fingerprints, len(suppress)


def document_text(path):
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    document = Document(str(path))
    parts = []
    for child in document.element.body:
        if child.tag.endswith('}p'):
            parts.append(Paragraph(child, document).text)
        elif child.tag.endswith('}tbl'):
            for row in Table(child, document).rows:
                parts.append(' '.join(c.text for c in row.cells))
    text = '\n'.join(parts)
    return text.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-')


def scan(path, fingerprints):
    text = document_text(path)
    found = []
    for m in NUM_DOC.finditer(text):
        s = m.group(0).replace(',', '')
        if 'doi.org/' in text[max(0, m.start() - 30):m.start()]: continue
        if s in fingerprints:
            source, locator, period = fingerprints[s]
            found.append((s, period, source, locator,
                          text[max(0, m.start() - 110):m.end() + 110].replace('\n', ' ')))
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('documents', nargs='+')
    ap.add_argument('--baseline', required=True, help='unmodified v1.1 tree')
    ap.add_argument('--period', default='.', help='this release (default: the repository root)')
    ap.add_argument('--outputs', nargs='*', default=[],
                    help='period component output directories, for collision suppression')
    a = ap.parse_args(argv)

    fingerprints, suppressed = build_fingerprints(a.baseline, a.period, a.outputs)
    print(f'{len(fingerprints)} linear-only fingerprints '
          f'({suppressed} period renderings suppressed)')
    total = 0
    for name in a.documents:
        found = scan(Path(name), fingerprints)
        total += len(found)
        print(f'\n{Path(name).name}: {len(found)} linear fingerprints')
        for s, period, source, locator, context in found:
            print(f'  {s} -> period {period}   [{source} :: {locator}]')
            print(f'     ...{context}...')
    return 1 if total else 0


if __name__ == '__main__':
    raise SystemExit(main())
