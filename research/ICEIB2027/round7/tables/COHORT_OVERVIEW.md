# Four-cohort overview

| Experiment | Stocks | Training/development | Evaluation/sample | Critical control |
| --- | --- | --- | --- | --- |
| Technical features | AAPL, TSLA | 2012–2022 fit; 2023 H1 stop/H2 calibrate | 2024–2025; 482/stock | Existing representation |
| Accounting fusion | AAPL, TSLA | Same market calendar | 2024–2025; 482/stock | Same-weight constant |
| Matched accounting | AAPL, TSLA | Fixed-config expanding fits; no new search | 2017–2022; 1,450/stock | Zero/duplicated values |
| News | AAPL | 2023 fit; 2024 select/calibrate | 2025; 230 dates, 65 extremes, 22 thinned | Density; historical prior |

Market features/fusion: 2012–2022 fit,2023 H1 stopping,2023 H2 calibration. Development folds: fit through2016/2018/2020 H1; respective H2 stopping; forward evaluation2017–2018/2019–2020/2021–2022. Original candidate selection uses these folds; later content controls inherit fixed configurations (24 logistic/36 tree fits). News:2023 training224 eligible/28 extreme dates;2024 selection/calibration232/36;2025 evaluation230/65, plus22 dates after fixed chronological thinning. Thinning does not certify independence.
