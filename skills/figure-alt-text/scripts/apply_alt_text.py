#!/usr/bin/env python3
"""Write approved alt text into a NEW copy of a Word report. Python 3.8+ standard library.

    python -I apply_alt_text.py REPORT.docx proposals.csv --out REPORT_alttext.docx [--dry-run]

proposals.csv: one row per image with slot_id, docpr_id and approved_alt_text (the
proposals.csv skeleton from extract_figures.py has these). Only rows with a non-empty
approved_alt_text are written, into wp:docPr/@descr of the drawing with that docPr id.

Safety:
- refuses when --out is the input (case-insensitive, same file) or already exists;
- writes to a temporary file and renames it only after verification;
- stops on duplicate rows for one docPr id, on a docPr id missing or not unique in the
  document, and (when the CSV has current_alt_text) on a row whose current_alt_text no
  longer matches the document, which means the proposals are stale;
- after writing, re-reads the copy: document.xml must parse, every target must hold its
  approved text, and no other descr attribute may differ.
"""
import argparse
import csv
import html
import os
import re
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

DOCPR = re.compile(r'<wp:docPr\b[^>]*>')
ILLEGAL = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]')


def descr_map(xml):
    """docPr id -> list of unescaped descr values (None when absent)."""
    out = {}
    for m in DOCPR.finditer(xml):
        tag = m.group(0)
        i = re.search(r'\bid="([^"]*)"', tag)
        d = re.search(r'\bdescr="([^"]*)"', tag)
        if i:
            out.setdefault(i.group(1), []).append(html.unescape(d.group(1)) if d else None)
    return out


def norm(text):
    return ' '.join((text or '').split())


def same_path(a, b):
    if os.path.exists(a) and os.path.exists(b):
        return os.path.samefile(a, b)
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('docx')
    ap.add_argument('proposals')
    ap.add_argument('--out', required=True)
    ap.add_argument('--column', default='approved_alt_text')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--ignore-current', action='store_true',
                    help='skip the stale-proposal check against current_alt_text')
    a = ap.parse_args()

    if same_path(a.out, a.docx):
        sys.exit('refusing to overwrite the input document; write a dated copy')
    if os.path.exists(a.out):
        sys.exit('%s already exists; choose a new name' % a.out)
    folder, name = os.path.split(os.path.abspath(a.docx))
    for lock in ('~$' + name, '~$' + name[2:]):
        if os.path.exists(os.path.join(folder, lock)):
            sys.exit('Word lock file found (%s); close the document first' % lock)

    rows = [r for r in csv.DictReader(open(a.proposals, encoding='utf-8-sig')) if norm(r.get(a.column))]
    zin = zipfile.ZipFile(a.docx)
    xml = zin.read('word/document.xml').decode('utf-8')
    before = descr_map(xml)
    targets = {}
    for r in rows:
        pid = (r.get('docpr_id') or '').strip()
        sid = r.get('slot_id', '')
        if not pid or len(before.get(pid, [])) != 1:
            sys.exit('%s: docPr id %r missing or not unique in the document; re-run extract_figures.py on it' % (sid, pid))
        if pid in targets:
            sys.exit('%s: a second approved row for docPr id %s' % (sid, pid))
        if 'current_alt_text' in r and not a.ignore_current and norm(r['current_alt_text']) != norm(before[pid][0]):
            sys.exit('%s: current_alt_text no longer matches the document (stale proposals?); '
                     're-extract, or pass --ignore-current' % sid)
        targets[pid] = ILLEGAL.sub('', norm(r[a.column]))

    def repl(m):
        tag = m.group(0)
        i = re.search(r'\bid="([^"]*)"', tag)
        if not i or i.group(1) not in targets:
            return tag
        val = escape(targets[i.group(1)], {'"': '&quot;'})
        if re.search(r'\bdescr="', tag):
            return re.sub(r'\bdescr="[^"]*"', lambda _: 'descr="%s"' % val, tag, count=1)
        return re.sub(r'^<wp:docPr\s', lambda mm: mm.group(0) + 'descr="%s" ' % val, tag, count=1)

    new_xml = DOCPR.sub(repl, xml)
    changing = [p for p in targets if norm(before[p][0]) != targets[p]]
    print('%d approved rows; %d alt texts differ from the document' % (len(targets), len(changing)))
    if a.dry_run:
        return

    fd, tmp = tempfile.mkstemp(suffix='.docx', dir=os.path.dirname(os.path.abspath(a.out)) or '.')
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, 'w') as zout:
            for info in zin.infolist():
                data = new_xml.encode('utf-8') if info.filename == 'word/document.xml' else zin.read(info.filename)
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = info.compress_type
                zi.external_attr = info.external_attr
                zout.writestr(zi, data)
        out_xml = zipfile.ZipFile(tmp).read('word/document.xml')
        ET.fromstring(out_xml)  # must still parse
        after = descr_map(out_xml.decode('utf-8'))
        if set(after) != set(before):
            raise SystemExit('verification failed: docPr ids changed')
        missed = [p for p in targets if norm(after[p][0]) != targets[p]]
        if missed:
            raise SystemExit('verification failed: alt text not written for docPr ids %s' % missed)
        unexpected = [p for p in after if p not in targets and after[p] != before[p]]
        if unexpected:
            raise SystemExit('verification failed: unexpected changes to docPr ids %s' % unexpected)
        os.replace(tmp, a.out)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print('wrote %s; %d targets hold their approved text; no other alt text changed' % (a.out, len(targets)))


if __name__ == '__main__':
    main()
