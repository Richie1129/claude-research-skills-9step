# 步驟 2｜矛盾偵測器（The Contradiction Finder）

從步驟 1 的五個初步矛盾出發，並以關鍵詞（length、words、perceive、safe deployment、AI-only、reveal、judge、self-preference）在 `texts/` 回查原句。引用規則：P04、P05、P07、P08、P10 是原文摘錄，可直接引用短句；P01、P02、P03、P06、P09 是閱讀筆記，只有摘要與筆記標了引號的短句以「原文」呈現，其餘標為「改寫」。

證據強弱的判斷依據：設計（隨機分派 > 有比較的觀察 > 單組描述）、樣本大小、測量是否經驗證、是否直接測量爭議點本身。設計與樣本的細節見步驟 5。

## 矛盾一覽
| # | 爭議點 | 一方 | 另一方 | 證據較強的一方 |
|---|---|---|---|---|
| 1 | 較長的 LLM 回饋比較好還是比較差？ | 較長較好或與較好結果並存（P09、P07） | 較長與較差的下一步表現相關，或增加負荷（P10、P02） | 難以判斷；若結果是「下一步除錯表現」，P10 較強 |
| 2 | 學生覺得有用、正確，能否當作回饋可靠的證據？ | 可以，感知良好表示可行（P05、P01） | 不行，感知與實際正確性脫節（P06、P03） | P06 一方（唯一同時測感知與實際正確性） |
| 3 | LLM 回饋能否不經人工審核直接給學生？ | 在其任務中可以（P09、P08） | 不宜，錯誤率與風險太高（P02、P06、P07） | 難以判斷，取決於任務；就錯誤率而言，人工編碼的一方較直接 |
| 4 | 回饋應該給程式碼範例，還是隱藏答案？ | 學生期待足夠的程式碼範例（P01） | 直接給完整解答是缺點，好回饋應不洩漏答案（P02、P03、P09、P07） | 難以判斷（雙方都沒有學習成效證據） |
| 5 | 用 LLM 當評審來評估回饋品質是否可靠？ | 與人工標註高度一致（P07） | 有自我偏好偏誤，與人的一致性低於人與人（P09） | P09 一方（以此為研究問題）；P07 的驗證只支持它自己的設定 |

## 矛盾 1：較長的 LLM 回饋比較好還是比較差？
- **立場 A**（P09、P07）：較長的回饋傾向得到較高的品質評分；AI 中介回饋較長，也伴隨較好的修改稿。
  - 改寫：P09 發現回饋越長，量規評分大致越高，但長度本身不夠（最長的 TA 分數低於回饋短得多的 TA）；九位 TA 的平均分與字數 r = 0.498、p = 0.143，未達顯著。[P09, §Discussion；§Results]
  - 原文：「contain significantly more words」（M = 286 對 157 個英文字）[P07, §6.2.3]
- **立場 B**（P10、P02）：較長的回饋與較差的後續表現相關，或可能增加認知負荷。
  - 原文：「longer feedback was associated with lower next-submission correctness, more remaining attempts, and longer resubmission time」[P10, §Abstract]
  - 改寫：P02 認為 GPT-4 Turbo 的回饋太長（中位數 360 個英文字）且不依重要性排序，可能增加認知負荷。[P02, §4.1；§5 Discussion]
- **為什麼不同**：
  - 結果指標不同：P09 的結果是評分者依量規給的品質分數，P07 是修改稿品質，P10 是下一次提交是否正確與花多少時間，P02 只是作者的判斷、沒有測量。
  - 任務與長度範圍不同：P09 的 TA 回饋平均 17.5–83.2 個英文字（EiPE 短答），P10 的長度 1 SD 就是 204.9 字元（網頁開發除錯），P07 是整篇短文的多則評語。
  - 長度都沒有被單獨操弄：P07 的長度和 AI 建議、規準涵蓋率綁在一起；P10 明說長度分析只是相關，不是把同一訊息縮短的效果 [P10, §6 Limitations]。較長的訊息可能出現在較難的錯誤上（推論）。
- **證據評估**：P09 的長度相關只有 9 個 TA、未達顯著；P07 的長度不是被比較的變項；P10 有數千筆觀察與混合效果模型，但是觀察性資料。→ 較強：難以判斷。若問題限定為「入門程式課中，回饋長度與下一步除錯表現的關係」，B（P10）較強，但仍不是因果證據。

