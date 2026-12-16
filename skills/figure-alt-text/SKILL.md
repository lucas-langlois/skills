---
name: figure-alt-text
description: Write or check alt text for the figures in a report or manuscript (Word DOCX) by looking at each image and carrying over everything its caption defines, in the house style of the document's own approved alt text. Use when adding missing alt text, refreshing alt text after figures or captions change (for example in an annual report), auditing alt text against the images, or matching an existing alt-text style. Writes proposals for author approval; applies only approved text to a copy.
---

# Figure alt text

Alt text tells a reader who cannot see the image what kind of figure it is and how it is built, so they can follow the caption and the text. By default it **describes the figure and does not interpret it**: chart type, panel count and layout, what each panel shows, the measure, the grouping, the period and the encodings (colours, lines, symbols). Results belong in the body text.

Each proposal combines two sources, and both are required:

- **The image** shows how the figure is built: type, panel count and arrangement, panel titles, legend, and the years with plotted data.
- **The caption** defines what the figure means: the measure and units, uncertainty (± SE, confidence intervals), pooling, place and groups, period, panel letters (a, b, c), the meaning of colours, lines and symbols (for example "dashed line shows the long-term average", "circle colour shows the number of sites"), and the source.

Carry every piece of information the caption defines into the alt text, in plain words. The sentences that cite the figure add terminology and context only. Take each fact from the source that can establish it, and record any conflict between the image and the caption instead of resolving it silently.

## Non-negotiables

1. **Look at every image.** Never write alt text from the caption alone. Counting panels, groups and encodings is the work. Alt text carried over from an earlier version often no longer matches a figure that was replotted.
2. **Look at the image as Word shows it.** Use the exported image cropped to Word's `srcRect`. If it could not be cropped (EMF/WMF, or Pillow is missing), say so and check the crop in the rendered page. If the crop cuts off content (a panel edge, the last axis label), describe what is visible and record the crop as an image finding.
3. **No results.** Leave out values, directions ("increased", "declined", "highest"), comparisons with thresholds, and statements of meaning. The exception is a structural fact the caption itself states, such as "red bars above average, blue bars below average".
4. **Never edit the master document.** Write proposals to a CSV. The author approves them, then `apply_alt_text.py` writes only the approved text into a new dated copy.
5. **Disagreements are findings.** Record any disagreement between the image and the caption for the author: panel counts, groups, a year range, a legend, an old image left in place. Do not fix the caption or replace the figure as a side effect.

## Workflow

1. **Collect.** Run the extractor (read-only):
   ```
   python -I <skill>/scripts/extract_figures.py REPORT.docx --out-dir RUN/figures
   ```
   It writes `figures.json` and `figures.csv`, a `proposals.csv` skeleton to fill in, and one image file per slot. Each slot records:
   - the docPr id and current alt text;
   - the full caption and label, and the caption position (a "check" note means the pairing is uncertain);
   - how many images share the caption;
   - up to eight body sentences that cite the label, including ranges and lists such as "Figures 8–12" and "Figures 4 and 5";
   - Word's crop.

   Keep run folders outside the report and outside this skill.
2. **Learn the house style.** Read the alt text the author has already approved, in this document or in the previous edition. Write a short house-style note following [references/house-style-note.md](references/house-style-note.md): figure families with templates, vocabulary, the period convention, and legacy variants to normalise. If the document has no approved alt text, use the default patterns in [references/alt-text-method.md](references/alt-text-method.md), and ask the author to confirm two or three proposals before writing the rest.
3. **Write one proposal per image.** Follow the field order in [references/alt-text-method.md](references/alt-text-method.md):
   - figure type and arrangement, from the image;
   - measure, with units and uncertainty as the caption gives them;
   - grouping and place;
   - period;
   - encodings as the caption defines them, and panel contents where panels differ, using the caption's panel letters.

   Use the caption's terms, except where the house-style note fixes a form (for example "% cover" for the caption's "per cent cover"). When several images share one caption (for example left and right halves), write distinct text for each image.

   - **Template plus caption.** When the figure belongs to a family in the house-style note, use its template as the skeleton:
     - correct it from the image: panel count, groups, arrangement, period;
     - add what the caption defines that the template lacks: reference lines, colour or symbol meanings, panel letters, uncertainty, pooling, source. Approved examples written before this rule often leave these out; the caption wins.
   - **Leave out image-only detail** that neither the caption nor the house style mentions, such as site codes, every legend entry, or unlabelled scales. The exception is image content that is the subject of the figure, such as the storm names on a storm-track map. An encoding the image legend explains may be described in the legend's words when a reader needs it. Raise an encoding explained nowhere as a finding.
   - **Caption coverage check.** Before moving on, read the caption clause by clause. Each clause must be reflected in the alt text, or deliberately left out with the reason in `basis` (for example a citation, or a value that would be a result).
   - **Periods.**
     - When the caption gives a period, use it, and check it against the years with plotted data (not the axis limits). A mismatch is a finding; don't choose silently.
     - When the caption has none, follow the family's approved template. If the template gives a period, use the first and last years with plotted data and say so in `basis`; the linter's `YEAR-NOT-IN-CAP` info finding is then expected. If the template gives none, leave the period out. With no template, give the period.
     - Express years in the document's convention: calendar years, financial or reporting years, or seasons.
   - **Illustrations and conceptual diagrams.** Give the subject in the caption's words, the main elements and the attribution, in about 150–300 characters. Summarise categories ("ten species grouped by life-history trait") rather than listing every label, unless the text depends on the full list.
   - **Panels.** Say what distinguishes the panels ("one panel per site", "one per habitat"). List panel names when there are few, or when the house style lists them. Use a site code only when it is the only thing that tells two panels apart.
   - **Attribution.** Copy an attribution from the caption or from a credit printed on the image. If only a citing sentence names the source, raise it as a finding instead of adding it.
