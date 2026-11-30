# DOCX／PDF 分頁修復

日期：2026-11-30。修復基準為 Round7 commit `a86064ceb039ebb2e00b78e061be0558274dc84c`。本次僅修復 Word 文件生成與匯出，不修訂論文科學內容。

## 問題與定位

原 DOCX 的 `docProps/app.xml` 沿用6頁等舊統計，原 PDF 卻實際排成8頁。舊程式更新了記憶體中的排版及PDF，沒有儲存重排後的DOCX；因此兩者未完成存檔／重開一致性驗證。舊頁數快取只是其中一個問題。

另外，模板保留 `w:docGrid type="lines"`、未明確指定的西文字級，以及累積6個 `w:updateFields`。本機控制副本顯示，文件格線會與目前排版引擎的版面處理互相影響，產生額外頁面留白。以下屬於文件工程診斷，不是金融實驗或跨平台普遍定律：

| 固定為11pt、清理輔助段落的診斷副本 | 實際PDF頁數 |
| --- | --- |
|保留原格線與雙向設定|9|
|僅取消雙向設定|7|
|僅停用全文件格線|6|
|僅移除頁首作定位對照|9|

交付版保留模板雙向設定與出版商標誌，停用干擾版面的全文件格線。沒有刪字、縮小字體、縮窄邊界或插入強制分頁來湊頁數。正文西文字級明確設為11pt，與模板既有11pt複雜文字設定一致；原有明確字級保留。頁面尺寸、邊界及段落行距不變。清除舊統計並去除重複更新欄位設定後，必須由實際排版引擎重新計算頁數。

## 交付驗證

| 文件 | 初次排版／儲存後重開兩次 | DOCX新頁數屬性 | 配套PDF |
| --- | --- | --- | --- |
|全文|6／6／6|6|6|
|185字主摘要|1／1／1|1|1|
|268字延伸摘要|1／1／1|1|1|

[驗證結果](WORD_LAYOUT_VALIDATION.json)確認：正文文字及所有數字完全相同、8條原生數學公式語義不變、圖及標誌保留、頁面尺寸與邊界不變、沒有手動換頁、主表沒有跨頁。公式比較解析真正的OMML括號與分數，沒有把XML文字擷取漏掉的括號／分數線當成內容刪除。

新版PDF由已儲存並重新開啟的最終DOCX匯出。所有頁面、兩份摘要、頁碼及公式另作視覺檢查。既有科學檔案與歷史8頁版保留；沒有重新訓練或2026金融評估。

目前可用的實際排版引擎為LibreOffice；沒有已連接的Microsoft Word執行環境，因此不宣稱已完成Microsoft Word原生測試。DOCX保留Palatino Linotype宣告，本機PDF使用P052替代並嵌入。原生字型與最終投稿條件仍需正式核定；本次不再要求使用者先自行轉檔才取得配套文件。

## 重現及防止回歸

目前通用入口已接回修復流程；歷史R7來源與生成器保留，透過包裝器套用文件修復。

```bash
python -B scripts/iceib2027_docx.py --template /private/preserved_round6.docx --bundle research/ICEIB2027 --out /private/new_fixed_layout
# 使用既有UNO環境／本機LibreOffice；不需安裝套件。
python -B scripts/iceib2027_render_pdf.py --out /private/new_fixed_layout --program /existing/libreoffice/program --registry /existing/libreoffice/registry
python -B scripts/iceib2027_r6_link_pdf.py --bundle research/ICEIB2027/round7 --layout /private/new_fixed_layout
python -B scripts/iceib2027_document_check.py --template /private/preserved_round6.docx --bundle research/ICEIB2027 --layout /private/new_fixed_layout
python -B -m unittest discover -s scripts -p 'test_iceib2027_word_layout.py'
```

直接修復既有私有DOCX可使用 [normalizer](../../../scripts/iceib2027_word_layout_repair.py)；它只產生中間檔，會清除過期統計，**不會自行指定頁數**。必須接續 [save/reopen/export](../../../scripts/iceib2027_word_roundtrip.py) 流程。公開GitHub僅含來源、檢查與報告，模板及DOCX/PDF二進位繼續留在私人研究目錄。

頁數屬性定義參考 [Microsoft Open XML Pages](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.extendedproperties.pages)；字型替代區分參考 [LibreOffice官方說明](https://help.libreoffice.org/latest/en-GB/text/shared/optionen/01010700.html)。實際分頁結論依本次檔案的存檔／重開與PDF結果，而非屬性欄位或工程測試自行推定。
