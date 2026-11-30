# Diagnosing apparent predictive gains in financial machine learning

Hsieh Hao-Hsuan and Jian-Jiun Ding *

Graduate Institute of Communication Engineering, National Taiwan University, Taipei 106319, Taiwan;

* correspondence: jjding@ntu.edu.tw; Tel.: +886-3-33669652

† 7th International Conference on Electronic Communications, Internet of Things and Big Data 2027 (ICEIB 2027). April 23-25, 2027, Tamkang University

## Abstract

{{ABSTRACT}}

Keywords: financial machine learning; incremental information; probability calibration; forecast combination; news sentiment

## 1. Introduction and Related Work

Financial prediction combines heterogeneous information under low signal-to-noise ratios and changing market conditions. Technical indicators summarize market histories, accounting reports describe business performance, and news records corporate developments. Their frequencies and observation processes differ: thousands of daily rows may repeatedly contain the same quarterly report. An apparent improvement can consequently reflect additional content, a convenient representation, estimation stability, or probability processing. Short-horizon reversals provide a useful test because accurate average probabilities and accurate event ordering are distinct objectives.

Gu et al. [1] identify nonlinear interactions as a source of machine-learning gains in empirical asset pricing. Lo et al. [2] formalize technical-pattern analysis, while StockNet [3] jointly models tweets and historical prices. These studies motivate richer inputs but concern different targets and populations. Feature-level early fusion concatenates sources; forecast-level late fusion combines expert predictions. Either can change model estimation as well as information availability, making a price-only comparison insufficient for attribution.

We examine five model architectures with different inductive biases. Logistic regression is a low-complexity probability baseline. XGBoost [4] and LightGBM [5] use gradient-boosted decision trees; their interaction learning and efficient fitting contrast with recurrent memory in long short-term memory networks (LSTM) [6] and input-dependent selective state spaces in Mamba [7]. The comparison asks whether augmentation and probability processing display consistent patterns across configurations, rather than assuming one architecture is universally preferable. FinBERT [8] supplies financial sentiment features; downstream classifiers, not FinBERT itself, estimate reversal probabilities.

Forecast combination [9] can stabilize predictions, while pooling [10] changes their concentration. Mixing with a constant may improve Brier loss without new information. Reliability and resolution diagnostics [11,12] distinguish calibration from discrimination: recalibration can reduce probability error while preserving, or even reversing, ranking. Historical text availability and model knowledge also require scrutiny [13]. Proper scoring rules [14] evaluate forecast quality but cannot by themselves identify which of these mechanisms produced a gain.

We address this attribution gap with an integrated, control-based evaluation framework. Three contributions organize the study: representation and information-content controls across technical, accounting and news inputs; a multi-model accounting-fusion analysis with matched constant shrinkage and raw/calibrated comparisons; and a density-controlled assessment separating publication activity from sentiment content. Technical reconstruction diagnostics, accounting metadata controls and historical-prior comparisons connect the evidence without pooling incompatible cohorts. The empirical contribution shows how interpretations change with the source-specific, temporally matched comparator. This approach complements model benchmarking with a reproducible explanation of what the observed forecast scores can support.

## 2. Integrated Evaluation Methodology

The integrated design uses source-specific controls across four distinct cohorts (Figure 1).

![Integrated evaluation framework](figures/framework.png)

Figure 1. Cohorts and controls; H1/H2 are half-years. Thinning does not ensure independence.

### 2.1. Data, Features and Prediction Task

Yahoo OHLC uses Adj Close/Close adjustment; Volume is unchanged. The 38 baseline features cover returns, averages, volatility and VIX/VXN; 13 additions encode RSI, MACD, averages, Bollinger bands, breakouts, volume, directional movement and QQQ-relative strength.

Accounting values comprise revenue growth, symmetric EPS growth, gross/net/operating margins, operating-cash-flow margin and cash/assets. Backward as-of joins follow two strictly subsequent sessions (five-session sensitivity). Age, seven missingness flags and shared direction augment values (45 training/nine evaluation-used vintages/stock, including carry-in).

