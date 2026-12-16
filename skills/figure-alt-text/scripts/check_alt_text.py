#!/usr/bin/env python3
"""Lint proposed alt text against its caption. Read-only; Python 3.8+ standard library.

    python -I check_alt_text.py proposals.csv [--terms house_terms.json] [--out findings.csv]

proposals.csv needs slot_id and proposed_alt_text, plus a caption column or
--figures RUN/figures/figures.csv to supply captions by slot_id.

Each finding is a prompt to look again at the image and caption, not a verdict.
'warn' findings usually need an edit; 'info' findings need a look (house style may
legitimately add axis years or leave the period out). Citation years such as
"Smith et al. 2027" are ignored when comparing years.
  EMPTY            captioned image with no proposal
  STARTS-WITH      begins with "Figure N", "Image of", "Picture of" or "Graph of a"
  HAS-LABEL        repeats the figure/table number (screen readers already announce it)
  YEAR-NOT-IN-CAP  a year or period in the alt text that the caption does not contain
  CAP-YEAR-MISSING the caption's last year or period is absent from the alt text
  MONTHS           month names, when the caption has none (house style may use years)
  INTERPRETIVE     trend or ranking words: alt text describes the figure, the text interprets it
  HYPHEN-RANGE     a year range written with a hyphen instead of an en dash
  LENGTH           under 40 or over 800 characters
  DUPLICATE        identical to another slot whose caption differs
  TERM             a term the house list says to replace (--terms)
  CAPTION-NOT-COVERED  the caption defines an element (± SE, a dashed/solid line, each colour
                   or symbol word, long-term reference, pooling, panel letters) the alt text
                   doesn't mention
  INTERPRETIVE-IN-CAPTION  (info) a trend word the caption itself uses, e.g. a term name
  Years: any 19xx/20xx number counts, and a caption range covers only its end years.
"""
import argparse
import csv
import json
import re
import sys

YEAR = re.compile(r'\b(19|20)\d{2}(?:\s*[–\-]\s*\d{2,4})?\b')
MONTH = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b')
INTERP = re.compile(r'\b(increas\w*|decreas\w*|declin\w*|improv\w*|deteriorat\w*|recover(?:ed|ing|y)|highest|lowest|peak(?:ed|s)?|remained|worse|better|significant\w*)\b', re.I)
LABEL = re.compile(r'\b(Figure|Fig\.|Table|Plate|Map)\s+\d+', re.I)
STARTS = re.compile(r'^\s*(Figure\s+\d+|Image of|Picture of|Photo of|Graph of a)\b', re.I)
HYPHEN = re.compile(r'\b(19|20)\d{2}-(\d{2}|(19|20)\d{2})\b')
# author-year citations only: "Smith et al. 2027", "Smith and Jones, 2019", "Lee et al. (2026)", "Smith (2019)"
CITATION = re.compile(r"\b[A-Z][A-Za-z'\-]+(?: et al\.?,?| and [A-Z][A-Za-z'\-]+,?) \(?(19|20)\d{2}[a-z]?\)?|\b[A-Z][A-Za-z'\-]+(?: et al\.?)? \((19|20)\d{2}[a-z]?\)")
INFO = {'YEAR-NOT-IN-CAP', 'CAP-YEAR-MISSING', 'MONTHS', 'INTERPRETIVE-IN-CAPTION'}
# caption elements that should normally reach the alt text: (name, caption pattern, alt-text pattern)
CAPTION_CUES = [
    ('uncertainty (± SE)', r'\u00b1\s*SE|standard error', r'\u00b1\s*SE|standard error|error bar'),
    ('confidence interval', r'confidence interval', r'confidence'),
    ('dashed line', r'dashed', r'dashed'),
    ('solid line', r'\bsolid\b', r'\bsolid\b'),
    ('dotted line', r'dotted', r'dotted'),
    ('long-term average/median', r'long-term (average|mean|median)|long-term', r'long-term'),
    ('pooling', r'pooled', r'pooled'),
]
PANEL_CAP = re.compile(r'(?:^|[\s(;:,])[a-f][.)]\s')          # case-sensitive: not "C. serrulata"
PANEL_ALT = re.compile(r'\([a-f]\)|\b[Pp]anels? [a-f]\b|(?:^|[\s(;:,])[a-f][.)]\s')
COLOUR_WORDS = r'red|blue|green|orange|yellow|purple|black|grey|gray|white|pink|brown|circles?|triangles?|squares?|dots|crosses|bars|shad(?:ed|ing)'


