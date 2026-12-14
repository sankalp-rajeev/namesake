1. **Identity, per article.** Apply the tests in this order: NO_MATCH first, then MATCH, then INSUFFICIENT. Age means completed years at the article's publication date.
   - Spelling and transliteration variants (Mohammed/Muhammad, Aleksandr/Alexander) count as the same name. Surname plus first initial only is a partial name.
   - **NO_MATCH** if the article's age or DOB differs from the customer's age at publication by more than 1 year, or the article's nationality or residence country differs from the customer's.
   - **MATCH** if the name matches (exactly or as a variant) and both age/DOB and country are stated and consistent.
   - **INSUFFICIENT** otherwise: nothing conflicts, but something is missing or the name is partial.
2. **Risk relevance, per article.** The article is risk-relevant only if all three hold:
   - (a) it reports a charge, conviction, regulatory sanction or investigation for fraud, money laundering, bribery/corruption, sanctions evasion, terrorist financing or tax evasion;
   - (b) it was published ≤ 6 years before the review date;
   - (c) no later article in the file reports acquittal, dismissal or dropped charges in that matter.
   
   Traffic offences, civil disputes, positive coverage, and an article that itself reports an acquittal are not risk-relevant.
3. **Decision.** ESCALATE if any article has identity MATCH or INSUFFICIENT and is risk-relevant. Otherwise CLEAR.
4. **Note.** 2–4 sentences: the deciding article(s), why, and the decision. Cite evidence IDs, and use only facts from the file.