News comprises 448 reconstructed Apple Newsroom articles (2023–2025). Five-session windows deduplicate text hashes, aggregating FinBERT tone, direction interaction, presence/log count and four event proportions. Dates map to the next strictly later session (one-/two-session delay sensitivities). Extremes use 2012–2022 five-day **log-return** deciles, −4.33%/+4.98%: 230 eligible 2025 dates, 65 extremes, 22 chronologically thinned dates, not independent trials.

Cₜ/Oₜ denote adjusted close/open; sₜ=sign[log(Cₜ/Cₜ₋₅)] excludes zero preceding returns. Next-open to fifth-close reversal is

`Yₜ = 1{sₜ log(Cₜ₊₅/Oₜ₊₁) < 0}.` (1)

For generic forecasts πᵢ and outcomes yᵢ, Brier loss and positive-favors-candidate benefit are

`BS = N⁻¹Σᵢ(πᵢ−yᵢ)².` (2)

`ΔBS = BS_ref−BS_cand; r(%) = 100ΔBS/BS_ref.` (3)

Gains use 10⁻³ Brier units; percentages use unrounded same-cohort references and imply no trading value.

### 2.2. Models, Fusion and Probability Diagnostics

Models use 60-session histories, flattened for logistic/trees. Table 1 lists selected 51-feature price experts; 38-feature references are separately selected. Neural projection feeds one LSTM layer or genuine Mamba block [7], last-step LayerNorm, dropout 0.1 and a linear head.

Three candidates/model vary tree complexity or neural width/rate (logistic C∈{0.001,0.01,0.1}). AdamW uses decay 0.01, batch 64, binary cross-entropy, clip 1, 24 epochs/patience four; trees use 300 rounds/patience 25. Late fusion combines frozen price probabilities with a current-date 16-feature logistic expert (C=0.01/0.001), not a retrained accounting-aware encoder.

Price expert p, accounting expert f and development-selected weight w define fusion q and matched shrinkage q₀. For n training labels, c=(1+Σᵢyᵢ)/(n+2):

`q = (1−w)p + wf; q₀ = (1−w)p + wc.` (4)

Table 1. Selected price experts (AAPL/TSLA); η: learning rate; λ: L2. Full candidates/selections: Supplement S0.

{{MODEL_TABLE}}

Development selects w∈{0,0.25,0.5,0.75,1}. For L(q,y)=(q−y)², raw gain is alignment minus a deviation penalty:

`L(q₀,y)−L(q,y) = 2w(f−c)(y−q₀)−w²(f−c)².` (5)

In ten bins, vₖ is weight, μₖ mean forecast and ȳₖ outcome rate; ȳ is the overall rate. Define REL=Σvₖ(μₖ−ȳₖ)², RES=Σvₖ(ȳₖ−ȳ)² and UNC=ȳ(1−ȳ):

`BS = REL − RES + UNC + G.` (6)

`G = ΣₖvₖEₖ[(π−μₖ)²−2(π−μₖ)(y−ȳₖ)].` (7)

G (positive or negative) reconciles continuous and bin-mean losses [11,12]. Each market pipeline independently fits ridge Platt calibration (C=1) on 2023 H2, clipping inputs to [10⁻⁶,1−10⁻⁶]:

`q_cal = sigmoid[a logit(q_raw) + b].` (8)

Positive/negative slopes preserve/reverse ordering, apart from clipping-induced ties. News uses current-day features, logistic C∈{0.01,0.1,1}, and 30 parent pseudo-observations/hierarchy level: direction, trend, volatility, then sentiment/event bins. The global prior is add-one-smoothed prevalence. News calibration is identity-regularized/monotone, reusing 2024 selection data.

### 2.3. Development Controls and Statistical Evaluation

Market training: 2012–2022; 2023 H1/H2 stop/calibration; 2024–2025 evaluation, 482 dates/stock. Expanding fits end 2016/2018/2020 H1, stop H2, evaluate 2017–2018/2019–2020/2021–2022. News uses 2023/2024/2025 training, selection/calibration and evaluation.

Development controls fix candidate zero: 24 logistic/36 tree fits, seed 42, on 1,450 forward dates/stock. Zero/duplicate values retain eight metadata features and 66 features/session; price-only has 51. Duplicates reuse seven price variables. Equal width does not ensure equal effective capacity.

