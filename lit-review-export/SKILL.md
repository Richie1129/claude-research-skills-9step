---
name: lit-review-export
description: "Export a finished (or partly finished) nine-step literature analysis workspace (_litreview folder) as Markdown, HTML, DOCX or PPTX. Use when the user asks to export, convert, re-render or download the nine-step literature report in another format. Triggers on: export literature report, render report, make slides from the analysis, 匯出報告, 輸出成 Word, 輸出成簡報, 轉成 PPTX, 轉成 HTML, 文獻分析報告輸出"
metadata:
  version: "0.3.0"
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

4. 回報輸出的檔案路徑。DOCX 的目錄在 Word 中按右鍵「更新功能變數」才會出現頁碼。PPTX 的長段落在投影片上最多放四句，完整內容在備忘稿。

## 報告外觀

四種格式共用 `theme/theme.json`：米白底（#FAF9F5）、近黑文字（#141413）、陶土色重點（#D97757，小字用較深的 #B5532E 以維持對比）、暖灰表頭與分隔線，字型是 **Noto Serif TC**（思源宋體的 Google Fonts 版本，SIL OFL 授權）。外觀只取這種暖色、留白多的編輯風格，不放任何公司名稱或標誌。

- **HTML**：從 Google Fonts 載入 Noto Serif TC，離線時依序退回 Source Han Serif TC、Songti TC、PMingLiU、serif。
- **DOCX／PPTX**：檔案裡指定 Noto Serif TC，但字型不會內嵌。電腦沒裝時 Word／PowerPoint 會用其他字型代替，版面仍正常。輸出後提醒使用者一次：到 https://fonts.google.com/noto/specimen/Noto+Serif+TC 下載安裝（Windows：右鍵「為所有使用者安裝」；macOS：用「字體簿」開啟安裝），再重開檔案。不要替使用者安裝字型。
- **Markdown**：開頭的前置資料寫明 `mainfont: Noto Serif TC`，用 pandoc 再轉檔時會沿用。
- 想換配色或字型：複製 `theme/theme.json` 改顏色與字型，再加 `--theme 新檔.json` 重新輸出。

## 想調整內容時

- 標題、副標、作者：改 `WS/report.meta.json` 後重新輸出。
- 某一步的內容：直接編輯 `WS/steps/` 裡的 Markdown，再重新輸出；不需要重跑分析。
- 支援的 Markdown：1–4 級標題、段落、兩層清單、表格、引言、程式碼區塊、粗體／斜體／連結。不支援 Mermaid 與圖片。
