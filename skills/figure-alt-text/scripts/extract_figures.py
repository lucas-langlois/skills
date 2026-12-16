#!/usr/bin/env python3
"""Collect what an agent needs to write alt text for every image in a Word report.

Read-only on the DOCX. Python 3.8+ standard library; Pillow (optional) crops each
image the way Word displays it.

    python -I extract_figures.py REPORT.docx --out-dir RUN/figures

Writes to --out-dir:
  figures.json   one record per image: slot id, docPr name/id, current alt text
                 (descr) and title, caption (full text and label, e.g. "Figure 12"),
                 whether the caption sits above or below the image, how many images
                 share that caption, the body sentences that cite the label, the
                 media file, Word's crop (srcRect) and the exported image path
  figures.csv    the same, one row per image, for review in a spreadsheet
  images/        IMGnnn_<media name>; cropped to Word's srcRect when Pillow can open
                 the format (EMF/WMF are copied uncropped and flagged)

Caption search: a paragraph with a caption style, or one starting "Figure|Table|
Plate|Map|Box N", within three paragraphs after the image, then three before it.
Treat a missing or odd caption as a finding to check by hand, not as an error.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'v': 'urn:schemas-microsoft-com:vml',
    'pr': 'http://schemas.openxmlformats.org/package/2006/relationships',
}
W = '{%s}' % NS['w']
R_EMBED = '{%s}embed' % NS['r']
R_ID = '{%s}id' % NS['r']
LABEL_RE = re.compile(r'^\s*(Figure|Fig\.|Table|Plate|Map|Box)\s+([A-Z]?\d+(?:[.\-]\d+)?)', re.I)
# an unstyled paragraph counts as a caption only if the number is followed by a separator,
# a capitalised word or the end: "Figure 3. Map", "Figure 48 Resilience", not "Figure 3 shows"
UNSTYLED_CAPTION_RE = re.compile(r'^\s*(?i:Figure|Fig\.|Table|Plate|Map|Box)\s+[A-Z]?\d+(?:[.\-]\d+)?'
                                 r'(?:\s*[.:\u2013\u2014|-]|\s+[A-Z(]|\s*$)')


def para_text(p):
    out = []
    for el in p.iter():
        if el.tag == W + 't':
            out.append(el.text or '')
        elif el.tag == W + 'tab':
            out.append(' ')
        elif el.tag in (W + 'br', W + 'cr'):
            out.append(' ')
    return re.sub(r'\s+', ' ', ''.join(out)).strip()


def para_style(p):
    ps = p.find('w:pPr/w:pStyle', NS)
    return ps.get(W + 'val') if ps is not None else ''


def caption_style_ids(z):
    """Style ids whose name is Caption (or a style based on it); ids are localised."""
    ids = {'Caption'}
    try:
        st = ET.fromstring(z.read('word/styles.xml'))
    except KeyError:
        return ids
    based = {}
    for s in st.findall('w:style', NS):
        sid = s.get(W + 'styleId')
        name = s.find('w:name', NS)
        if name is not None and name.get(W + 'val', '').lower() == 'caption':
            ids.add(sid)
        b = s.find('w:basedOn', NS)
        if b is not None:
            based[sid] = b.get(W + 'val')
    changed = True
    while changed:
        changed = False
        for sid, parent in based.items():
            if parent in ids and sid not in ids:
                ids.add(sid)
                changed = True
    return ids


def top_level_paragraphs(body):
    """Body paragraphs in reading order, including those in table cells, but not
    paragraphs nested inside text boxes (those belong to their host paragraph)."""
    out = []

    def walk(el, in_para):
        for ch in el:
            if ch.tag == W + 'p':
                if not in_para:
                    out.append(ch)
                walk(ch, True)
            else:
                walk(ch, in_para)
    walk(body, False)
    return out


def is_caption(p, cap_ids):
    t = para_text(p)
    if not t:
        return False
    return para_style(p) in cap_ids or bool(UNSTYLED_CAPTION_RE.match(t))


def cited_numbers(sentence, kind):
    """Numbers a sentence cites for one label kind, expanding 'Figures 98-104',
    'Figures 4 and 5' and 'Figures 4, 5 and 7'."""
    out = set()
    pat = re.compile(r'\b%s\w*\.?\s+(\d+)(?:\s*[a-z]\b)?((?:\s*(?:[\u2013\u2014-]|to|,|and|&)\s*\d+(?:\s*[a-z]\b)?)*)' % re.escape(kind[:3]), re.I)
    for m in pat.finditer(sentence):
        nums = [int(m.group(1))]
        rest = m.group(2) or ''
        prev = nums[0]
        for sep, n in re.findall(r'\s*([\u2013\u2014-]|to|,|and|&)\s*(\d+)', rest):
            n = int(n)
            if sep in ('\u2013', '\u2014', '-', 'to') and n > prev and n - prev < 60:
                nums.extend(range(prev + 1, n + 1))
            else:
                nums.append(n)
            prev = n
        out.update(nums)
    return out


def crop_image(data, src):
    """Apply Word's srcRect (per-mille thousandths: 100000 = 100 %)."""
    try:
        from PIL import Image
    except ImportError:
        return None, 'pillow-missing'
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None, 'format-not-croppable'
    if not src:
        return im, ''
    w, h = im.size
    def frac(key):
        v = str(src.get(key, '0'))
        return float(v[:-1]) / 100.0 if v.endswith('%') else int(v) / 100000.0
    try:
        l, t, r, b = frac('l'), frac('t'), frac('r'), frac('b')
    except ValueError:
        return im, 'crop-ignored-unreadable'
    box = (max(0, round(w * l)), max(0, round(h * t)), min(w, round(w * (1 - r))), min(h, round(h * (1 - b))))
    if box[2] <= box[0] or box[3] <= box[1]:
        return im, 'crop-ignored-invalid'
    return im.crop(box), 'cropped'


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('docx')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--no-images', action='store_true', help='skip exporting images')
    a = ap.parse_args()

    z = zipfile.ZipFile(a.docx)
    rels = {}
    for rel in ET.fromstring(z.read('word/_rels/document.xml.rels')).findall('pr:Relationship', NS):
        rels[rel.get('Id')] = rel.get('Target')
    cap_ids = caption_style_ids(z)
    body = ET.fromstring(z.read('word/document.xml')).find('w:body', NS)
    paras = top_level_paragraphs(body)
    texts = [para_text(p) for p in paras]
    caps = [is_caption(p, cap_ids) for p in paras]

    os.makedirs(a.out_dir, exist_ok=True)
    img_dir = os.path.join(a.out_dir, 'images')
    if not a.no_images:
        os.makedirs(img_dir, exist_ok=True)

    records = []
    for i, p in enumerate(paras):
        for drawing in p.iter('{%s}inline' % NS['wp']), p.iter('{%s}anchor' % NS['wp']):
            for d in drawing:
                doc_pr = d.find('wp:docPr', NS)
                blip = d.find('.//a:blip', NS)
                if doc_pr is None or blip is None:
                    continue
                src_el = d.find('.//a:srcRect', NS)
                src = {k: v for k, v in (src_el.attrib.items() if src_el is not None else []) if v not in ('0', '')}
                ext = d.find('wp:extent', NS)
                target = rels.get(blip.get(R_EMBED), '')
                cap_idx, cap_pos = None, ''
                for j in range(i + 1, min(i + 4, len(paras))):
                    if caps[j]:
                        cap_idx, cap_pos = j, 'below'
                        break
                    if texts[j] and not caps[j]:
                        break
                if cap_idx is None:
                    skipped = 0
                    for j in range(i - 1, max(i - 5, -1), -1):
                        if caps[j]:
                            cap_idx = j
                            cap_pos = 'above' if not skipped else 'above, past %d text paragraph(s): check' % skipped
                            break
                        if texts[j]:
                            skipped += 1
                caption = texts[cap_idx] if cap_idx is not None else ''
                # a caption broken over two paragraphs (stray paragraph mark mid-sentence)
                if caption and not caption.rstrip().endswith(('.', ':')) and cap_idx + 1 < len(paras) \
                        and cap_idx + 1 != i and texts[cap_idx + 1] and not caps[cap_idx + 1] \
                        and texts[cap_idx + 1][:1].islower():
                    caption = caption + ' ' + texts[cap_idx + 1]
                m = LABEL_RE.match(caption)
                label = ('%s %s' % (m.group(1).capitalize(), m.group(2))) if m else ''
                if label.startswith('Table') and cap_pos == 'below':
                    cap_pos = 'below, but a Table caption usually sits above its table: check'
                records.append({
                    'slot_id': 'IMG%03d' % (len(records) + 1),
                    'paragraph_index': i,
                    'docpr_id': doc_pr.get('id', ''),
                    'docpr_name': doc_pr.get('name', ''),
                    'current_alt_text': doc_pr.get('descr', ''),
                    'current_title': doc_pr.get('title', ''),
                    'decorative_flag': bool(d.find('.//{http://schemas.microsoft.com/office/drawing/2017/decorative}decorative', NS) is not None),
                    'caption_label': label,
                    'caption': caption,
                    'caption_position': cap_pos,
                    'caption_paragraph_index': cap_idx,
                    'media': target,
                    'srcRect': src,
                    'extent_cm': [round(int(ext.get('cx')) / 360000, 2), round(int(ext.get('cy')) / 360000, 2)] if ext is not None else None,
                    'image_file': '',
                    'image_note': '',
                    'images_sharing_caption': 0,
                    'callouts': [],
                })

    # images sharing one caption, and body sentences citing each label
    by_cap = {}
    for r in records:
        if r['caption_paragraph_index'] is not None:
            by_cap.setdefault(r['caption_paragraph_index'], []).append(r)
    for group in by_cap.values():
        if len(group) > 1 and any(g['caption_position'] != group[0]['caption_position'] for g in group):
            for g in group:
                g['caption_position'] += '; caption also claimed by another image: check'
        for k, r in enumerate(group, 1):
            r['images_sharing_caption'] = len(group)
            r['position_in_caption_group'] = k
    cap_set = {i for i, c in enumerate(caps) if c}
    for r in records:
        if not r['caption_label']:
            continue
        kind, num = r['caption_label'].split(' ', 1)
        hits = []
        if num.isdigit():
            for j, t in enumerate(texts):
                if j in cap_set or not t:
                    continue
                for s in re.split(r'(?<=[.!?])\s+(?=[A-Z(])', t):
                    if int(num) in cited_numbers(s, kind):
                        hits.append(s.strip())
        r['callouts'] = hits[:8]

    if not a.no_images:
        for r in records:
            name = 'word/' + r['media'] if not r['media'].startswith('/') else r['media'][1:]
            try:
                data = z.read(name)
            except KeyError:
                r['image_note'] = 'media-missing (linked or external image)'
                continue
            base = '%s_%s' % (r['slot_id'], os.path.basename(name))
            im, note = crop_image(data, r['srcRect'])
            if im is not None and note in ('cropped', ''):
                if note == 'cropped':
                    base = os.path.splitext(base)[0] + '_cropped.png'
                    if im.mode not in ('RGB', 'RGBA', 'L', 'LA', 'P'):
                        im = im.convert('RGB')
                    im.save(os.path.join(img_dir, base))
                else:
                    open(os.path.join(img_dir, base), 'wb').write(data)
            else:
                open(os.path.join(img_dir, base), 'wb').write(data)
                if r['srcRect']:
                    note = (note or 'uncropped') + '; Word crops this image: srcRect=%s' % r['srcRect']
            r['image_file'] = os.path.join('images', base)
            r['image_note'] = note

    with open(os.path.join(a.out_dir, 'figures.json'), 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=1, ensure_ascii=False)
    cols = ['slot_id', 'docpr_id', 'caption_label', 'caption_position', 'images_sharing_caption', 'docpr_name',
            'current_alt_text', 'caption', 'callouts', 'image_file', 'image_note', 'srcRect', 'decorative_flag']
    with open(os.path.join(a.out_dir, 'figures.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in records:
            row = dict(r)
            row['callouts'] = ' || '.join(r['callouts'])
            row['srcRect'] = json.dumps(r['srcRect']) if r['srcRect'] else ''
            w.writerow(row)
    # hand-over skeleton for the agent to fill (proposed, basis, conflicts) and the author to approve
    pcols = ['slot_id', 'docpr_id', 'caption_label', 'caption', 'current_alt_text', 'proposed_alt_text',
             'approved_alt_text', 'basis', 'image_caption_conflict', 'text_conflict']
    with open(os.path.join(a.out_dir, 'proposals.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=pcols, extrasaction='ignore')
        w.writeheader()
        for r in records:
            w.writerow(r)
    n_cap = sum(1 for r in records if r['caption'])
    print('%d images; %d with a caption; %d with alt text; %d cropped by Word' % (
        len(records), n_cap, sum(1 for r in records if r['current_alt_text']),
        sum(1 for r in records if r['srcRect'])))


if __name__ == '__main__':
    sys.exit(main())