## 矛盾 2：學生的感知能否當作回饋可靠的證據？
- **立場 A**（P05、P01）：多數學生認為 LLM 回饋有用、正確或符合形成性準則，表示它可行。
  - 原文：「indicating that most students perceive LLM feedback as both useful and reliable」[P05, §IV Results & Discussion]
  - 原文：「This study demonstrated that ChatGPT could generate Java programming assignment feedback that students perceived as formative.」[P01, §Abstract]
- **立場 B**（P06、P03）：學生的感知和回饋實際上是否正確脫節，評分本身也可能被操弄。
  - 原文：「the feedback contained errors in 20% of cases; errors that often went unnoticed by the students」[P06, §Abstract]
  - 改寫：P03 的強制評分中，四位重度使用者幾乎都按最高分以跳過評分，排除後平均由 5.54 降到 5.05；也有學生重新整理頁面避開評分。[P03, §IV-A]
- **為什麼不同**：
  - 測量：P05 與 P01 沒有檢查回饋實際是否正確（P05 只比較 LLM 分數與選擇題對錯），P06 則由研究者把 64 則回饋逐一編碼為正確或有錯 [P06, §Method]。
  - 情境：P05 的回饋延遲 1–2 週、填問卷有加分 [P05, §III.3]；P01 在成績公布後才送回饋 [P01, §Experimental design]；P06 是程度很高的奧林匹亞參賽者，連他們都只有 2 人察覺錯誤 [P06, §Results]。
  - 量表品質：P05 的正確性題目在方法寫四點、結果寫六點量表 [P05, §III.3；§IV Results & Discussion]。
- **證據評估**：P06 是語料中唯一同時測量感知與實際正確性的研究，直接回答爭議點；但樣本小（38 人、64 則評分），Problem 1 的感知差異檢定（p = 0.2805）檢定力低，作者自己也說不能據此下結論。A 方樣本較大（P05 N = 730／565），但沒有測量爭議點的另一半（實際正確性）。→ 較強：B（理由：只有 B 方有實際正確性的資料；但「學生察覺不了錯誤」的推論仍只建立在一篇小樣本研究上）。

## 矛盾 3：LLM 回饋能否不經人工審核直接給學生？
- **立場 A**（P09、P08）：在他們研究的任務中，LLM 回饋已足以直接用於形成性回饋。
  - 改寫：P09 的作者認為 o1 的回饋在其量規上平均追平或超過 TA、且較穩定，因此可以用於 EiPE 題的形成性回饋。[P09, §9 Conclusions]
  - 原文：「supporting the safe deployment of natural language feedback in classroom settings」[P08, §4.5]
- **立場 B**（P02、P06、P07）：錯誤率與誤導風險使「全自動」不宜直接給初學者。
  - 改寫：P02 認為以目前的輸出，不建議全自動地直接交給初學者，較適合給助教或程度較好的學生使用。[P02, §5 Discussion]
  - 原文：「risks associated with uncritical reliance on LLM-based feedback」[P06, §Abstract]
  - 原文：「suggesting nontrivial error risk of using an AI-only pipeline」[P07, §7.2]
- **為什麼不同**：
  - 任務複雜度：A 方是用白話解釋一小段程式（P09）與「只指出一個重要問題」的簡短提示（P08）；B 方是完整的 Java 作業（P02）、多步驟物理解題（P06）與知識密集的經濟學短文（P07）。P06 的摘要也說 LLM 在較簡單的概念題表現較好（[P06, §Abstract]）。
  - 評估方法：P08 的 92.5% helpful 來自 GPT-4.1 擔任評審，摘錄中沒有報告人工驗證 [P08, §4.5]；P09 用人工盲評；P02 與 P06 用人工逐則編碼是否正確。
  - 模型與年代：P02 是 GPT-4 Turbo（2023–2024），P06 與 P07 是 GPT-4o，P08 是 gpt-4o-mini，P09 是 o1。
  - P07 的「AI-only 有風險」是從 TA 推翻 11.3% 判斷推得的「suggestive evidence」，並沒有實際比較 AI-only 條件 [P07, §7.2]。
