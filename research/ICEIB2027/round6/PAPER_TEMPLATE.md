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

Figure 1 combines representation, shrinkage and calibration controls with information-content controls retaining accounting metadata or news density. These diagnose separate cohorts, not a joint three-source model.

![Integrated evaluation framework](figures/framework.png)

Figure 1. Separate cohorts share an evaluation logic, not a multimodal training dataset.

### 2.1. Data, Features and Prediction Task

Frozen AAPL/TSLA Yahoo data adjust Open, High, Low and Close by Adj Close/Close; Volume is unchanged. The 38 price-based features summarize averages, volatility, VIX/VXN and multi-scale trends. Thirteen additions encode moving averages, RSI, MACD, Bollinger bands, volume-confirmed breakouts, directional movement and QQQ-relative strength, giving 51 price-based features.

Issuer releases supply revenue growth, symmetric EPS growth, gross, net and operating margins, operating-cash-flow margin and cash/assets. Daily as-of features carry vintages forward after two sessions (five-session sensitivity), with age and missingness. Limited quarterly updates motivate a compact logistic expert.

News uses 448 reconstructed Apple Newsroom articles (2023–2025). Five-session windows deduplicate hashes and average FinBERT tone (positive minus negative), its preceding-direction interaction, presence and log count; four event proportions extend them. Publication dates map to the next strictly later session, with one-/two-session delay tests. Extreme events use 2012–2022 five-day log-return deciles (≤−4.327495%, ≥4.976202%): 65 evaluation events, 42 reversals and 22 after chronological five-session thinning.

Let sₜ=sign[log(Cₜ/Cₜ₋₅)], excluding zero directions. With next-open entry and fifth-close exit,

`Yₜ = 1{sₜ log(Cₜ₊₅/Oₜ₊₁) < 0}.` (1)

For probabilities pᵢ and outcomes yᵢ, Brier loss and positive-favors-candidate benefit are

`BS = N⁻¹Σᵢ(pᵢ−yᵢ)².` (2)

`ΔBS = BS_ref−BS_cand; r(%) = 100ΔBS/BS_ref.` (3)

Market training: 2012–2022; stopping/calibration: 2023 H1/H2; evaluation: 2024–2025 (482 dates/stock). News training, selection/calibration and evaluation use 2023/2024/2025 (224/232/230 dates). Cohort scores remain separate.

### 2.2. Fusion and Probability Diagnostics

Price expert p, accounting expert f, training constant c and development-selected weight w define fusion and matched contraction:

`q = (1−w)p + wf; q₀ = (1−w)p + wc.` (4)

With L(q,y)=(q−y)², raw-mixture benefit separates residual alignment and a deviation penalty:

`L(q₀,y)−L(q,y) = 2w(f−c)(y−q₀)−w²(f−c)².` (5)

For ten bins, vₖ, μₖ, oₖ denote weight, mean forecast and outcome rate; o is the overall rate and Eₖ a bin mean. Define REL=Σvₖ(μₖ−oₖ)², RES=Σvₖ(oₖ−o)² and UNC=o(1−o):

`BS = REL − RES + UNC + G.` (6)

`G = ΣₖvₖEₖ[(p−μₖ)²−2(p−μₖ)(y−oₖ)].` (7)

G reconciles continuous and bin-mean losses [11,12]. Each market pipeline uses separate ridge Platt calibration (C=1), clipping probabilities before logit:

`q_cal = sigmoid[a logit(q_raw) + b].` (8)

Positive slopes preserve single-seed ROC-AUC; negative slopes reverse ranking. Equation (5) applies to raw mixtures, not separately calibrated pipelines. News uses identity-regularized monotone calibration.

### 2.3. Development Controls and Statistical Evaluation

Models share 60 sessions, flattened for logistic/tree inputs. Three candidates use three expanding folds (2017–2022; 1,450 dates/stock). Neural AdamW uses batch 64, ≤24 epochs, patience four; trees use ≤300 rounds, patience 25. Seeds 42–46 measure stability; labels have 20-session purging.

Zero-value and duplicated-price controls preserve width and metadata. Spearman and forward Ridge (alpha=10) use training-only scaling. Paired HAC [15], calendar-block bootstrap and Holm [16] retain separate technical-eight, fusion-twenty, news-two and development-six families: 9,999 primary resamples, 4,999 for development/block 60. Seed losses are averaged by date. Configurations and sensitivities are supplementary.

## 3. Results and Analysis

**Technical representation.** None of eight primary contrasts establishes corrected benefit (Table 1). Tree differences are small; sequence-model point gains are negative. TSLA XGBoost gains 0.000235 (0.094%), CI[−0.000378,0.000837], almost reproduced by QQQ-only augmentation. RSI and standardized price deviation correlate 0.890/0.880 across AAPL/TSLA, yet forward Ridge R² is 0.755/−0.948. Association and unstable reconstruction measure different properties: neither high correlation proves conditional redundancy nor negative reconstruction R² proves predictive information.

Table 1. Technical-feature gains×10³; primary bootstrap Holm-eight p.

{{TECHNICAL_TABLE}}