def years(text):
    """Set of individual years named in text; '2025-26' and '2025–26' give 2025 and 2026."""
    out = set()
    for m in YEAR.finditer(text):
        tok = m.group(0)
        parts = re.split(r'\s*[–\-]\s*', tok)
        y0 = int(parts[0])
        out.add(y0)
        if len(parts) > 1:
            p = parts[1]
            y1 = int(p) if len(p) == 4 else (y0 // 100) * 100 + int(p)
            if y1 < y0:
                y1 += 100
            out.add(y1)
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('proposals')
    ap.add_argument('--terms', help='JSON {"replace this": "with this", ...}; keys are case-insensitive regexes')
    ap.add_argument('--alt-column', default='proposed_alt_text')
    ap.add_argument('--figures', help='figures.csv or figures.json from extract_figures.py, to supply captions by slot_id')
    ap.add_argument('--out')
    a = ap.parse_args()

    terms = json.load(open(a.terms, encoding='utf-8')) if a.terms else {}
    rows = list(csv.DictReader(open(a.proposals, encoding='utf-8-sig')))
    if a.figures:
        if a.figures.endswith('.json'):
            figs = json.load(open(a.figures, encoding='utf-8'))
        else:
            figs = list(csv.DictReader(open(a.figures, encoding='utf-8-sig')))
        caps = {f['slot_id']: f for f in figs}
        for r in rows:
            f = caps.get(r.get('slot_id'), {})
            if not (r.get('caption') or '').strip():
                r['caption'] = f.get('caption', '')
            if not (r.get('caption_label') or '').strip():
                r['caption_label'] = f.get('caption_label', '')
    if rows and not any((r.get('caption') or '').strip() for r in rows):
        sys.exit('no captions found: add a caption column or pass --figures figures.csv')
    findings = []

    def add(r, code, detail):
        findings.append({'slot_id': r.get('slot_id', ''), 'caption_label': r.get('caption_label', ''),
                         'severity': 'info' if code in INFO else 'warn', 'code': code, 'detail': detail})

    seen = {}
    for r in rows:
        alt = (r.get(a.alt_column) or '').strip()
        cap = (r.get('caption') or '').strip()
        if not alt:
            if cap:
                add(r, 'EMPTY', 'captioned image has no proposal')
            continue
        if STARTS.search(alt):
            add(r, 'STARTS-WITH', alt[:40])
        if LABEL.search(alt):
            add(r, 'HAS-LABEL', LABEL.search(alt).group(0))
        ya, yc = years(CITATION.sub(' ', alt)), years(CITATION.sub(' ', cap))
        extra = sorted(ya - yc)
        if cap and extra:
            add(r, 'YEAR-NOT-IN-CAP', ', '.join(map(str, extra)))
        if yc and max(yc) not in ya:
            add(r, 'CAP-YEAR-MISSING', 'caption runs to %d' % max(yc))
        if MONTH.search(alt) and not MONTH.search(cap):
            add(r, 'MONTHS', MONTH.search(alt).group(0))
        for m in INTERP.finditer(alt):
            if re.search(r'\b%s\b' % re.escape(m.group(0)), cap, re.I):
                add(r, 'INTERPRETIVE-IN-CAPTION', m.group(0))
            else:
                add(r, 'INTERPRETIVE', m.group(0))
        if HYPHEN.search(alt):
            add(r, 'HYPHEN-RANGE', HYPHEN.search(alt).group(0))
        if len(alt) < 40 or len(alt) > 800:
            add(r, 'LENGTH', '%d characters' % len(alt))
        for name, cpat, apat in CAPTION_CUES:
            if re.search(cpat, cap, re.I) and not re.search(apat, alt, re.I):
                add(r, 'CAPTION-NOT-COVERED', name)
        if PANEL_CAP.search(cap) and not PANEL_ALT.search(alt):
            add(r, 'CAPTION-NOT-COVERED', 'panel letters')
        missing = sorted({w.lower() for w in re.findall(r'\b(%s)\b' % COLOUR_WORDS, cap, re.I)}
                         - {w.lower() for w in re.findall(r'\b(%s)\b' % COLOUR_WORDS, alt, re.I)})
        if missing:
            add(r, 'CAPTION-NOT-COVERED', 'colour/symbol words: ' + ', '.join(missing))
        for pat, repl in terms.items():
            m = re.search(pat, alt, re.I)
            if m:
                add(r, 'TERM', '"%s" -> "%s"' % (m.group(0), repl))
        key = alt.lower()
        if key in seen:
            add(r, 'DUPLICATE', 'same text as %s%s' % (seen[key][0], ' (shared caption: describe each image)' if seen[key][1] == cap else ''))
        seen.setdefault(key, (r.get('slot_id', ''), cap))

    out = open(a.out, 'w', encoding='utf-8-sig', newline='') if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=['slot_id', 'caption_label', 'severity', 'code', 'detail'])
    w.writeheader()
    w.writerows(findings)
    if a.out:
        out.close()
    print('%d rows checked; %d findings' % (len(rows), len(findings)), file=sys.stderr)


if __name__ == '__main__':
    main()
