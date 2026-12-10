# Formal Round 8, Word-fit V4

The user confirmed the exact V4 formal DOCX as **eight pages in Microsoft Word** on 2026-11-30. Its paired PDF has eight pages in the workstation renderer. These are separate observations: the assistant did not run Microsoft Word, and a Word-exported V4 PDF has not been supplied. Confirmed DOCX SHA256: `6b09cda1f3eee5dd3499d346c049eefacf80fa267d70b1b040acf7c2a21c4084`.

Returned V1/V3 PDFs identify Microsoft Word 2021 as producer, with nine pages and final pages beginning at references 10/8. Both are preserved privately. Larger effective line heights and deferred figures/tables show why eight LibreOffice pages alone were insufficient evidence. V2 compatibility overrides and static reference numbering did not solve pagination and are not used here.

V4 places Figure 2 before its calibration interpretation and Table 5 before its news interpretation, addressing gaps visible in the returned V3 PDF. Relative to V3, no prose, numbers, equations, fonts, spacing or margins change. Relative to original Round 8, repeated wording/model-table labels and diagram canvases are compacted; figure type remains 8.5pt. All five tables, two figures, eight equations, 17 references, 185/268-word abstracts, 400-word Introduction, 258-word Discussion, 100-word Conclusion and author/declaration/funding statements remain.

All financial aggregates are unchanged. Original Round 8 source and public author copies remain preserved. The evidence commit remains `6f29a9f8375b21ac2894878aa424f12b8d6fa138`. This is an editorial/layout variant, not a new financial experiment.

## Rebuild privately

Use existing environments and the repaired Round 7 baseline specified in `audits/BASELINE_RECORD.json`. Template-formatted documents stay outside public Git.

```bash
python -B scripts/iceib2027_wordfit_build.py --bundle research/ICEIB2027/round8/wordfit_v4
python -B scripts/iceib2027_wordfit_figures.py --bundle research/ICEIB2027/round8/wordfit_v4
python -B scripts/iceib2027_r8_docx.py --template /private/preserved_repaired_round7.docx --bundle research/ICEIB2027/round8/wordfit_v4 --out /private/new_wordfit_layout
python -B scripts/iceib2027_word_roundtrip.py --out /private/new_wordfit_layout --program /existing/libreoffice/program --registry /existing/libreoffice/registry
python -B scripts/iceib2027_wordfit_check.py --bundle research/ICEIB2027/round8/wordfit_v4 --layout /private/new_wordfit_layout --previous /private/preserved_formal_v1.pdf --official /private/Engineering_proceedings_Template.docx --report /private/wordfit_check.json
```

The active-source entry point resolves to this profile. Runtime metadata can change rebuilt DOCX bytes; user confirmation applies to the pinned delivery. Materially changed source/layout requires another page check. No compatibility override, static-reference conversion, manual page break, font reduction or margin reduction is used.

## Verification records

- [Workstation validation](audits/WORKSTATION_VALIDATION.json): all 226 source elements, eight editable equations, 17 references, five unsplit tables, embedded fonts and unchanged font/spacing/geometry.
- [Native Word feedback](audits/NATIVE_WORD_FEEDBACK.json): returned PDF hashes, unsuccessful variants and user confirmation with exact scope.
- [Frozen scores](tables/SCORES_UNROUNDED.csv): original precision and comparisons remain separate by cohort and correction family.

Existing [public author copies](../public_author/README.md) remain independent-layout Round 8 Word/PDF copies, not the publisher-formatted V4. Formal documents and returned Word PDFs stay private under the template distribution restriction.
