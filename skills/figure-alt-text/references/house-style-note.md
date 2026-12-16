# Building a house-style note

Alt text reads best when it matches the style the author has already approved. Build this note before you write proposals. Keep it beside the run outputs, not in the skill.

## Steps

1. **Pick the gold set.** Use alt text the author approved: the current document, if the author has reviewed it, or the previous published edition. Leave out:
   - text carried over unchanged from an older edition;
   - external figures that have not been updated;
   - anything flagged as wrong.

   If the author has kept an approval record, use it.
2. **Group by figure family:** the same plot type and measure repeated across sections (for example one per region or site). Annual reports often repeat ten or so families many times.
3. **Write one template per family,** with `{placeholders}` for what varies: panel count, arrangement, groups, place, period. Add one verbatim example per family.
4. **Check each template against its caption family.** Add any caption-defined element the approved examples leave out: reference lines, uncertainty, colour meanings, panel letters. Mark these additions so the author can see them.
5. **Record the vocabulary:**
   - names for the program, places, groups and indices;
   - units and their spacing;
   - dash use in ranges (en dash);
   - British or US spelling;
   - whether texts end with a full stop.
6. **Record the period convention:** calendar years, financial or reporting years (and how they are named), or seasons. Note whether alt text gives years or months.
7. **List legacy variants to normalise:** old index names, typos, retired terms. Get the author to confirm the list, then save it as a `--terms` JSON file for the linter, for example:
   ```json
   {"condition index": "Quality Index", "\\bBarchart\\b": "Bar chart"}
   ```

## Note layout

```
# {Document} alt-text house style
Gold set: {which texts, approved when and by whom}
Period convention: {…}
Vocabulary: {…}
Detail level: {what approved texts include and leave out}

| Family (caption starts) | Template | Example |
|---|---|---|

Legacy variants: {…}
```
