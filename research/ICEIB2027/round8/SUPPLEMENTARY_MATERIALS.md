# Supplementary methods, complete results and source index

Round 8 rearranges existing evidence. It adds no forecast fit, calibration fit, bootstrap, market-data retrieval or independent test. Positive ΔBS is reference minus candidate Brier; table/forest effects are multiplied by 1000. Raw and calibrated references differ. Seeds average losses before paired inference, not market observations into independent replications. Cohorts, labels and multiplicity families are never pooled into a model ranking.

## S0. Models, inputs and configuration roles

[Actual archived selections](tables/MODEL_CONFIGURATION_AUDIT.json) preserve every original price-arm/model selection and compact accounting selection. [Full schema/grid](../round6/FEATURE_SCHEMA_AND_CONFIG.json), [feature/method audit](../round6/FEATURE_AND_EXPERIMENT_DEFINITION_AUDIT.md), [technical definitions](../round6/TECHNICAL_FEATURE_DEFINITIONS.csv) and [accounting definitions](../round6/FUNDAMENTAL_FEATURE_DEFINITIONS.csv) specify all 38 baseline and 13 added dimensions and all seven ratios.

Market inputs are 60 sessions: 38 or 51 dimensions per session. Logistic/tree inputs flatten the window; neural inputs preserve time. The original three candidates are:

| Model | Original candidate grid |
| --- | --- |
| Logistic | L2 C=0.001, 0.01, 0.1; lbfgs, max_iter=500 |
| XGBoost | (depth, min_child_weight, L2, rate): (2,20,10,0.03), (3,30,20,0.03), (4,50,40,0.02) |
| LightGBM | (leaves, min_child_samples, L2, rate): (4,40,10,0.03), (8,60,20,0.03), (16,80,40,0.02); max_depth=-1 |
| LSTM / Mamba | (width, rate, AdamW decay): (32,0.001,0.01), (32,0.0003,0.01), (64,0.0003,0.01) |

Table 1 reports the selected **51-feature price** configurations. Their forecasts are frozen for late fusion. The 38-feature references have separate selections. XGBoost uses histogram/max_bin=64, LightGBM max_bin=63; both use row/column sampling 0.8, at most 300 rounds and patience 25 on stopping Brier. LSTM has one recurrent layer. Genuine `mamba_ssm.Mamba` has one block, `d_state=16`, `d_conv=4`, `expand=2`. Both use input projection, last encoder output, LayerNorm, dropout 0.1 and a linear logit head. AdamW, BCEWithLogits, batch 64, clip 1, max 24 epochs, patience four and minimum Brier improvement 10⁻⁵ apply. These are this classification study's settings, not the earlier batch-eight volatility experiment.

The compact accounting expert uses **current-date** seven ratios, seven missingness indicators, clipped release age and shared preceding direction, totaling 16. Its selected logistic C is 0.01 for AAPL and 0.001 for TSLA. This low-dimensional expert is not a retrained fundamental-aware sequence encoder. Ratios are clipped to [−5,5], train-median-imputed and standardized; reports older than 370 days are missing; age is clipped at 180 days/divided by 180. Date-lag/backward-as-of evidence is a retrospective availability proxy, not a certified historical source/arrival tape.

The later development controls are **fixed candidate index zero**, not the selected configurations in Table 1. They use 24 logistic and 36 tree fits on the three original expanding folds (seed 42). The logistic control permits a predeclared max_iter extension from 500 to 2000 for convergence; this is not parameter search. Matched accounting, zero and duplicate arms each have 51 price + eight metadata + seven content/control dimensions, totaling 66 per session. The shared direction already appears in price, so it is not added twice. Duplicate values are past5, past20, past60, past120, RV5, RV20 and Close. Price-only retains 51 dimensions. Fixed-grid XGBoost therefore has depth 2/child 20/L2 10/rate 0.03; LightGBM has four leaves/child 40/L2 10/rate 0.03. Equal dimensions do not guarantee equal effective capacity.

## S1. Technical features and reconstruction

Main Table 2 retains all eight stock/model contrasts. [Unrounded scores](tables/SCORES_UNROUNDED.csv), `technical_*`, retain baseline/candidate Brier, relative percentages, paired CIs and primary Holm-eight p-values. Negative and unfavorable results are retained. [All representation diagnostics](../../E9b/tables/technical_representation_joint.csv) and [sample sizes](../../E9b/tables/technical_sample.csv) retain the complete 13-feature analysis, not only RSI.

