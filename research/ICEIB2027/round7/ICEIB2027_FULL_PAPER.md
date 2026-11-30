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

Figure 1 integrates source-specific controls and four distinct evaluation cohorts; the sources are not jointly trained.

![Integrated evaluation framework](figures/framework.png)

Figure 1. Cohorts and controls; H1/H2 are half-years. Thinning does not ensure independence.

### 2.1. Data, Features and Prediction Task

Yahoo OHLC prices use Adj Close/Close adjustment; Volume is unchanged. The 38 price-based features cover multi-scale returns, averages, volatility and VIX/VXN. Thirteen additions encode RSI, MACD, averages, Bollinger bands, breakouts, volume, directional movement and QQQ-relative strength.

Issuer reports supply revenue and symmetric EPS growth, gross/net/operating margins, operating-cash-flow margin and cash/assets. As-of features carry each vintage forward after two sessions (five-session sensitivity), retaining age and missingness. Each stock contributes 45 training and nine evaluation-used vintages, including carry-in reports.

For 448 reconstructed Apple Newsroom articles, five-session windows deduplicate hashes and aggregate FinBERT tone, direction interaction, presence/log count and four event proportions. Publication dates map to the next strictly later session, with extra one-/two-session delay tests. Frozen five-day-return deciles define extremes (Supplement). Figure 1 distinguishes eligible, extreme and chronologically thinned dates.

Cₜ/Oₜ denote adjusted close/open; sₜ=sign[log(Cₜ/Cₜ₋₅)] excludes zero returns. Next-open to fifth-close reversal is

`Yₜ = 1{sₜ log(Cₜ₊₅/Oₜ₊₁) < 0}.` (1)

For generic forecasts πᵢ and outcomes yᵢ, positive-favors-candidate benefit is defined by

`BS = N⁻¹Σᵢ(πᵢ−yᵢ)².` (2)

`ΔBS = BS_ref−BS_cand; r(%) = 100ΔBS/BS_ref.` (3)

Gains use 10⁻³ Brier units; percentages use unrounded same-cohort references and imply no trading value.

### 2.2. Fusion and Probability Diagnostics

Price expert p, accounting expert f and development-selected weight w define fusion q and matched shrinkage q₀. For n training labels, c=(1+Σᵢyᵢ)/(n+2):

`q = (1−w)p + wf; q₀ = (1−w)p + wc.` (4)

For L(q,y)=(q−y)², raw benefit equals residual alignment minus a deviation penalty:

`L(q₀,y)−L(q,y) = 2w(f−c)(y−q₀)−w²(f−c)².` (5)

In ten bins, vₖ is weight, μₖ mean forecast and ȳₖ outcome rate; ȳ is the overall rate. Define REL=Σvₖ(μₖ−ȳₖ)², RES=Σvₖ(ȳₖ−ȳ)² and UNC=ȳ(1−ȳ):

`BS = REL − RES + UNC + G.` (6)

`G = ΣₖvₖEₖ[(π−μₖ)²−2(π−μₖ)(y−ȳₖ)].` (7)

G (positive or negative) reconciles continuous and bin-mean losses [11,12]. Each market pipeline fits separate ridge Platt calibration (C=1) on 2023 H2, clipping inputs to [10⁻⁶,1−10⁻⁶]:

`q_cal = sigmoid[a logit(q_raw) + b].` (8)

Positive/negative slopes preserve/reverse ordering, apart from clipping-induced ties. Equation (5) concerns raw mixtures only. News uses identity-regularized monotone calibration on 2024.

### 2.3. Development Controls and Statistical Evaluation

Models use 60 sessions, flattened for logistic/trees. Three candidates use expanding fits through 2016/2018/2020 H1, respective H2 stopping, and 2017–2018/2019–2020/2021–2022 evaluation. Neural AdamW uses batch 64, ≤24 epochs/patience four; trees use ≤300 rounds/patience 25. Seeds 42–46 assess stability; block ends have 20-session purging.

