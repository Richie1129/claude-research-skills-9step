---
name: lit-review-export
description: "Export a finished (or partly finished) nine-step literature analysis workspace (_litreview folder) as Markdown, HTML, DOCX or PPTX. Use when the user asks to export, convert, re-render or download the nine-step literature report in another format. Triggers on: export literature report, render report, make slides from the analysis, 匯出報告, 輸出成 Word, 輸出成簡報, 轉成 PPTX, 轉成 HTML, 文獻分析報告輸出"
metadata:
  version: "0.1.0"
  last_updated: "2026-12-11"
  status: active
  related_skills:
    - lit-review-9step
---

# 九步驟文獻分析：輸出報告

把 `lit-review-9step` 產生的工作區（`_litreview/`）組成報告。這個 skill 只負責輸出，不做分析。

## 需要的東西

- 工作區 `WS`：裡面有 `steps/01-intake.md` … `steps/09-so-what.md`（缺的步驟會在報告中標記「尚未完成」）。
- 選用：`WS/report.meta.json`（標題、作者、研究問題、語言）、`WS/references.md`（參考文獻清單）、`WS/inventory.json`（文獻清單）。
- Python 3。DOCX 需要 `python-docx`，PPTX 需要 `python-pptx`；沒裝時先跑 `python3 -m pip install python-docx python-pptx`（先問使用者是否要安裝）。Markdown 與 HTML 不需要任何套件。

## 做法

1. 找工作區：使用者給了路徑就用；沒給就在目前目錄往下找 `_litreview/steps`。找到多個時列出來請使用者選。
2. 使用者沒說格式時，問一次（可複選）：
   - **Markdown**：純文字，方便繼續編輯。
   - **HTML**：單一網頁檔，有目錄側欄，可列印成 PDF。
   - **DOCX**：Word，有封面、目錄、標題樣式。
   - **PPTX**：簡報，每步一個章節頁，完整內容在備忘稿。
3. 執行（`SKILL_DIR` 是本 skill 的資料夾）：

   ```bash
   python3 "SKILL_DIR/scripts/render_report.py" <WS> --format <md|html|docx|pptx|all|docx,pptx> [--name 檔名] [--out-dir 資料夾]
   ```

4. 回報輸出的檔案路徑。DOCX 的目錄在 Word 中按右鍵「更新功能變數」才會出現頁碼。PPTX 的長段落只放第一句在投影片上，完整內容在備忘稿。

## 想調整外觀時

- 標題、副標、作者：改 `WS/report.meta.json` 後重新輸出。
- 某一步的內容：直接編輯 `WS/steps/` 裡的 Markdown，再重新輸出；不需要重跑分析。
- 支援的 Markdown：1–4 級標題、段落、兩層清單、表格、引言、程式碼區塊、粗體／斜體／連結。不支援 Mermaid 與圖片。
