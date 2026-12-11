# 九步驟 AI 文獻分析 — Claude Code Plugin

[![Version](https://img.shields.io/badge/version-v0.2.0-D97757)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) | 繁體中文

把一個資料夾裡的論文，依序跑完九個提示：先畫領域地景，再找矛盾、引用鏈、研究缺口、方法強弱、未經檢驗的假設，最後建知識地圖、寫綜合、做「所以呢？」測試。九步做完，**由你選擇輸出成 Markdown、HTML、DOCX 或 PPTX**。

九個步驟來自數位時代〈[Claude變身「史丹佛博士生」助理：研究生如何用9個提示，把40多篇論文變成研究報告？](https://www.bnext.com.tw/article/90291/ai-redefining-academic-research-literature-analysis)〉（李先泰，2026-03-12），提示原作者是 Jainam Parmar。原文是給 Claude 對話用的九個提示；這個 plugin 把它們改成 Claude Code 可以在你電腦上的論文執行、可中斷、引用可追溯的流程。結構比照 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills)（skill 資料夾、斜線指令、子代理、marketplace 安裝）。

**30 秒安裝**（Claude Code）：

```text
/plugin marketplace add Richie1129/claude-research-skills-9step
/plugin install lit-review-9step@richie-research-skills
```

裝完跑：

```text
/lr9-run ~/papers/feedback-literacy
```

> **AI 是助手，不是作者。** 這個 plugin 產出的是分析初稿與一份「人工檢核清單」，每一個主張都標了出處（[P03, p.5]）。判斷、取捨與最後的文字由你負責。這也是 Cochrane、Campbell、JBI、CEE 在 2025 年聯合立場聲明的要求：在人工監督下使用 AI，並揭露工具、版本與用途（Flemyng et al., 2025）。報告會自動附上「AI 使用揭露」附錄。

---

## 九個步驟

| # | 步驟 | 原文分段 | 做什麼 | 輸出檔 |
|---|---|---|---|---|
| 1 | 進場協議 The Intake Protocol | 先畫地圖，不要先看細節 | 每篇的作者、年份、核心主張；依共享假設分群；標出矛盾 | `steps/01-intake.md` |
| 2 | 矛盾偵測器 The Contradiction Finder | 挖矛盾，找真正的爭議 | 直接衝突的主張、雙方原句、為何不同、誰的證據較強 | `steps/02-contradictions.md` |
| 3 | 引用鏈追蹤 The Citation Chain | 挖矛盾，找真正的爭議 | 最常被引用的三個概念的「家族樹」：提出、挑戰、修正 | `steps/03-citation-chain.md` |
| 4 | 研究缺口掃描器 The Gap Scanner | 找缺口，這裡藏著研究機會 | 五個沒人完整回答的問題、最接近的論文、建議研究設計 | `steps/04-gaps.md` |
| 5 | 研究方法審核 The Methodology Audit | 審方法，判斷哪些證據可信 | 方法分布、主流與被低估的方法、逐項評分的嚴謹度排序 | `steps/05-methodology.md` |
| 6 | 假設殺手 The Assumption Killer | 建地圖，讓知識結構可視化 | 全領域共享但從未檢驗的假設、誰依賴它、錯了會怎樣 | `steps/06-assumptions.md` |
| 7 | 知識地圖建構 The Knowledge Map Builder | 建地圖，讓知識結構可視化 | 1 個核心主張、3–5 支柱、2–3 爭論、1–2 前沿問題 | `steps/07-knowledge-map.md` |
| 8 | 主文獻綜合 The Master Synthesis | 整合與收尾 | 共識、分歧、匯聚，加上「三句話：我們實際上知道什麼」 | `steps/08-synthesis.md` |
| 9 | 「所以呢？」測試 The "So What" Test | 整合與收尾 | 對外行人五分鐘說明：已證實的、還不知道的、最重要的意涵 | `steps/09-so-what.md` |

原文建議的順序是 1 → 2–3 → 4–5 → 6–7 → 8 → 9，後面的步驟會用到前面的結果，所以 plugin 一律依序執行。每一步的提示詞（依原文意譯）、輸出格式與檢查清單在 [`lit-review-9step/references/`](lit-review-9step/references/)。

## 前提：論文要放在同一個資料夾嗎？

**建議，但不是硬性前提。** 這是預設做法，因為它讓分析「有根據」最可靠；但也接受檔案清單，以及沒有全文時的「書目模式」。

### 為什麼建議放在一個資料夾

1. **Claude Code 沒有「上傳」。** 原文是在 Claude 對話裡上傳 PDF；Claude Code 是讀你電腦上的檔案，所以「上傳」就等於「放在一個它讀得到的路徑」，資料夾是最簡單的指定方式。
2. **九個步驟都要回到全文。** 步驟 2 要引用雙方原句、步驟 3 要計算概念出現在幾篇、步驟 5 要讀方法段落、步驟 6 要確認某個假設「真的沒人檢驗」。這些都要能搜尋全文，只看摘要做不到。
3. **避開捏造引用。** 讓 GPT-4o 憑記憶寫文獻回顧時，約 20% 的引用是捏造的，真實引用中約 45% 有錯（Linardon et al., 2025）。只分析你提供的檔案，就避開了這個最大的風險；語料外的文獻一律標示「未查核」。
4. **引用可以追溯。** 每篇拿到固定代號（P01…），PDF 保留頁碼，報告裡的 [P03, p.5] 都能回去對照。
5. **可以中斷、可以重跑。** 中間產物都存在 `<資料夾>/_litreview/`，下次接著做；改了某一步的內容，不用重跑分析就能重新輸出報告。

### 三種輸入方式

| 方式 | 怎麼用 | 適合 |
|---|---|---|
| **資料夾（建議）** | `/lr9-run ~/papers/topic` | 一般情況。支援 .pdf .docx .txt .md .html，子資料夾也會讀 |
| **檔案清單** | 對 Claude 說「分析這幾個檔案：…」 | 論文分散在不同地方；效果與資料夾相同 |
| **書目模式** | 給 DOI、標題清單、.bib 或貼上摘要 | 手上沒有全文。Claude 會先找開放取用全文；找不到的只用摘要分析，報告每一步都會標示「書目模式」，步驟 2、3、5、6 的可靠度明顯較低 |

不適合：掃描檔 PDF（請先 OCR，程式會警告）；超過約 80 篇（可以做，但建議先分批或先篩選）。

## 安裝

需要 [Claude Code](https://docs.claude.com/en/docs/claude-code/setup) 與 Python 3.10 以上。輸出 DOCX 需要 `python-docx`、PPTX 需要 `python-pptx`（`python3 -m pip install python-docx python-pptx`）；Markdown 與 HTML 不需要任何套件。讀 PDF 用 `pypdf`、`pdfplumber` 或系統的 `pdftotext`，有哪個用哪個。

**方法一：Plugin（推薦）**

```text
/plugin marketplace add Richie1129/claude-research-skills-9step
/plugin install lit-review-9step@richie-research-skills
```

> 若這個 repo 是私人的，Claude Code 需要能用你的 GitHub 帳號存取它（例如已用 `gh auth login` 登入）。或改用方法二。

**方法二：clone 後從本機加入**

```bash
git clone https://github.com/Richie1129/claude-research-skills-9step.git ~/claude-research-skills-9step
```

```text
/plugin marketplace add ~/claude-research-skills-9step
/plugin install lit-review-9step@richie-research-skills
```

**方法三：只裝 skills（不要斜線指令）**

```bash
mkdir -p .claude/skills
ln -s ~/claude-research-skills-9step/lit-review-9step  .claude/skills/lit-review-9step
ln -s ~/claude-research-skills-9step/lit-review-export .claude/skills/lit-review-export
```

兩個 skill 資料夾要放在一起（輸出程式在 `lit-review-export/`）。這種裝法沒有 `/lr9-*` 指令，直接對 Claude 說「用九步驟分析 ~/papers」即可觸發。

## 使用

| 指令 | 作用 |
|---|---|
| `/lr9-run <資料夾> [--format docx] [--checkpoints \| --step-by-step]` | 跑完整流程：建立工作區 → 論文卡片 → 九步驟 → 選格式輸出 |
| `/lr9-step <1-9> [工作區]` | 只執行或重做某一步（會先檢查前置步驟） |
| `/lr9-status [工作區]` | 看進度：卡片、九步驟、已輸出的檔案 |
| `/lr9-export [工作區] [--format …]` | 把結果輸出成 Markdown / HTML / DOCX / PPTX（可複選或 `all`） |

不用指令也可以，直接說：

```text
幫我用九步驟分析 ~/papers/feedback-literacy，研究問題是「回饋素養是個人特質還是可以培養的能力？」，最後輸出 Word 和簡報。
```

**三種節奏**

- 預設：九步一次跑完，需要你確認的事集中寫在 `review-checklist.md`，並放進報告附錄。
- `--checkpoints`：在步驟 1、4、6、7 之後停下來請你確認（地景分群、研究缺口、未檢驗假設、知識地圖）。步驟 4、6 目前沒有直接驗證 LLM 可靠度的研究，最需要人判斷。
- `--step-by-step`：每一步都停下來。

### 流程與工作區

```
你的資料夾/
├── paper-a.pdf, paper-b.docx, ...
└── _litreview/                  ← plugin 建立
    ├── inventory.md / .json     文獻清單與代號（P01…）
    ├── texts/P01.txt …          抽出的全文，PDF 每頁有 [[p.N]] 標記
    ├── cards/P01.md …           每篇一張論文卡片（篇數多時用子代理平行處理）
    ├── references.md            參考文獻（APA 7，依代號）
    ├── report.meta.json         標題、研究問題、語言、AI 工具與模型
    ├── steps/01-intake.md …     九個步驟的結果（Markdown，可直接編輯）
    ├── review-checklist.md      人工檢核清單
    └── exports/                 輸出的報告
```

### 四種輸出格式

| 格式 | 內容 | 適合 |
|---|---|---|
| **Markdown** | 一份完整的 .md，有目錄 | 放進 Obsidian／Notion、繼續編輯 |
| **HTML** | 單一網頁檔，有側欄目錄，可列印成 PDF | 瀏覽、分享給沒有 Word 的人 |
| **DOCX** | 封面、目錄（在 Word 中「更新功能變數」）、標題樣式、表格 | 交給指導教授、接著寫文獻探討 |
| **PPTX** | 16:9，每步一個章節頁，表格自動分頁，完整內容在備忘稿 | meeting 報告 |

### 報告外觀

四種格式用同一套外觀（[`lit-review-export/theme/theme.json`](lit-review-export/theme/theme.json)）：

- **配色**：米白底 `#FAF9F5`、近黑文字 `#141413`、陶土色重點 `#D97757`（小字用較深的 `#B5532E`，維持可讀對比）、暖灰表頭與分隔線。
- **字型**：**Noto Serif TC**（思源宋體，SIL Open Font License），中英文都用它。
- **版面**：留白多、標題前有一小段陶土色線，像期刊編輯版面；只取這種風格，不含任何公司名稱或標誌。

| 格式 | 字型怎麼來 |
|---|---|
| HTML | 自動從 Google Fonts 載入；離線時退回 Source Han Serif TC → Songti TC → PMingLiU → serif |
| DOCX／PPTX | 檔案指定 Noto Serif TC，但**不內嵌字型**。請先安裝：到 [Google Fonts 的 Noto Serif TC 頁面](https://fonts.google.com/noto/specimen/Noto+Serif+TC) 下載，Windows 右鍵「為所有使用者安裝」，macOS 用「字體簿」安裝。沒裝時 Word／PowerPoint 會用別的字型代替，內容不受影響 |
| Markdown | 開頭的前置資料寫 `mainfont: Noto Serif TC`，用 pandoc 轉 PDF／DOCX 時沿用 |

想換配色或字型：複製 `theme.json` 修改，輸出時加 `--theme 你的主題.json`。

三種報告都附三個附錄：**人工檢核清單**、**AI 使用揭露**（工具、模型、日期、範圍、限制）、**文獻清單**。

想改內容時，直接編輯 `_litreview/steps/` 的 Markdown，再跑 `/lr9-export`，不需要重跑分析。

## 範例

[`examples/feedback-literacy-demo/`](examples/feedback-literacy-demo/) 是一次完整執行的結果：用 [`tests/fixtures/papers/`](tests/fixtures/papers/) 的 5 篇**虛構測試論文**（3 篇 PDF、1 篇 DOCX、1 篇 TXT，內容刻意設計了矛盾與未檢驗的假設），研究問題是「回饋素養是個人特質還是可以培養的能力？」。

- 九步結果：[`_litreview/steps/`](examples/feedback-literacy-demo/_litreview/steps/)
- 四種輸出：[`_litreview/exports/`](examples/feedback-literacy-demo/_litreview/exports/)（demo-report.md / .html / .docx / .pptx，簡報 67 頁）

> 測試論文的作者與數據都是虛構的，只用來測試流程，請勿引用。

## 測試

```bash
python3 tests/smoke_test.py      # 不需要網路，也不需要 Claude
claude plugin validate .         # 檢查 plugin 與 marketplace 清單
```

煙霧測試會：用測試論文跑 `prepare_corpus.py`（代號、頁碼標記、DOCX／TXT 抽取、重跑保留代號）；用範例工作區輸出四種格式，檢查 HTML 標籤配對、DOCX 與 PPTX 能被 python-docx／python-pptx 開啟並有九個步驟，檢查四種格式都套用了主題（Noto Serif TC 字型、米白底、深色文字、陶土色重點，且沒有公司名稱或標誌）；系統有 LibreOffice 時再把 DOCX、PPTX 轉成 PDF，確認 Office 類軟體能開。

## 研究依據與限制

[`docs/EVIDENCE.zh-TW.md`](docs/EVIDENCE.zh-TW.md) 整理了 2025–2026 年 14 篇相關文獻，以及它們對每一步設計的影響。重點：

- **整體框架**：四大證據綜合組織的聯合立場聲明支持「人工監督下的 AI 輔助」，不支持全自動，並要求揭露（Flemyng et al., 2025）。→ 每一步都寫入人工檢核點、自動產生 AI 使用揭露。
- **步驟 1（擷取）**：Claude 初擷＋人工核對的準確度 91%，純人工 89%，最常見錯誤是漏擷（Gartlehner, Kugley et al., 2025）。→ 檢核清單請你抽查 2–3 篇。
- **步驟 5（方法審核）**：逐題判斷比直接給整體判斷準確得多（Huang et al., 2025）。→ 先逐項評分，排名只由分數加總得出。
- **步驟 8、9（綜合）**：LLM 摘要有 26–73% 把結論講得比原文更廣（Peters & Chin-Yee, 2025）。→ 要求保留對象與情境的限定詞，每個綜合句標證據強度與來源數。
- **步驟 4、6（缺口、假設）**：目前沒有直接驗證 LLM 做這兩件事的同儕審查研究。→ 輸出一律標為「待人工確認」。
- 現有證據多半來自醫學領域的系統性回顧；教育與學習科學領域的直接驗證還很少。

## 授權與致謝

- 程式與 skill 文字：[MIT](LICENSE)。
- 九個提示的構想來自 Jainam Parmar，經數位時代李先泰的文章整理介紹；本 repo 的提示詞是依原文意譯並改寫為 Claude Code 流程，不是原文逐字轉載。詳見 [NOTICE.md](NOTICE.md)。
- Plugin 結構參考 Cheng-I Wu 的 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills)（CC BY-NC 4.0）；本 repo 沒有複製其內容。
