# 2025–2026 支持（與限制）AI 輔助文獻分析的權威文獻

整理日期：2026-12-11
用途：作為「九步驟文獻分析」Claude Code plugin／skills 的設計依據。九步驟來源：李先泰（2026 年 3 月 12 日），〈AI 正在重新定義學術研究〉，數位時代。<https://www.bnext.com.tw/article/90291/ai-redefining-academic-research-literature-analysis>

## 一句話結論

2025–2026 的權威意見（Cochrane、Campbell、JBI、CEE 聯合立場聲明）與實證研究一致支持「人工監督下的 AI 輔助」，不支持「全自動」。證據最強的是資料擷取、篩選與方法品質評估；最弱的是由模型憑記憶產生引用、以及摘要與綜合時的過度概括。所以 plugin 的設計應該：只分析使用者放進資料夾的論文、每個主張都標出處、在關鍵步驟留下人工檢核點，並記錄模型版本與提示詞。

## 對設計的四個直接啟示

1. **「論文須放在一個資料夾」這個前提有文獻支持。** 讓 GPT-4o 憑記憶寫文獻回顧，約 20% 引用是捏造的，真實引用中約 45% 有錯誤（Linardon et al., 2025）。只分析使用者提供的檔案，可以避開這個最大風險。
2. **每一步保留人工檢核。** 聯合立場聲明與 Cochrane 快速回顧方法組都明言：不要用 AI 全自動完成任何一步，人類作者負最終責任（Flemyng et al., 2025；Gartlehner, Nussbaumer-Streit et al., 2025）。
3. **記錄 AI 使用。** 需揭露工具、版本、日期、用途、受影響步驟與限制；生成式模型要保留提示詞（同上）。plugin 可自動輸出一份「AI 使用揭露」附錄。
4. **用結構化提示，並提防過度概括。** 結構化的逐題提示能明顯提高方法品質判斷的準確度（Huang et al., 2025）；而 LLM 摘要比人寫的摘要更常把結論講得過寬（Peters & Chin-Yee, 2025）。

## 九步驟對照

| 步驟 | 有支持的文獻 | 需要提防的文獻 | 對 plugin 的含意 |
|---|---|---|---|
| 1 進場協議（作者、年份、核心主張、分群） | Gartlehner, Kugley et al. (2025)；Kataoka et al. (2026) | Kataoka et al. (2026)：數值欄位準確度較低 | 擷取結果要附檔名與頁碼，讓使用者抽查 |
| 2 矛盾偵測 | — | Javaji et al. (2025)：LLM 連結分散證據與主張的能力仍有明顯限制 | 每個矛盾都要並列兩方原文段落 |
| 3 引用鏈追蹤 | — | Linardon et al. (2025)：憑記憶產生的引用常捏造或有誤 | 只在資料夾內的論文之間追溯；資料夾外的來源標示「未查核」 |
| 4 研究缺口掃描 | 未找到 2025–2026 經同儕審查、直接驗證 LLM 找研究缺口的研究 | Lai et al. (2026)：LLM 評估研究多半缺乏可查核的防護措施 | 將缺口定位為「待人工確認的假設」 |
| 5 研究方法審核 | Huang et al. (2025)：結構化提示下逐題判斷準確度約 83% | 同篇：整體判斷準確度僅約 57–70% | 用逐題檢核表，再由規則推出整體判斷 |
| 6 假設殺手 | 未找到直接證據 | Peters & Chin-Yee (2025) | 每個假設需列出依賴它的論文與原文 |
| 7 知識地圖 | Wen et al. (2026)：GPT-4o 歸納主題與人類主題語意接近 | 同篇：主題過於寬泛，需人工修正 | 地圖輸出後安排一次人工修訂 |
| 8 主文獻綜合 | Wen et al. (2026) | Peters & Chin-Yee (2025)：26–73% 摘要過度概括 | 綜合句要標示證據強度與來源數 |
| 9「所以呢？」測試 | — | Peters & Chin-Yee (2025) | 以「誠實承認的未知」欄位對沖過度概括 |
| 整體框架 | Flemyng et al. (2025)；Gartlehner, Nussbaumer-Streit et al. (2025)；Lieberum et al. (2025)；Harasgama et al. (2026) | Lai et al. (2026) | 人在迴路、透明揭露、不全自動 |
| （選用）前置篩選 | Oami et al. (2025)；Tran et al. (2025) | Oami et al. (2025)：敏感度與特異度此消彼長 | 若日後加上篩選功能，可當第二篩選者 |

## 附註解的文獻清單

### A. 官方立場與指引

1. **Flemyng, E., Noel-Storr, A., Macura, B., Gartlehner, G., Thomas, J., et al. (2025).** Position statement on artificial intelligence (AI) use in evidence synthesis across Cochrane, the Campbell Collaboration, JBI, and the Collaboration for Environmental Evidence 2025. *JBI Evidence Synthesis, 23*(11), 2162–2166. https://doi.org/10.11124/JBIES-25-00480
   四大證據綜合組織的聯合聲明（同步刊於 Cochrane Database of Systematic Reviews、Campbell Systematic Reviews、Environmental Evidence）。AI 可用，但必須在人工監督下，且能證明不損及方法嚴謹度；凡由 AI 做或建議判斷的地方都要完整揭露工具、版本、日期、用途與限制；支持 RAISE 建議。這是 plugin 最有分量的依據。（作者共 13 位，此處只列前 5 位。）

