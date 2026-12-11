# Nine-Step AI Literature Analysis — Claude Code Plugin

[![Version](https://img.shields.io/badge/version-v0.3.0-D97757)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

English | [繁體中文](README.zh-TW.md)

Point Claude Code at a folder of papers and it runs nine prompts in order: map the field, find contradictions, trace citation chains, scan for gaps, audit methods, surface untested assumptions, build a knowledge map, write a master synthesis, and finish with the "so what" test. When the nine steps are done, **you choose the output: Markdown, HTML, DOCX or PPTX**.

The nine prompts come from Jainam Parmar, as presented in the Business Next (數位時代) article [〈Claude變身「史丹佛博士生」助理：研究生如何用9個提示，把40多篇論文變成研究報告？〉](https://www.bnext.com.tw/article/90291/ai-redefining-academic-research-literature-analysis) (in Chinese; 李先泰, 2026-03-12). The article's prompts were written for the Claude chat app; this plugin turns them into a Claude Code workflow that works on local files, can be paused and resumed, and keeps every claim traceable to a paper and page. The packaging follows [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) (skill folders, slash commands, a subagent, marketplace install).

**Install** (Claude Code):

```text
/plugin marketplace add Richie1129/claude-research-skills-9step
/plugin install lit-review-9step@richie-research-skills
```

Then run:

```text
/lr9-run ~/papers/feedback-literacy
```

> **AI drafts, you decide.** The plugin produces an analysis draft and a human review checklist, and cites every claim as `[P03, p.5]`. In line with the 2025 joint position statement of Cochrane, the Campbell Collaboration, JBI and CEE (Flemyng et al., 2025), it is built for human oversight, and every report ends with an automatically generated AI-use disclosure.

## The nine steps

| # | Step | What it produces |
|---|---|---|
| 1 | The Intake Protocol | Author, year and core claim for each paper; groups by shared assumptions; contradictions flagged |
| 2 | The Contradiction Finder | Direct conflicts, both sides quoted with pages, why they differ, whose evidence is stronger |
| 3 | The Citation Chain | "Family trees" for the three most-cited concepts: proposed, challenged, revised |
| 4 | The Gap Scanner | Five unanswered questions, why each gap exists, the closest paper, a study design to fill it |
| 5 | The Methodology Audit | Method distribution, dominant vs. underrated methods, item-scored rigour ranking |
| 6 | The Assumption Killer | Assumptions the field shares but never tests, who depends on them, what changes if wrong |
| 7 | The Knowledge Map Builder | 1 core claim, 3–5 pillars, 2–3 active debates, 1–2 frontier questions |
| 8 | The Master Synthesis | Consensus, disagreement, convergence, and "three sentences on what we actually know" |
| 9 | The "So What" Test | A five-minute explanation for a smart non-specialist: what is proven, what is unknown, why it matters |

Prompts (paraphrased from the article), output templates and checklists live in [`lit-review-9step/references/`](lit-review-9step/references/). Outputs follow the user's language (Traditional Chinese by default for Chinese-speaking users).

## Do the papers have to be in one folder?

**Recommended, not required.**

- **Why a folder by default:** Claude Code has no "upload" button, so "uploading" means putting files where it can read them. Every step needs the full text (quoting both sides of a contradiction, counting how many papers use a concept, reading method sections, checking that an assumption is really never tested). Analysing only the files you supply also avoids the biggest risk of LLM literature reviews: when GPT-4o wrote reviews from memory, about 20% of its citations were fabricated and about 45% of the real ones had errors (Linardon et al., 2025). Each paper gets a stable ID (P01…) and page markers, and all intermediate results are saved in `<folder>/_litreview/`, so work can be resumed and re-exported.
- **Alternatives:** a list of file paths works just as well. With only DOIs, titles, a `.bib` file or pasted abstracts, the plugin runs in **metadata mode**: it first looks for open-access full text, analyses the rest from abstracts only, and labels every step as lower-reliability.
- **Not suitable:** scanned PDFs without a text layer (OCR first; the script warns you) and very large sets (> ~80 papers; batch them).

## Commands

| Command | What it does |
|---|---|
| `/lr9-run <folder> [--format docx] [--checkpoints \| --step-by-step]` | Full run: workspace → paper cards → steps 1–9 → export |
| `/lr9-step <1-9> [workspace]` | Run or redo a single step |
| `/lr9-status [workspace]` | Show progress |
| `/lr9-export [workspace] [--format md\|html\|docx\|pptx\|all]` | Export the report |

`--checkpoints` pauses after steps 1, 4, 6 and 7, the steps that most need human judgement (steps 4 and 6 have no direct validation studies for LLMs yet).

## Output formats

| Format | Contents |
|---|---|
| Markdown | One `.md` file with a table of contents |
| HTML | Single self-contained page with a sidebar TOC; prints to PDF |
| DOCX | Cover, TOC field (update fields in Word), heading styles, tables |
| PPTX | 16:9, one section slide per step, tables paginated, full text in speaker notes |

All four formats share one look, defined in [`lit-review-export/theme/theme.json`](lit-review-export/theme/theme.json): warm off-white background `#FAF9F5`, near-black text `#141413`, a muted clay accent `#D97757` (darker `#B5532E` for small text), warm grey rules, generous whitespace, and **Noto Serif TC** for both CJK and Latin text. No company names or logos are included.

- HTML loads Noto Serif TC from Google Fonts and falls back to Source Han Serif TC, Songti TC, PMingLiU, serif.
- DOCX and PPTX name the font but do not embed it. Install [Noto Serif TC from Google Fonts](https://fonts.google.com/noto/specimen/Noto+Serif+TC) (SIL OFL) for the intended look; otherwise Word or PowerPoint substitutes another font.
- Markdown carries `mainfont: Noto Serif TC` in its front matter for pandoc.
- To use another palette or font, copy `theme.json`, edit it and pass `--theme my-theme.json`.

All reports include three appendices: human review checklist, AI-use disclosure, and the reference list.

## What the four outputs look like (10 arXiv papers)

[`examples/llm-feedback-arxiv/`](examples/llm-feedback-arxiv/) is a full run on **10 real arXiv papers** (2023–2026) asking how good LLM-generated feedback is in programming, writing and physics courses, how students see it, and when it improves learning. The [example's README](examples/llm-feedback-arxiv/README.md) (in Chinese) lists the papers with arXiv IDs, licences and a download loop, and says what was checked by hand.

> The report is a draft generated by the plugin, shown here for its format. Five of the papers carry the arXiv non-exclusive licence, so they were analysed from reading notes rather than full text; the report says so on its cover. No paper files are included in this repo.

**HTML** — one page with a fixed sidebar table of contents (steps 01–09, then the appendices). Citations such as [P07, §6.1.1] are set in small clay-coloured text. Prints to PDF from the browser.

![HTML report cover](examples/llm-feedback-arxiv/previews/html-cover.png)

![HTML report, step 7 knowledge map](examples/llm-feedback-arxiv/previews/html-step7.png)

**DOCX** — cover, table of contents (update fields in Word), each step on a new page, warm-grey table headers with column widths fitted to content, report title in the footer. About 49 pages for this example.

![DOCX cover, step 1 and the step 5 scoring table](examples/llm-feedback-arxiv/previews/docx-pages.png)

**PPTX** — 16:9: cover, agenda, a large-number section slide per step, content slides of up to about 10 lines, long tables split every 7 rows, full text in the speaker notes. 101 slides for this example.

![PPTX cover, agenda, section slide and table slides](examples/llm-feedback-arxiv/previews/pptx-slides.png)

**Markdown** — one `.md` file: front matter (`mainfont: Noto Serif TC`), table of contents, the nine steps and three appendices, ready for Obsidian, Notion or pandoc. [Open the example](examples/llm-feedback-arxiv/_litreview/exports/llm-feedback-report.md).

```markdown
---
lang: zh-TW
mainfont: Noto Serif TC
CJKmainfont: Noto Serif TC
monofont: Consolas
theme: warm-editorial
---

# LLM 生成的回饋對學生有用嗎？文獻分析：九步驟

…

## 步驟 9｜「所以呢？」測試（The "So What" Test）

### 五分鐘說明
- **已被證實**：在大學入門課（主要是程式課，另有一門經濟學寫作課）的課堂實驗中，由 AI 寫出、針對學生錯誤的文字提示，能讓學生把「同一份作業」改得更好或更常完成，但這些提示也有一部分是錯的（依步驟 7 支柱 1、支柱 3，皆為強證據）。
…
```

## Requirements and tests

Claude Code and Python 3.10+. DOCX needs `python-docx`, PPTX needs `python-pptx`; Markdown and HTML need nothing extra. PDFs are read with `pypdf`, `pdfplumber` or `pdftotext`, whichever is available.

```bash
python3 tests/smoke_test.py   # offline, no Claude needed
claude plugin validate .
```

[`examples/feedback-literacy-demo/`](examples/feedback-literacy-demo/) is a separate run on five **fictional** test papers (3 PDF, 1 DOCX, 1 TXT), kept to test file extraction. Its authors and data are invented; do not cite them.

## Evidence and limitations

See [`docs/EVIDENCE.zh-TW.md`](docs/EVIDENCE.zh-TW.md) (in Chinese) for 14 sources from 2025–2026 and how each shaped a step: human-in-the-loop checkpoints, item-by-item method scoring (Huang et al., 2025), guarding against over-generalisation in synthesis (Peters & Chin-Yee, 2025), and treating gaps and assumptions as hypotheses for the researcher to confirm. Most of this evidence comes from medical systematic reviews; direct validation in education research is still scarce.

## License and credits

Code and skill text: [MIT](LICENSE). The nine-prompt idea is by Jainam Parmar, as presented by Business Next; the prompts here are paraphrased and adapted, not copied. Packaging inspired by Cheng-I Wu's Academic Research Skills (CC BY-NC 4.0); no content from it is included. See [NOTICE.md](NOTICE.md).