- **證據評估**：雙方各自在自己的任務上成立，沒有一篇在同一任務上比較「AI-only」與「人工審核」。就「LLM 回饋有多少錯」這一點，B 方以人工編碼取得的錯誤率（P02 48% 不完整或不完全正確、P06 20% 有錯）比 A 方以 LLM 評審得到的 2.0% incorrect 更直接。→ 較強：難以判斷（取決於任務）；在錯誤率的測量上，B 較直接。

## 矛盾 4：回饋應該給程式碼範例，還是隱藏答案？
- **立場 A**（P01）：學生期待具體、能修正錯誤、附足夠程式碼範例的回饋。
  - 原文：「students generally expected specific and corrective feedback with sufficient code examples」[P01, §Abstract]
  - 改寫：117 則改進意見中有 8 則要求更多範例程式（正確解答或類似錯誤），16 則要求超出作業範圍的協助。[P01, §Results, RQ3]
- **立場 B**（P02、P03、P09、P07）：好的回饋應引導而不洩漏答案；直接給完整解答是缺點。
  - 改寫：P02 指出模型傾向直接給完整範例解答，而非逐步提示，列為缺點之一。[P02, §5 Discussion]
  - 原文：「provide feedback on programming tasks, without giving away the solution」[P03, §Abstract]
  - 改寫：P09 把「不洩漏答案」（Concealment of Answers）列為五項品質準則之一。[P09, §Rubric for feedback quality]
  - 原文：「much harder to craft helpful feedback that doesn't reveal the solution」[P07, §6.5.3]
- **為什麼不同**：A 方是學生的偏好（問卷開放題），B 方是設計原則或專家判斷。P01 的回饋在成績公布後才送出，學生不需要再交作業，想看解答可能很合理（推論）。P10 引用 Santos 等人指出學生偏好的格式不一定是表現最好的格式（語料外，依 P10 的引用）[P10, §5 Discussion]。
- **證據評估**：語料中沒有任何研究比較「附範例程式」與「隱藏答案」對學習的影響。P08 的自然語言提示被要求不給程式碼，與較高完成率相關，但沒有「給程式碼」的對照條件 [P08, §3.5；§4.3]。→ 較強：難以判斷（雙方都沒有學習成效的直接證據）。

## 矛盾 5：用 LLM 當評審來評估回饋品質是否可靠？
- **立場 A**（P07）：LLM 評估管線與人工標註高度一致，可以大規模使用。
  - 原文：「The LLM-human agreement was high for all steps」[P07, §5.6.3]
  - 補充：四個二元品質指標的 κ 介於 0.789–0.908；以 GPT-4o 評修改稿，對專家標註的 accuracy 84.6% [P07, §5.6.2；§5.6.3]。
- **立場 B**（P09）：LLM 評審與人的一致性低於人與人，且偏好自己的輸出。
  - 原文：「we also uncover significant self-preference bias when using LLMs to evaluate feedback quality」[P09, §Abstract]
  - 改寫：人與人的整體 QWK 約 0.55–0.58，人與 LLM 只有 0.31–0.41。[P09, §Results]
- **為什麼不同**：
  - 判斷形式：P07 是每個意見單位的 0／1 判斷；P09 是每項準則 0–2 分的序位評分。
  - 評審與被評者的關係：P09 是 o1 評 o1 自己的回饋；P07 用 GPT-4.1 評經 TA 編修、源自 GPT-4o 的回饋，另用 GPT-4o 評學生自己寫的短文。P07 自己也討論了生成—評估偏誤，並認為在學生寫的短文上影響較小 [P07, §5.6.2]。
  - 驗證樣本：P07 以兩位研究者標註的 100 則回饋為基準；P09 讓三位研究者評全部回饋。
- **證據評估**：兩者不必然互斥：二元判斷的高一致與序位評分的偏誤可能同時成立（推論）。P09 是唯一以此為研究問題的論文，B 方對「LLM 評審有偏誤」的證據較強；P07 的驗證只支持它自己的二元指標設定。值得注意的是，P07 的 RQ2 結論（AI 中介回饋在可行動性、語氣上較好）正是由 LLM 評估 AI 參與生成的文字，屬於 P09 警告的情境，雖然 P07 有人工驗證。P08 的回饋品質評估也用 GPT-4.1 評審，但摘錄未見人工驗證 [P08, §4.5]。→ 較強：B（P09）。