2. **Gartlehner, G., Nussbaumer-Streit, B., Hamel, C., Garritty, C., Griebler, U., King, V. J., Devane, D., & Kamel, C. (2025).** Responsible integration of artificial intelligence in rapid reviews: A position statement from the Cochrane Rapid Reviews Methods Group. *Cochrane Evidence Synthesis and Methods, 3*(6), e70063. https://doi.org/10.1002/cesm.70063
   明列七項原則：不全自動化任何步驟、AI 作為品質檢查的第二道關、在「AI 使用揭露」段落記錄工具與提示詞、作者負責、注意版權與資料保護。可直接轉成 plugin 的檢核規則。

### B. 整體回顧（AI 在文獻回顧的現況）

3. **Lieberum, J.-L., Toews, M., Metzendorf, M.-I., Heilmeyer, F., Siemens, W., Haverkamp, L. C. A. S., Böhringer, D., Meerpohl, J. J., & Eisele-Metzger, A. (2025).** Large language models for conducting systematic reviews: On the rise, but not yet ready for use—A scoping review. *Journal of Clinical Epidemiology, 181*, 111746. https://doi.org/10.1016/j.jclinepi.2025.111746
   37 篇 LLM 研究中，最常用於檢索、篩選與資料擷取；篩選與擷取最常被評為有前景，檢索最常被評為不理想。結論：謹慎使用、限於特定任務、須人工監督。（書目資料取自圖書館目錄，內容摘要取自其 medRxiv 預印本。）

4. **Harasgama, S., Pearce, H., Appel, C., Loftus, L., Painter, H., Kuhn, I., Karpusheff, J., Ceesay, A., & Ford, J. (2026).** Artificial intelligence tools for automating evidence synthesis: Scoping review. *Journal of Medical Internet Research, 28*, e81597. https://doi.org/10.2196/81597
   222 篇研究，2024 年起 LLM 研究暴增；很少研究在真實回顧情境測試，也很少量化節省的時間；建議保留人在迴路。

5. **Lai, H., Sousa-Pinto, B., Cao, C., Moher, D., Estill, J., Liu, J., Zhao, W., Wang, Y., Ye, Z., Tong, B., Yang, Z., Luo, X., Wang, B., Li, Y., Pan, B., Zhang, L., Tian, J., Chen, Y., Shi, N., & Ge, L. (2026).** Large language models for systematic reviews were reported to perform well but rarely with verifiable safeguards: A cross-sectional study. *Journal of Clinical Epidemiology, 197*, 112383. https://scholars.hkbu.edu.hk/en/publications/large-language-models-for-systematic-reviews-were-reported-to-per/
   分析 229 篇研究、440 項任務：報告透明度中等，99.8% 的任務沒有在調整提示前鎖定測試集。提醒：「表現很好」的報告本身也需要保留看待。（未看到 DOI。）

### C. 實證：資料擷取、方法評估、篩選

6. **Gartlehner, G., Kugley, S., Crotty, K., Viswanathan, M., Dobrescu, A., Nussbaumer-Streit, B., Booth, G., Treadwell, J. R., Han, J. M., Wagner, J., Apaydin, E. A., Coppola, E. L., Maglione, M., Hilscher, R., Chew, R., Pilar, M., Swanton, B., & Kahwati, L. C. (2025).** Artificial intelligence–assisted data extraction with a large language model: A study within reviews. *Annals of Internal Medicine, 178*(12), 1763–1771. https://doi.org/10.7326/ANNALS-25-00739
   在 6 個進行中的系統性回顧裡做前瞻比較（63 篇研究、9,341 個資料項）。用 Claude 初擷、人工核對，準確度 91.0%，純人工 89.0%；每篇省下中位數 41 分鐘。最常見的錯誤是漏擷。這是「Claude＋人工核對」最直接的頂刊證據，支持步驟 1。

7. **Kataoka, Y., Takayama, T., Yoshimura, K., So, R., Tsujimoto, Y., Yamagishi, Y., Takagi, S., Furukawa, Y., Sakata, M., Bašić, Đ., Cipriani, A., Cuijpers, P., Karyotaki, E., Harrer, M., Leucht, S., Homiar, A., Ostinelli, E. G., Miguel, C., Rodolico, A., & Furukawa, T. A. (2026).** Automating the data extraction process for systematic reviews using GPT-4o and o3. *Research Synthesis Methods, 17*(1), 42–62. https://doi.org/10.1017/rsm.2025.10030
   全自動擷取在更新檢索資料集只有約 75% 準確度；文字欄位比數值欄位好；分批擷取比一次全擷好（96.3% vs 84.4%）。作者結論：數值擷取還不能取代人工。支持「分批處理、人工核對數字」的設計。

