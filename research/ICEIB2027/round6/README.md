# Round 6 — academic content and scientific contribution

[Current paper](ICEIB2027_FULL_PAPER.md), [193-word primary abstract](ABSTRACT.md), [academic revision report](ACADEMIC_CONTENT_ENHANCEMENT_REPORT.md), [contribution/literature audit](RESEARCH_CONTRIBUTION_AND_LITERATURE_AUDIT.md), [feature/experiment audit](FEATURE_AND_EXPERIMENT_DEFINITION_AUDIT.md), [multi-model interpretation](MULTI_MODEL_INTERPRETATION_REVIEW.md), [claim validation](CLAIM_AND_NUMBER_VALIDATION.md), [format validation](FORMAT_AND_PAGE_VALIDATION.md), and [supplement/source index](SUPPLEMENTARY_MATERIALS.md).

All financial effects, tests and cutoffs come from the preserved scientific version `6f29a9f8375b21ac2894878aa424f12b8d6fa138`; prior professor manuscript `fd4ab00fe3c8ab2e4fd4d0dfdbf267f74608bf70` remains intact. Current authored source is this versioned bundle and its SHA256 artifact manifest. The full bibliography, including identifiers omitted from print, is in [REFERENCES.json](REFERENCES.json).

```bash
python -B scripts/iceib2027_r6_validate.py --repo . --bundle research/ICEIB2027/round6
python -B scripts/iceib2027_r6_reproduce.py --repo . --bundle research/ICEIB2027/round6 --out /tmp/ICEIB_R6_NEW
python -B scripts/test_iceib2027_r6.py
python -B scripts/test_iceib2027.py
```

This replay reads aggregate tables and source schemas; it does not train models, reconstruct restricted raw corpora, certify PIT or execute financial holdouts. Synthetic tests check algebra only.

Private template layout uses the user-preserved R5 Word matching [baseline hash](audits/BASELINE_RECORD.json), existing python-docx/PyMuPDF and LibreOffice/UNO. Publisher-formatted outputs and the senior example are not redistributed.

```bash
python -B scripts/iceib2027_r6_figure.py --out research/ICEIB2027/round6/figures
python -B scripts/iceib2027_r6_docx.py --template /PRIVATE/R5/ICEIB2027_FULL_PAPER.docx --bundle research/ICEIB2027/round6 --out /PRIVATE/R6
python -B scripts/iceib2027_r6_render_pdf.py --out /PRIVATE/R6 --program /EXISTING/LibreOffice/program --registry /EXISTING/LibreOffice/registry
python -B scripts/iceib2027_r6_link_pdf.py --bundle research/ICEIB2027/round6 --layout /PRIVATE/R6
python -B scripts/iceib2027_r6_document_check.py --template /PRIVATE/R5/ICEIB2027_FULL_PAPER.docx --bundle research/ICEIB2027/round6 --layout /PRIVATE/R6
```

The link step repairs only the source-declared repository annotation omitted by this LibreOffice export, without changing page text. Native Palatino, portal limits, publication route and final author approval remain submission checks. No main merge or conference submission.
