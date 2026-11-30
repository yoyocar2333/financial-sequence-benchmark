# Claim and number validation

Frozen aggregates, not new statistical estimation:

| Claim | Source |
| --- | --- |
|Eight technical effects and Holm8 p|[R2 interpretation source](../round2/tables/R2_SCORE_INTERPRETATION.csv), technical_* rows; compare original E5 feature_gains|
|Ten raw/calibrated fusion effects and references|Same source, fusion_* rows; [R5 full source map](../round5/MODEL_RESULTS_SOURCE_MAP.csv)|
|Block60 CIs for AAPL sequence point gains|Same frozen source, fusion_AAPL_lstm/mamba_calibrated; pointwise, not multiplicity-adjusted CIs|
|LR/XGBoost/LightGBM values vs zero/duplicate/price|[Development source](../../E9b/tables/development_all12_contrasts.csv), C1–C3 block60; gains scaled×1000|
|C6 .005726, p.0240/.0480, block120 .0744|Same source, LR C6; no recomputed p-value|
|Saved Platt slopes and seed-mean Brier/AUC|[R3 calibration summary](../round3/tables/CALIBRATION_SUMMARY.csv), [coefficients](../round3/tables/CALIBRATION_PER_SEED.csv)|
|News .021825/.000744/.022569, primary .1512|R2 news_lr_D_vs_lr_P / news_lr_S_vs_lr_D / news_lr_S_vs_lr_P|
|Hierarchical .006702/.028, delays .1894/.3714; prior .256489 vs .259011|R2 news_hier_S_vs_hier_P and news_hier_S_vs_global; full news supplement|
|Return tail definitions and event counts|[Event aggregate](audits/NEWS_EVENT_DEFINITION.json), original E4c thresholds/protocol/support|

Positive benefit always equals reference Brier minus candidate Brier. Relative percent uses unrounded reference from the same comparison. Rounding is deterministic and no sign is changed. Raw gains use raw constants, calibrated gains their own calibrated constants. A sign change after separate transformations does not identify information causally. Primary/secondary and Holm6/Holm12/Holm20/Holm2 families remain distinct.

Eight equations are kept. Equations2/3 share a row with separate numbers and editable objects; the exact raw mixture identity and signed grouping remainder are unchanged. New word counts are source whitespace counts, not a claim about an unavailable portal counter. Document QA checks Math expressions, displayed numeric tokens, text and hyperlinks. Source replay is aggregate-only; it is not new financial validation or independent human review.