8. **Huang, J., Lai, H., Zhao, W., Xia, D., Bai, C., Sun, M., Liu, J., Liu, J., Pan, B., Tian, J., & Ge, L. (2025).** Large language model–assisted risk-of-bias assessment in randomized controlled trials using the revised risk-of-bias tool: Evaluation study. *Journal of Medical Internet Research, 27*, e70450. https://doi.org/10.2196/70450
   以 Claude 3.5 Sonnet 做 RoB 2：逐題判斷平均準確度 83.2%，但整體判斷只有 57.5–70%；改由規則從逐題答案推出整體判斷後，大幅提升（例如 70% 升到 90%）。支持步驟 5 用「逐題檢核表＋規則」的寫法。

9. **Oami, T., Okada, Y., & Nakada, T. (2025).** Optimal large language models to screen citations for systematic reviews. *Research Synthesis Methods, 16*(6), 859–875. https://doi.org/10.1017/rsm.2025.10014
   比較 GPT-4o、Gemini 1.5 Pro、Claude 3.5 Sonnet、Llama 3.3 70B 篩選文獻：敏感度與特異度互有取捨，重複執行一致性高。

10. **Tran, V.-T., Grana Possamai, C., Boutron, I., & Ravaud, P. (2025).** Using large language models to directly screen electronic databases as an alternative to traditional search strategies such as the Cochrane highly sensitive search for filtering randomized controlled trials in systematic reviews. *Research Synthesis Methods, 16*(6), 1035–1041. https://doi.org/10.1017/rsm.2025.10034
    GPT-4o-mini 找出全部 210 篇 RCT，人工篩選量約減半；作者強調這是概念驗證，複雜納入條件仍需驗證。

### D. 綜合、主題分析與風險

11. **Wen, C., Clough, P., Paton, R., et al. (2026).** Leveraging large language models for thematic analysis: A case study in the charity sector. *AI & Society, 41*, 731–748. https://doi.org/10.1007/s00146-025-02487-4
    GPT-4o 演繹編碼與人類有相當一致性，歸納出的主題與人類主題語意接近但偏寬泛；省下的時間大多被人工審查抵銷。提出「LLM 先標註、再當驗證者、人類做最終決定」的雙角色框架，適合套在步驟 7、8。

12. **Peters, U., & Chin-Yee, B. (2025).** Generalization bias in large language model summarization of scientific research. *Royal Society Open Science, 12*(4). https://doi.org/10.1098/rsos.241776
    10 個 LLM、4,900 份摘要：26–73% 的摘要把結論講得比原文更廣，比人寫摘要高近 5 倍；明確要求「準確」也擋不住，新模型反而更嚴重。直接關係到步驟 8、9。（書目資料取自 DOAJ 圖書館目錄與 arXiv 版本。）

13. **Linardon, J., Jarman, H. K., McClure, Z., Anderson, C., Liu, C., & Messer, M. (2025).** Influence of topic familiarity and prompt specificity on citation fabrication in mental health research using large language models: Experimental study. *JMIR Mental Health, 12*, e80371. https://doi.org/10.2196/80371
    GPT-4o 寫 6 篇文獻回顧，176 筆引用中 19.9% 捏造，真實引用 45.4% 有錯（以 DOI 錯誤最多）；越冷門的主題捏造越多。這是「論文必須由使用者提供在資料夾」最直接的理由，也支持步驟 3 只在資料夾內追溯。

14. **Javaji, S. R., Cao, Y., Li, H., Yu, Y., Muralidhar, N., & Zhu, Z. (2025).** Can AI validate science? Benchmarking LLMs on claim→evidence reasoning in AI papers. In *Proceedings of IJCNLP-AACL 2025* (pp. 2355–2379). Association for Computational Linguistics. https://aclanthology.org/2025.ijcnlp-long.127
    CLAIM-BENCH 顯示 LLM 處理複雜科學主張與證據的能力仍有明顯限制；逐一、多輪提示較好但成本較高。支持步驟 2 要並列原文、分批逐一比對。

## 查找範圍與限制

- 搜尋範圍：PubMed／PMC、Cambridge Core（Research Synthesis Methods）、JMIR、Springer、ACL Anthology、機構典藏與圖書館目錄、一般網路搜尋。
- 每篇都打開了出處頁核對書目。Annals 那篇的出版社頁面打不開，書目改由 RTI 機構頁核對；Lieberum、Peters & Chin-Yee 的書目由圖書館目錄核對。
- 打不開而未列入：*Journal of Biomedical Informatics*（2026）的〈Performance of large language models in data extraction for evidence synthesis: A systematic review〉，ScienceDirect 與 PubMed 頁面都無法讀取，無法核對。
- 證據多半來自醫學／健康領域的系統性回顧；教育或學習科學領域專門驗證 LLM 做文獻綜合的同儕審查研究，這次沒有找到夠權威的。
- 九步驟中的「研究缺口」與「假設檢驗」是詮釋性任務，沒找到直接驗證研究；目前只能以上述原則（人工檢核、標出處）支撐。
- 本清單是對文獻的整理，未包含尚未經同儕審查的 arXiv 預印本作為支持證據。
