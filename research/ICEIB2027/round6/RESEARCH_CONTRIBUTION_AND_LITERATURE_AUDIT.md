# Research contribution and literature audit

Checked 2026-11-29. This is a focused primary-source check, not a new systematic review.

| Contribution | Established components | Integration in this study | Observed insight |
| --- | --- | --- | --- |
| Source-specific incremental evaluation | Feature controls, correlation/reconstruction, proper scores | Related controls assigned to each of three separate cohorts/information sources | Lower loss has comparator-dependent interpretations |
| Shrinkage/calibration-aware fusion | Linear pooling, constant shrinkage, Platt, Brier diagnostics | Same accounting expert across five price architectures, matched weights, raw/calibrated audit | All ten raw effects negative; two positive AAPL calibrated sequence estimates unresolved |
| Density-controlled sentiment | FinBERT, logistic models, hierarchical priors | Price→density→sentiment with fixed dates and labels | Most point gain precedes sentiment; primary total comparison uncertain |

No first-ever, causal-identification, universal-superiority or independent-confirmation claim is made. The framework integrates existing tools; its contribution is their controlled application and resulting empirical interpretation.

## Four added original model citations

| Model | Bibliography and identifier | Primary/archived evidence |
| --- | --- | --- |
|XGBoost|Chen, T.; Guestrin, C. 2016. XGBoost: A Scalable Tree Boosting System. KDD,785–794. DOI10.1145/2939672.2939785|[Author arXiv record](https://arxiv.org/abs/1603.02754) explicitly links ACM DOI; direct publisher endpoint403. Prior E9a DOI metadata retained.|
|LightGBM|Ke, G.; Meng, Q.; Finley, T.; Wang, T.; Chen, W.; Ma, W.; Ye, Q.; Liu, T.-Y. 2017. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. NIPS30,3146–3154.|[Official proceedings](https://papers.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html) and publisher metadata. No verified DOI is invented.|
|LSTM|Hochreiter, S.; Schmidhuber, J. 1997. Long Short-Term Memory. Neural Computation9,1735–1780. DOI10.1162/neco.1997.9.8.1735|[Author-hosted paper](https://people.idsia.ch/~juergen/lstm1997-2024head.pdf), [prior DOI audit](../../E9a/literature/citation_audit.csv). Current publisher endpoint403; author PDF text extraction is imperfect, not claimed to be a fresh full-text review.|
|Mamba|Gu, A.; Dao, T. 2023. Mamba: Linear-Time Sequence Modeling with Selective State Spaces. arXiv2312.00752, DOI10.48550/arXiv.2312.00752|[Author record](https://arxiv.org/abs/2312.00752), first submission2023; v2 revised2024. Cited as preprint, not an invented journal article.|

The other twelve citations retain their source identities from [R5](../round5/ICEIB2027_FULL_PAPER.md), reordered by first appearance. StockNet [ACL original](https://aclanthology.org/P18-1183/) concerns joint text/price movements, not proof of this reversal task. [FinBERT](https://arxiv.org/abs/1908.10063) supplies sentiment, not the reversal classifier. [Temporal text risk](https://arxiv.org/abs/2309.17322) motivates scrutiny; no automatic accusation of leakage in every financial-language model follows.

[Full numbered references and DOIs](REFERENCES.json) preserve identifiers omitted from compact print bibliography. All16 are cited; first-appearance order is checked. Gu/Kelly/Xiu author PDF timed out this check; narrow prior verified citation evidence is retained rather than declaring a new successful full-text retrieval.

## Format/source-access check

[ICEIB official page](https://www.iceib.asia/) states4–8 full-paper pages. Its submission link currently returns the same public page; a dedicated abstract form/field limit was not verified. [Engineering Proceedings](https://www.mdpi.com/journal/engproc/instructions) recommends about200 abstract words maximum. Use193-word primary abstract. The extended professor discussion text is not certified for the portal. No submission, application, payment or email was made.
