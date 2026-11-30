# ICEIB2027 Round7: scientific narrative and numerical presentation

Start with the [paper](ICEIB2027_FULL_PAPER.md), [185-word main abstract](ABSTRACT.md), [268-word extended candidate](EXTENDED_ABSTRACT.md), [single integrated revision report](ROUND7_REVISION_REPORT.md) and [supplement/source index](SUPPLEMENTARY_MATERIALS.md). Prior Round6 is preserved at commit `ca7d3e8fbd599f65eafc8e4ae29015682fcbecb6`.

Source templates and frozen aggregate evidence generate the manuscript without financial training, network data retrieval or2026 evaluation:

```bash
python -B scripts/iceib2027_r7_build.py --bundle research/ICEIB2027/round7
python -B scripts/iceib2027_r7_validate.py --bundle research/ICEIB2027/round7
python -B scripts/iceib2027_r7_reproduce.py --bundle research/ICEIB2027/round7 --out /tmp/iceib_r7_new_replay
python -B -m unittest discover -s scripts -p 'test_iceib2027*.py'
```

Use the existing research environment containing NumPy/pandas for inherited evidence checks. No dependency installation is required in the workstation environment. Figure reproduction additionally needs matplotlib. Word generation needs python-docx/lxml; PDF review uses the existing isolated LibreOffice/UNO renderer and PyMuPDF. See the integrated report for exact review limits.

```bash
python -B scripts/iceib2027_r7_figure.py --out research/ICEIB2027/round7/figures
python -B scripts/iceib2027_r7_docx.py --template /private/preserved_round6.docx --bundle research/ICEIB2027/round7 --out /private/new_layout
# Existing local UNO-enabled Python; no package or system changes:
python -B scripts/iceib2027_r7_render_pdf.py --out /private/new_layout --program /existing/libreoffice/program --registry /existing/libreoffice/registry
python -B scripts/iceib2027_r6_link_pdf.py --bundle research/ICEIB2027/round7 --layout /private/new_layout
python -B scripts/iceib2027_r7_document_check.py --template /private/preserved_round6.docx --bundle research/ICEIB2027/round7 --layout /private/new_layout
```

The preserved Word baseline must match [its SHA256](audits/BASELINE_RECORD.json). DOCX/PDF stay private under the existing publisher-template terms. Generated MD and scientific conclusions are synchronized with these private review files. Linux review rendering uses embedded P052 in place of unavailable Palatino Linotype; native-font re-export and pagination remain formal-submission checks. The extended abstract is a professor-review candidate; its portal eligibility has not been verified.