4. **Classify the edge cases.** Decide each case before writing:
   - decorative images (cover photo, logos, licence badge): keep a short descriptive or credit text, or mark them decorative only if the author asks;
   - table pictures: start with "Table showing …";
   - equation images: describe the equation and its purpose briefly;
   - external figures (agency maps, figures from other reports): describe what is visible and name the source. Don't change their periods unless the image itself changed.
5. **Check.** Run the linter, then review each finding against the image:
   ```
   python -I <skill>/scripts/check_alt_text.py RUN/figures/proposals.csv --figures RUN/figures/figures.csv --out RUN/alt_text_findings.csv [--terms house_terms.json]
   ```
   - `CAPTION-NOT-COVERED` enforces the caption rule. It flags a caption element missing from the alt text: uncertainty, a dashed or solid line, each colour or symbol word, a long-term reference, pooling, panel letters. Fix it or explain the omission in `basis`.
   - The linter also flags years not in the caption, a missing end year, months, interpretive words, a repeated figure number, hyphenated ranges and duplicates (including identical text for images that share a caption).
   - `--terms` takes a JSON file of `{"pattern": "replacement"}` built from the house-style note's legacy variants.

   A clean lint result does not show that the text matches the image; only looking at the image does.
6. **Hand over.** Give the author the filled `proposals.csv`, keeping its columns: `slot_id, docpr_id, caption_label, caption, current_alt_text, proposed_alt_text, approved_alt_text (blank), basis, image_caption_conflict, text_conflict`.
   - `basis` names what you inspected, for example "image: 10 panels, 5×2; caption: habitats, 1999–2026".
   - `text_conflict` records citing sentences that disagree with the figure, such as body text still describing an earlier period. These are often the most useful findings for the author.

   Add a short list of conflicts and edge cases, and the house-style note.
7. **Apply only after approval.** Dry-run first, then write the copy:
   ```
   python -I <skill>/scripts/apply_alt_text.py REPORT.docx RUN/figures/proposals.csv --out REPORT_<YYYYMMDD>_alttext.docx --dry-run
   python -I <skill>/scripts/apply_alt_text.py REPORT.docx RUN/figures/proposals.csv --out REPORT_<YYYYMMDD>_alttext.docx
   ```
   The script refuses to:
   - overwrite the input or an existing file;
   - write while Word holds a lock file;
   - apply stale proposals, where `current_alt_text` no longer matches the document.

   It checks that the copy's XML parses, that every target holds its approved text, and that no other alt text changed. Re-run the extractor on the copy to confirm the result.

## Quality bar

A proposal is ready when a reader who cannot see the image could:

- say what kind of figure it is and how many panels it has, in what arrangement;
- name what each panel or row shows;
- know the place, groups and period;
- decode the colours and marks that the caption or text refers to;
- find each element the caption defines.

It contains no result, and every fact comes from the image, the caption or the approved house template. Most single figures need 150–450 characters. Composite figures with distinct panels need one clause per panel, up to about 800 characters.

## Limits

This is an instruction-based workflow for an agent that can read images. It does not render pages, so floating images, grouped drawings, charts drawn natively in Word and linked images need a rendered-page check.

The scripts read `wp:docPr` drawings in the document body only:
- legacy VML pictures (`v:shape`) and images in headers or footers are not listed;
- grouped pictures report their first image only;
- headers, footers, footnotes and text boxes are not searched for citing sentences;
- the apply script cannot mark an image as decorative.

The scripts need Python 3.8+ and use the standard library; cropping needs Pillow. The author decides the final text.