Spearman uses 2,768 complete 2012–2022 dates/stock. Three-fold Ridge (alpha=10), with training-only X/Y scaling, reconstructs 13 same-date additions from 38 inputs; R² averages fold scores, not future-RSI forecasts.

Paired daily losses average seeds 42–46; overlapping labels and common shocks preclude independent-date/seed inference. End-of-block 20-session purging, Bartlett HAC [15], calendar-block bootstrap and Holm [16] retain separate technical-eight, fusion-twenty, news-two and development-six families. Primary tests use 9,999 resamples; development/block60 uses 4,999, with 20/120 sensitivities. Cross-stock resampling preserves calendars.

## 3. Results and Analysis

### 3.1. Technical Indicators and Representation

Technical additions lack reliable gains (Table 2). TSLA XGBoost gains 0.09% of reference loss, with its CI crossing zero; sequence estimates are negative. QQQ-only nearly reproduces this gain, separating cross-asset input from stock transformations.

Table 2. Technical ΔBS (10⁻³ Brier units), Holm-eight p. All eight comparisons; full reference scores/CIs: Supplement S1.

{{TECHNICAL_TABLE}}

RSI/deviation correlations are high (0.890/0.880 AAPL/TSLA), but forward Ridge R² differs (0.755/−0.948). Association and temporal reconstruction concern different properties; neither proves conditional redundancy, predictive signal or overfitting.

### 3.2. Fundamental Information, Fusion and Calibration

All ten raw gains favor same-weight shrinkage (Table 3): deviation penalties exceed alignment in every setting. Equation (5) requires useful residual alignment, beyond forecast diversity.

Table 3. Fusion versus same-weight shrinkage; ΔBS in 10⁻³ units; calibrated reference BS. Raw references: Supplement S2. Primary Holm-twenty p=1 throughout; rounded equality need not mean identical forecasts.

{{ALL_FUSION_TABLE}}

![Calibration effects and matched fusion controls](figures/calibration_fusion.png)

Figure 2. AAPL, 482 dates, seed-averaged loss. (a) Four pipelines, local Brier axis; percentages: within-fusion reductions. (b) Benefits versus matched constants and original pointwise 95% block-60 intervals. Squares: raw; circles: calibrated. Within-pipeline CIs unavailable; intervals are not simultaneous.

Calibration reduces raw fusion Brier by 3.63% (LSTM) and {{MAMBA_WITHIN}}% (Mamba), versus 0.40%/0.48% gains over separately calibrated constants (Figure 2). Both benefit intervals cross zero. Different calibrators preclude attributing the larger within-pipeline reductions to accounting information.

Calibrated logistic/tree and all TSLA gains remain negative; identical TSLA rows select accounting alone (w=1). LSTM mean AUC remains 0.583; Mamba falls from 0.573 to 0.550 despite lower Brier. Seed 46 has slope −0.160, reversing its ranking. Reduced dispersion and reliability diagnostics support sensitivity to probability processing rather than uniformly better event ordering.



Table 4. Development ΔBS (10⁻³ units); zero/duplicate controls retain metadata/width. Minimum Holm-six p: logistic 0.105, trees 0.4032. Full CIs: Supplement S3.

{{MATCHED_TABLE}}

Logistic effects are more negative than the small tree effects; no corrected positive content advantage emerges. Architecture, estimation and quarterly/five-day frequency mismatch remain possible, unisolated explanations.

Allocation gains +5.726 only at 2017–2018 initialization (Holm-six/twelve p=0.0240/0.0480); later choices coincide; block120 p=0.0744. Fixed accounting scores lower over full development for both stocks (Supplement S4).

Secondary direct-up fusion selects accounting alone and does not beat fixed probability 0.5 (Supplement S4); component-relative gains need not establish complementarity.

### 3.3. News Density and Sentiment

Table 5. Nine calibrated methods, identical 65 Apple extreme dates (2025). Lower Brier/log loss and higher AUC are preferable.

{{NEWS_TABLE}}

