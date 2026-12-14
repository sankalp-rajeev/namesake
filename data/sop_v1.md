1. **Identity, per article.** Apply the tests in this order: NO_MATCH first, then MATCH, then INSUFFICIENT. Age means completed years at the article's publication date; if the article gives a date of birth instead of an age, compute the age. If it gives only a birth year, compare birth years instead.
   - Spelling and transliteration variants (Mohammed/Muhammad, Aleksandr/Alexander) and the same name in a different order (surname first) count as the same name. Surname plus first initial only is a partial name.
   - **NO_MATCH** if the article's age differs from the customer's age at publication by more than 1 year (or the birth years differ by more than 1), or the article's nationality or residence country differs from the customer's.
   - **MATCH** if the name matches (exactly, as a variant or reordered), and both an age, date of birth or birth year and a country are stated and consistent.
   - **INSUFFICIENT** otherwise: nothing conflicts, but something is missing or the name is partial.
2. **Risk relevance, per article.** The article is risk-relevant only if all three hold:
   - (a) it reports that the person named was themselves charged with, convicted of, sanctioned by a regulator for, or placed under investigation for fraud, money laundering, bribery/corruption, sanctions evasion, terrorist financing or tax evasion. Being named only as a victim, a witness, or a relative or officer of someone else who faces the action does not count, and neither does a civil lawsuit or a regulatory action for any other breach, even if it uses words like "fraud";
   - (b) it was published ≤ 6 years before the review date;
   - (c) no later article in the file reports that the matter ended in acquittal, dismissal or dropped charges. If a later article resolves only some of the charges, the article stays risk-relevant.
   
   Traffic offences, civil disputes and positive coverage are not risk-relevant. An article that reports an acquittal, dismissal or dropped charges is not risk-relevant itself, unless it also reports charges that remain open; those remaining charges are judged under (a) to (c).
3. **Decision.** ESCALATE if any article has identity MATCH or INSUFFICIENT and is risk-relevant. Otherwise CLEAR.
4. **Note.** 2–4 sentences: the deciding article(s), why, and the decision. Cite evidence IDs, and use only facts from the file.
