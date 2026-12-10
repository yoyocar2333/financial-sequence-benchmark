# ICEIB 2027 Round 8: scientific enrichment and visual evidence

**Current author document: [manually adjusted original R8](../current/README.md), selected 2026-12-10.** This directory and [Word-fit V4](wordfit_v4/README.md) are preserved historical editions. The default active-source generator is locked to protect the private author-edited Word. Use an explicit historical bundle and a new output directory for replay. The artifact measurements below describe the original Round 8 baseline.

**Word / PDF downloads:** [editable author Word](public_author/ICEIB2027_R8_20261130_AUTHOR.docx) · [matching eight-page PDF](public_author/ICEIB2027_R8_20261130_AUTHOR.pdf) · [version/layout notes](public_author/README.md). These independently formatted author copies are public; publisher-template review copies remain private.

Read the [paper](ICEIB2027_FULL_PAPER.md), unchanged [185-word abstract](ICEIB2027_ABSTRACT.md), [268-word extended abstract](EXTENDED_ABSTRACT.md), [integrated revision report](ROUND8_REVISION_REPORT.md) and [complete supplementary/source index](SUPPLEMENTARY_MATERIALS.md).

The saved DOCX, two reopenings and corresponding PDF are **8/8/8/8 pages**, including references, in the existing isolated LibreOffice/P052 review environment. Both standalone abstracts are one page. Template body type remains 11 pt; no font, paragraph spacing or page margin was reduced. Native Microsoft Word/Palatino pagination remains untested. Template-formatted documents are privately delivered, not public Git artifacts. [Layout evidence](audits/WORD_LAYOUT_VALIDATION.json) and [artifact hashes](audits/PRIVATE_ARTIFACT_MANIFEST.csv) identify the exact pair.

## Reproduce the aggregate manuscript

Use the existing environment with NumPy/pandas for inherited validation; plotting needs matplotlib, Word generation python-docx/lxml, and document validation PyMuPDF. No dependency installation or training is required.

```bash
python -B scripts/iceib2027_r8_build.py --bundle research/ICEIB2027/round8
python -B scripts/iceib2027_r8_validate.py --bundle research/ICEIB2027/round8
python -B scripts/iceib2027_r8_reproduce.py --bundle research/ICEIB2027/round8 --out /tmp/new_iceib_r8_replay
python -B scripts/iceib2027_r8_figure.py --bundle /tmp/new_iceib_r8_replay
python -B -m unittest discover -s scripts -p 'test_iceib2027*.py'
```

This is frozen-aggregate editorial replay, not reproduction of the financial fits, independent validation, or historical PIT certification. The optional private calendar check requires the pre-existing E4c predictions; it publishes only a hash/status:

```bash
python -B scripts/iceib2027_r8_news_calendar.py --predictions /private/frozen_daily_mean_probabilities.csv.gz --out /private/calendar_check.json
```

## Rebuild editable private documents

Use the **repaired six-page Round 7 Word** identified by [baseline SHA256](audits/BASELINE_RECORD.json), not an older Round 6 template or unrepaired draft. The generic entry points also resolve Round 8.

```bash
python -B scripts/iceib2027_docx.py --template /private/preserved_repaired_round7.docx --bundle research/ICEIB2027 --out /private/new_round8_layout
# Use the existing UNO-enabled Python / isolated LibreOffice, without installing software:
python -B scripts/iceib2027_render_pdf.py --out /private/new_round8_layout --program /existing/libreoffice/program --registry /existing/libreoffice/registry
python -B scripts/iceib2027_r6_link_pdf.py --bundle research/ICEIB2027/round8 --layout /private/new_round8_layout
python -B scripts/iceib2027_document_check.py --template /private/preserved_repaired_round7.docx --bundle research/ICEIB2027 --layout /private/new_round8_layout
```

The renderer saves the actual final DOCX, reopens it twice and exports its PDF. The optional PDF link repair adds only the source-declared repository annotation; page text/geometry are unchanged. The checker verifies text/numbers, eight native equation meanings, original graphics, page counts, all five unsplit tables, embedded fonts, page fields and preserved margins. Raw input/output intermediate documents remain private.

Round 7 and all E0–E9b scientific artifacts are preserved. No 2026 labels, new data collection, financial fits or frozen-protocol changes are part of this revision. The new PR is left open for review; it is not merged or submitted to a conference.
