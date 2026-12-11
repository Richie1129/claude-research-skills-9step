# Changelog

## v0.1.0 — 2026-12-11

- 第一版：`lit-review-9step`（九步驟流程）與 `lit-review-export`（輸出）兩個 skill。
- 斜線指令 `/lr9-run`、`/lr9-step`、`/lr9-status`、`/lr9-export`；子代理 `paper-card-agent`（平行製作論文卡片）。
- `prepare_corpus.py`：抽取 PDF（含頁碼標記）、DOCX、TXT、MD、HTML，給固定代號，重跑不打亂。
- `render_report.py`：輸出 Markdown、HTML、DOCX、PPTX；自動附上人工檢核清單、AI 使用揭露與文獻清單。
- 依 2025–2026 文獻加入人工檢核點、逐項方法評分、防止過度概括的規則（`docs/EVIDENCE.zh-TW.md`）。
- `tests/smoke_test.py` 與五篇虛構測試論文；`examples/feedback-literacy-demo/` 完整範例。
