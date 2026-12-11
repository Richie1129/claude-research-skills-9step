# 範例：LLM 生成的回饋對學生有用嗎？（10 篇 arXiv 論文）

這個資料夾是 lit-review-9step 對 **10 篇真實 arXiv 論文**跑完九個步驟的結果，用來示範四種輸出長什麼樣子。

- 研究問題：大型語言模型（LLM）自動生成的回饋，在程式、寫作與物理等課程中，品質如何、學生怎麼看，以及在什麼條件下能改善學習？
- 九步結果：[`_litreview/steps/`](_litreview/steps/)；論文卡片：[`_litreview/cards/`](_litreview/cards/)
- 四種輸出：[`_litreview/exports/`](_litreview/exports/)
  - [llm-feedback-report.md](_litreview/exports/llm-feedback-report.md)
  - [llm-feedback-report.html](_litreview/exports/llm-feedback-report.html)（下載後用瀏覽器開）
  - [llm-feedback-report.docx](_litreview/exports/llm-feedback-report.docx)（LibreOffice 轉 PDF 約 49 頁）
  - [llm-feedback-report.pptx](_litreview/exports/llm-feedback-report.pptx)（101 張投影片）
- 預覽圖：[`previews/`](previews/)

> **這份報告是 plugin 自動產生的分析初稿，不是經過同儕審查的文獻回顧。** 用來看格式與流程；要引用其中任何結論，請先讀原論文。

## 10 篇論文

代號依檔名（arXiv 編號）排序產生。每篇都在 arXiv 摘要頁確認過標題、作者、版本與授權。