Matched controls inherit fixed configurations: 24 logistic/36 tree fits, without re-search. Zero/duplicated values retain width and metadata. Spearman/forward Ridge (alpha=10) use training-only scaling. HAC [15], calendar-block bootstrap and Holm [16] preserve separate technical-eight, fusion-twenty, news-two and development-six families: 9,999 primary resamples, 4,999 development/block-60. Seed losses average by date; full intervals/sensitivities are supplementary.

## 3. Results and Analysis

**3.1. Technical Indicators and Representation.** Technical gains are unreliable (Table 1). TSLA XGBoost gains 0.09% with a CI spanning zero; sequence estimates are negative. QQQ-only augmentation nearly reproduces this small gain, separating cross-asset input from stock-derived transforms.

Table 1. Technical ΔBS (10⁻³ Brier units), Holm-eight p; full scores/CIs: Supplement S1.

| Model | AAPL ΔBS | AAPL p | TSLA ΔBS | TSLA p |
| --- | --- | --- | --- | --- |
| XGBoost | −0.420 | 0.9952 | +0.235 | 1.0000 |
| LightGBM | −0.020 | 1.0000 | −0.033 | 1.0000 |
| LSTM | −1.643 | 1.0000 | −0.009 | 1.0000 |
| Mamba | −3.616 | 1.0000 | −0.506 | 1.0000 |

RSI/deviation correlation is high (0.890/0.880 AAPL/TSLA), yet forward Ridge R² varies (0.755/−0.948). Association can coexist with unstable reconstruction. Existing trend/volatility summaries suggest overlap; neither diagnostic establishes conditional redundancy, extra signal or overfitting.

**3.2. Fundamental Information, Fusion and Calibration.** All ten raw fusions lose to matched shrinkage (Table 2). In every algebra diagnostic, accounting deviations incur more loss than their alignment offsets. Equation (5) explains why diversity alone is insufficient.

Table 2. Fusion vs. same-weight shrinkage. ΔBS in 10⁻³ units; Ref. BS is calibrated. Raw references: Supplement Table S2. Holm-twenty p=1 throughout; rounded scores need not imply identical forecasts.

| Price expert | AAPL ref. BS | Raw ΔBS | Cal. ΔBS | TSLA ref. BS | Raw ΔBS | Cal. ΔBS |
| --- | --- | --- | --- | --- | --- | --- |
| Logistic | 0.2493 | −4.719 | −0.502 | 0.2501 | −3.343 | −0.530 |
| XGBoost | 0.2496 | −1.779 | −0.476 | 0.2501 | −2.250 | −0.470 |
| LightGBM | 0.2494 | −1.598 | −0.311 | 0.2501 | −3.343 | −0.530 |
| LSTM | 0.2479 | −2.834 | +0.980 | 0.2502 | −2.586 | −0.506 |
| Mamba | 0.2488 | −2.919 | +1.198 | 0.2501 | −3.343 | −0.530 |

**Two comparisons.** AAPL LSTM fusion BS falls from 0.2562 raw to 0.2469 calibrated: **3.63% within-pipeline reduction**. Calibrated constant BS 0.2479 versus fusion 0.2469 yields only **0.40% beyond-control reduction**. Mamba yields 0.48%. Their block-60 CIs (10⁻³ units) are [−1.351,3.419]/[−0.735,3.321]. Separately fitted calibrators preclude causal accounting-content attribution.

Calibrated logistic/tree and all TSLA gains remain negative; identical TSLA rows select accounting alone (w=1). LSTM mean AUC stays 0.583; Mamba falls from 0.573 to 0.550 despite lower loss. Seed 46 has slope −0.160 and reversed ranking. Dispersion and reliability diagnostics support probability-processing sensitivity, not better ordering.

