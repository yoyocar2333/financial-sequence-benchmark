# Diagnosing apparent predictive gains in financial machine learning

Hsieh Hao-Hsuan and Jian-Jiun Ding *

Graduate Institute of Communication Engineering, National Taiwan University, Taipei 106319, Taiwan;

* correspondence: jjding@ntu.edu.tw; Tel.: +886-3-33669652

† 7th International Conference on Electronic Communications, Internet of Things and Big Data 2027 (ICEIB 2027). April 23-25, 2027, Tamkang University

## Abstract

Financial machine learning combines technical indicators, accounting information and news, yet better scores may reflect feature representation or probability processing rather than new predictive information. We present an integrated evaluation framework for five-day stock reversals, using matched representations, constant probability shrinkage and calibration diagnostics. Apple and Tesla experiments compare logistic regression, XGBoost, LightGBM, LSTM and Mamba; a separate Apple news cohort controls sentiment for publication density. Technical indicators show no statistically reliable improvement over existing price-based representations. All ten raw accounting-fusion settings underperform same-weight constant shrinkage. After calibration, favorable estimates occur only in two Apple sequence configurations, amounting to less than 0.5% of reference Brier loss and remaining statistically uncertain. In the news cohort, approximately 97% of the observed price-to-sentiment point improvement appears when publication density is added; additional sentiment improvement is small, and the overall comparison remains uncertain. A historical-probability baseline also has lower loss than the hierarchical sentiment model. These exploratory findings show how source-specific controls change the interpretation of apparent gains. The framework connects representation, information-content and probability-processing comparisons without pooling incompatible cohorts, providing a reproducible basis for evaluating incremental predictive value.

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

Frozen AAPL/TSLA Yahoo OHLC uses Adj Close/Close adjustment, unchanged Volume. The 38 baseline features cover returns, averages, volatility and VIX/VXN; 13 additions encode RSI, MACD, averages, Bollinger bands, breakouts, volume, directional movement and cross-asset QQQ-relative strength.

Accounting values comprise revenue growth, symmetric EPS growth, gross/net/operating margins, operating-cash-flow margin and cash/assets. Backward as-of joins follow two strictly subsequent sessions (five-session sensitivity). Age, seven missingness flags and shared direction augment values (45 training/nine evaluation-used vintages/stock, including carry-in).

News comprises 448 reconstructed Apple Newsroom articles (2023–2025). Five-session windows deduplicate text hashes, aggregating FinBERT tone, direction interaction, presence/log count and four event proportions. Dates map to the next strictly later session (one-/two-session delay sensitivities). Extremes use 2012–2022 five-day **log-return** deciles, −4.33%/+4.98%: 230 eligible 2025 dates, 65 extremes, 22 chronologically thinned dates, not independent trials.

Cₜ/Oₜ denote adjusted close/open; sₜ=sign[log(Cₜ/Cₜ₋₅)] excludes zero preceding returns. Next-open to fifth-close reversal is

`Yₜ = 1{sₜ log(Cₜ₊₅/Oₜ₊₁) < 0}.` (1)

For generic forecasts πᵢ and outcomes yᵢ, Brier loss and positive-favors-candidate benefit are

`BS = N⁻¹Σᵢ(πᵢ−yᵢ)².` (2)

`ΔBS = BS_ref−BS_cand; r(%) = 100ΔBS/BS_ref.` (3)

Gains use 10⁻³ Brier units; percentages use unrounded same-cohort references and imply no trading value.

### 2.2. Models, Fusion and Probability Diagnostics

Market inputs are 60-session histories, flattened for logistic regression/trees. Table 1 gives selected 51-feature price experts; 38-feature references have separate selections. Neural inputs pass through projection, one encoder, last-step LayerNorm, dropout 0.1 and a linear probability head; Mamba is genuine [7].

Three development candidates/model vary tree complexity or neural width/rate; logistic C∈{0.001,0.01,0.1}. Neural AdamW uses weight decay 0.01, batch 64, binary cross-entropy, gradient clipping 1, at most 24 epochs/patience four; trees use 300 rounds/patience 25. Late fusion reuses frozen price probabilities and a current-date 16-feature logistic accounting expert (C=0.01/0.001), not an accounting-aware neural encoder.

Price expert p, accounting expert f and development-selected weight w define fusion q and matched shrinkage q₀. For n training labels, c=(1+Σᵢyᵢ)/(n+2):