There are 2,768 complete dates per stock, 2012-01-03 through 2022-12-30. Spearman uses those development rows. Ridge alpha=10 reconstructs the 13 same-date additions jointly from 38 inputs across the existing three expanding folds. X and Y scalers are fitted only on the respective training partition; evaluation predictions are transformed back before scoring. R² is computed for each feature within each fold, then averaged across folds. Negative average R² can coexist with strong pooled correlation; it neither proves extra information nor predicts future RSI. [Producer](../../../scripts/e9b_technical.py) preserves the exact objective/scoring implementation.

## S2. Fusion, calibration and Figure 2

Main Table 3 retains all ten configurations' raw/calibrated point benefits. [Unrounded scores](tables/SCORES_UNROUNDED.csv), `fusion_*`, contain both references and all existing paired intervals/correction families. Original primary Holm-twenty p-values are 1 throughout; the pointwise block-60 intervals in Figure 2 are a separate existing sensitivity, not simultaneous confidence intervals or a new family test.

[Figure inputs](tables/CALIBRATION_FIGURE_UNROUNDED.csv) contain all four pipelines for each displayed AAPL architecture: raw constant, raw fusion, calibrated constant and calibrated fusion. [Derived quantities](audits/DERIVED_QUANTITIES.json) preserve unrounded denominators. Within-fusion reductions are 3.62923264234747% (LSTM) and 3.68354550366274% (Mamba). Beyond separately calibrated constants, relative gains are 0.39530755572105% and 0.48162946956768%. The former divides by raw fusion loss; the latter by calibrated constant loss. There is no causal subtraction/decomposition, and no available within-pipeline CI is invented.

| AAPL model / comparison | Benefit × 1000 | Existing block-60 95% interval × 1000 |
| --- | --- | --- |
| LSTM raw vs raw constant | −2.834 | [−9.967, 3.904] |
| LSTM calibrated vs calibrated constant | +0.980 | [−1.351, 3.419] |
| Mamba raw vs raw constant | −2.919 | [−10.109, 3.790] |
| Mamba calibrated vs calibrated constant | +1.198 | [−0.735, 3.321] |

[Ten original alignment/deviation identities](tables/RAW_ALIGNMENT_UNROUNDED.csv) retain archive/reconstruction discrepancies at original precision. [Calibration coefficients](../round3/tables/CALIBRATION_PER_SEED.csv), [loss/AUC/dispersion summary](../round3/tables/CALIBRATION_SUMMARY.csv) and [reliability/resolution/remainder](../round3/tables/CALIBRATION_DECOMPOSITION.csv) retain every seed. Mean seed AUC is not AUC of averaged probabilities. AAPL Mamba seed 46 has slope −0.1597887869304916, changing AUC from approximately 0.558 to 0.442; other seeds yield the reported mean 0.573→0.550. LSTM remains approximately 0.583. Clipping may introduce ties; positive slopes otherwise preserve ordering.

## S3. All accounting content contrasts

[Main nine-contrast display](tables/MATCHED_CONTENT_TABLE.md) is restored to Table 4. [Complete original twelve-contrast table](tables/MATCHED_ALL_CONTRASTS_UNROUNDED.csv) preserves candidate/reference, model, block length, HAC, bootstrap interval, Holm-six and supplementary combined-twelve families. The original LR-six and tree-six families are distinct. No corrected positive content advantage is established; this does not prove zero effects. Logistic's largest negative estimate is −23.083 × 10⁻³ versus price-only; its primary Holm-six p is 0.105. Architecture/capacity/estimation explanations remain hypotheses, not isolated causes.

## S4. Sequential allocation and secondary direct-up case

[Full-period fixed/selected expert scores](tables/SEQUENTIAL_EXPERT_SCORES.csv) restore the missing allocation reference:

| Stock | Fixed accounting expert | Sequential allocation | Prior-selected single expert |
| --- | --- | --- | --- |
| AAPL | 0.24376602337096806 | 0.24507663443241756 | 0.25123133512704293 |
| TSLA | 0.24873804569688016 | 0.2508980489819549 | 0.25619546976614455 |

Each row uses the same 1,450 development dates. The pooled existing allocation benefit of 0.0057260607394075 versus prior-selected single experts has block-60 CI [0.0015478808849133, 0.0093057660179098], Holm-six p=0.0240 and combined-twelve p=0.0480. All positive differences occur in the first 2017–2018 initialization segment; 2019–2022 choices coincide. Block-120 p=0.0744. Fixed accounting has lower full-period point loss for **both** stocks. These observations do not identify persistent complementarity; no new significance test versus the fixed expert is added.