| 代號 | arXiv | 論文 | 授權 | 分析用的文本 |
|---|---|---|---|---|
| P01 | [2312.11567](https://arxiv.org/abs/2312.11567) | Zhang et al. (2023). Students' perceptions and preferences of generative AI feedback for programming | arXiv 非專屬散布授權 | 閱讀筆記 |
| P02 | [2403.04449](https://arxiv.org/abs/2403.04449) | Azaiz, Kiesler & Strickroth (2024). Feedback-generation for programming exercises with GPT-4（ITiCSE 2024） | arXiv 非專屬散布授權 | 閱讀筆記 |
| P03 | [2403.09744](https://arxiv.org/abs/2403.09744) | Jacobs & Jaschke (2024). Evaluating the application of LLMs to generate feedback in programming education（EDUCON 2024） | arXiv 非專屬散布授權 | 閱讀筆記 |
| P04 | [2503.14630](https://arxiv.org/abs/2503.14630) | Silva & Costa (2025). Assessing LLMs for automated feedback generation in learning programming problem solving | CC BY-NC-SA 4.0 | 逐字摘錄 |
| P05 | [2508.14759](https://arxiv.org/abs/2508.14759) | Allen, Shanker & Rebello (2025). Students' perceptions to an LLM's generated feedback and scores of argumentation essays（PERC 2025） | CC BY 4.0 | 逐字摘錄 |
| P06 | [2512.10785](https://arxiv.org/abs/2512.10785) | Maus et al. (2026, v3). Developing an LLM-based feedback system grounded in evidence-centered design to support physics problem solving | arXiv 非專屬散布授權 | 閱讀筆記 |
| P07 | [2602.16820](https://arxiv.org/abs/2602.16820) | Lu et al. (2026, v2). AI-mediated feedback improves student revisions: A randomized trial with FeedbackWriter | CC BY 4.0 | 逐字摘錄 |
| P08 | [2606.08807](https://arxiv.org/abs/2606.08807) | Heickal & Lan (2026). A classroom study of LLM-generated feedback intervention in introductory programming（IRAISE 2026） | CC BY 4.0 | 逐字摘錄 |
| P09 | [2608.21850](https://arxiv.org/abs/2608.21850) | Chen et al. (2026). Consistently good vs. occasionally great: A rubric for open-ended feedback quality from humans and machines | arXiv 非專屬散布授權 | 閱讀筆記 |
| P10 | [2610.25244](https://arxiv.org/abs/2610.25244) | Mihaylova et al. (2026). It's complicated: Factors influencing the effectiveness of LLM-generated feedback in a live programming course | CC BY 4.0 | 逐字摘錄 |

完整 APA 書目（含 DOI）見 [`_litreview/references.md`](_litreview/references.md)。

### 為什麼有一半是「閱讀筆記」

- **CC BY／CC BY-NC-SA 的 5 篇**（P04、P05、P07、P08、P10）：從 arXiv HTML 全文逐字摘錄段落，刪節處標「[…]」。
- **arXiv 非專屬散布授權的 5 篇**（P01、P02、P03、P06、P09）：這種授權不允許轉載全文，所以分析用的是依全文整理的閱讀筆記：摘要逐字、少數短句加引號，其餘是改寫，數字照原文抄錄。這 5 篇的卡片只引用筆記中加了引號的句子。
- 報告封面與「AI 使用揭露」附錄都寫了這件事（`report.meta.json` 的 `source_note`）。
- 論文的 PDF 與分析用的文字檔（`_litreview/texts/`）**都沒有放進 repo**。

P04 的內容依 CC BY-NC-SA 4.0 使用：Silva, P., & Costa, E. (2025), arXiv:2503.14630，僅供非商業用途，改作部分（卡片與步驟中的摘錄）以相同授權分享。其餘 CC BY 4.0 論文的作者與出處見上表與 `references.md`。

## 自己重跑一次

下載 PDF（檔名用 arXiv 編號，`prepare_corpus.py` 就會給出相同的 P01–P10）：

```bash
mkdir -p ~/papers/llm-feedback && cd ~/papers/llm-feedback
for id in 2312.11567 2403.04449 2403.09744 2503.14630 2508.14759 \
          2512.10785 2602.16820 2606.08807 2608.21850 2610.25244; do
  curl -L -o "$id.pdf" "https://arxiv.org/pdf/$id"
  sleep 3   # arXiv 要求自動下載放慢速度
done
```

然後在 Claude Code 跑：

```text
/lr9-run ~/papers/llm-feedback
```

用 PDF 全文跑，P01、P02、P03、P06、P09 會讀到比筆記更多的內容，所以結果不會和這份範例一字不差。

## 哪些是 plugin 產生的、哪些人工確認過

**plugin 產生**（Claude Code + lit-review-9step v0.3.0，模型 claude-opus-5-5，2026-12-11）：10 張論文卡片、九個步驟的文字、`references.md`、`review-checklist.md`，以及四種輸出。除了下面列的修正，步驟內容沒有人工改寫。

**人工確認過**：

- 10 篇論文都存在，標題、作者、年份、版本、授權與 arXiv 摘要頁一致。
- 逐字摘錄與卡片中的引文，以腳本比對過分析用的文字檔，確定是原文。
- 抽查幾個關鍵數字，與文字檔一致：P08 的 92.5%「helpful」（由 GPT-4.1 判定）、P07 的效果量 d = 0.50、P06 約 20% 的回饋含錯、P05 是物理課的論證短文。
- 論文本身的前後不一致（例如 P07 v2 報表中的數字差異）照原文記錄在卡片與步驟 5，沒有替作者更正。

**沒有人工確認**：步驟 2–9 的詮釋（矛盾、缺口、方法排名、假設、知識地圖與綜合）。`review-checklist.md` 列了使用者應該自己核對的 20 項。

## 預覽圖怎麼做的

- 字型：Noto Serif TC（SIL Open Font License）。
- HTML 用 WeasyPrint 以螢幕版面算圖後截圖；在瀏覽器開啟時，左側目錄會固定不動，右邊內容捲動。
- DOCX、PPTX 用 LibreOffice 轉 PDF 後截圖；在 Word／PowerPoint 中的版面會略有差異。
