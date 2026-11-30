# Round 8 科學內容、視覺證據與交付紀錄

日期：2026-11-30（Asia/Taipei）。本輪以 Round 7 科學來源 `a86064ceb039ebb2e00b78e061be0558274dc84c` 及最新 main `9f92854642300a836c22436e8e8688c478d16a57` 為基礎；保留 11 月 30 日的 Word 分頁修復 `debb4715ab668fb94bb723aafcf9ef53c121e688`。不回退 Round 6，不重新選模、不訓練、不計算新 p-value，不接觸新的 2026 金融評估。

## 1. 6 頁／8 頁差異與最終頁數

問題已定位為文件版本／排版狀態問題，不能只歸因於字型。原文件保留全文件行格線、未明確指定的西文字級、重複更新欄位與舊頁數統計；舊匯出流程只輸出 PDF，沒有把實際重排後的 DOCX 儲存並重開核對。[原修復證據](../word_layout_fix/README.md)保留全部控制副本和原始版本。

本輪先保存已修復的 Round 7 六頁 Word/PDF，再豐富科學內容。最終全文初次排版、儲存後重開兩次、PDF **均為 8 頁**，含圖表、聲明及 17 筆參考文獻；185 字摘要和 268 字延伸摘要各 1 頁。沒有以頁數屬性或任意手動分頁冒充實際排版驗證。見 [DOCX/PDF 驗證](audits/WORD_LAYOUT_VALIDATION.json)、[儲存重開紀錄](audits/WORD_ROUNDTRIP.json)及 [精確檔案 SHA256](audits/PRIVATE_ARTIFACT_MANIFEST.csv)。

模板字體宣告 Palatino Linotype，工作站缺少其原生字型，PDF 使用嵌入的 P052。正文仍為 11 pt，圖內字型 8.5 pt；原有表格、標題、參考文獻樣式與頁面尺寸／邊界保留，未縮小行距或段落間距。實際可用的排版引擎是 LibreOffice；**尚未在 Microsoft Word + 原生 Palatino 執行分頁驗證**，不把工作站的八頁認定為所有平台的保證。

## 2. 新增科學結果圖

[Figure 2](figures/calibration_fusion.png)以雙面板呈現 AAPL LSTM／Mamba：左圖為 raw constant、raw fusion、calibrated constant、calibrated fusion 四種 pipeline 的點圖；右圖為 raw／calibrated 融合對相應常數的 benefit 與既有 block-60 CI。點圖清楚標示局部 Brier 座標，效果圖保留零線及負向結果，沒有補造 within-pipeline CI。

| 問題 | LSTM | Mamba |
| --- | --- | --- |
|同一融合模型經校準的相對 Brier 下降|3.63%|3.68%|
|相對各自校準常數的相對增益|0.40%|0.48%|
|calibrated benefit ×1000／95% block-60 CI|+0.980／[−1.351, 3.419]|+1.198／[−0.735, 3.321]|

兩種百分比的分母不同，從[未四捨五入的輸入](tables/CALIBRATION_FIGURE_UNROUNDED.csv)精確推導。[公式與完整精度](audits/DERIVED_QUANTITIES.json)可核對。LSTM AUC 約 0.583 不變；Mamba 約 0.573→0.550，seed 46 斜率 −0.160 造成排序反轉。較低 Brier 不自動代表更好的事件排序或新增基本面資訊；圖中沒有因果貢獻分解。

## 3. 恢復的跨模型證據

- **Table 1：五種模型實際設定。** 列出選中的價格專家；正文補齊 60-session 輸入、候選配置、訓練／early stopping、LSTM 一層及真正 Mamba 一個 block、state16／conv4／expand2、LayerNorm／dropout／head。明確區分 frozen 51-feature price、原 38-feature baseline、current-date 16-feature accounting expert 與 development 的 fixed candidate-zero controls。後者不是原選中配置；此區分在本輪逐項核對程式後補足。
- **Table 2：八項技術比較完整保留。** 保留所有正負方向與原 Holm-eight p-value，沒有只選有利模型。
- **Table 3：十組 raw／calibrated 融合完整保留。** 原主要 Holm-twenty p=1，與 Figure 2 的 pointwise block-60 區間分開解讀。
- **Table 4：九項 matched accounting controls 回正文。** Logistic／XGBoost／LightGBM 對 zero、duplicated-price、price-only 的完整點估計恢復。CI 與原 family／block sensitivity 完整留在補充表。固定配置 LR 的負向估計較大、樹模型接近零，沒有已校正正向內容優勢；不把此差異直接歸因於架構或過擬合。
- **Table 5：原九個新聞方法回正文。** 除使用者列出的八個例子，也保留原 `event` historical-prior 方法。Brier／Log Loss／AUC 全部來自同 65 個事件。[日期與標籤一致性證據](audits/NEWS_COMMON_COHORT.json)由私有凍結預測逐一核對。Global prior 的 Brier 在這九個方法中最低，沒有擴大至其他 cohort。

