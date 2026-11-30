# Feature and experiment definition audit

Sources: [source index](SOURCE_INDEX.csv), [schema and configuration](FEATURE_SCHEMA_AND_CONFIG.json), [all13 technical definitions](TECHNICAL_FEATURE_DEFINITIONS.csv), [seven accounting definitions](FUNDAMENTAL_FEATURE_DEFINITIONS.csv).

## Market inputs

Frozen Yahoo Finance via yfinance. Adjusted Close equals raw Adj Close; adjusted Open/High/Low equal raw values times Adj Close/Close; Volume is unchanged. Original source provenance explicitly says retrospective, not a PIT archive. Only through2025 model snapshots are used. Historical later adjustment factors can embed later corporate-action information, so executable labels here are adjusted-price research proxies, not certified tradable historical tapes. Source-metadata exposure to2026 is recorded in prior integrity files; no new2026 financial rows/labels are evaluated.

The38 baseline dimensions are15 original market/volatility/orientation features plus23 multi-scale/context/state summaries. They include OHLCV, MA5/MA20, rolling Close SD10, RV5/RV20, VIX/VXN levels/changes and past-direction metadata; multi-scale raw/standardized returns5/20/60/120, non-overlapping long contexts, sigma60, tails and volatility-state flags complete the representation. Thirteen additional features make51, not51 prices. Reference direction is common conditioning information, not an augmentation-only clue.

## Timing and selection

Market: fit2012–2022; stop2023H1; calibration2023H2; evaluate2024–2025 with482 common dates per stock. Three expanding fits end2016H1,2018H1,2020H1, stop in the following half-year and evaluate2017–2018,2019–2020,2021–2022. All blocks require the maximum20-session label to end inside the block, preserving identical horizons/dates. Sequence length60; training-only preprocessing.

Logistic/XGBoost/LightGBM flatten the same window; LSTM and genuine mamba_ssm.Mamba keep sequences. All use identical end labels. Price grids are in the JSON: LR C .001/.01/.1, bounded depth/leaves and regularization for trees, widths32/64 and learning rates.001/.0003 for sequences. Single-layer LSTM or one Mamba(d_state16,d_conv4,expand2) follows a linear projection, LayerNorm, dropout.1 and last-step head. AdamW uses weight decay.01, BCE, clip1, batch64, max24 epochs/patience4. Trees max300 rounds/patience25. Three candidates×three folds choose raw mean Brier on seed42, then seeds42–46 characterize stability. Seeds are not additional days.

## Accounting

[Issuer data audit](../../E6/results/data_source_audit.csv): Apple quarterly releases/statements and Tesla shareholder/update PDFs, retrieved retrospectively; SEC direct access403 did not become invented SEC timestamps. Seven derived ratios have source-document meanings in the CSV. EPS uses the symmetric denominator abs(now)+abs(prior)+.1; CFO and revenue bases match, including Apple fiscal-YTD reports. Unknown legacy amounts remain missing, not zero facts.

Availability is the second stock session strictly after release DATE, with five-session sensitivity. Daily backward as-of join carries that vintage only; no later revisions backfill prior days. Values stale after370 days become missing. Seven ratios are clipped[-5,5], training-median imputed and standardized; seven missing flags, age clipped at180 days/divided by180 and shared past sign yield16 current-date features. Forty-five distinct training vintages per stock and nine evaluation-used vintages explain the compact expert; daily repetition is not independent report evidence. A late-fusion LSTM/Mamba price expert is frozen, not a newly trained fundamental-aware neural encoder.

## News

448 Apple Newsroom reconstructed full-text articles dated2023–2025 and exact matching full-view FinBERT features; no Gemini/FNSPID/TSLA inputs enter this cohort. [News protocol](../../../scripts/e4c_protocol.py) and [assembly](../../../scripts/run_e4c.py) show five-information-session windows, text-hash dedup and equal article weights. Tone is mean positive-minus-negative probability; multiply by known preceding direction for the interaction. Density is presence and log(1+n). Event proportions are earnings, product, legal/regulatory and M&A, extracted by the fixed upstream rules, not event labels learned from returns.

Date-only publications enter the first stock session strictly later than date; extra delays1/2 preserve common calendars. These are proxies, not historical version/arrival proof. [Frozen event definition](audits/NEWS_EVENT_DEFINITION.json) uses inclusive2012–2022 q10/q90 of past5 log-percent return:−4.327494956355071/+4.97620172552543. This is not a new threshold search or a z-score event. The2025 sample has230 eligible all-dates,65 tail events/42 reversals; first-chronological five-session thinning retains22, a sensitivity subset rather than22 new independent trials.

Training2023 has224 eligible dates/28events, validation2024 has232/36; three LR C candidates.01/.1/1 are selected by RAW all-date2024 Brier, without refitting weights on2024. Identity-regularized Platt uses the same2024 dates, slope0..3 and lambda20, an explicitly reused selection/calibration period. LBFGS predictions are deterministic across five seeds. Hierarchical Beta priors use fixed pseudo-count30 and state hierarchy, optional sentiment bins; this is a separate small-sample design, not a pure architecture comparison with the market cohort.

## Integrity boundary

Market primary target is sign(past5)×log(next-open to fifth-close)<0; exact-zero past signs excluded, future flats non-reversal. Five-day return magnitude is distinct from probability. Publication coverage, independent historical content versions and actual arrival evidence remain unverified; engineering reconstruction does not confer L3/L4 qualification. Existing full disclosure: [E6 access record](../../E6/audits/holdout_access_disclosure.json) and [R3 source index](../round3/SOURCE_VERSION_INDEX.md). The existing2026 protocol remains unchanged and unexecuted.

Compact accounting expert settings and selected weights are preserved in [selected F configs](../../E6/config/selected_F_configs.json) and [fusion weights](../../E6/config/fusion_weights.json); they must not be confused with the high-dimensional price grids.

The E9b matched value controls use frozen selected configurations, not a new hyperparameter search per control. Their24 logistic/36 tree fits and explicit added-six-tree correction family are retained separately from the original three-candidate market-model selection.