`q = (1−w)p + wf; q₀ = (1−w)p + wc.` (4)

Table 1. Selected price experts, AAPL/TSLA order; η: learning rate, λ: L2 regularization. Full candidates/selections: Supplement S0.

| Model | Selected architecture / settings: AAPL / TSLA |
| --- | --- |
| Logistic | L2; C 0.001 / 0.001; lbfgs, 500 iterations |
| XGBoost | Histogram trees; depth 3; child weight 30; λ 20; η 0.03 (both) |
| LightGBM | Leaf-wise; leaves 8 / 16; child size 60 / 80; λ 20 / 40; η 0.03 / 0.02; no depth cap |
| LSTM | One layer; width 32 / 32; η 0.0003 / 0.001 |
| Mamba | One block; width 32 / 64; η 0.0003; state 16, convolution 4, expansion 2 |

Development selects w∈{0,0.25,0.5,0.75,1}. For L(q,y)=(q−y)², raw gain is alignment minus a deviation penalty:

`L(q₀,y)−L(q,y) = 2w(f−c)(y−q₀)−w²(f−c)².` (5)

In ten bins, vₖ is weight, μₖ mean forecast and ȳₖ outcome rate; ȳ is the overall rate. Define REL=Σvₖ(μₖ−ȳₖ)², RES=Σvₖ(ȳₖ−ȳ)² and UNC=ȳ(1−ȳ):

`BS = REL − RES + UNC + G.` (6)

`G = ΣₖvₖEₖ[(π−μₖ)²−2(π−μₖ)(y−ȳₖ)].` (7)

G (positive or negative) reconciles continuous and bin-mean losses [11,12]. Each market pipeline independently fits ridge Platt calibration (C=1) on 2023 H2, clipping inputs to [10⁻⁶,1−10⁻⁶]:

`q_cal = sigmoid[a logit(q_raw) + b].` (8)

Positive/negative slopes preserve/reverse ordering, apart from clipping-induced ties. News uses current-day features, logistic C∈{0.01,0.1,1}, and 30 parent pseudo-observations/hierarchy level: direction, trend, volatility, then sentiment/event bins. The global prior is add-one-smoothed prevalence. News calibration is identity-regularized/monotone, reusing 2024 selection data.

### 2.3. Development Controls and Statistical Evaluation

Market training uses 2012–2022, 2023 H1/H2 stopping/calibration and 2024–2025 evaluation (482 dates/stock). Expanding selection folds fit through 2016/2018/2020 H1, stop H2, evaluate 2017–2018/2019–2020/2021–2022. News uses 2023/2024/2025 training, selection/calibration and evaluation.

Development controls fix candidate zero: 24 logistic/36 tree fits, seed 42, on 1,450 forward dates/stock. Zero/duplicate values retain eight metadata features and 66 features/session; price-only has 51. Duplicates reuse seven price variables. Equal width does not ensure equal effective capacity.

Spearman diagnostics use 2,768 complete 2012–2022 dates/stock. Three-fold forward Ridge (alpha=10) reconstructs 13 same-date additions from 38 features, with training-only input/target scaling. R² averages per-fold scores: temporal reconstruction transfer, not future-RSI forecasting.

Paired daily losses average seeds 42–46; overlapping labels and common shocks preclude independent-date/seed inference. End-of-block 20-session purging, Bartlett HAC [15], calendar-block bootstrap and Holm [16] retain separate technical-eight, fusion-twenty, news-two and development-six families. Primary tests use 9,999 resamples; development/block60 uses 4,999, with 20/120 sensitivities. Cross-stock resampling preserves calendars.

## 3. Results and Analysis

### 3.1. Technical Indicators and Representation

Technical additions do not establish reliable improvement (Table 2). TSLA XGBoost gains only 0.09% of reference loss, with a CI spanning zero; sequence estimates are negative. QQQ-only augmentation nearly reproduces that small gain, separating cross-asset input from stock-derived transformations.

Table 2. Technical ΔBS (10⁻³ Brier units), Holm-eight p. All eight comparisons; full reference scores/CIs: Supplement S1.

| Model | AAPL ΔBS | AAPL p | TSLA ΔBS | TSLA p |
| --- | --- | --- | --- | --- |
| XGBoost | −0.420 | 0.9952 | +0.235 | 1.0000 |
| LightGBM | −0.020 | 1.0000 | −0.033 | 1.0000 |
| LSTM | −1.643 | 1.0000 | −0.009 | 1.0000 |
| Mamba | −3.616 | 1.0000 | −0.506 | 1.0000 |