On 65 events (Table 5), density adds +21.825 versus sentiment's +0.744 (10⁻³ Brier): {{NEWS_SHARE}}% of total gain precedes sentiment, descriptively. Primary uncertainty remains (Holm-two p=0.1512; CI [−2.035,47.736]); extra sentiment has secondary p=0.8564. Event features worsen loss (primary p=0.3445).



Hierarchical sentiment gains +6.702 (secondary p=0.028), but delays yield p=0.1894/0.3714. The global prior has lowest Brier despite hierarchy's higher AUC. Density strata contain 6/30/29 dates; zero retained articles does not establish market-news absence or measure investor attention.

**Cross-experiment synthesis.** Representation/QQQ controls separate transformations from cross-asset inputs; metadata controls separate accounting content from input expansion; matched constants test forecasts against contraction. Density/prior controls test tone beyond publication activity and average probabilities. Stronger references narrow gains or retain uncertainty, without pooling cohort scores, labels or correction families.

## 4. Discussion

Technical indicators reorganize histories already represented by returns, volatility and averages. RSI correlation documents association; forward reconstruction tests its temporal transfer. Neither alone establishes conditional predictive value. QQQ controls separate added market input from alternative coordinates of a stock's history.

Quarterly accounting data differ in frequency from five-day targets. Carry-forward adds rows without independent business updates. Retaining age/missingness in matched controls separates release metadata from numerical content. Frequency mismatch is financially plausible but unisolated; logistic/tree differences also leave estimation sensitivity as an alternative explanation.

Probability processing provides more direct diagnostic evidence. Equation (5) links realized raw fusion losses to insufficient residual alignment relative to added deviations. Separate calibration can contract dispersion and improve reliability while preserving, or reversing, ranking. Figure2 therefore contrasts two different questions: whether a pipeline benefits from recalibration, and whether its varying expert adds value over an equally weighted constant. Smaller Brier loss cannot answer both. AUC, reliability/resolution and the selected fusion weight provide necessary complementary information.

Corporate publication activity is likewise distinct from emotional language and measured attention. Search-based attention research [17] motivates separate measurement; this study tests neither attention, liquidity nor trading mechanisms. Future news comparisons should establish density-only and historical-prior baselines before sentiment attribution. More generally, representations, metadata controls, matched constants and calibration rules should be fixed before evaluation, with raw/calibrated probabilities and discrimination reported jointly.

Limits include two selected stocks, repeatedly explored 2024–2025, overlapping labels, few independent updates/events, incomplete historical content/arrival evidence and local multiplicity correction. Broader stocks, authenticated point-in-time availability and genuinely unseen validation are needed to test external validity.

## 5. Conclusions

The contribution is an integrated evaluation design for diagnosing apparent gains, rather than a new forecasting algorithm. Technical representation, accounting content and news sentiment require different controls, but share the need to separate information from estimation and probability processing. Matched constants reveal the difficulty of attributing fusion benefits; calibration can improve loss without better event ordering; publication density changes the interpretation of sentiment augmentation. These exploratory comparisons support more informative baseline design and transparent reporting of raw and calibrated forecasts. Reproducible, source-specific controls provide a stronger foundation for future independent evaluation than an isolated improvement over a weak reference model.

## Back Matter

Author Contributions: Conceptualization, methodology, software, validation, formal analysis, investigation, resources, data curation, writing—original draft preparation, and visualization, H.-H.H. (Hsieh Hao-Hsuan); writing—review and editing, supervision, project administration, and funding acquisition, J.-J.D. (Jian-Jiun Ding).

Funding: This research was funded by the National Science and Technology Council, Taiwan, under the contract of NSTC 114-2221-E-002-122-MY2.

Institutional Review Board Statement: Not applicable.

Informed Consent Statement: Not applicable.

Data Availability Statement: No new data were created for this manuscript revision. Code, aggregate results, scientific evidence commit {{EVIDENCE_COMMIT}}, manuscript source and supplementary index are available in the [research repository](https://github.com/yoyocar2333/financial-sequence-benchmark). Aggregate replay excludes restricted raw data and weights.

Conflicts of Interest: The authors declare no conflicts of interest.

Acknowledgments: OpenAI Codex assisted source audits, code, drafting and formatting; authors are responsible for reviewing and approving the final manuscript.

## References

{{REFERENCES}}
