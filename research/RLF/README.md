# RLF — Residual Learning and Forecast Representation

**Target-aware stock-specific residual learning for financial time-series forecasting**

[第一階段結論與決策](PHASE1_SUMMARY.md) · [研究計畫](RESEARCH_PLAN.md) · [文獻比較](LITERATURE_REVIEW.md) · [資料與母體](DATA_AND_UNIVERSE_POLICY.md) · [鎖定協定](EXPERIMENT_PROTOCOL.md) · [設定](config.json) · [實驗登錄](EXPERIMENT_REGISTRY.json)

| 階段 | 問題 | 主要證據 |
|---|---|---|
| [RLF0](RLF0/TARGET_REPRESENTATION_REPORT.md) | 同一未來調整收盤價以何種尺度學習？ | [逐股及逐折表](tables/metrics.csv)、[停止路徑](tables/stopping_paths.csv)、[訓練成本](tables/training.csv) |
| [RLF1](RLF1/RESIDUAL_STRUCTURE_REPORT.md) | 哪些共同報酬誤差具系統性？ | [狀態與分布](tables/diagnostics.csv)、[相關](tables/acf.csv)、[跨股](tables/cross_stock.csv)、[滾動偏誤](tables/rolling.csv) |
| [RLF2](RLF2/RESIDUAL_LEARNING_REPORT.md) | 成熟誤差能否超越平均與仿射校正？ | [等股彙整](tables/equal_stock.csv)、[時間稽核](tables/availability_audit.csv)、[配對檢定](tables/paired.csv) |

這是獨立開發研究。只用實體截到 2022 年底的資料。所有統計條件於兩檔目的性樣本與 seed 42。原稿、既有成績、E3c2026 協定與資料不在本案執行範圍。

## 公開重現

從儲存庫根目錄進入 research/RLF。建議 Python 3.10 及 [CPU 套件](../../requirements/public-cpu.txt)。以下只使用合成測試或公開彙整，不抓取資料、啟動 GPU 或覆蓋已發表圖表。

```bash
cd research/RLF
python verify.py
RLF_DATA=. RLF_RUN=. python -m unittest -v test_rlf
python figures.py --out ../../outputs/rlf_replay_figures
```

verify.py 核對檔案雜湊、訓練格數、同日樣本彙總、損失恆等式、OOS R²、等股表、配對點估計與 Holm 調整。原始時序與 HAC、bootstrap 分布的獨立重算需要下列受限制輸入。即使重新下載同名資料也可能版本不同。

## 授權環境中的完整流程

需要既有 E9b market_development 內三份雜湊相符 CSV、[訓練套件](../../requirements/gpu-tested.txt)、相容的 CUDA 環境及可用的工作目錄。RLF_HOME 應指向同一主機上各研究共用 GPU 鎖的專案根目錄。以下自 research/RLF 執行，將兩個路徑改為實際位置。RLF_RUN 必須是新的私人輸出目錄，請勿指向舊實驗。

```bash
export RLF_DATA=/path/to/market_development
export RLF_HOME=/path/to/shared/project
export RLF_RUN="$RLF_HOME/outputs/rlf_new"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export CUDA_VISIBLE_DEVICES=0 CUBLAS_WORKSPACE_CONFIG=:4096:8
python base.py plan
plan_sha=$(sha256sum "$RLF_RUN/plan.json" | cut -d' ' -f1)
python base.py cpu "$plan_sha"
python base.py gpu "$plan_sha"
python residual.py
python evaluate.py
python register.py
python figures.py --tables "$RLF_RUN/tables" --out "$RLF_RUN/figures"
```

使用正常主機 GPU 授權。GPU 啟動至少 2 GiB 可用、單一程序、batch 8、allocator 0.10、duty 0.25，失敗停止，不用替代模型或不完整 checkpoint。CPU 與 GPU 佇列可獨立執行，須有同一 plan 的兩個完成標記才進行修正。實際 run ID 為 rlf_v1。執行時間、壓縮檔與 GPU 浮點結果可能因系統而不同。勿使用 python -O。

## 讀表方式

* fold 是擬合結束年份，all 合併三個外折。thin=True 按每折第一日起每五個交易日取一筆 h5 評分，歷史更新仍為每日。h1 全部已不重疊。rolling.csv 是 60 筆滾動平均誤差按起始日所在季度再平均，至少 10 個完整視窗。診斷使用已實現結果，不用於預測。
* 價格為回溯調整水準。報酬以小數記，bias 是預測減實際，diagnostics.mean 是相反號。MSFE、alignment、penalty、gain 單位為報酬平方。改善為正。等股表的 RMSE 和 R² 先逐股計算再平均，min、median、max、worst_stock 均針對 MSFE。improved 指相對自身 R0 的改善比例。
* R0 不修正，R1 兩股平均，R2 個股平均，E10/E60 為 R3 指數加權，R4 為完整殘差 Ridge，R6 僅用基礎預測。保留 R5 編號供後續收縮實驗。paired.csv 的 difference 是 reference 減 candidate。若 reference 寫成 price_R0 等，則對照不同目標。bootstrap 區間為逐項區間，多重檢定看兩欄 Holm p。
* 私人輸出保留 plan.json、masks.csv、兩組佇列的逐次紀錄與模型、各股 ledger.csv.gz。ledger 中 error 是原始報酬殘差，R0–R6 欄為加法修正量，最終預測為 forecast 加對應欄。history_count 與 last_update_used 記錄可用集合的上界，基準列只作時間對照。無逐日行情、模型或逐筆預測上傳。

## 作者版下載與文件核對

依據本專案的第一階段摘要獨立排版，未使用會議模板。以 python-docx 1.2.0 執行 `python author_report.py brief.docx` 可重建編輯稿，再使用 LibreOffice Writer 7.3.7 載入、回存並轉出 PDF。發布版已核對 Writer 與 PDF 實際各 4 頁，A4，PDF 字型嵌入。未在 Microsoft Word 測試分頁。下列連結固定到報告提交，檔案 SHA256 如下。

| 下載 | SHA256 |
|---|---|
| [可編輯 Word](https://raw.githubusercontent.com/yoyocar2333/financial-sequence-benchmark/a4dead854200ddb15639986547d02a00a1b95cf4/research/RLF/RLF_PHASE1_V1_20261218_AUTHOR.docx) | `3b19fa6d9c25b9dfd7c6daf93b18b16b38bc39e7d051c896e5533f691717c6c1` |
| [配對 PDF](https://raw.githubusercontent.com/yoyocar2333/financial-sequence-benchmark/a4dead854200ddb15639986547d02a00a1b95cf4/research/RLF/RLF_PHASE1_V1_20261218_AUTHOR.pdf) | `fb0188ba3d90bf8c01de1b6b51190ce982290ad43e7fe363a4490e1cc34f343a` |
