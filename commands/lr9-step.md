---
disable-model-invocation: true
name: lr9-step
description: 九步驟文獻分析 — 只執行（或重做）其中一步，例如 /lr9-step 6
argument-hint: "<1-9> [工作區或論文資料夾]"
---

First invoke the Skill tool with `skill: "lit-review-9step:lit-review-9step"`. Then run only the step requested below, following that step's reference file.

Request: $ARGUMENTS

- Check the workspace with the skill's `status.py` first. If earlier steps this one depends on are missing, say which ones and ask whether to run them first.
- If the step already has a result, overwrite it only after confirming the user wants it redone.
- Do not export a report unless the user asks.

If the skill or a required file cannot be loaded, report the loading failure and stop.