## 4. 方法細節與次要結果

Spearman 使用每股 2,768 個 2012–2022 完整日期；Ridge alpha=10、三組 expanding folds、training-only X/Y scaling，從 38 特徵重建 13 個**同日**特徵；R² 先逐 fold 再平均。沒有把 forward reconstruction 寫成預測未來 RSI。

七項會計比率、每股 45 個 training／九個 evaluation-used vintages（含 carry-in）、age／missingness／共同方向、two-session date-lag／five-session sensitivity 與 backward as-of 均明確保留。新聞門檻核對為五日 **log-return percentages**，約 −4.33%／+4.98%；230 eligible／65 extremes／22 thinned 是不同支持，22 並非已確認獨立試驗。

配對日損失、seed averaging、標籤重疊、HAC、calendar-block bootstrap、Holm family 與跨股共同曆保留於 Section 2.3。沒有把五個 seeds 當成五份獨立金融樣本。

Allocation 的 +5.726×10⁻³ 及原 Holm-six/twelve p=0.0240/0.0480 全部來自 2017–2018 初始化；block120 p=0.0744，後續策略選擇相同。新增指出固定 accounting expert 在兩股完整開發期均有較低點損失，精確分數見 [Supplement S4](SUPPLEMENTARY_MATERIALS.md)。

原 AAPL direct-up 例外在正文保留科學判讀，完整 0.315318→0.251362、block60 校正 p=0.0024／0.004、weight1、calibration-period prior0.251469 及固定0.5的解析 Brier0.25 回補至 Supplement S4。這是不同於主要 reversal 的次要標籤；沒有刪去有利結果，也沒有將它升格為互補融合成功。

## 5. Discussion 與整合性

Discussion 為 **258 words**，依序解釋：價格表示重疊與跨期 reconstruction 的不同意義；季度財報更新與五日目標的頻率差；raw fusion identity、dispersion、Platt slope、Brier reliability/resolution 與 AUC；企業發文活動與情緒、投資者注意力的區別；未來控制設計與最後集中限制。

Results 結尾的 Cross-experiment synthesis 比 Round 7 更明確對照四種控制：representation／QQQ、metadata／同寬輸入、matched constant contraction、density／historical prior。它建立共同評估邏輯，而非把技術、基本面與新聞串成分數排名。沒有重複 Figure 1 再加一張相同概念表，以節省篇幅。

## 6. 篇幅取捨與可讀性

初始完整復原版為 9 頁。優先保留新 Figure 2、全部九項會計對照、全部九個新聞方法、五種模型設定；精簡重複方法敘述／表說，將模型表整理為兩欄，避免重複三欄的輸入表示，並依科學順序安排圖表。完整 grid、全部 CI／p-value、secondary direct-up 的全數字留在 Supplement，正文保留其解釋。沒有縮小字體、邊界或行距。

185 字主摘要、268 字延伸摘要、400 字 Introduction、100 字 Conclusion、八條公式、17 筆文獻原文保留。正文 gain 統一10⁻³單位，absolute Brier 通常四位、AUC／相關／R²三位、比例兩位或一位。Figures 呈現關係，tables 呈現數字，Results 解釋證據，Discussion 討論未識別機制。

## 7. 完整性、測試與交付

[來源驗證](audits/SOURCE_VALIDATION.json)逐項核對原始來源、設定、數值方向、分母、CI與p-value，並作 byte-identical aggregate replay。17項工程／呈現測試通過；它們不代表新金融實驗、PIT 認證或獨立人工科學 QA。全部五個主表未跨頁、公式以原生 Word 數學保留，PDF 字型嵌入；最終八頁與兩份摘要逐頁視覺檢視。DOCX/PDF 中資料可得性連結指向 repository；其餘教授指定作者、順序、單位、電話、會議資訊、contributions、NSTC 114-2221-E-002-122-MY2 經費及六項聲明、致謝均保留。

原 E0–E9b 科學產物及 Round 7 版本不更動；只新增 Round 8 與目前入口／文件驗證支援。公開 Git 僅含自撰程式、論文來源、原創圖及 aggregate 表；第三方原始文字、權重、官方模板及模板版 DOCX/PDF 不公開。私有交付文件與原基準可透過 SHA256 核對。保留歷史版本並新增原創圖／稽核表後，整體封裝上限由21MB調至22MB；單檔2MB、私人資料及原始資料／模型禁入規則不變。

PR #11、#12 在本輪開始前均已合併，不能再作為有效未合併審閱 PR；因此建立 `research/iceib2027-round8-20261130` 的新研究 PR。**不合併 main，不投稿、不付款。**

正式投稿前尚須：以原生 Microsoft Word／Palatino 檢查最終分頁與方程式；教授核定全部內容與作者聲明；確認摘要入口字數／欄位、實際出版管道與最終模板要求。這份八頁 Word／PDF 可先供教授審閱，不宣稱已獲會議接受或完成正式投稿。
