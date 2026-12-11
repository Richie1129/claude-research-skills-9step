---
disable-model-invocation: true
name: lr9-status
description: 九步驟文獻分析 — 查看工作區進度（卡片、九個步驟、已輸出的檔案）
argument-hint: "[工作區或論文資料夾]"
---

First invoke the Skill tool with `skill: "lit-review-9step:lit-review-9step"`. Then run its `scripts/status.py` on the workspace below (if a papers folder is given, the workspace is its `_litreview/` subfolder; if nothing is given, look for `_litreview/` under the current directory) and summarise the progress and the next step in two or three sentences.

Target: $ARGUMENTS