RSI/deviation correlations are high (0.890/0.880 AAPL/TSLA), yet mean forward Ridge R² differs (0.755/−0.948). Strong association and unstable temporal reconstruction concern different properties. Existing trend/volatility summaries suggest overlap, but neither diagnostic establishes conditional redundancy, extra predictive signal or overfitting.

### 3.2. Fundamental Information, Fusion and Calibration

All ten raw point gains favor same-weight shrinkage (Table 3). Existing algebra diagnostics show that accounting deviations incur more loss than their alignment offsets in every setting. Equation (5) explains why a varying expert needs useful residual alignment rather than diversity alone.

Table 3. Fusion vs. same-weight shrinkage. ΔBS in 10⁻³ units; reference BS is calibrated. Raw references: Supplement S2. Primary Holm-twenty p=1 throughout; rounded scores need not imply identical forecasts.

| Price expert | AAPL ref. BS | Raw ΔBS | Cal. ΔBS | TSLA ref. BS | Raw ΔBS | Cal. ΔBS |
| --- | --- | --- | --- | --- | --- | --- |
| Logistic | 0.2493 | −4.719 | −0.502 | 0.2501 | −3.343 | −0.530 |
| XGBoost | 0.2496 | −1.779 | −0.476 | 0.2501 | −2.250 | −0.470 |
| LightGBM | 0.2494 | −1.598 | −0.311 | 0.2501 | −3.343 | −0.530 |
| LSTM | 0.2479 | −2.834 | +0.980 | 0.2502 | −2.586 | −0.506 |
| Mamba | 0.2488 | −2.919 | +1.198 | 0.2501 | −3.343 | −0.530 |

LSTM fusion reduces raw Brier by 3.63% through calibration, but gains only 0.40% beyond its separately calibrated constant; Mamba gives 3.68% versus 0.48% (Figure 2). Both calibrated benefit intervals cross zero. The larger within-pipeline reduction does not identify accounting-information value: candidate/control use different calibrators.

Calibrated logistic/tree and all TSLA gains remain negative; identical TSLA rows select accounting alone (w=1). LSTM mean AUC remains 0.583; Mamba falls from 0.573 to 0.550 despite lower Brier. Seed 46 has slope −0.160, reversing its ranking. Reduced dispersion and reliability diagnostics support sensitivity to probability processing rather than uniformly better event ordering.

![Calibration effects and matched fusion controls](figures/calibration_fusion.png)

Figure 2. AAPL, 482 dates, seed-averaged losses. (a) Four pipelines, local Brier range. (b) Fusion versus matched constants; positive favors fusion. Bars: original pointwise 95% block-60 intervals, not simultaneous intervals. Within-pipeline reductions lack CIs.

Table 4. Development ΔBS (10⁻³ units); zero/duplicate controls retain metadata/width. Minimum Holm-six p: logistic 0.105, trees 0.4032. Full CIs: Supplement S3.

| Reference control | Logistic | XGBoost | LightGBM |
| --- | --- | --- | --- |
| Zero values | −7.655 | −0.332 | +0.149 |
| Duplicated prices | −6.319 | +0.095 | −1.027 |
| Price-only | −23.083 | +0.157 | −0.308 |

Logistic effects are more negative than the small tree effects; no corrected positive content advantage emerges. Architecture, estimation and quarterly/five-day frequency mismatch remain possible, unisolated explanations.

Allocation gains +5.726 only at 2017–2018 initialization (Holm-six/twelve p=0.0240/0.0480); later choices coincide; block120 p=0.0744. Fixed accounting scores lower over full development for both stocks (Supplement S4).

Secondary direct-up fusion selects accounting alone and does not beat fixed probability 0.5 (Supplement S4); component-relative gains need not establish complementarity.

### 3.3. News Density and Sentiment

On 65 events (Table 5), density adds +21.825 versus sentiment's +0.744 (10⁻³ Brier): 96.7% of total gain precedes sentiment, descriptively. Primary uncertainty remains (Holm-two p=0.1512; CI [−2.035,47.736]); extra sentiment has secondary p=0.8564. Event features worsen loss (primary p=0.3445).

Table 5. Nine calibrated methods, identical 65 Apple extreme dates (2025). Lower Brier/log loss and higher AUC are preferable.

