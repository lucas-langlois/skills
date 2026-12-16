# Lucas's skills

Reusable agent skills maintained by [Lucas Langlois](https://github.com/lucas-langlois).

Each skill lives in its own folder under `skills/`, with a `SKILL.md` entry point and supporting references. Install individual skills as needed.

## Available skills

| Skill | Purpose |
| --- | --- |
| [figure-alt-text](skills/figure-alt-text/SKILL.md) | Propose and check alt text for every figure in a Word report from the image itself and its caption (every caption-defined element carried over), in the report's approved house style. |
| [manuscript-citation-audit](skills/manuscript-citation-audit/SKILL.md) | Find original publications and check whether each cited manuscript claim is supported by the relevant full text. |
| [scientist-led-writing](skills/scientist-led-writing/SKILL.md) | Review, draft and edit scientific reports or journal manuscripts while preserving author decisions, evidence, Word review history and EndNote fields. Works with any supplied template. |

## Install in Codex

Ask Codex:

```text
Use $skill-installer to install manuscript-citation-audit from
https://github.com/lucas-langlois/skills/tree/main/skills/manuscript-citation-audit
```

Alternatively, copy `skills/manuscript-citation-audit/` into your Codex skills directory. Start a new session if the skill is not yet listed. Existing installations should be backed up or compared before replacement.

For the writing skill, ask:

```text
Use $skill-installer to install scientist-led-writing from
https://github.com/lucas-langlois/skills/tree/main/skills/scientist-led-writing
```

For the alt-text skill, ask:

```text
Use $skill-installer to install figure-alt-text from
https://github.com/lucas-langlois/skills/tree/main/skills/figure-alt-text
```

## Install in Claude Code

Ask Opus or Sonnet in Claude Code:

```text
Install manuscript-citation-audit, scientist-led-writing and figure-alt-text from
https://github.com/lucas-langlois/skills as personal Claude Code skills.
Copy each complete folder from skills/ into ~/.claude/skills/, including
its supporting files. Compare any existing installation before replacing
it, preserve local changes, and verify that the skills are available.
```

## Use the citation audit

```text
Use $manuscript-citation-audit to audit all citations in my manuscript.docx.
Check reference identity and whether each cited sentence is supported by
the original publication. Save an evidence report and proposed corrections;
do not edit the manuscript.
```

The skill guides an agent through reference identification, lawful original-publication retrieval, targeted reading of methods/results/limitations, and a separate assessment of every cited use. It preserves Word comments, tracked changes and reference-manager fields.

PDF and complete article HTML are both suitable. Abstracts, resolving DOIs and downloaded files alone do not establish citation support. Reading starts with relevant sections and expands when needed; the agent records what it actually inspected.

Typical outputs are `AUDIT_REPORT.md`, `source_manifest.csv`, `claim_audit.csv`, a source-reading ledger and saved evidence where available. Missing access, ambiguous attribution and author-manual verification remain explicit.

This is an instruction-based workflow, not a standalone program or a validated automatic fact checker. It needs an agent with suitable file-reading, search and retrieval tools. Existing institutional access may help through an authorized browser session; the skill does not provide a subscription or bypass access controls. Scientific judgments and proposed corrections remain for author review.

## Use scientist-led writing

```text
Use $scientist-led-writing to review my scientific manuscript using the
supplied journal template. Preserve my scientific meaning, comments,
tracked changes and EndNote fields. Work in a copy and give me a short
decision list for changes that affect interpretation.
```

In Claude Code, use `/scientist-led-writing` instead of `$scientist-led-writing`.

The skill supports audits, proofreading/formatting, revision and drafting from supplied evidence. It includes blank author-brief, evidence-ledger and review-register forms, plus a read-only DOCX structural audit that uses Python 3's standard library. Native Word/EndNote operations and rendered-page review still depend on available host tools.

Use any supplied report or journal template; NESP is optional. The included NESP 2026 profile records one inspected template's requirements and conflicts. The institutional Word template itself is not distributed. Users should supply their current authorised template, and the agent should inspect it rather than applying the NESP profile to unrelated documents.

## Use figure alt text

```text
Use $figure-alt-text to propose alt text for every figure in report.docx.
Look at each image, follow the house style of the approved examples, and
give me a CSV to approve. Don't edit the report.
```

In Claude Code, use `/figure-alt-text`. The skill bundles three Python 3.8+ scripts:

- `extract_figures.py` exports each image with its caption, the body sentences that cite it, its current alt text and a proposals skeleton. It crops images as Word shows them when Pillow is installed; otherwise it uses the standard library only.
- `check_alt_text.py` lints proposals against their captions. It flags caption elements left out, years, interpretive wording and house terms.
- `apply_alt_text.py` writes only approved text into a new copy. It refuses stale proposals and checks that each target holds its new text and no other alt text changed.

By default, alt text describes how a figure is built, not what it shows, and carries over everything the caption defines. The agent records disagreements between the image, the caption and the body text for the author.

The agent first writes a short house-style note from the alt text the author has already approved in that document or its previous edition. Without approved text, it uses the skill's default patterns and asks the author to confirm a few proposals.

## Add another skill

Create `skills/<skill-name>/SKILL.md` with YAML `name` and `description` fields. Keep supporting references beside it, link them from the entry point, and add the skill to the table above. Publish reusable instructions and resources; keep manuscript files, downloaded publications, credentials and project-specific audit outputs outside this repository.

## License and attribution

This repository is licensed under the [MIT License](LICENSE). Design references are acknowledged in the [citation-audit reporting reference](skills/manuscript-citation-audit/references/reporting.md#design-provenance) and [scientist-led-writing provenance](skills/scientist-led-writing/references/sources.md). No upstream implementation code, journal publications or institutional Word templates are bundled.
