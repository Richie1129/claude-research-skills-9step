---
disable-model-invocation: true
name: lr9-export
description: 九步驟文獻分析 — 把分析結果輸出成 Markdown / HTML / DOCX / PPTX
argument-hint: "[工作區] [--format md|html|docx|pptx|all]"
---

First invoke the Skill tool with `skill: "lit-review-9step:lit-review-export"`. Pass the user's arguments below, then follow the loaded skill.

Request: $ARGUMENTS

If no format is given, ask which format(s) the user wants, as the skill describes.

If the skill or a required file cannot be loaded, report the loading failure and stop.