**Accounting fusion and calibration.** All ten raw fusion settings underperform same-weight shrinkage (Table 2). Calibrated logistic and tree gains stay negative for both stocks. Positive calibrated point gains occur only in the two examined AAPL sequence configurations: 0.000980/0.001198 (0.395%/0.482%), with block-60 CIs [−0.001351,0.003419]/[−0.000735,0.003321]. TSLA does not reproduce this pattern. No architecture interaction is established. Identical TSLA rows select accounting alone (w=1), not independent architectures.

Table 2. Fusion gain×10³, raw→calibrated; calibrated reference BS shown. Raw gains use raw references. Primary block-20 Holm-twenty p=1 for all ten.

{{ALL_FUSION_TABLE}}

AAPL LSTM fusion Brier falls 0.256221→0.246922 while AUC stays 0.583474. Mamba falls 0.257093→0.247623 but AUC falls 0.573053→0.549749; seed 46 has slope −0.159789, reversing ranking. LSTM slopes span 0.066202–0.490017. Reduced dispersion and altered reliability support calibration sensitivity, not an identified information contribution: different transformations are applied to candidate and control.

**Matched accounting content.** Against zero values, duplicated prices and price-only, development gains×10³ are respectively −7.655/−6.319/−23.083 (logistic), −0.332/+0.095/+0.157 (XGBoost), and +0.149/−1.027/−0.308 (LightGBM). Holm-six minima are p=0.105 for logistic and 0.4032 for trees. No corrected positive content advantage is established. Width matching does not equalize effective capacity; estimation explanations remain hypotheses. Full tables/CIs are supplementary.

Sequential fusion beats prior-selected experts by 0.005726 (Holm-six p=0.0240; combined-twelve p=0.0480), entirely during 2017–2018 initialization; later choices coincide. Block-120 p=0.0744 prevents interpreting this as persistent complementarity.

**Publication density and sentiment.** In 65 Apple events, price→density improves Brier by 0.021825; density→sentiment adds 0.000744 (secondary p=0.8564). Total gain 0.022569 has primary Holm-two p=0.1512, CI[−0.002035,0.047736]. Event features worsen loss by 0.001248 (primary p=0.3445). This arithmetic comparison does not causally attribute improvement to attention. Hierarchical sentiment gains 0.006702 (secondary p=0.028), but delayed-news p rises to 0.1894/0.3714; its Brier 0.259011 is worse than the historical prior's 0.256489. Zero retained articles does not establish absence of market news; sparse strata are detailed in the supplement.

**Integrated interpretation.** Technical representations change estimation without reliable incremental gains. Accounting comparisons show why a varying expert must beat matched contraction and why raw/calibrated results belong together. News comparisons show why publication activity must precede sentiment attribution. These source-specific controls narrow alternative explanations while preserving cohort-specific uncertainty; they do not pool scores or correction families.

## 4. Discussion

The controls clarify the interpretation of financial model comparisons. Forecast pooling [9,10] can improve scores through contraction rather than complementary content. Calibration diagnostics [11,12] explain how probability accuracy and ranking can diverge. Observed model/stock differences motivate hypotheses about dispersion and estimation, without establishing architectural causes.

For multi-source studies, matched constants, metadata controls and density ablations provide more informative references than a weak price model alone. Reporting raw and calibrated probabilities jointly prevents the probability transformation from being mistaken for new content. The same logic applies when observations arrive at different frequencies or source coverage changes.

Inference is limited by two selected equities, repeatedly explored 2024–2025, overlapping labels and few independent quarterly/event updates. Local corrections do not cover the entire research history. Retrospective accounting/news versions lack authenticated historical content and arrival evidence. Broader stocks, verified availability and a genuinely unseen period are needed to assess external validity; integrity records remain supplementary.

## 5. Conclusions

We present an integrated evaluation framework that interprets financial prediction gains through representation, information-content and probability-processing controls. Technical additions do not establish corrected improvement over multi-scale prices in the examined configurations. Accounting fusion loses to matched shrinkage before calibration; small positive calibrated AAPL sequence estimates contrast with negative logistic/tree and TSLA results. News-density features precede most of the observed improvement, while additional sentiment remains uncertain against density and historical-prior baselines. These comparisons demonstrate the practical value of examining the mechanism implied by a benchmark rather than its score alone. Reproducible controls provide a clearer basis for designing future multi-source forecasting studies.

## Back Matter

Author Contributions: Conceptualization, methodology, software, validation, formal analysis, investigation, resources, data curation, writing—original draft preparation, and visualization, H.-H.H. (Hsieh Hao-Hsuan); writing—review and editing, supervision, project administration, and funding acquisition, J.-J.D. (Jian-Jiun Ding).

Funding: This research was funded by the National Science and Technology Council, Taiwan, under the contract of NSTC 114-2221-E-002-122-MY2.

Institutional Review Board Statement: Not applicable.

Informed Consent Statement: Not applicable.

Data Availability Statement: No new data were created for this manuscript revision. Code, aggregate results, scientific evidence commit {{EVIDENCE_COMMIT}}, manuscript source and supplementary index are available in the [research repository](https://github.com/yoyocar2333/financial-sequence-benchmark/tree/research/iceib2027-readability-r2-20261123/research/ICEIB2027/round6). Aggregate replay excludes restricted raw data and weights.

Conflicts of Interest: The authors declare no conflicts of interest.

Acknowledgments: OpenAI Codex assisted source audits, code, drafting and formatting; authors are responsible for reviewing and approving the final manuscript.

## References

{{REFERENCES}}