**Content controls.** Fixed-config logistic gains against zero values, duplicated prices and price-only are negative; XGBoost/LightGBM effects are nearer zero (Supplement Table S3). No corrected positive advantage emerges. Quarterly updates may mismatch five-day reversals: carry-forward adds rows, not independent reports. Metadata controls do not isolate this mechanism.

Sequential fusion gains +5.726 (10⁻³ units) over prior-selected experts, entirely in 2017–2018 initialization (Holm-six p=0.0240; combined-twelve p=0.0480). Later selections coincide; block-120 p=0.0744. The effect is not sustained complementarity.

**3.3. News Density and Sentiment.** Publication density accounts descriptively for 96.7% of the observed price-to-sentiment point gain. Logistic price-only BS 0.3183 falls to 0.2965 with density and 0.2957 with sentiment. The respective gains are +21.825 and +0.744 in 10⁻³ units. Their sum has primary Holm-two p=0.1512 and CI [−2.035,47.736]; the extra sentiment comparison has secondary p=0.8564. Event features worsen loss by 1.248 in the same units (primary p=0.3445).

Hierarchical sentiment's +6.702 gain over its price control has secondary p=0.028, but one-/two-session delays raise p to 0.1894/0.3714. Its BS 0.2590 still exceeds the historical prior's 0.2565. Density strata contain only 6/30/29 event dates; zero retained articles is not evidence of no market news. Apple Newsroom counts measure corporate publication activity, not investor attention. The score ratio is descriptive, not causal attribution.

**Synthesis.** Across cohorts, representation, shrinkage and density controls leave uncertain or unfavorable gains; scores and statistical families remain separate.

## 4. Discussion

Raw alignment deficits and calibration/ranking divergence directly support probability-processing sensitivity. Technical overlap and quarterly-update mismatch remain unisolated explanations for weak augmentation. Cross-model differences motivate estimation-stability tests rather than architectural claims.

Publication counts measure corporate information supply; attention studies use behavior such as search activity [17]. Attention, trading and liquidity mechanisms remain untested here, requiring density controls before sentiment attribution.

Future designs should preregister these source-specific controls. Limitations include two selected stocks, repeatedly explored 2024–2025, overlapping labels, few independent reports/events, incomplete historical content/arrival evidence and local multiplicity correction. External validity requires verified availability, broader stocks and genuinely unseen data.

## 5. Conclusions

The contribution is an integrated evaluation design for diagnosing apparent gains, rather than a new forecasting algorithm. Technical representation, accounting content and news sentiment require different controls, but share the need to separate information from estimation and probability processing. Matched constants reveal the difficulty of attributing fusion benefits; calibration can improve loss without better event ordering; publication density changes the interpretation of sentiment augmentation. These exploratory comparisons support more informative baseline design and transparent reporting of raw and calibrated forecasts. Reproducible, source-specific controls provide a stronger foundation for future independent evaluation than an isolated improvement over a weak reference model.

## Back Matter

Author Contributions: Conceptualization, methodology, software, validation, formal analysis, investigation, resources, data curation, writing—original draft preparation, and visualization, H.-H.H. (Hsieh Hao-Hsuan); writing—review and editing, supervision, project administration, and funding acquisition, J.-J.D. (Jian-Jiun Ding).

Funding: This research was funded by the National Science and Technology Council, Taiwan, under the contract of NSTC 114-2221-E-002-122-MY2.

Institutional Review Board Statement: Not applicable.

Informed Consent Statement: Not applicable.

Data Availability Statement: No new data were created for this manuscript revision. Code, aggregate results, scientific evidence commit 6f29a9f8375b21ac2894878aa424f12b8d6fa138, manuscript source and supplementary index are available in the [research repository](https://github.com/yoyocar2333/financial-sequence-benchmark/tree/research/iceib2027-readability-r2-20261123/research/ICEIB2027/round7). Aggregate replay excludes restricted raw data and weights.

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
