# Changelog

## v0.3.0 — 2026-12-11

- 新增 `examples/llm-feedback-arxiv/`：對 10 篇真實 arXiv 論文（LLM 生成的回饋，2023–2026）跑完九步與四種輸出，附論文清單、授權、下載指令與人工確認說明；論文檔與分析用的文字檔不放進 repo。
- README 新增「四種輸出長什麼樣」一節，附 HTML、DOCX、PPTX 預覽圖與 Markdown 片段；虛構測試論文的範例另列一節。
- DOCX、PPTX 表格欄寬改為依內容比例分配，不再平均分配（避免窄欄一字一行）。
- `report.meta.json` 新增 `source_note`：有檔案不是全文（摘錄、閱讀筆記）時寫一句說明，報告封面與 AI 使用揭露都會顯示。
- 論文卡片範本新增「文本類型」「文本說明」；沒有頁碼的檔案改用 [Pxx, §段落名] 引用；閱讀筆記只能引用其中標了引號的句子。
- `prepare_corpus.py`：Markdown 檔的標題不再帶「#」。
- 虛構範例的輸出用新版重新產生。

## v0.2.0 — 2026-12-11

- 報告外觀改為暖色編輯風：米白底、近黑文字、陶土色重點、留白多的版面，四種格式共用。
- 字型改為 Noto Serif TC（HTML 從 Google Fonts 載入；DOCX／PPTX 指定字型，需在本機安裝）。
- 新增 `lit-review-export/theme/theme.json` 與 `scripts/theme.py`；`render_report.py` 新增 `--theme` 參數。
- DOCX：移除範本的藍色表格樣式與佈景主題字型，改用暖灰表頭、細分隔線、陶土色標題線與米白頁面底色。
- PPTX：每張投影片米白底、標題前陶土色短線、章節頁加大號步驟編號、表格套主題色、標題靠左。
- Markdown：加上前置資料（`mainfont: Noto Serif TC`）。
- 煙霧測試新增 15 項主題檢查；範例輸出已重新產生。

## v0.1.0 — 2026-12-11

- 第一版：`lit-review-9step`（九步驟流程）與 `lit-review-export`（輸出）兩個 skill。
- 斜線指令 `/lr9-run`、`/lr9-step`、`/lr9-status`、`/lr9-export`；子代理 `paper-card-agent`（平行製作論文卡片）。
- `prepare_corpus.py`：抽取 PDF（含頁碼標記）、DOCX、TXT、MD、HTML，給固定代號，重跑不打亂。
- `render_report.py`：輸出 Markdown、HTML、DOCX、PPTX；自動附上人工檢核清單、AI 使用揭露與文獻清單。
- 依 2025–2026 文獻加入人工檢核點、逐項方法評分、防止過度概括的規則（`docs/EVIDENCE.zh-TW.md`）。
- `tests/smoke_test.py` 與五篇虛構測試論文；`examples/feedback-literacy-demo/` 完整範例。
