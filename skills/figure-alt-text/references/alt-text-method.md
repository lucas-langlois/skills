# Alt-text method

## What comes from where

| Fact | Source | How to check |
|---|---|---|
| Figure type (bar, line with markers, box plot, area plot, map, table, illustration, composite) | Image | Name the type from the marks, not from old alt text or caption wording |
| Panel count and arrangement | Image | Count the panels. Say "N by M matrix" as columns by rows, "displayed in a single row" or "displayed in a single column". Empty panels still count when they keep a group's place |
| Panel titles: groups, sites, places | Image, confirmed by the caption | List them in the order shown when there are few, or when the house style lists them |
| Measure, units, uncertainty, pooling | Caption | Use the caption's terms; don't invent units |
| Encodings: colour meanings, bars vs dots, line types, shading, reference lines | Caption first, then the image legend | Include every encoding the caption defines, in the caption's words. An encoding the image legend explains but the caption doesn't may be described in the legend's words when the reader needs it. An encoding explained nowhere (no legend entry, no caption) is a finding, not a guess |
| Place and groups | Caption, confirmed by the image | A conflict is a finding |
| Period | Caption, checked against the plotted data | Use the caption's years. If the caption has none, use the first and last years with plotted data (not the axis limits) and note it in `basis`. If the data plainly start or end outside the caption's years, raise a finding. Use the document's year convention |
| Source attribution ("from Smith et al. (2024)", "adapted from …") | Caption, or a credit printed on the image | Keep it when the figure is someone else's. A source named only in a citing sentence is a finding |
| Context and terminology | Citing sentences | Use them for vocabulary only, never for results |

**Periods when a family has none.** Some approved templates give no period, and keeping that is acceptable. For historical method figures, give the years shown or leave the period out, rather than converting them to another year convention.

## Field order

Follow this order and leave out fields that do not apply:

1. **Type and arrangement:** "Panel of six graphs, displayed in three by two matrix," / "Pair of scatter plots" / "Two-panel map of …" / "Figure of six panels".
2. **"showing" + measure:** the caption's measure, with units and uncertainty as the caption gives them.
3. **Grouping:** "for each habitat (…)", "in each region", "at each monitoring site".
4. **Place and period:** "in the {region} from {first year} to {last year}".
5. **Row or panel roles, and encodings as the caption defines them:** "Top row displays the data as box plots and the bottom row as …", "Dashed line represents the long-term average". Use "(a) … (b) …" for composites whose panels differ.

Write one sentence for a simple figure. For a composite, write a lead sentence, then one sentence or clause per panel. Leave out "Figure N", "Image of" and any closing summary.

## Default patterns by figure family

Use these when the document has no approved alt text, or to fill gaps in its house-style note. Placeholders are in `{braces}`, and optional parts in `[brackets]`.

| Family | Pattern |
|---|---|
| Single time series or index | `Line chart with markers showing {measure} (± SE) [with {secondary series}] for each {time step} from {y0} to {y1}[; dashed line marks {reference}]` |
| Small multiples, one panel per group | `Panel of {n} graphs, displayed in {cols} by {rows} matrix, showing {measure} for each {group} ({group list}) [in {place}] from {y0} to {y1}[. {encoding clauses}]` |
| Two-row matrix with row roles | `Panel of {n} graphs, displayed in {cols} by two matrix, showing {measure} for each {group} from {y0} to {y1}. Top row displays {representation} and the bottom row {representation}[, with {encoding}]` |
| Pair of related plots | `Pair of {type} showing {measure A} (left) and {measure B} (right) [for {place}]. {encoding clauses}` |
| Composite with lettered panels | `Figure of {n} panels showing {subject} in {place} in {period}. (a) {what a shows}. (b) {…}. …` |
| Anomaly bars | `Bar chart showing, for each {unit}, the difference between {measure} in {period} and the long-term average ({baseline years}); {colour} bars above average, {colour} bars below average` |
| Stacked composition bars | `Set of {n} stacked bar graphs, one per {site/group}, showing {composition measure} ({classes}) at {place} each {sampling event} from {y0} to {y1}` |
| Combined bar and point plot | `Panel of {n} composite bar and scatter plot graphs showing {measure A} (bars) and {measure B} (dots) [± SE] at {groups} in {place}[, {y0} to {y1}]` |
| Map | `Map of {area} showing {features}[, with {symbols/encoding}][; panel a {…}, panel b {…}]` |
| Map series | `Map triptych [from {source}] showing {measure}: the left map shows {…}, the centre map {…} and the right map {…}` |
| Table picture | `Table showing {caption subject}` |
| Illustration or conceptual model | `{Illustration / Conceptual model} showing {caption subject}[: {main elements in one clause}] [(adapted from {source})]` |
| Photograph | `{Photograph / Cover image} of {what and where}. Photographer: {name}` |

### Example: before and after (invented figure)

Caption: "Proportion of colonising species at intertidal and subtidal habitats in Region X, 2005 to 2026. Dashed line represents the long-term average for each habitat."

- **Legacy:** Panel of five graphs showing proportion of colonising species in each habitat.
- **Corrected:** Panel of four graphs, displayed in a single row, showing proportion of total abundance composed of colonising species in each intertidal and subtidal habitat (coastal intertidal, coastal subtidal, reef intertidal and reef subtidal; sites pooled) in Region X from 2005 to 2026. Dashed line in each panel represents the long-term average for that habitat.

The corrected version takes the panel count and habitats from the image. It takes the period and the dashed-line meaning from the caption.

## Common errors to fix

These rules come from an author's corrections to a year of legacy alt text:

- **Recount panels every edition.** Typical corrections were five to four, six to eight, eight to ten, and "three by two" to "single row".
- **Name the groups when panels are groups.** "Habitats pooled" is wrong when the panels split habitats.
- **Use years, not months, for long series** ("from 2001 to 2026", not "April 2001 to May 2025"). Keep months where the caption defines a season window.
- **Use current names** for indices and chart types. Name the chart type from the image, not from old alt text.
- **Remove stale years** that describe no part of the figure (for example a table picture still naming an old year).
- **Describe what the plot now pools or filters,** for example "at each sampling event" instead of a season the script no longer filters by.
- **Fix typos and spacing**, including a space before units such as "63 µm".
- **Replace vague composite text** ("Figures showing pressures including …") with a panel-by-panel description.

## Image–caption conflict checklist

Before finalising each figure, check:

- Panel count in the caption or old alt text equals the panel count in the image.
- Groups or sites in the panel titles match the caption's list.
- The years with plotted data agree with the caption's period.
- Legend categories match the caption's description of colours.
- The image is current: the period in panel titles, the last plotted year, the legend year. If the image is out of date, flag it rather than writing alt text for the new period.
- Several images share one caption, so each needs its own text.
- Citing sentences describe the figure as it now is, not an earlier version.