| Model / information | Brier | Log loss | AUC |
| --- | --- | --- | --- |
| Logistic: price | 0.3183 | 0.8417 | 0.394 |
| + publication density | 0.2965 | 0.7900 | 0.476 |
| + density + sentiment | 0.2957 | 0.7889 | 0.534 |
| + density + sentiment + events | 0.2970 | 0.7915 | 0.532 |
| Hierarchical: price | 0.2657 | 0.7251 | 0.522 |
| Hierarchical: sentiment | 0.2590 | 0.7116 | 0.587 |
| Hierarchical: events | 0.2571 | 0.7078 | 0.576 |
| Global historical prior | 0.2565 | 0.7061 | 0.500 |
| Extreme-event historical prior | 0.2777 | 0.7490 | 0.500 |

Hierarchical sentiment gains +6.702 over hierarchical price (secondary p=0.028), but delays yield p=0.1894/0.3714. The global prior's Brier remains lowest, despite hierarchy's higher AUC. Density strata have 6/30/29 dates; zero retained articles does not establish market-news absence. These counts measure corporate publication activity, not investor attention.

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

Data Availability Statement: No new data were created for this manuscript revision. Code, aggregate results, scientific evidence commit 6f29a9f8375b21ac2894878aa424f12b8d6fa138, manuscript source and supplementary index are available in the [research repository](https://github.com/yoyocar2333/financial-sequence-benchmark). Aggregate replay excludes restricted raw data and weights.

Conflicts of Interest: The authors declare no conflicts of interest.

Acknowledgments: OpenAI Codex assisted source audits, code, drafting and formatting; authors are responsible for reviewing and approving the final manuscript.

## References

1. Gu, S.; Kelly, B.; Xiu, D. Empirical Asset Pricing via Machine Learning. Rev. Financ. Stud. 2020, 33, 2223-2273.

2. Lo, A.W.; Mamaysky, H.; Wang, J. Foundations of Technical Analysis: Computational Algorithms, Statistical Inference, and Empirical Implementation. J. Finance 2000, 55, 1705-1765.

3. Xu, Y.; Cohen, S.B. Stock Movement Prediction from Tweets and Historical Prices. Proc. ACL (Vol. 1: Long Papers) 2018, 1970-1979.

4. Chen, T.; Guestrin, C. XGBoost: A Scalable Tree Boosting System. Proc. KDD 2016, 785–794.

5. Ke, G.; Meng, Q.; Finley, T.; Wang, T.; Chen, W.; Ma, W.; Ye, Q.; Liu, T.-Y. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. Adv. Neural Inf. Process. Syst. 2017, 30, 3146–3154.

6. Hochreiter, S.; Schmidhuber, J. Long Short-Term Memory. Neural Comput. 1997, 9, 1735–1780.

7. Gu, A.; Dao, T. Mamba: Linear-Time Sequence Modeling with Selective State Spaces. arXiv:2312.00752, 2023.

8. Dogu Araci FinBERT: Financial Sentiment Analysis with Pre-trained Language Models. arXiv preprint arXiv:1908.10063 2019.

9. Bates, J.M.; Granger, C.W.J. The Combination of Forecasts. J. Oper. Res. Soc. 1969, 20, 451-468.

10. Ranjan, R.; Gneiting, T. Combining Probability Forecasts. J. R. Stat. Soc. B 2010, 72, 71-91.

11. Bröcker, J. Some Remarks on the Reliability of Categorical Probability Forecasts. Mon. Weather Rev. 2008, 136, 4488-4502.

12. Dimitriadis, T.; Gneiting, T.; Jordan, A.I. Stable reliability diagrams for probabilistic classifiers. Proc. Natl. Acad. Sci. USA 2021, 118.

13. Glasserman, P.; Lin, C. Assessing Look-Ahead Bias in Stock Return Predictions Generated By GPT Sentiment Analysis. arXiv preprint arXiv:2309.17322 2023.

14. Gneiting, T.; Raftery, A.E. Strictly Proper Scoring Rules, Prediction, and Estimation. J. Am. Stat. Assoc. 2007, 102, 359-378.

15. Newey, W.K.; West, K.D. A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 1987, 55, 703.

16. Holm, S. A Simple Sequentially Rejective Multiple Test Procedure. Scand. J. Stat. 1979, 6, 65–70.

17. Da, Z.; Engelberg, J.; Gao, P. In Search of Attention. J. Finance 2011, 66, 1461–1499.