The secondary **direct-up**, not reversal, target uses a distinct label. [Original scores](tables/DIRECT_UP_SECONDARY_SCORES.csv) show AAPL calibrated logistic price Brier 0.315317554908134, late fusion 0.2513616947362256 and calibration-period constant 0.2514688597464839. The selected accounting weight is 1, excluding price. [Original block-60 paired row](tables/DIRECT_UP_SECONDARY_TEST.csv) gives benefit 0.06395586017190844, bootstrap CI [0.03018657995334302, 0.08942802009212905], adjusted p=0.0024 within twelve / 0.004 across twenty. For binary y, a fixed π=0.5 has `(0.5−y)²=0.25` for every observation, hence Brier 0.25 analytically; this is a deterministic baseline, not a new fitted result or statistical test. A component-relative gain does not demonstrate fusion complementarity or superiority to simple probabilities.

## S5. All nine news methods and event support

[Full-precision nine-method metrics](tables/NEWS_ALL_NINE_UNROUNDED.csv) restore original Brier, log loss and AUC in main Table 5. The original `event` historical-prior baseline is included as the ninth method, beyond the eight examples in the request. The global historical prior has the lowest Brier **among these nine**, on this cohort only. [Calendar/label equality audit](audits/NEWS_COMMON_COHORT.json) hashes all 65 matched test-event dates/labels across the nine methods. [Optional private replay](../../../scripts/iceib2027_r8_news_calendar.py) reads only the existing E4c predictions and exports hashes/aggregate status; private daily data are not redistributed.

Price→density benefit is 0.02182529547712487; density→sentiment is 0.000743926620311428. Their nested ratio is 96.7038003476605%, a descriptive share of observed score differences, not a causal effect or an investor-attention measurement. Price→sentiment has primary Holm-two p=0.1512 and original CI [−0.0020345485395467655, 0.047735645797654234]. Additional sentiment has secondary p=0.8564; event features worsen logistic loss (primary p=0.3445). Hierarchical sentiment's secondary 0.006702035717904142 benefit has p=0.028, rising to 0.1894/0.3714 with one-/two-session delays. [All original tests and unfavorable results](../round2/SUPPLEMENTARY_RESULTS.md) preserve the different correction families; same-state AUC 0.5532 has unadjusted p=0.5721.

The [frozen deciles](../round6/audits/NEWS_EVENT_DEFINITION.json) are five-day **log-return percentages**, −4.327494956355071 and +4.97620172552543, estimated in 2012–2022. Fit/validation/test supports are 224/232/230 eligible dates and 28/36/65 extreme dates. Fixed thinning leaves 22 test dates, without certifying independence. Density strata contain 6/30/29 dates, not independent trials. Six zero-retained-article events do not demonstrate absence of market news.

News logistic features are current-day compact price (8), density-augmented (10), sentiment-augmented (12) and event-augmented (16), not market cohort 60-session inputs. C∈{0.01,0.1,1} is selected on 2024 raw Brier; scaling uses 2023 only. Hierarchical predictions start from add-one training prevalence, then shrink direction, long-trend, volatility and source-specific sentiment/event cells toward parents with 30 pseudo-observations per level. Global and event priors are separate training-history baselines. All pipelines use the existing 2024 identity-regularized monotone calibrator. Selection/calibration reuse of that year is retained as a limitation. The 448 reconstructed articles enter with FinBERT features; Gemini, FNSPID and TSLA text are not added to this cohort.

## S6. Integrity, source access and interpretation limits

[Source index and SHA256](SOURCE_INDEX.csv), [row/field ledger](audits/SOURCE_CLAIM_LEDGER.csv), [original claim ledger](../audits/SOURCE_CLAIM_LEDGER.csv), [version](EVIDENCE_VERSION.json), [all 17 references/DOIs](REFERENCES.json) and [existing citation audit](../round6/RESEARCH_CONTRIBUTION_AND_LITERATURE_AUDIT.md) preserve traceability. Original scientific evidence remains commit `6f29a9f8375b21ac2894878aa424f12b8d6fa138`; Round 8 is editorial/aggregate presentation.

The [prior holdout-access disclosure](../../E6/audits/holdout_access_disclosure.json) and [source-version integrity index](../round3/SOURCE_VERSION_INDEX.md) retain incidental 2026 aggregate/discovery exposure; they provide no independent validation. This revision accesses no new 2026 financial labels, fits no model and changes no frozen protocol. Existing 2024–2025 results have been repeatedly explored. Calendar dependence, two selected stocks, few report updates, sparse corporate-source events and incomplete historical source-version/vendor-arrival proof limit inference. Daily carry-forward, software test success and reproducible reconstruction do not certify historical PIT eligibility or independent human review.

Restricted market/news/social data, article text, per-record private manifests, weights, publisher template and template-formatted DOCX/PDF remain outside public Git. Figure 2 is an original aggregate visualization. Public replay recreates authored Markdown/tables from frozen aggregates, not the upstream data or financial experiments.
