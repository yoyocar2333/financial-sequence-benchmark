# Round 8 — Word and PDF downloads

- [Editable Word author manuscript](ICEIB2027_R8_20261130_AUTHOR.docx)
- [Matching PDF author manuscript](ICEIB2027_R8_20261130_AUTHOR.pdf)
- [Exact versions, SHA256 and sizes](DOCUMENT_ARTIFACT_MANIFEST.csv)
- [Content and layout checks](document_quality.json)

These files contain the complete Round 8 scientific text, all five tables, two figures, eight native equations and 17 references. They use a newly constructed author layout, without the publisher template, logos or publisher styles. The original conference-template Word/PDF remain separate private review documents. The [journal's instructions](https://www.mdpi.com/journal/engproc/instructions) restrict using its template for posting on websites; this author layout was built directly from the owned Markdown and original figures instead.

The PDF has **8 actual pages**. The saved author DOCX has eight cached pages and was reopened twice at eight pages in the existing LibreOffice environment. The public DOCX embeds full, unmodified Liberation Serif regular/bold/italic/bold-italic fonts under the [font license and embedding exception](FONT_LICENSE.txt), to reduce font substitution. No connected Microsoft Word session was available: native Word pagination is **not verified**, and a cache value is not proof of a native Word layout.

Each page identifies `Author manuscript · Round 8 · 2026-11-30`; the PDF footer runs `1 / 8` through `8 / 8`. Figure 2 is on page 5, and the complete nine-method news table is on page 6. An earlier six-page draft does not contain these restored results. Both PDF and Word having six pages cannot be explained by Word-only font reflow; the exact six-page download the user opened was not available for byte comparison. Use the versioned pair here rather than generic filenames from older folders or an unmerged main branch.

## Reproduce

```bash
python -B scripts/iceib2027_author_docx.py --bundle research/ICEIB2027/round8 --out /private/new_author_layout
# Existing local UNO Python and LibreOffice; no package installation:
python -B scripts/iceib2027_word_roundtrip.py --out /private/new_author_layout --program /existing/libreoffice/program --registry /existing/libreoffice/registry
python -B scripts/iceib2027_embed_author_fonts.py --source /private/new_author_layout/ICEIB2027_FINAL.docx --out /private/embedded_author/ICEIB2027_FULL_PAPER.docx --fontdir /existing/liberation/fonts --report /private/font_embedding.json
python -B scripts/iceib2027_author_export.py --out /private/embedded_author --program /existing/libreoffice/program --registry /existing/libreoffice/registry
```

The last export opens/reopens the embedded document read-only, preserving embedded fonts and exporting its PDF from that exact document. The body is independently checked against the frozen Round 8 Markdown; all 226 non-equation text/table elements and eight equation meanings match. All five tables remain together. Public PDF fonts are embedded; restricted data, weights and publisher-template parts are excluded. Research data, results, p-values and frozen protocols are unchanged.

The user requested that future legally shareable Word/PDF reports be published together. Future deliveries should provide a same-version pair, explicit filenames, a manifest and commit-specific download links; they should report the tested layout engine without claiming an unperformed native Word test.
