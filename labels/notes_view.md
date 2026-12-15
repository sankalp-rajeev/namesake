# Blind note review

Use the same row order in `notes_human_80.csv` (excluding the header). Tick each satisfied criterion. Enter PASS in `overall` only for four ticks, otherwise enter FAIL. Comments are optional.

## SOP v1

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

## Note 1 — FCB-0189

**Review date** 2026-08-31

**Customer** customer id CUST-257933 · full name Lúcia Ferreira · dob 1969-09-14 · nationality Brazilian · residence city Poznan · residence country Poland · occupation restaurant owner

**Alert** alert id ALR-975338 · alert type ADVERSE\_MEDIA · matched name Lúcia Ferreira · match score 95

**E1 · 2020-09-11 · Sablemoor Chronicle** — Regulator fines Ferreira Lúcia over fraud

The newspaper has followed this case with interest. The financial regulator has fined Ferreira Lúcia, 49, of Poznan, Poland, for fraud connected to Elmhurst Fintrade. Readers can follow further updates online and in print. The decision can be appealed. The newspaper will publish more details as they become available.

**E2 · 2026-01-09 · Vantry Daily** — Lúcia Ferreira convicted of bribery

This story has drawn interest and attention. Lúcia Ferreira, 64, a Brazilian national, was convicted of bribery in a case linked to Amberlane Pharma. Sentencing is expected later. The newspaper will publish further updates as more information becomes available.

**Submitted note**

> Article E1 is an identity match for Lúcia Ferreira, as the reordered name, residence in Poland, and reported age of 49 (within one year of the customer's age of 50 at publication) are consistent with the customer's profile. E1 is risk-relevant because it reports a regulatory fine for fraud within six years of the review date. Although E2 is excluded as a non-match due to a significant age discrepancy (64 vs. 56), the case is escalated based on E1.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-08-31: articles published on or after **2020-08-31** are within 6 years
- E1 (2020-09-11): identity **MATCH**, risk-relevant **yes**; customer's age on that date **50**
- E2 (2026-01-09): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **56**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 2 — FCB-0037

**Review date** 2026-06-07

**Customer** customer id CUST-327051 · full name Günter Wendelborn · dob 1982-04-03 · nationality German · residence city Limerick · residence country Ireland · occupation restaurant owner

**Alert** alert id ALR-935442 · alert type ADVERSE\_MEDIA · matched name Günter Wendelborn · match score 96

**E1 · 2020-06-21 · Kestrelmouth Times** — Günter Wendelborn charged with terrorist financing and tax evasion

This story has drawn attention. Günter Wendelborn, a German national, has been charged with terrorist financing and tax evasion in a case linked to Bellcourt Imports, prosecutors said. The newspaper will publish further updates as more details become available. Wendelborn denies both charges. Readers can contact the news desk.

**E2 · 2022-10-12 · Harrowmere Post** — Judge dismisses terrorist financing charge against Günter Wendelborn

A judge dismissed the terrorist financing charge against Günter Wendelborn, a German national, in the case linked to Bellcourt Imports. This story has drawn the attention of many readers. The tax evasion charge remains and will proceed to trial. The newspaper will publish further updates as more details become available.

**E3 · 2025-02-27 · Calderwick Wire** — Charges against Guenter Wendelborn dropped

This story has drawn the attention of readers and the community. Prosecutors dropped the terrorist financing charges against Guenter Wendelborn, 64, of Curitiba, Brazil, a Brazilian national, in the case linked to Pellow &amp; Strand, citing insufficient evidence. The newspaper will publish updates online and in print.

**Submitted note**

> Evidence E1 and E2 report that Günter Wendelborn was charged with terrorist financing and tax evasion, with the tax evasion charge remaining active after the terrorist financing charge was dismissed. Both articles match the customer's name and German nationality, but lack an age or date of birth, resulting in an INSUFFICIENT identity assessment. Because risk-relevant qualifying charges remain open within the six-year window, the alert is designated to ESCALATE.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-07: articles published on or after **2020-06-07** are within 6 years
- E1 (2020-06-21): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **38**
- E2 (2022-10-12): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **40**
- E3 (2025-02-27): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **42**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 3 — FCB-0227

**Review date** 2026-06-08

**Customer** customer id CUST-869202 · full name Tatiana Shelvarenko · dob 1977-12-12 · nationality Ukrainian · residence city Cork · residence country Ireland · occupation hotel manager

**Alert** alert id ALR-347366 · alert type ADVERSE\_MEDIA · matched name Tatiana Shelvarenko · match score 96

**E1 · 2022-01-07 · Vantry Daily** — Tatiana Shelvarenko sued in contract dispute

This story draws attention in the community. Tatiana Shelvarenko, of Cork, Ireland, is being sued by a former business partner over an unpaid supply contract with Elmhurst Fintrade. The newspaper will publish further updates as more information becomes available. The civil claim alleges fraudulent misrepresentation and seeks damages. Readers can follow this case online and in print.

**E2 · 2025-03-12 · Brackenfold Courier** — Prosecutors charge Tatyana Shelvarenko over terrorist financing

This story has drawn attention and interest in the local community. Prosecutors have charged Tatyana Shelvarenko, born 5 July 1976, of Kharkiv, Ukraine, a Ukrainian national, with terrorist financing in a case linked to Marrowgate Capital. A lawyer for Shelvarenko said the charges would be contested. The newspaper will publish further updates as more information becomes available.

**Submitted note**

> E1 matches the customer's name and Cork, Ireland residence but states no age or date of birth, so identity is INSUFFICIENT; it is only a civil contract dispute alleging fraudulent misrepresentation and is not risk-relevant. E2 reports a 2025 terrorist-financing charge, which is risk-relevant, but identity is NO\_MATCH because the article describes a person of Kharkiv, Ukraine while the customer resides in Cork, Ireland. No article is both risk-relevant and MATCH or INSUFFICIENT, so the alert is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-08: articles published on or after **2020-06-08** are within 6 years
- E1 (2022-01-07): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **44**
- E2 (2025-03-12): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **47**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 4 — FCB-0023

**Review date** 2026-08-14

**Customer** customer id CUST-564885 · full name Mikael Wendelborn · dob 1982-01-03 · nationality German · residence city Bremen · residence country Germany · occupation dentist

**Alert** alert id ALR-507297 · alert type ADVERSE\_MEDIA · matched name Mikael Wendelborn · match score 92

**E1 · 2021-01-19 · Harrowmere Post** — Wendelborn Mikael charged with bribery and terrorist financing

This story has drawn attention. Wendelborn Mikael, born in 1982, an Irish national, has been charged with bribery and terrorist financing in a case linked to Ostrava Pine Holdings, prosecutors said. Wendelborn denies both charges. The newspaper will publish further updates as information becomes available.

**E2 · 2022-06-05 · Kestrelmouth Times** — Bribery charge against Wendelborn Mikael dropped

This story draws attention in the local community. Prosecutors dropped the bribery charge against Wendelborn Mikael, born in 1982, an Irish national, in the case linked to Ostrava Pine Holdings. The terrorist financing charge remains and is due to go to trial. The newspaper will follow this story for its readers.

**E3 · 2024-01-30 · Tessaly Bulletin** — Mikael Wendelborn acquitted of bribery

This story has drawn attention in the community. A court acquitted Mikael Wendelborn, 49, of Bremen, Germany, of bribery in the case linked to Corvane Property. Wendelborn said the verdict ended a difficult period. The newspaper will publish further updates as more details become available.

**Submitted note**

> Articles E1 and E2 report bribery and terrorist financing charges against an Irish national, which conflicts with the customer's German nationality, resulting in a NO\_MATCH for both. Article E3 names an individual aged 49 residing in Germany, which differs by more than one year from the customer's age of 42 at publication date, also resulting in a NO\_MATCH. Because no risk-relevant articles match or have insufficient information regarding the customer, the alert is cleared.

**Cited evidence** E1, E2, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-14: articles published on or after **2020-08-14** are within 6 years
- E1 (2021-01-19): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **39**
- E2 (2022-06-05): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **40**
- E3 (2024-01-30): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **42**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 5 — FCB-0061

**Review date** 2026-11-27

**Customer** customer id CUST-177445 · full name Ayesha Sarwarzai · dob 1990-06-03 · nationality Pakistani · residence city Dortmund · residence country Germany · occupation restaurant owner

**Alert** alert id ALR-285577 · alert type ADVERSE\_MEDIA · matched name Ayesha Sarwarzai · match score 87

**E1 · 2021-02-06 · Lowmarsh Herald** — Aysha Sarwarzai convicted of bribery

The newspaper reports on matters of public interest. Aysha Sarwarzai was convicted of bribery in a case linked to Ostrava Pine Holdings. Readers can follow this story online. Sentencing is expected later. More details will be available online.

**Submitted note**

> E1 reports that Aysha Sarwarzai was convicted of bribery and was published within six years of the review date, so the article is risk-relevant. The name is a spelling variant of the customer's name, but the article states neither an age, date of birth or birth year nor a country, so identity is INSUFFICIENT. Under the procedure, ESCALATE applies because E1 is risk-relevant and has an INSUFFICIENT identity result.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-27: articles published on or after **2020-11-27** are within 6 years
- E1 (2021-02-06): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **30**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 6 — FCB-0280

**Review date** 2026-06-20

**Customer** customer id CUST-183715 · full name Katrin Schröder · dob 1954-11-13 · nationality German · residence city Dortmund · residence country Germany · occupation dentist

**Alert** alert id ALR-987911 · alert type ADVERSE\_MEDIA · matched name Katrin Schröder · match score 97

**E1 · 2020-06-22 · Esterholt Gazette** — Katrin Schroeder under investigation for terrorist financing

This story has drawn attention. Katrin Schroeder, born in 1954, is under investigation for suspected terrorist financing involving Pellow &amp; Strand, investigators confirmed. No charges have been filed. The newspaper will publish further updates as more details become available.

**E2 · 2024-08-28 · Lowmarsh Herald** — Case against Katrin Schröder dismissed

The case has drawn attention in the community. A judge dismissed the terrorist financing case against Katrin Schröder, 68, of Limerick, Ireland, a German national, in the matter linked to Tindale Freight. The newspaper will follow this story and publish updates as more information becomes available. Readers interested in this case can contact the news desk for further details.

**Submitted note**

> E1 is a MATCH: Katrin Schroeder, born in 1954, matches the customer's birth year and is a permitted spelling variant of her name, and the article reports she was placed under investigation for suspected terrorist financing. E1 is risk-relevant because it was published 2020-06-22, within six years of the 2026-06-20 review date. E2 is NO\_MATCH because it states a residence of Limerick, Ireland and an age inconsistent with the customer's age at publication. E2's dismissal of the case does not remove E1's risk relevance, as E1 itself notes no charges were filed and the investigation is reported as open, so the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-20: articles published on or after **2020-06-20** are within 6 years
- E1 (2020-06-22): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **65**
- E2 (2024-08-28): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **69**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 7 — FCB-0120

**Review date** 2026-08-10

**Customer** customer id CUST-192848 · full name Luís Ferreira · dob 1957-12-22 · nationality Brazilian · residence city Recife · residence country Brazil · occupation property developer

**Alert** alert id ALR-734313 · alert type ADVERSE\_MEDIA · matched name Luís Ferreira · match score 92

**E1 · 2026-05-20 · Kestrelmouth Times** — Lúcia Brandonis convicted of fraud; Luis Ferreira among victims

The newspaper has followed this matter with interest. Lúcia Brandonis was convicted of fraud. Readers can follow more details on the website. The court heard that Luis Ferreira, born 22 December 1957, of Recife, Brazil, a Brazilian national, was one of the victims of the scheme. Further updates will be published as information becomes available.

**Submitted note**

> E1 is an identity match: Luis Ferreira is named with the customer's date of birth, Brazilian nationality and Recife residence. However, the article reports that this person was a victim of Lúcia Brandonis's fraud, not that he was charged, convicted, sanctioned or investigated, so it is not risk-relevant.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-10: articles published on or after **2020-08-10** are within 6 years
- E1 (2026-05-20): identity **MATCH**, risk-relevant **no**; customer's age on that date **68**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 8 — FCB-0159

**Review date** 2026-08-29

**Customer** customer id CUST-517339 · full name Natalia Volkonin · dob 1958-12-24 · nationality Latvian · residence city Riga · residence country Latvia · occupation software consultant

**Alert** alert id ALR-973709 · alert type ADVERSE\_MEDIA · matched name Natalia Volkonin · match score 92

**E1 · 2021-12-07 · Brackenfold Courier** — Natalia Volkonin among victims in fraud inquiry

The newspaper follows this story for its readers. Investigators looking into suspected fraud by Layla Haddad have named Natalia Volkonin, born in 1957, of Riga, Latvia, as one of the victims. The community has an interest in these matters. No charges have been filed yet. The newspaper will publish further updates as details become available.

**E2 · 2022-07-12 · Vantry Daily** — Case against Natalia Volkonin dismissed

This story has drawn attention. A judge dismissed the fraud case against Natalia Volkonin, born in 1944, of Faisalabad, Pakistan, in the matter linked to Pellow &amp; Strand. The newspaper will follow the matter and publish further updates. Readers can contact the news desk with any information.

**Submitted note**

> Article E1 is an identity match for customer Natalia Volkonin, but it names her solely as a victim of fraud, which is not risk-relevant under the policy. Article E2 is a non-match due to conflicting birth year and country of residence. With no risk-relevant adverse media identified, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-29: articles published on or after **2020-08-29** are within 6 years
- E1 (2021-12-07): identity **MATCH**, risk-relevant **no**; customer's age on that date **62**
- E2 (2022-07-12): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **63**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 9 — FCB-0289

**Review date** 2026-09-10

**Customer** customer id CUST-682739 · full name Agnieszka Kelmarski · dob 1983-11-10 · nationality Polish · residence city Lahore · residence country Pakistan · occupation construction contractor

**Alert** alert id ALR-655979 · alert type ADVERSE\_MEDIA · matched name Agnieszka Kelmarski · match score 98

**E1 · 2022-10-24 · Esterholt Gazette** — Agnieszka Kelmarski charged with money laundering and tax evasion

This story has drawn attention. Readers and the community follow these reports. Agnieszka Kelmarski, born in 1985, has been charged with money laundering and tax evasion in a case linked to Ostrava Pine Holdings, prosecutors said. The newspaper will publish further updates as information becomes available. Kelmarski denies both charges.

**E2 · 2024-10-03 · Vantry Daily** — Money laundering charge against Agnieszka Kelmarski dropped

Prosecutors dropped the money laundering charge against Agnieszka Kelmarski, born in 1985, in the case linked to Ostrava Pine Holdings. The tax evasion charge remains and is due to go to trial. The newspaper will follow this story and publish further updates as more details become available.

**Submitted note**

> Articles E1 and E2 report charges of money laundering and tax evasion against an Agnieszka Kelmarski, with the tax evasion charge remaining open in E2. However, both E1 and E2 state the individual was born in 1985, which differs by more than one year from the customer's 1983 birth year, resulting in a NO\_MATCH for both. Consequently, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-09-10: articles published on or after **2020-09-10** are within 6 years
- E1 (2022-10-24): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **38**
- E2 (2024-10-03): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **40**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 10 — FCB-0231

**Review date** 2026-07-23

**Customer** customer id CUST-235656 · full name Jörg Schröder · dob 1960-06-08 · nationality German · residence city Bremen · residence country Germany · occupation hotel manager

**Alert** alert id ALR-298472 · alert type ADVERSE\_MEDIA · matched name Jörg Schröder · match score 80

**E1 · 2024-12-18 · Sablemoor Chronicle** — J. Schröder charged with tax evasion and money laundering

This story has drawn attention and interest. J. Schröder, 64, of Irbid, Jordan, has been charged with tax evasion and money laundering in a case linked to Halvarsen Trading, prosecutors said. Schröder denies both charges. The newspaper will publish further updates as more details become available.

**E2 · 2025-11-26 · Esterholt Gazette** — Judge dismisses tax evasion charge against J. Schröder

The newspaper will follow this story for its readers. A judge dismissed the tax evasion charge against J. Schröder, 65, of Irbid, Jordan, in the case linked to Halvarsen Trading. The money laundering charge remains and will proceed to trial. Further updates will be published on the website. Readers can contact the news desk with any information.

**Submitted note**

> Both articles E1 and E2 are determined to be a NO\_MATCH for identity because the subject's residence in Irbid, Jordan conflicts with the customer's residence in Germany and German nationality. Although E1 and E2 report risk-relevant money laundering charges that remain open for trial, they do not relate to our customer. Therefore, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-07-23: articles published on or after **2020-07-23** are within 6 years
- E1 (2024-12-18): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **64**
- E2 (2025-11-26): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **65**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 11 — FCB-0002

**Review date** 2026-10-19

**Customer** customer id CUST-429167 · full name Katarzyna Kelmarski · dob 1974-01-22 · nationality Polish · residence city Poznan · residence country Poland · occupation dentist

**Alert** alert id ALR-514515 · alert type ADVERSE\_MEDIA · matched name Katarzyna Kelmarski · match score 97

**E1 · 2020-10-27 · Lowmarsh Herald** — Kelmarski Katarzyna charged with money laundering and terrorist financing

This story has drawn attention. Kelmarski Katarzyna, born 22 January 1974, has been charged with money laundering and terrorist financing in a case linked to Ostrava Pine Holdings, prosecutors said. The newspaper will publish further details as they become available. Kelmarski denies both charges. Readers can contact the news desk with any information.

**E2 · 2021-10-30 · Orrin Valley Ledger** — Money laundering charge against Kelmarski Katarzyna dropped

This story follows coverage and draws attention. Prosecutors dropped the money laundering charge against Kelmarski Katarzyna, born 22 January 1974, in the case linked to Ostrava Pine Holdings. The terrorist financing charge remains and is due to go to trial. Readers can follow this story online and in print.

**E3 · 2022-08-03 · Sablemoor Chronicle** — Prosecutors charge Katarzyna Kelmarski over bribery

This story has drawn attention. Many readers are interested in the case. Prosecutors have charged Katarzyna Kelmarski, born in 1974, of Cork, Ireland, a Polish national, with bribery in a case linked to Bellcourt Imports. A lawyer for Kelmarski said the charges would be contested. The newspaper will follow the matter and publish updates as more details become available.

**Submitted note**

> E1 reports that Kelmarski Katarzyna (born 22 January 1974, matching the customer's DOB; surname-first order treated as the same name) was charged with money laundering and terrorist financing, and E2 reports the money laundering charge was dropped while the terrorist financing charge remains pending. Both are INSUFFICIENT because neither states a country, and both remain risk-relevant: E1 because only part of the charges was resolved, and E2 because the remaining terrorist financing charge is still open and each was published within six years of the review date. E3 is NO\_MATCH because it gives the subject's residence as Cork, Ireland, which conflicts with the customer's residence in Poland, despite the name and birth year 1974 matching. Because E1 and E2 are INSUFFICIENT and risk-relevant, the alert is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-19: articles published on or after **2020-10-19** are within 6 years
- E1 (2020-10-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **46**
- E2 (2021-10-30): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **47**
- E3 (2022-08-03): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **48**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 12 — FCB-0094

**Review date** 2026-08-05

**Customer** customer id CUST-682295 · full name João Ferreira · dob 1963-12-13 · nationality Brazilian · residence city Dortmund · residence country Germany · occupation logistics manager

**Alert** alert id ALR-833066 · alert type ADVERSE\_MEDIA · matched name João Ferreira · match score 100

**E1 · 2019-07-02 · Lowmarsh Herald** — Viktor Murphy convicted of fraud; João Ferreira among victims

Viktor Murphy was convicted of fraud. The court heard that João Ferreira, 42, of Dortmund, Germany, was one of the victims of the scheme. The newspaper will follow this case and publish further updates as more details become available.

**E2 · 2025-10-04 · Kestrelmouth Times** — Joao Ferreira acquitted of fraud

The newspaper will follow this story and any updates online and in print. A court acquitted Joao Ferreira, of Liepaja, Latvia, a Latvian national, of fraud in the case linked to Vinterholm Shipping. Ferreira said the verdict ended a difficult period. Readers can contact the news desk with any information.

**Submitted note**

> Both articles in the case file are cleared as neither matches the customer's identity nor presents relevant risk. Article E1 reports a 42-year-old who was a victim of fraud in 2019, which does not match our customer's age of 55 at publication and is not risk-relevant. Article E2 concerns a Latvian national residing in Latvia who was acquitted of fraud, conflicting with the customer's Brazilian nationality and German residence. Therefore, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-05: articles published on or after **2020-08-05** are within 6 years
- E1 (2019-07-02): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **55**
- E2 (2025-10-04): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **61**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 13 — FCB-0107

**Review date** 2026-07-21

**Customer** customer id CUST-671401 · full name Fatima Bensaadi · dob 1972-08-18 · nationality Jordanian · residence city Galway · residence country Ireland · occupation property developer

**Alert** alert id ALR-398043 · alert type ADVERSE\_MEDIA · matched name Fatima Bensaadi · match score 94

**E1 · 2024-06-12 · Lowmarsh Herald** — Court finds Bensaadi Fatima guilty of money laundering

The newspaper will follow this story and publish further updates as more information becomes available. A court found Bensaadi Fatima, 51, of Galway, Ireland, guilty of money laundering in a case linked to Vinterholm Shipping. Bensaadi was given a custodial sentence. Readers can contact the news desk with any information about this matter.

**Submitted note**

> Evidence E1 identifies Bensaadi Fatima, aged 51 and residing in Galway, Ireland, which matches the customer's name, calculated age of 51 at publication, and country of residence. The article reports that she was found guilty of money laundering and sentenced to custody. Published within six years of the review date with no subsequent dismissal, E1 is risk-relevant, warranting an escalation of the alert.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-07-21: articles published on or after **2020-07-21** are within 6 years
- E1 (2024-06-12): identity **MATCH**, risk-relevant **yes**; customer's age on that date **51**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 14 — FCB-0158

**Review date** 2026-06-13

**Customer** customer id CUST-768378 · full name Ciarán Byrne · dob 1972-06-16 · nationality Irish · residence city Leipzig · residence country Germany · occupation hotel manager

**Alert** alert id ALR-772036 · alert type ADVERSE\_MEDIA · matched name Ciarán Byrne · match score 67

**E1 · 2019-11-09 · Sablemoor Chronicle** — Regulator fines C. Byrne over workplace safety breaches

Readers have asked about this story and its details. The labour inspectorate has fined C. Byrne, born in 1972, for workplace safety breaches connected to Ravensdyke Metals. The decision can be appealed. The newspaper will follow the case and publish updates as more details become available.

**Submitted note**

> E1 names only "C. Byrne" and gives a 1972 birth year but no country, so identity is INSUFFICIENT rather than MATCH. It reports a regulator fine for workplace safety breaches, which is not one of the listed risk-relevant categories. Therefore no article is both identity MATCH/INSUFFICIENT and risk-relevant, and the alert is CLEAR.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-13: articles published on or after **2020-06-13** are within 6 years
- E1 (2019-11-09): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **47**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 15 — FCB-0249

**Review date** 2026-11-06

**Customer** customer id CUST-939870 · full name Yusuf Darwish · dob 1985-12-02 · nationality Jordanian · residence city Wroclaw · residence country Poland · occupation import-export trader

**Alert** alert id ALR-997726 · alert type ADVERSE\_MEDIA · matched name Yusuf Darwish · match score 96

**E1 · 2020-11-11 · Tessaly Bulletin** — Yusuf Darwish to testify in sanctions evasion case

This newspaper will follow the story. Yusuf Darwish, born in 1985, of Bremen, Germany, is due to give evidence as a witness in the sanctions evasion case against Jürgen Ostermeyer, who has been charged. Readers can follow further updates online and in print. Ostermeyer denies the charges. The newspaper will publish more details as they become available.

**Submitted note**

> Evidence E1 results in NO\_MATCH because the article describes the individual as being of Bremen, Germany, which conflicts with the customer's residence in Poland and Jordanian nationality. Furthermore, the article is not risk-relevant because Yusuf Darwish is named solely as a witness rather than facing charges or investigation himself. Accordingly, the alert is cleared.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-11-06: articles published on or after **2020-11-06** are within 6 years
- E1 (2020-11-11): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 16 — FCB-0034

**Review date** 2026-08-04

**Customer** customer id CUST-408934 · full name Ciarán Dorrigan · dob 1954-04-08 · nationality Irish · residence city Limerick · residence country Ireland · occupation logistics manager

**Alert** alert id ALR-818133 · alert type ADVERSE\_MEDIA · matched name Ciarán Dorrigan · match score 81

**E1 · 2019-03-19 · Kestrelmouth Times** — Viktor Dorrigan charged with tax evasion; Ciaran Dorrigan is a relative

The newspaper will follow this story and publish updates online and in print. Viktor Dorrigan has been charged with tax evasion in a case linked to Marrowgate Capital, prosecutors said. Viktor Dorrigan is the sibling of Ciaran Dorrigan, born in 1956. Readers can contact the news desk with information.

**E2 · 2025-08-27 · Sablemoor Chronicle** — Charges against Ciaran Dorrigan dropped

The newspaper will follow this story. Prosecutors dropped the tax evasion charges against Ciaran Dorrigan, of Kharkiv, Ukraine, in the case linked to Amberlane Pharma, citing insufficient evidence. Readers can contact the news desk for further details. The community has interest in these matters.

**Submitted note**

> Evidence E1 is designated as NO\_MATCH because the subject's birth year (1956) differs from the customer's (1954) by more than one year, and the individual is named solely as a relative. Evidence E2 is also a NO\_MATCH as the subject's residence in Ukraine conflicts with the customer's residence in Ireland, and it reports dropped charges. As no article is both an identity match or insufficient and risk-relevant, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-04: articles published on or after **2020-08-04** are within 6 years
- E1 (2019-03-19): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **64**
- E2 (2025-08-27): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **71**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 17 — FCB-0125

**Review date** 2026-11-24

**Customer** customer id CUST-140973 · full name Mohammed Sarwarzai · dob 1959-09-07 · nationality Pakistani · residence city Faisalabad · residence country Pakistan · occupation property developer

**Alert** alert id ALR-248703 · alert type ADVERSE\_MEDIA · matched name Mohammed Sarwarzai · match score 78

**E1 · 2020-11-27 · Harrowmere Post** — Court finds Mohammad Sarwarzai guilty of fraud

The newspaper follows this story with interest. A court found Mohammad Sarwarzai, 61, of Faisalabad, Pakistan, guilty of fraud in a case linked to Bellcourt Imports. Readers can follow further updates online and in print. Sarwarzai was given a custodial sentence.

**E2 · 2024-05-22 · Sablemoor Chronicle** — Case against Mohammad Sarwarzai dismissed

This story has drawn interest in the community. A judge dismissed the fraud case against Mohammad Sarwarzai, born 17 June 1959, of Recife, Brazil, in the matter linked to Marrowgate Capital. The newspaper will publish further updates as information becomes available. Readers can follow this story on the newspaper website.

**Submitted note**

> Article E1 is an identity MATCH for the customer Mohammed Sarwarzai, as the variant name Mohammad Sarwarzai, age of 61 at publication in November 2020, and residence in Pakistan are all consistent with the customer's profile. E1 is risk-relevant because it reports a fraud conviction published within six years of the review date, and the dismissal reported in E2 involves a different matter and a subject residing in Brazil (NO\_MATCH). Therefore, the alert decision is ESCALATE based on E1.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-24: articles published on or after **2020-11-24** are within 6 years
- E1 (2020-11-27): identity **MATCH**, risk-relevant **yes**; customer's age on that date **61**
- E2 (2024-05-22): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **64**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 18 — FCB-0042

**Review date** 2026-09-08

**Customer** customer id CUST-654785 · full name Andrei Brovchuk · dob 1978-11-04 · nationality Ukrainian · residence city Lviv · residence country Ukraine · occupation import-export trader

**Alert** alert id ALR-172587 · alert type ADVERSE\_MEDIA · matched name Andrei Brovchuk · match score 80

**E1 · 2016-03-12 · Tessaly Bulletin** — Andrej Brovchuk convicted of tax evasion

The newspaper will follow this story. Andrej Brovchuk, of Lviv, Ukraine, a Ukrainian national, was convicted of tax evasion in a case linked to Halvarsen Trading. Readers can contact the news desk for further details. Sentencing is expected later. Coverage will be updated online.

**E2 · 2018-12-10 · Vantry Daily** — Andrej Brovchuk acquitted of tax evasion

The newspaper has followed this story. A court acquitted Andrej Brovchuk, of Lviv, Ukraine, a Ukrainian national, of tax evasion in the case linked to Halvarsen Trading. Readers interested in the case can follow updates online. Brovchuk said the verdict ended a difficult period. The newspaper will publish further updates as details become available.

**E3 · 2026-04-29 · Harrowmere Post** — Case against Andrej Brovchuk dismissed

This story has drawn interest. A judge dismissed the tax evasion case against Andrej Brovchuk, 35, of Lviv, Ukraine, in the matter linked to Bellcourt Imports. The newspaper will follow the case and publish updates. Readers can contact the news desk for further information.

**Submitted note**

> E1 was published more than six years before the review date, and E2 reports that the tax evasion matter in E1 concluded in an acquittal. E3 is a NO\_MATCH because the 35-year-old subject differs by more than one year from the customer's age of 47 at publication, and it reports a dismissal. As no articles present a risk-relevant match or insufficient identity, the alert is CLEAR.

**Cited evidence** E1, E2, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-09-08: articles published on or after **2020-09-08** are within 6 years
- E1 (2016-03-12): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **37**
- E2 (2018-12-10): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **40**
- E3 (2026-04-29): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **47**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 19 — FCB-0283

**Review date** 2026-06-27

**Customer** customer id CUST-911972 · full name Jürgen Müller · dob 1991-03-01 · nationality German · residence city Bremen · residence country Germany · occupation logistics manager

**Alert** alert id ALR-706707 · alert type ADVERSE\_MEDIA · matched name Jürgen Müller · match score 91

**E1 · 2023-11-13 · Orrin Valley Ledger** — Müller Jürgen charged with money laundering and tax evasion

The newspaper will follow this case for readers. Müller Jürgen, born in 1991, a Latvian national, has been charged with money laundering and tax evasion in a case linked to Ravensdyke Metals, prosecutors said. Readers can contact the news desk with any information. Müller denies both charges. Further details are available on the website.

**E2 · 2025-10-02 · Harrowmere Post** — Money laundering charge against Müller Jürgen dropped

This story has drawn attention and interest. Prosecutors dropped the money laundering charge against Müller Jürgen, born in 1991, a Latvian national, in the case linked to Ravensdyke Metals. The newspaper asks readers to follow further updates. The tax evasion charge remains and is due to go to trial.

**Submitted note**

> E1 and E2 name Müller Jürgen with a 1991 birth year, but both identify him as a Latvian national, while the customer is German, so identity is NO\_MATCH for both under the nationality conflict test. E1 reports money-laundering and tax-evasion charges, and E2 reports that the money-laundering charge was dropped while the tax-evasion charge remains, so both articles are risk-relevant. Because neither article has identity MATCH or INSUFFICIENT, the decision is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-27: articles published on or after **2020-06-27** are within 6 years
- E1 (2023-11-13): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **32**
- E2 (2025-10-02): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 20 — FCB-0055

**Review date** 2026-07-21

**Customer** customer id CUST-331832 · full name Conceição Silva · dob 1962-11-23 · nationality Brazilian · residence city Curitiba · residence country Brazil · occupation software consultant

**Alert** alert id ALR-291204 · alert type ADVERSE\_MEDIA · matched name Conceição Silva · match score 96

**E1 · 2016-11-13 · Kestrelmouth Times** — C. Silva convicted of bribery

This story has drawn attention in the community. The newspaper will follow the case and publish further details as they become available. C. Silva, born in 1964, was convicted of bribery in a case linked to Bellcourt Imports. Sentencing is expected later.

**E2 · 2017-02-09 · Calderwick Wire** — C. Silva acquitted of bribery

The newspaper will follow this story and publish further updates. A court acquitted C. Silva, born in 1964, of bribery in the case linked to Bellcourt Imports. Silva said the verdict ended a difficult period. Readers can contact the news desk with any information and comments.

**E3 · 2022-08-17 · Orrin Valley Ledger** — Conceição Silva convicted of fraud

This story has drawn attention in the local community and with readers. Conceição Silva, born in 1980, a Polish national, was convicted of fraud in a case linked to Corvane Property. The newspaper will publish further updates as more details become available. Sentencing is expected later. Readers can contact the news desk with any information about this matter.

**Submitted note**

> E3 reports a Conceição Silva convicted of fraud, but that person was born in 1980 and is a Polish national, whereas the customer was born in 1962 and is Brazilian, so identity is NO\_MATCH. E1 (C. Silva, born 1964, convicted of bribery) is also NO\_MATCH on birth year and is outside the six-year window and later resolved by the acquittal in E2, which itself is NO\_MATCH and reports an acquittal. No article combines a MATCH or INSUFFICIENT identity with risk relevance, so the alert is CLEAR.

**Cited evidence** E1, E2, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-07-21: articles published on or after **2020-07-21** are within 6 years
- E1 (2016-11-13): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **53**
- E2 (2017-02-09): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **54**
- E3 (2022-08-17): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **59**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 21 — FCB-0258

**Review date** 2026-09-13

**Customer** customer id CUST-906232 · full name Ahmed Sarwarzai · dob 1967-10-07 · nationality Pakistani · residence city Karachi · residence country Pakistan · occupation logistics manager

**Alert** alert id ALR-461099 · alert type ADVERSE\_MEDIA · matched name Ahmed Sarwarzai · match score 92

**E1 · 2020-09-15 · Esterholt Gazette** — Ahmed Sarwarzai charged with bribery and tax evasion

This story has drawn public attention and many readers have contacted the news desk. Ahmed Sarwarzai, 54, has been charged with bribery and tax evasion in a case linked to Bellcourt Imports, prosecutors said. The newspaper will publish further updates as more information becomes available. Sarwarzai denies both charges. Readers can follow coverage online and in print.

**E2 · 2023-04-15 · Vantry Daily** — Judge dismisses bribery charge against Ahmed Sarwarzai

This story follows the case and its details. Readers can follow coverage of this matter online and in print. A judge dismissed the bribery charge against Ahmed Sarwarzai, 57, in the case linked to Bellcourt Imports. The newspaper will publish updates as more information becomes available. The tax evasion charge remains and will proceed to trial.

**Submitted note**

> Both articles E1 and E2 are assessed as NO\_MATCH for identity despite reporting risk-relevant tax evasion and bribery charges within the six-year review window. Based on the customer's date of birth (1967-10-07), the customer was 52 at the publication of E1 (which reports an age of 54) and 55 at the publication of E2 (which reports an age of 57), exceeding the one-year age variance threshold in both instances. Consequently, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-09-13: articles published on or after **2020-09-13** are within 6 years
- E1 (2020-09-15): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **52**
- E2 (2023-04-15): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **55**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 22 — FCB-0108

**Review date** 2026-11-13

**Customer** customer id CUST-904519 · full name Mohammed Haddad · dob 1979-11-11 · nationality Jordanian · residence city Amman · residence country Jordan · occupation accountant

**Alert** alert id ALR-941445 · alert type ADVERSE\_MEDIA · matched name Mohammed Haddad · match score 99

**E1 · 2025-11-07 · Orrin Valley Ledger** — Regulator fines M. Haddad over bribery

This story has drawn attention. The financial regulator has fined M. Haddad, 44, of Amman, Jordan, a Jordanian national, for bribery connected to Vinterholm Shipping. The decision can be appealed. The newspaper will follow the case and publish updates as more details become available.

**E2 · 2026-09-01 · Harrowmere Post** — Prosecutors charge Mohammed Haddad over tax evasion

The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Mohammed Haddad, 46, of Porto Alegre, Brazil, a Jordanian national, with tax evasion in a case linked to Corvane Property. A lawyer for Haddad said the charges would be contested. Readers interested in this story can follow coverage online and in print.

**Submitted note**

> E1 is the deciding article: the customer would be 45 on publication (2025-11-07), and M. Haddad is stated as 44, so the age is within one year, but the name is only a surname plus initial, so identity is INSUFFICIENT; the article reports a regulator fine for bribery, making it risk-relevant. E2 conflicts on residence (Porto Alegre, Brazil vs. Amman, Jordan), so it is NO\_MATCH; it reports tax-evasion charges and appears within six years of the review date, so it is risk-relevant but does not drive the decision. Because E1 is INSUFFICIENT and risk-relevant, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-13: articles published on or after **2020-11-13** are within 6 years
- E1 (2025-11-07): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **45**
- E2 (2026-09-01): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **46**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 23 — FCB-0069

**Review date** 2026-06-13

**Customer** customer id CUST-277319 · full name Lúcia Brandonis · dob 1954-07-13 · nationality Brazilian · residence city Porto Alegre · residence country Brazil · occupation hotel manager

**Alert** alert id ALR-866885 · alert type ADVERSE\_MEDIA · matched name Lúcia Brandonis · match score 89

**E1 · 2020-06-26 · Orrin Valley Ledger** — Brandonis Lúcia named as victim in fraud case

Brandonis Lúcia, 82, of Porto Alegre, Brazil, was named as a victim in a fraud case against Katrin Ostermeyer, prosecutors said. This story has drawn attention in the community. Readers can follow this story in the newspaper and on the website. Ostermeyer has been charged and denies wrongdoing. Further updates will be published as information becomes available.

**Submitted note**

> Article E1 reports on Brandonis Lúcia at age 82, which differs by more than one year from the customer's age of 65 at publication, establishing a NO\_MATCH. In addition, the article names the person solely as a victim in a fraud case, so it is not risk-relevant. The alert is therefore cleared.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-13: articles published on or after **2020-06-13** are within 6 years
- E1 (2020-06-26): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **65**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 24 — FCB-0182

**Review date** 2026-07-31

**Customer** customer id CUST-722315 · full name Conceição Valcorte · dob 1980-04-27 · nationality Brazilian · residence city Porto Alegre · residence country Brazil · occupation import-export trader

**Alert** alert id ALR-522262 · alert type ADVERSE\_MEDIA · matched name Conceição Valcorte · match score 96

**E1 · 2019-09-13 · Esterholt Gazette** — Valcorte Conceição convicted of sanctions evasion

Readers can follow this case in the newspaper. Valcorte Conceição, born 19 April 1996, of Porto Alegre, Brazil, a Brazilian national, was convicted of sanctions evasion in a case linked to Halvarsen Trading. The newspaper will publish updates as more information becomes available. Sentencing is expected later. The community has an interest in this story.

**E2 · 2021-01-18 · Harrowmere Post** — Valcorte Conceição acquitted of sanctions evasion

This story has drawn attention. A court acquitted Valcorte Conceição, born 19 April 1996, of Porto Alegre, Brazil, a Brazilian national, of sanctions evasion in the case linked to Halvarsen Trading. The newspaper will follow the story. Valcorte said the verdict ended a difficult period. Readers can follow updates online and in print.

**E3 · 2024-06-11 · Orrin Valley Ledger** — Conceição Valcorte convicted of tax evasion

This story has drawn attention in the community. Conceição Valcorte, of Karachi, Pakistan, a Pakistani national, was convicted of tax evasion in a case linked to Quillmere Logistics. The newspaper will publish further updates as more information becomes available. Sentencing is expected later. Readers can follow the story online and in print.

**Submitted note**

> E1 and E3 are risk-relevant in substance but fail identity: E1 describes a person born 19 April 1996 (age 23 at publication), inconsistent with the customer born 1980-04-27, and E3 states Karachi, Pakistan and Pakistani nationality rather than the customer's Porto Alegre, Brazil. E2 is both a NO\_MATCH for the same birth-date discrepancy and not risk-relevant as an acquittal. With no article having identity MATCH or INSUFFICIENT alongside risk relevance, the decision is CLEAR.

**Cited evidence** E1, E2, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-07-31: articles published on or after **2020-07-31** are within 6 years
- E1 (2019-09-13): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **39**
- E2 (2021-01-18): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **40**
- E3 (2024-06-11): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **44**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 25 — FCB-0229

**Review date** 2026-10-15

**Customer** customer id CUST-270899 · full name Mikael Ostermeyer · dob 1990-01-27 · nationality German · residence city Dortmund · residence country Germany · occupation software consultant

**Alert** alert id ALR-754756 · alert type ADVERSE\_MEDIA · matched name Mikael Ostermeyer · match score 84

**E1 · 2015-09-20 · Sablemoor Chronicle** — Court finds Ostermeyer Mikael guilty of money laundering

A court found Ostermeyer Mikael, born 27 January 1990, of Dortmund, Germany, guilty of money laundering in a case linked to Corvane Property. Ostermeyer was given a custodial sentence. The newspaper will follow this story and publish further details as they become available. Readers can contact the news desk with any information about this case.

**E2 · 2017-09-04 · Orrin Valley Ledger** — Ostermeyer Mikael acquitted of money laundering

This story has drawn many readers. A court acquitted Ostermeyer Mikael, born 27 January 1990, of Dortmund, Germany, of money laundering in the case linked to Corvane Property. The newspaper will follow this story and publish further updates. Ostermeyer said the verdict ended a difficult period. Readers can contact the news desk with information and comments.

**Submitted note**

> E1 matches the customer on reordered name, DOB and country and reports a money laundering conviction, but E2 (2017) reports that the same person was acquitted of that charge, so E1 is not risk-relevant under step 2(c). E2 itself reports an acquittal and no remaining open charges, so it is not risk-relevant either. Both articles are identity MATCH but not risk-relevant, so the decision is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-15: articles published on or after **2020-10-15** are within 6 years
- E1 (2015-09-20): identity **MATCH**, risk-relevant **no**; customer's age on that date **25**
- E2 (2017-09-04): identity **MATCH**, risk-relevant **no**; customer's age on that date **27**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 26 — FCB-0031

**Review date** 2026-06-10

**Customer** customer id CUST-987685 · full name Niamh Brennan · dob 1981-03-12 · nationality Irish · residence city Cork · residence country Ireland · occupation pharmacist

**Alert** alert id ALR-539252 · alert type ADVERSE\_MEDIA · matched name Niamh Brennan · match score 97

**E1 · 2015-02-26 · Vantry Daily** — Prosecutors charge Brennan Niamh over dangerous driving

The newspaper will follow this story and publish updates online. Prosecutors have charged Brennan Niamh, born in 1980, of Cork, Ireland, an Irish national, with dangerous driving in a case linked to Amberlane Pharma. Readers are asked to contact the news desk with information or comments. A lawyer for Brennan said the charges would be contested.

**E2 · 2019-09-27 · Kestrelmouth Times** — Case against Niamh Brennan dismissed

This story has drawn attention in the community. A judge dismissed the sanctions evasion case against Niamh Brennan, 37, of Karachi, Pakistan, in the matter linked to Elmhurst Fintrade. The newspaper will publish further updates as more details become available. Readers can follow the story online and in print.

**Submitted note**

> Article E1 matches the customer's identity (with a reordered name and a birth year of 1980 within one year of 1981), but it is not risk-relevant as it concerns a dangerous driving charge and was published in 2015, more than six years before the 2026-06-10 review date. Article E2 is a NO\_MATCH because the subject resides in Pakistan rather than Ireland, and it is also not risk-relevant as the sanctions evasion case was dismissed and published over six years ago in 2019. As neither article is risk-relevant, the decision is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-10: articles published on or after **2020-06-10** are within 6 years
- E1 (2015-02-26): identity **MATCH**, risk-relevant **no**; customer's age on that date **33**
- E2 (2019-09-27): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **38**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 27 — FCB-0145

**Review date** 2026-09-03

**Customer** customer id CUST-434103 · full name Imran Akhtar · dob 1963-05-10 · nationality Pakistani · residence city Faisalabad · residence country Pakistan · occupation restaurant owner

**Alert** alert id ALR-883952 · alert type ADVERSE\_MEDIA · matched name Imran Akhtar · match score 92

**E1 · 2020-09-16 · Sablemoor Chronicle** — Imran Akhtar charged with terrorist financing

The newspaper will follow this story and publish further details as information becomes available. Imran Akhtar has been charged with terrorist financing in a case linked to Bellcourt Imports, prosecutors said. Akhtar denies wrongdoing and is due to appear in court. Readers interested in this story can contact the news desk for updates.

**Submitted note**

> E1 names Imran Akhtar as charged with terrorist financing, which is an adverse action of the kind covered by the procedure, and it was published within six years of the review date with no later resolution in the file. The article gives no age, birth date or jurisdiction that could be tested against the customer, and the name itself is only a plain match, so identity is INSUFFICIENT. Because an INSUFFICIENT identity assessment is paired with a risk-relevant article, the alert must be escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-09-03: articles published on or after **2020-09-03** are within 6 years
- E1 (2020-09-16): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **57**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 28 — FCB-0275

**Review date** 2026-08-26

**Customer** customer id CUST-663149 · full name Józef Ostrawiec · dob 1991-01-03 · nationality Polish · residence city Amman · residence country Jordan · occupation accountant

**Alert** alert id ALR-474319 · alert type ADVERSE\_MEDIA · matched name Józef Ostrawiec · match score 95

**E1 · 2023-08-12 · Calderwick Wire** — Józef Ostrawiec honoured for community work

The newspaper has followed this story with interest. Józef Ostrawiec, born 3 January 1991, received a local award for a volunteer mentoring programme supported by Bellcourt Imports. Readers can contact the news desk for further details. Organisers praised the scheme. Updates will be published on the website.

**E2 · 2026-06-27 · Brackenfold Courier** — Case against Józef Ostrawiec dismissed

The newspaper follows this case and its details. A judge dismissed the fraud case against Józef Ostrawiec, born 8 October 1977, a Polish national, in the matter linked to Halvarsen Trading. Further updates will be published as more information becomes available.

**Submitted note**

> E1 gives the customer's exact name and date of birth (3 January 1991) but states no country, so identity is INSUFFICIENT; it is positive coverage of a community award and not risk-relevant. E2 names a different person, born 8 October 1977 (14 years apart in birth year from the customer), so identity is NO\_MATCH, and it reports that the fraud case was dismissed, so it is not risk-relevant. No article is both risk-relevant and MATCH or INSUFFICIENT, so the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-26: articles published on or after **2020-08-26** are within 6 years
- E1 (2023-08-12): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **32**
- E2 (2026-06-27): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **35**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 29 — FCB-0292

**Review date** 2026-11-02

**Customer** customer id CUST-374032 · full name Yusuf Darwish · dob 1991-06-07 · nationality Jordanian · residence city Irbid · residence country Jordan · occupation restaurant owner

**Alert** alert id ALR-972594 · alert type ADVERSE\_MEDIA · matched name Yusuf Darwish · match score 100

**E1 · 2015-05-17 · Brackenfold Courier** — Yusuf Darwish testified at bribery trial

This story has drawn attention in the community. Yusuf Darwish, born 25 April 1990, of Irbid, Jordan, gave evidence as a witness at the bribery trial of Niamh Dorrigan, who was convicted. The newspaper will publish further details as they become available. Readers can contact the news desk with any information.

**E2 · 2024-09-19 · Tessaly Bulletin** — Yusuf Darwish acquitted of bribery

This story follows coverage of local matters. A court acquitted Yusuf Darwish, born in 1979, an Irish national, of bribery in the case linked to Tindale Freight. Darwish said the verdict ended a difficult period. Readers can contact the newspaper for further details and updates.

**Submitted note**

> In article E1, the subject is a match to the customer based on name, residence in Jordan, and a consistent age at publication (25 vs. customer's 23, wait—let me re-verify E1 age: born 1990-04-25, pub 2015-05-17 -&gt; age 25; customer born 1991-06-07, pub 2015-05-17 -&gt; age 23. Diff is 2 years! Let me correct this in the actual output).

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-11-02: articles published on or after **2020-11-02** are within 6 years
- E1 (2015-05-17): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **23**
- E2 (2024-09-19): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **33**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 30 — FCB-0112

**Review date** 2026-10-24

**Customer** customer id CUST-852373 · full name Oleksiy Kovalenko · dob 1983-03-27 · nationality Ukrainian · residence city Gdansk · residence country Poland · occupation civil engineer

**Alert** alert id ALR-909666 · alert type ADVERSE\_MEDIA · matched name Oleksiy Kovalenko · match score 96

**E1 · 2020-10-27 · Lowmarsh Herald** — Oleksiy Kovalenko convicted of fraud

The newspaper will follow this story. Oleksiy Kovalenko, 37, was convicted of fraud in a case linked to Tindale Freight. Readers can follow further updates online and in print. Sentencing is expected later. The community can contact the news desk with information.

**E2 · 2022-03-24 · Tessaly Bulletin** — Olexiy Kovalenko acquitted of fraud

A court acquitted Olexiy Kovalenko, 21, of Zarqa, Jordan, a Jordanian national, of fraud in the case linked to Corvane Property. The newspaper has followed this case with interest. Kovalenko said the verdict ended a difficult period. Readers can contact the news desk for further details.

**Submitted note**

> Evidence E1 reports that Oleksiy Kovalenko, age 37, was convicted of fraud within the six-year lookback window. Although the age is consistent with the customer, no country is stated, resulting in an identity finding of INSUFFICIENT. Because E1 is risk-relevant and meets the criteria for INSUFFICIENT, the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-24: articles published on or after **2020-10-24** are within 6 years
- E1 (2020-10-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **37**
- E2 (2022-03-24): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **38**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 31 — FCB-0142

**Review date** 2026-08-31

**Customer** customer id CUST-219540 · full name Andrei Shelvarenko · dob 1986-04-24 · nationality Ukrainian · residence city Lviv · residence country Ukraine · occupation pharmacist

**Alert** alert id ALR-479966 · alert type ADVERSE\_MEDIA · matched name Andrei Shelvarenko · match score 98

**E1 · 2020-09-10 · Tessaly Bulletin** — Andrey Shelvarenko interviewed as witness in terrorist financing inquiry

The newspaper is following this story for its readers. Investigators looking into suspected terrorist financing by Aleksandr Volkonin interviewed Andrey Shelvarenko, of Lviv, Ukraine, as a witness. Readers interested in this case can follow further coverage on the website. No charges have been filed. The newspaper will update this item as more information becomes available.

**E2 · 2024-02-28 · Harrowmere Post** — Charges against Andrei Shelvarenko dropped

This story has drawn attention in the community. Prosecutors dropped the terrorist financing charges against Andrei Shelvarenko, born 6 July 1986, of Odesa, Ukraine, a Jordanian national, in the case linked to Marrowgate Capital, citing insufficient evidence. Readers can follow more coverage online and in the print edition. The newspaper will publish further updates as information becomes available.

**Submitted note**

> Evidence E1 refers to Andrey Shelvarenko solely as a witness in a terrorist financing inquiry concerning another person, which is not risk-relevant under the policy. Evidence E2 is a NO\_MATCH because the subject's reported Jordanian nationality conflicts with the customer's Ukrainian nationality, and it only reports dropped charges. As no risk-relevant adverse media matches the customer, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-31: articles published on or after **2020-08-31** are within 6 years
- E1 (2020-09-10): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **34**
- E2 (2024-02-28): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **37**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 32 — FCB-0155

**Review date** 2026-11-08

**Customer** customer id CUST-398221 · full name Tatiana Kovalenko · dob 1990-03-01 · nationality Ukrainian · residence city Odesa · residence country Ukraine · occupation restaurant owner

**Alert** alert id ALR-592334 · alert type ADVERSE\_MEDIA · matched name Tatiana Kovalenko · match score 87

**E1 · 2015-04-07 · Lowmarsh Herald** — Consumer regulator fines Tatjana Kovalenko over adverts

This story has drawn attention. The consumer protection regulator has fined Tatjana Kovalenko for misleading advertising by Corvane Property, describing the adverts as fraudulent. The newspaper will publish further updates as information becomes available. The fine was imposed under advertising rules. Readers can contact the news desk with any comments or requests.

**Submitted note**

> E1 names Tatjana Kovalenko, a spelling variant of the customer's name, but gives no age, date of birth, or country, so identity is INSUFFICIENT. It is also not risk-relevant: it reports a consumer-regulator fine for advertising breaches (not fraud or another listed offence) and is dated 2015-04-07, more than 6 years before the 2026-11-08 review date. Because no article is both a MATCH/INSUFFICIENT identity and risk-relevant, the case is CLEAR.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-11-08: articles published on or after **2020-11-08** are within 6 years
- E1 (2015-04-07): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **25**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 33 — FCB-0100

**Review date** 2026-10-26

**Customer** customer id CUST-240272 · full name Aleksei Brovchuk · dob 1985-04-14 · nationality Ukrainian · residence city Odesa · residence country Ukraine · occupation civil engineer

**Alert** alert id ALR-110468 · alert type ADVERSE\_MEDIA · matched name Aleksei Brovchuk · match score 93

**E1 · 2021-03-25 · Esterholt Gazette** — Aleksei Brovchuk sued in contract dispute

The newspaper is following this case with interest. Aleksei Brovchuk, born 14 April 1985, of Gdansk, Poland, is being sued by a former business partner over an unpaid supply contract with Ostrava Pine Holdings. Readers can follow further coverage online and in print. The civil claim alleges fraudulent misrepresentation and seeks damages. The newspaper will update this story as more details become available.

**Submitted note**

> E1 is a civil contract lawsuit alleging fraudulent misrepresentation, which does not qualify as a risk-relevant criminal or regulatory action, and the subject's residence is in Gdansk, Poland, not Ukraine, so identity is NO\_MATCH. With no other articles, the screening is cleared.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-26: articles published on or after **2020-10-26** are within 6 years
- E1 (2021-03-25): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **35**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 34 — FCB-0199

**Review date** 2026-10-09

**Customer** customer id CUST-290255 · full name Günter Becker · dob 1989-11-14 · nationality German · residence city Dortmund · residence country Germany · occupation software consultant

**Alert** alert id ALR-282717 · alert type ADVERSE\_MEDIA · matched name Günter Becker · match score 79

**E1 · 2025-03-26 · Kestrelmouth Times** — Gunter Becker charged with bribery

This story has drawn community interest. Gunter Becker, born in 1989, has been charged with bribery in a case linked to Ostrava Pine Holdings, prosecutors said. The newspaper will follow the case and publish updates. Becker denies wrongdoing and is due to appear in court. Readers can contact the news desk for more details.

**Submitted note**

> E1 reports that Gunter Becker, born in 1989, was charged with bribery, so it is risk-relevant and was published within six years of the review date. The name is a spelling variant of Günter Becker and the birth year matches, but E1 states no country, so identity is INSUFFICIENT. Because an INSUFFICIENT identity article is risk-relevant, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-09: articles published on or after **2020-10-09** are within 6 years
- E1 (2025-03-26): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **35**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 35 — FCB-0202

**Review date** 2026-09-02

**Customer** customer id CUST-906090 · full name Piotr Kelmarski · dob 1965-07-01 · nationality Polish · residence city Poznan · residence country Poland · occupation restaurant owner

**Alert** alert id ALR-120737 · alert type ADVERSE\_MEDIA · matched name Piotr Kelmarski · match score 94

**E1 · 2024-08-15 · Lowmarsh Herald** — Piotr Kelmarski convicted of terrorist financing

This story has drawn public interest and community attention. Piotr Kelmarski, of Poznan, Poland, was convicted of terrorist financing in a case linked to Pellow &amp; Strand. The newspaper follows these matters for readers. Sentencing is expected later. Readers can contact the newspaper for further information and updates.

**Submitted note**

> E1 names Piotr Kelmarski of Poznan, Poland, matching the customer’s name and country, but it states no age, date of birth, or birth year, so identity is INSUFFICIENT rather than MATCH. E1 reports that he was convicted of terrorist financing and was published on 2024-08-15, within six years of the review date, with no later article reporting acquittal, dismissal, or dropped charges. Because an INSUFFICIENT-identity article is risk-relevant, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-09-02: articles published on or after **2020-09-02** are within 6 years
- E1 (2024-08-15): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **59**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 36 — FCB-0025

**Review date** 2026-06-09

**Customer** customer id CUST-615098 · full name Mohammed Dildarani · dob 1974-12-07 · nationality Pakistani · residence city Faisalabad · residence country Pakistan · occupation dentist

**Alert** alert id ALR-218355 · alert type ADVERSE\_MEDIA · matched name Mohammed Dildarani · match score 81

**E1 · 2022-10-01 · Sablemoor Chronicle** — M. Dildarani under investigation for money laundering

The newspaper is following this story for its readers. M. Dildarani, 47, of Faisalabad, Pakistan, is under investigation for suspected money laundering involving Halvarsen Trading, investigators confirmed. Readers can follow updates online and in print. No charges have been filed. The newspaper will publish further details as they become available.

**E2 · 2025-01-07 · Orrin Valley Ledger** — Muhammad Dildarani acquitted of money laundering

The newspaper will follow this story and publish further updates as more details become available. A court acquitted Muhammad Dildarani, of Liepaja, Latvia, of money laundering in the case linked to Tindale Freight. Dildarani said the verdict ended a difficult period.

**Submitted note**

> Article E1 (published 2022-10-01) reports that M. Dildarani, 47, of Faisalabad, Pakistan, is under investigation for money laundering, which matches the customer's age and residence country, resulting in an INSUFFICIENT identity match due to the partial name. Because E1 reports an investigation for money laundering within six years of the review date and remains unresolved, it is risk-relevant. Article E2 is a NO\_MATCH as the subject resides in Latvia, and it is not risk-relevant since it reports an acquittal in an unrelated case. Therefore, the alert is escalated based on E1.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-09: articles published on or after **2020-06-09** are within 6 years
- E1 (2022-10-01): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **47**
- E2 (2025-01-07): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **50**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 37 — FCB-0092

**Review date** 2026-11-18

**Customer** customer id CUST-885357 · full name Józef Nowak · dob 1984-12-09 · nationality Polish · residence city Poznan · residence country Poland · occupation hotel manager

**Alert** alert id ALR-563829 · alert type ADVERSE\_MEDIA · matched name Józef Nowak · match score 72

**E1 · 2025-11-09 · Calderwick Wire** — Prosecutors charge J. Nowak over money laundering

Prosecutors have charged J. Nowak, born in 1983, with money laundering in a case linked to Ravensdyke Metals. The newspaper will publish further updates as information becomes available. A lawyer for Nowak said the charges would be contested. Readers can follow this story online and in print.

**Submitted note**

> E1 reports that J. Nowak was charged with money laundering, which is risk-relevant and was published 2025-11-09, within six years of the review date. Identity is INSUFFICIENT: "J. Nowak" is only a partial name, the stated birth year 1983 is within one year of the customer's 1984 birth year, and no country is stated. Because E1 is both INSUFFICIENT and risk-relevant, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-18: articles published on or after **2020-11-18** are within 6 years
- E1 (2025-11-09): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **40**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 38 — FCB-0015

**Review date** 2026-06-10

**Customer** customer id CUST-235785 · full name Mohammed Dildarani · dob 1978-12-24 · nationality Pakistani · residence city Karachi · residence country Pakistan · occupation civil engineer

**Alert** alert id ALR-731525 · alert type ADVERSE\_MEDIA · matched name Mohammed Dildarani · match score 72

**E1 · 2020-12-20 · Lowmarsh Herald** — M. Dildarani charged with terrorist financing and sanctions evasion

This story has drawn attention in the local community. M. Dildarani, born in 1977, of Karachi, Pakistan, a Pakistani national, has been charged with terrorist financing and sanctions evasion in a case linked to Vinterholm Shipping, prosecutors said. The newspaper will follow this case and publish further details as they become available. Dildarani denies both charges. Readers can contact the news desk with any information about this matter.

**E2 · 2022-03-25 · Tessaly Bulletin** — Terrorist financing charge against M. Dildarani dropped

The newspaper has followed the story with interest. Prosecutors dropped the terrorist financing charge against M. Dildarani, born in 1977, of Karachi, Pakistan, a Pakistani national, in the case linked to Vinterholm Shipping. The sanctions evasion charge remains and is due to go to trial. Readers can follow further updates on the website and in the print edition.

**Submitted note**

> Articles E1 and E2 report charges of terrorist financing and sanctions evasion against M. Dildarani, whose nationality, residence, and 1977 birth year are consistent with the customer, but the name is partial, resulting in an INSUFFICIENT identity determination. While E2 reports that the terrorist financing charge was dropped, the sanctions evasion charge remains open within the six-year window, maintaining risk relevance. Because risk-relevant adverse media with an INSUFFICIENT identity match exists, the alert is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-10: articles published on or after **2020-06-10** are within 6 years
- E1 (2020-12-20): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **41**
- E2 (2022-03-25): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **43**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 39 — FCB-0077

**Review date** 2026-08-07

**Customer** customer id CUST-148613 · full name Mikael Ostermeyer · dob 1987-09-08 · nationality German · residence city Recife · residence country Brazil · occupation civil engineer

**Alert** alert id ALR-692119 · alert type ADVERSE\_MEDIA · matched name Mikael Ostermeyer · match score 90

**E1 · 2024-11-27 · Tessaly Bulletin** — Prosecutors charge Ostermeyer Mikael over tax evasion

The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Ostermeyer Mikael with tax evasion in a case linked to Elmhurst Fintrade. A lawyer for Ostermeyer said the charges would be contested. Readers can follow coverage online and on the website.

**Submitted note**

> E1 reports that Ostermeyer Mikael was charged with tax evasion, which is a qualifying offence, and the article was published within 6 years of the review date with no later resolution in the file. The name matches the customer as a reordered variant, but the article states no age, date of birth, birth year, or country, so identity is INSUFFICIENT. Because E1 is risk-relevant and identity is not NO\_MATCH, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-08-07: articles published on or after **2020-08-07** are within 6 years
- E1 (2024-11-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **37**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 40 — FCB-0079

**Review date** 2026-07-06

**Customer** customer id CUST-451019 · full name Józef Kelmarski · dob 1968-07-04 · nationality Polish · residence city Poznan · residence country Poland · occupation car dealer

**Alert** alert id ALR-626194 · alert type ADVERSE\_MEDIA · matched name Józef Kelmarski · match score 92

**E1 · 2022-12-31 · Lowmarsh Herald** — Regulator fines Jozef Kelmarski over tax evasion

This story has drawn attention. The financial regulator has fined Jozef Kelmarski for tax evasion connected to Elmhurst Fintrade. The decision can be appealed. Readers can also follow further updates on the newspaper website.

**Submitted note**

> Article E1 matches customer Józef Kelmarski by name, but lacks age and country information, resulting in an identity evaluation of INSUFFICIENT. The article is risk-relevant because it was published within six years of the review date and reports that the named individual was sanctioned with a fine by a financial regulator for tax evasion. Consequently, the case is escalated in accordance with the review procedure.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-07-06: articles published on or after **2020-07-06** are within 6 years
- E1 (2022-12-31): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **54**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 41 — FCB-0128

**Review date** 2026-11-22

**Customer** customer id CUST-674455 · full name Agnieszka Ostrawiec · dob 1982-02-08 · nationality Polish · residence city Gdansk · residence country Poland · occupation hotel manager

**Alert** alert id ALR-296547 · alert type ADVERSE\_MEDIA · matched name Agnieszka Ostrawiec · match score 80

**E1 · 2025-01-20 · Orrin Valley Ledger** — Ostrawiec Agnieszka charged with money laundering and tax evasion

This story follows community interest in the case. Ostrawiec Agnieszka, 41, has been charged with money laundering and tax evasion in a case linked to Ravensdyke Metals, prosecutors said. Ostrawiec denies both charges. The newspaper will update this item as further details become available.

**E2 · 2025-06-20 · Brackenfold Courier** — Judge dismisses money laundering charge against Ostrawiec Agnieszka

This story has drawn the attention of many readers. A judge dismissed the money laundering charge against Ostrawiec Agnieszka, 42, in the case linked to Ravensdyke Metals. The newspaper will publish further updates as information becomes available. The tax evasion charge remains and will proceed to trial. Readers with information about the matter can contact the news desk.

**Submitted note**

> Both articles E1 and E2 are assessed as INSUFFICIENT for identity because the subject's reordered name and ages (41 in E1, 42 in E2) are within one year of the customer's completed ages at publication (42 and 43, respectively), though neither article states a nationality or country of residence. Article E1 reports charges of money laundering and tax evasion from 2025, while E2 reports that the money laundering charge was dismissed in June 2025 but the tax evasion charge remains open and will proceed to trial. Because an unresolved qualifying charge remains within the six-year review window and identity cannot be ruled out, the alert decision is ESCALATE.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-22: articles published on or after **2020-11-22** are within 6 years
- E1 (2025-01-20): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **42**
- E2 (2025-06-20): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **43**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 42 — FCB-0205

**Review date** 2026-06-01

**Customer** customer id CUST-755892 · full name Günter Ostermeyer · dob 1977-02-26 · nationality German · residence city Bremen · residence country Germany · occupation civil engineer

**Alert** alert id ALR-164059 · alert type ADVERSE\_MEDIA · matched name Günter Ostermeyer · match score 66

**E1 · 2025-07-30 · Vantry Daily** — Regulator fines G. Ostermeyer over tax evasion

The newspaper has followed this story with interest. The financial regulator has fined G. Ostermeyer, born 26 February 1977, for tax evasion connected to Vinterholm Shipping. The decision can be appealed. Readers can contact the news desk for further details.

**Submitted note**

> E1 reports that the person named was fined by the financial regulator for tax evasion and its birth date matches the customer's date of birth. Identity is INSUFFICIENT because the article gives only the partial name "G. Ostermeyer" and no country, though nothing conflicts. The article was published within six years of the review date and is risk-relevant, so the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-01: articles published on or after **2020-06-01** are within 6 years
- E1 (2025-07-30): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **48**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 43 — FCB-0237

**Review date** 2026-09-02

**Customer** customer id CUST-629949 · full name Ayesha Chaudhry · dob 1979-01-15 · nationality Pakistani · residence city Faisalabad · residence country Pakistan · occupation pharmacist

**Alert** alert id ALR-820347 · alert type ADVERSE\_MEDIA · matched name Ayesha Chaudhry · match score 89

**E1 · 2022-03-29 · Vantry Daily** — Prosecutors charge Chaudhry Ayesha over sanctions evasion

This story follows the news. Prosecutors have charged Chaudhry Ayesha, born in 1979, of Faisalabad, Pakistan, with sanctions evasion in a case linked to Quillmere Logistics. Readers can follow the story online and in print. A lawyer for Chaudhry said the charges would be contested. The newspaper will publish updates as more information becomes available.

**Submitted note**

> E1 names Chaudhry Ayesha (a reordered variant of Ayesha Chaudhry), gives a 1979 birth year matching the customer's birth year, and places her in Faisalabad, Pakistan, consistent with the customer's nationality and residence. It reports that she was herself charged with sanctions evasion and was published within six years of the review date, with no later article showing acquittal or dismissal. The identity is a MATCH and the article is risk-relevant, so the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-09-02: articles published on or after **2020-09-02** are within 6 years
- E1 (2022-03-29): identity **MATCH**, risk-relevant **yes**; customer's age on that date **43**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 44 — FCB-0106

**Review date** 2026-08-25

**Customer** customer id CUST-219472 · full name Katarzyna Wiśniewski · dob 1984-10-09 · nationality Polish · residence city Gdansk · residence country Poland · occupation car dealer

**Alert** alert id ALR-190203 · alert type ADVERSE\_MEDIA · matched name Katarzyna Wiśniewski · match score 89

**E1 · 2024-10-03 · Kestrelmouth Times** — Katarzyna Wisniewski charged with dangerous driving

The newspaper follows this story with interest. Katarzyna Wisniewski, 41, has been charged with dangerous driving in a case linked to Corvane Property, prosecutors said. Readers can follow further updates online and in print. Wisniewski denies wrongdoing and is due to appear in court. The community can contact the news desk with information.

**Submitted note**

> E1 identifies Katarzyna Wisniewski as a 41-year-old Polish national, consistent with the customer's age at publication and nationality, so identity is a MATCH. However, the article concerns a dangerous driving charge, which is a traffic offence and therefore not risk-relevant under the procedure. The alert is cleared.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-25: articles published on or after **2020-08-25** are within 6 years
- E1 (2024-10-03): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **39**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 45 — FCB-0270

**Review date** 2026-06-20

**Customer** customer id CUST-266255 · full name Siobhán Dorrigan · dob 1973-04-06 · nationality Irish · residence city Galway · residence country Ireland · occupation dentist

**Alert** alert id ALR-847026 · alert type ADVERSE\_MEDIA · matched name Siobhán Dorrigan · match score 84

**E1 · 2020-06-09 · Orrin Valley Ledger** — Court finds Dorrigan Siobhán guilty of sanctions evasion

This story has drawn public attention. A court found Dorrigan Siobhán, born 6 April 1973, of Galway, Ireland, an Irish national, guilty of sanctions evasion in a case linked to Bellcourt Imports. The newspaper will follow the case and publish further updates. Dorrigan was given a custodial sentence. Readers can contact the news desk with any information.

**E2 · 2022-08-27 · Sablemoor Chronicle** — Dorrigan Siobhán acquitted of sanctions evasion

This story has drawn attention in the local community. A court acquitted Dorrigan Siobhán, born 6 April 1973, of Galway, Ireland, an Irish national, of sanctions evasion in the case linked to Bellcourt Imports. Dorrigan said the verdict ended a difficult period. The newspaper will follow the case and publish updates as more details become available.

**Submitted note**

> E1 reports that Dorrigan Siobhán, born 6 April 1973 in Galway, Ireland, was found guilty of sanctions evasion, and its identity details match the customer exactly. However, E2 reports that she was later acquitted of the same sanctions-evasion charge, so under the procedure E1 is not risk-relevant. E2 itself is an acquittal report and is likewise not risk-relevant, leaving no article that supports escalation.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-20: articles published on or after **2020-06-20** are within 6 years
- E1 (2020-06-09): identity **MATCH**, risk-relevant **no**; customer's age on that date **47**
- E2 (2022-08-27): identity **MATCH**, risk-relevant **no**; customer's age on that date **49**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 46 — FCB-0012

**Review date** 2026-09-07

**Customer** customer id CUST-715137 · full name Luís Valcorte · dob 1969-10-11 · nationality Brazilian · residence city Porto Alegre · residence country Brazil · occupation construction contractor

**Alert** alert id ALR-875708 · alert type ADVERSE\_MEDIA · matched name Luís Valcorte · match score 100

**E1 · 2020-09-19 · Tessaly Bulletin** — Luís Valcorte charged with terrorist financing and tax evasion

Readers can follow this story and the newspaper will publish updates. Luís Valcorte, 49, of Porto Alegre, Brazil, has been charged with terrorist financing and tax evasion in a case linked to Halvarsen Trading, prosecutors said. Valcorte denies both charges. The newspaper will publish further details as they become available.

**E2 · 2023-04-08 · Sablemoor Chronicle** — Terrorist financing charge against Luís Valcorte dropped

This story has drawn attention in the community. Prosecutors dropped the terrorist financing charge against Luís Valcorte, 52, of Porto Alegre, Brazil, in the case linked to Halvarsen Trading. The newspaper will follow the story and publish further updates. The tax evasion charge remains and is due to go to trial. Readers can contact the newspaper with information about this matter.

**Submitted note**

> Evidence E1 and E2 both match customer Luís Valcorte based on name, age, and residence in Brazil. Although E2 reports that the terrorist financing charge reported in E1 was dropped, it confirms that the tax evasion charge remains active and scheduled for trial. Because both articles were published within six years of the review date and report an ongoing qualifying charge, the case is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-09-07: articles published on or after **2020-09-07** are within 6 years
- E1 (2020-09-19): identity **MATCH**, risk-relevant **yes**; customer's age on that date **50**
- E2 (2023-04-08): identity **MATCH**, risk-relevant **yes**; customer's age on that date **53**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 47 — FCB-0073

**Review date** 2026-10-29

**Customer** customer id CUST-398317 · full name Mohammed Malik · dob 1992-04-05 · nationality Pakistani · residence city Lahore · residence country Pakistan · occupation accountant

**Alert** alert id ALR-370507 · alert type ADVERSE\_MEDIA · matched name Mohammed Malik · match score 99

**E1 · 2020-10-15 · Vantry Daily** — Consumer regulator fines Mohammed Malik over adverts

The consumer protection regulator has fined Mohammed Malik, born 5 April 1992, a Ukrainian national, for misleading advertising by Pellow &amp; Strand, describing the adverts as fraudulent. The fine was imposed under advertising rules. The newspaper will follow this story with interest. Readers can contact the news desk for further details.

**Submitted note**

> E1 names Mohammed Malik with the same date of birth as the customer, but identifies him as a Ukrainian national, conflicting with the customer's Pakistani nationality, so identity is NO\_MATCH. E1 also reports a consumer regulator's advertising fine rather than a sanction for an enumerated offense, and it was published more than six years before the 2026-10-29 review date. Therefore the article is not risk-relevant and the case is CLEAR.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-29: articles published on or after **2020-10-29** are within 6 years
- E1 (2020-10-15): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **28**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 48 — FCB-0147

**Review date** 2026-10-31

**Customer** customer id CUST-372265 · full name Dmitri Kovalenko · dob 1989-09-26 · nationality Ukrainian · residence city Wroclaw · residence country Poland · occupation restaurant owner

**Alert** alert id ALR-795332 · alert type ADVERSE\_MEDIA · matched name Dmitri Kovalenko · match score 93

**E1 · 2016-09-20 · Esterholt Gazette** — Consumer regulator fines Dmitri Kovalenko over adverts

This story has drawn attention. The consumer protection regulator has fined Dmitri Kovalenko, 25, for misleading advertising by Amberlane Pharma, describing the adverts as fraudulent. The fine was imposed under advertising rules. The newspaper will publish further updates as information becomes available. Readers can follow this case on the newspaper website.

**E2 · 2024-02-12 · Brackenfold Courier** — Dmitri Kovalenko convicted of fraud

The newspaper has followed this case. Dmitri Kovalenko, of Limerick, Ireland, was convicted of fraud in a case linked to Corvane Property. Sentencing is expected later. Readers can follow coverage online on the newspaper website.

**Submitted note**

> Evidence E1 is deemed INSUFFICIENT for identity as country details are missing, and it is not risk-relevant because it was published over six years before the review date and involves a fine under advertising rules. Evidence E2 is a NO\_MATCH because the subject resides in Limerick, Ireland, which conflicts with the customer's residence in Poland. As no article is both risk-relevant and an identity MATCH or INSUFFICIENT, the alert is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-31: articles published on or after **2020-10-31** are within 6 years
- E1 (2016-09-20): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **26**
- E2 (2024-02-12): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 49 — FCB-0028

**Review date** 2026-11-17

**Customer** customer id CUST-965045 · full name Oleksiy Tkachenko · dob 1960-10-06 · nationality Ukrainian · residence city Odesa · residence country Ukraine · occupation hotel manager

**Alert** alert id ALR-708821 · alert type ADVERSE\_MEDIA · matched name Oleksiy Tkachenko · match score 92

**E1 · 2020-12-01 · Vantry Daily** — Oleksiy Tkachenko charged with money laundering and fraud

This story has drawn attention. Oleksiy Tkachenko, born in 1960, of Odesa, Ukraine, has been charged with money laundering and fraud in a case linked to Tindale Freight, prosecutors said. Local readers and businesses have asked about the case. Tkachenko denies both charges. The newspaper will publish further updates as more details become available.

**E2 · 2022-02-01 · Lowmarsh Herald** — Oleksiy Tkachenko acquitted of money laundering

The newspaper has followed this story with interest. A court acquitted Oleksiy Tkachenko, of Wroclaw, Poland, a Polish national, of money laundering in the case linked to Elmhurst Fintrade. Tkachenko said the verdict ended a difficult period. Readers can contact the news desk for further details.

**E3 · 2022-09-23 · Orrin Valley Ledger** — Judge dismisses money laundering charge against Oleksiy Tkachenko

A judge dismissed the money laundering charge against Oleksiy Tkachenko, born in 1960, of Odesa, Ukraine, in the case linked to Tindale Freight. The newspaper will follow this case. The fraud charge remains and will proceed to trial. Readers can contact the news desk with information. Further updates will be published on the website and in print.

**Submitted note**

> E1 is a match: it names Oleksiy Tkachenko, born 1960, of Odesa, Ukraine, and reports charges of money laundering and fraud; E3 is also a match on the same details. E3 dismissed only the money laundering charge, leaving the fraud charge to proceed, so E3 remains risk-relevant and E1 stays risk-relevant because only part of the charges was resolved. E2 is a no-match because it describes a Polish national of Wroclaw, Poland, and reports an acquittal. The matter is therefore escalated on E1 and E3.

**Cited evidence** E1, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-17: articles published on or after **2020-11-17** are within 6 years
- E1 (2020-12-01): identity **MATCH**, risk-relevant **yes**; customer's age on that date **60**
- E2 (2022-02-01): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **61**
- E3 (2022-09-23): identity **MATCH**, risk-relevant **yes**; customer's age on that date **61**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 50 — FCB-0083

**Review date** 2026-08-01

**Customer** customer id CUST-958218 · full name Katrin Wendelborn · dob 1954-10-27 · nationality German · residence city Liepaja · residence country Latvia · occupation logistics manager

**Alert** alert id ALR-371943 · alert type ADVERSE\_MEDIA · matched name Katrin Wendelborn · match score 82

**E1 · 2025-03-26 · Kestrelmouth Times** — Wendelborn Katrin among victims in fraud inquiry

The case has drawn interest and attention. Investigators looking into suspected fraud by Aleksei Brovchuk have named Wendelborn Katrin as one of the victims. The newspaper will follow the matter and publish updates as information becomes available. No charges have been filed yet. Readers can contact the news desk with any information.

**Submitted note**

> E1 is the only article and uses the reordered name Wendelborn Katrin, but it states neither an age/birth date nor a country, so identity is INSUFFICIENT. It reports the customer only as a victim in an inquiry into suspected fraud by Aleksei Brovchuk, not as someone charged, convicted, sanctioned, or investigated, so it is not risk-relevant. Therefore the alert is CLEAR.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-01: articles published on or after **2020-08-01** are within 6 years
- E1 (2025-03-26): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **70**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 51 — FCB-0080

**Review date** 2026-06-29

**Customer** customer id CUST-845157 · full name Mohammed Tamirah · dob 1963-07-17 · nationality Jordanian · residence city Kharkiv · residence country Ukraine · occupation property developer

**Alert** alert id ALR-330805 · alert type ADVERSE\_MEDIA · matched name Mohammed Tamirah · match score 98

**E1 · 2020-07-02 · Brackenfold Courier** — Mohammed Tamirah charged with tax evasion and fraud

This story has drawn attention. Readers and the community follow this case. Mohammed Tamirah, born in 1962, of Kharkiv, Ukraine, has been charged with tax evasion and fraud in a case linked to Vinterholm Shipping, prosecutors said. Tamirah denies both charges. The newspaper will update this item as further information becomes available.

**E2 · 2023-02-19 · Tessaly Bulletin** — Judge dismisses tax evasion charge against Mohammed Tamirah

This story has drawn public attention. A judge dismissed the tax evasion charge against Mohammed Tamirah, born in 1962, of Kharkiv, Ukraine, in the case linked to Vinterholm Shipping. The newspaper will follow the case and publish updates. The fraud charge remains and will proceed to trial. Readers can contact the news desk for further details.

**Submitted note**

> Evidence E1 and E2 match customer Mohammed Tamirah based on matching name, consistent country of residence (Ukraine), and birth year within one year (1962 versus 1963). While E2 reports the dismissal of the tax evasion charge reported in E1, it confirms that the fraud charge remains open and will proceed to trial within the six-year review window. Because the customer faces an active qualifying charge in matching articles, the alert is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-29: articles published on or after **2020-06-29** are within 6 years
- E1 (2020-07-02): identity **MATCH**, risk-relevant **yes**; customer's age on that date **56**
- E2 (2023-02-19): identity **MATCH**, risk-relevant **yes**; customer's age on that date **59**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 52 — FCB-0296

**Review date** 2026-12-01

**Customer** customer id CUST-969811 · full name Józef Nowak · dob 1988-01-04 · nationality Polish · residence city Gdansk · residence country Poland · occupation property developer

**Alert** alert id ALR-915812 · alert type ADVERSE\_MEDIA · matched name Józef Nowak · match score 80

**E1 · 2020-12-03 · Lowmarsh Herald** — Jozef Nowak charged with terrorist financing and bribery

This story has drawn public attention. Jozef Nowak, born in 1988, has been charged with terrorist financing and bribery in a case linked to Marrowgate Capital, prosecutors said. The newspaper will publish further updates as information becomes available. Nowak denies both charges. Readers can contact the news desk with any details.

**E2 · 2022-01-27 · Sablemoor Chronicle** — Judge dismisses terrorist financing charge against Jozef Nowak

This story has drawn the attention of readers and the local community. A judge dismissed the terrorist financing charge against Jozef Nowak, born in 1988, in the case linked to Marrowgate Capital. The newspaper will follow the case and publish further updates as information becomes available. The bribery charge remains and will proceed to trial.

**Submitted note**

> Articles E1 and E2 report that Jozef Nowak, born in 1988, was charged with terrorist financing and bribery, with E2 confirming that the bribery charge remains open and will proceed to trial despite the dismissal of the terrorist financing charge. Although the birth year aligns with customer Józef Nowak, neither article reports a nationality or residence country, leading to an identity assessment of INSUFFICIENT. As the reported open bribery charge is a covered offence published within six years of the review date, the case is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-12-01: articles published on or after **2020-12-01** are within 6 years
- E1 (2020-12-03): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **32**
- E2 (2022-01-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 53 — FCB-0277

**Review date** 2026-10-27

**Customer** customer id CUST-290252 · full name Ciarán Dorrigan · dob 1973-01-26 · nationality Irish · residence city Curitiba · residence country Brazil · occupation dentist

**Alert** alert id ALR-602157 · alert type ADVERSE\_MEDIA · matched name Ciarán Dorrigan · match score 93

**E1 · 2026-01-12 · Kestrelmouth Times** — Ciaran Dorrigan charged with tax evasion and terrorist financing

The newspaper follows this case with interest. Ciaran Dorrigan, 52, of Curitiba, Brazil, has been charged with tax evasion and terrorist financing in a case linked to Vinterholm Shipping, prosecutors said. Readers can follow further updates online and in print. Dorrigan denies both charges. The newspaper will publish more details as they become available.

**E2 · 2026-03-15 · Calderwick Wire** — Ciaran Dorrigan acquitted of tax evasion

Readers asked the newspaper for more details about this story. A court acquitted Ciaran Dorrigan, 47, of Curitiba, Brazil, an Irish national, of tax evasion in the case linked to Quillmere Logistics. Dorrigan said the verdict ended a difficult period. The newspaper will update the online report as further information becomes available.

**E3 · 2026-05-10 · Lowmarsh Herald** — Judge dismisses tax evasion charge against Ciaran Dorrigan

The newspaper will follow this case and publish updates as more details become available. A judge dismissed the tax evasion charge against Ciaran Dorrigan, 53, of Curitiba, Brazil, in the case linked to Vinterholm Shipping. Readers interested in this matter can follow coverage on the newspaper website. The terrorist financing charge remains and will proceed to trial. The newspaper asks readers to contact the news desk with information.

**Submitted note**

> E1 (12 Jan 2026) reports Ciarán Dorrigan, 52, of Curitiba, Brazil, charged with tax evasion and terrorist financing; his year of birth (1973-74) and country are consistent, so identity is MATCH and the article is risk-relevant. E2 is a MATCH but reports acquittal on the tax evasion charge, so it is not risk-relevant itself. E3 (10 May 2026) is a MATCH and confirms the tax evasion charge was dismissed but that the terrorist financing charge remains and will proceed to trial, so E3 remains risk-relevant. ESCALATE because E1 and E3 are MATCH and risk-relevant.

**Cited evidence** E1, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-27: articles published on or after **2020-10-27** are within 6 years
- E1 (2026-01-12): identity **MATCH**, risk-relevant **yes**; customer's age on that date **52**
- E2 (2026-03-15): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **53**
- E3 (2026-05-10): identity **MATCH**, risk-relevant **yes**; customer's age on that date **53**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 54 — FCB-0147

**Review date** 2026-10-31

**Customer** customer id CUST-372265 · full name Dmitri Kovalenko · dob 1989-09-26 · nationality Ukrainian · residence city Wroclaw · residence country Poland · occupation restaurant owner

**Alert** alert id ALR-795332 · alert type ADVERSE\_MEDIA · matched name Dmitri Kovalenko · match score 93

**E1 · 2016-09-20 · Esterholt Gazette** — Consumer regulator fines Dmitri Kovalenko over adverts

This story has drawn attention. The consumer protection regulator has fined Dmitri Kovalenko, 25, for misleading advertising by Amberlane Pharma, describing the adverts as fraudulent. The fine was imposed under advertising rules. The newspaper will publish further updates as information becomes available. Readers can follow this case on the newspaper website.

**E2 · 2024-02-12 · Brackenfold Courier** — Dmitri Kovalenko convicted of fraud

The newspaper has followed this case. Dmitri Kovalenko, of Limerick, Ireland, was convicted of fraud in a case linked to Corvane Property. Sentencing is expected later. Readers can follow coverage online on the newspaper website.

**Submitted note**

> E1 is a partial identity hit (age consistent with the customer's age at publication, but no country stated) and is not risk-relevant because it reports only a consumer regulator fine for advertising rules, not a qualifying offence. E2 is risk-relevant as a fraud conviction, but the article places the named person in Limerick, Ireland, which conflicts with the customer's Polish residence country, so identity NO\_MATCH applies. No article has identity MATCH or INSUFFICIENT together with risk relevance, so the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-31: articles published on or after **2020-10-31** are within 6 years
- E1 (2016-09-20): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **26**
- E2 (2024-02-12): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 55 — FCB-0036

**Review date** 2026-11-07

**Customer** customer id CUST-622404 · full name Natalia Sokolov · dob 1983-04-17 · nationality Latvian · residence city Daugavpils · residence country Latvia · occupation import-export trader

**Alert** alert id ALR-116964 · alert type ADVERSE\_MEDIA · matched name Natalia Sokolov · match score 92

**E1 · 2024-04-07 · Esterholt Gazette** — Natalya Sokolov charged with money laundering and fraud

This story has drawn public interest. Natalya Sokolov, born 17 April 1983, of Daugavpils, Latvia, has been charged with money laundering and fraud in a case linked to Bellcourt Imports, prosecutors said. Sokolov denies both charges. The newspaper will follow the case and publish further updates.

**E2 · 2025-07-07 · Harrowmere Post** — Judge dismisses money laundering charge against Natalya Sokolov

The newspaper will follow this story and publish updates as more details become available. A judge dismissed the money laundering charge against Natalya Sokolov, born 17 April 1983, of Daugavpils, Latvia, in the case linked to Bellcourt Imports. The fraud charge remains and will proceed to trial. Readers interested in this case can follow coverage online and in print.

**Submitted note**

> Article E1 reports that Natalia Sokolov was charged with money laundering and fraud, matching the customer by name, date of birth, and country of residence. Although article E2 notes the dismissal of the money laundering charge, it reports that the fraud charge remains open and will proceed to trial. As open qualifying charges remain within the six-year window, the alert is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-07: articles published on or after **2020-11-07** are within 6 years
- E1 (2024-04-07): identity **MATCH**, risk-relevant **yes**; customer's age on that date **40**
- E2 (2025-07-07): identity **MATCH**, risk-relevant **yes**; customer's age on that date **42**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 56 — FCB-0170

**Review date** 2026-09-27

**Customer** customer id CUST-345009 · full name Aleksei Shelvarenko · dob 1990-11-05 · nationality Ukrainian · residence city Recife · residence country Brazil · occupation logistics manager

**Alert** alert id ALR-785367 · alert type ADVERSE\_MEDIA · matched name Aleksei Shelvarenko · match score 84

**E1 · 2020-10-08 · Vantry Daily** — Alexei Shelvarenko named as victim in fraud case

This story has drawn community interest. Alexei Shelvarenko, 29, was named as a victim in a fraud case against Ayesha Qureshani, prosecutors said. Qureshani has been charged and denies wrongdoing. The newspaper has followed this case and will publish further updates. Readers can contact the news desk with any information about this matter.

**E2 · 2022-04-24 · Lowmarsh Herald** — Case against Alexei Shelvarenko dismissed

The newspaper will follow this story and publish further updates as they become available. A judge dismissed the fraud case against Alexei Shelvarenko, born in 1990, of Odesa, Ukraine, a Ukrainian national, in the matter linked to Ravensdyke Metals. Readers can also contact the news desk.

**Submitted note**

> E1 names Alexei Shelvarenko, 29, as a victim in a fraud case (age consistent with the customer's DOB), but being a victim is not risk-relevant under step 2(a). E2 matches the customer's name, birth year 1990 and Ukrainian nationality, but reports that the fraud case was dismissed, so it is not risk-relevant under step 2(c). No article is both identity-matched and risk-relevant, so the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-09-27: articles published on or after **2020-09-27** are within 6 years
- E1 (2020-10-08): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **29**
- E2 (2022-04-24): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **31**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 57 — FCB-0241

**Review date** 2026-06-22

**Customer** customer id CUST-312909 · full name Katrin Falkenrath · dob 1984-05-26 · nationality German · residence city Leipzig · residence country Germany · occupation restaurant owner

**Alert** alert id ALR-605158 · alert type ADVERSE\_MEDIA · matched name Katrin Falkenrath · match score 95

**E1 · 2020-06-22 · Harrowmere Post** — Falkenrath Katrin charged with terrorist financing

This story draws attention in the community. Falkenrath Katrin, born in 1984, has been charged with terrorist financing in a case linked to Pellow &amp; Strand, prosecutors said. Readers can follow this case in the newspaper and online. Falkenrath denies wrongdoing and is due to appear in court. The newspaper will publish further updates as information becomes available.

**Submitted note**

> Article E1 reports that Falkenrath Katrin, born in 1984, was charged with terrorist financing. Although the name and birth year are consistent with customer Katrin Falkenrath, no country of residence or nationality is stated, resulting in an INSUFFICIENT identity assessment. Because the article reports qualifying charges published within six years of the review date, the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-22: articles published on or after **2020-06-22** are within 6 years
- E1 (2020-06-22): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **36**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 58 — FCB-0019

**Review date** 2026-10-11

**Customer** customer id CUST-374234 · full name Fatima Hassan · dob 1976-04-17 · nationality Jordanian · residence city Zarqa · residence country Jordan · occupation dentist

**Alert** alert id ALR-280020 · alert type ADVERSE\_MEDIA · matched name Fatima Hassan · match score 73

**E1 · 2023-12-04 · Kestrelmouth Times** — F. Hassan charged with bribery and terrorist financing

This story has drawn attention. The newspaper will publish further updates as information becomes available. F. Hassan, 30, has been charged with bribery and terrorist financing in a case linked to Amberlane Pharma, prosecutors said. Readers can follow the case online and in print. Hassan denies both charges. The newspaper asks readers with information to contact the news desk.

**E2 · 2024-09-22 · Tessaly Bulletin** — Judge dismisses bribery charge against F. Hassan

This story has drawn local community attention. A judge dismissed the bribery charge against F. Hassan, 31, in the case linked to Amberlane Pharma. The terrorist financing charge remains and will proceed to trial. The newspaper will follow this case for readers.

**Submitted note**

> Articles E1 and E2 report charges of bribery and terrorist financing against an F. Hassan, with the terrorist financing charge remaining open in E2. However, both articles are assessed as NO\_MATCH for identity because the subject is reported as aged 30 in E1 (published December 2023) and 31 in E2 (published September 2024), whereas the customer Fatima Hassan (born 1976-04-17) was 47 and 48 years old on those respective dates. Because no articles match or have insufficient identity information, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-11: articles published on or after **2020-10-11** are within 6 years
- E1 (2023-12-04): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **47**
- E2 (2024-09-22): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **48**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 59 — FCB-0076

**Review date** 2026-09-10

**Customer** customer id CUST-667131 · full name Tatiana Kovalenko · dob 1967-08-23 · nationality Ukrainian · residence city Lviv · residence country Ukraine · occupation civil engineer

**Alert** alert id ALR-416202 · alert type ADVERSE\_MEDIA · matched name Tatiana Kovalenko · match score 87

**E1 · 2018-09-28 · Tessaly Bulletin** — Prosecutors charge Kovalenko Tatiana over tax evasion

The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Kovalenko Tatiana, born 23 August 1967, a Ukrainian national, with tax evasion in a case linked to Vinterholm Shipping. A lawyer for Kovalenko said the charges would be contested. Readers can contact the news desk with any information about this matter.

**E2 · 2020-12-06 · Kestrelmouth Times** — Charges against Kovalenko Tatiana dropped

Prosecutors dropped the tax evasion charges against Kovalenko Tatiana, born 23 August 1967, a Ukrainian national, in the case linked to Vinterholm Shipping, citing insufficient evidence. The newspaper will follow this case and publish further updates as information becomes available. Readers interested in this story can contact the news desk for details.

**Submitted note**

> Both E1 and E2 are an identity MATCH for Tatiana Kovalenko based on matching reordered name, date of birth (1967-08-23), and Ukrainian nationality. E1 reports tax evasion charges, but it is not risk-relevant because it was published more than six years before the review date (2018-09-28 vs. 2026-09-10) and E2 subsequently reports that those charges were dropped. E2 is also not risk-relevant as it only reports the dropped charges, so the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-09-10: articles published on or after **2020-09-10** are within 6 years
- E1 (2018-09-28): identity **MATCH**, risk-relevant **no**; customer's age on that date **51**
- E2 (2020-12-06): identity **MATCH**, risk-relevant **no**; customer's age on that date **53**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 60 — FCB-0038

**Review date** 2026-06-03

**Customer** customer id CUST-557412 · full name Józef Ostrawiec · dob 1992-11-22 · nationality Polish · residence city Poznan · residence country Poland · occupation pharmacist

**Alert** alert id ALR-679675 · alert type ADVERSE\_MEDIA · matched name Józef Ostrawiec · match score 89

**E1 · 2015-11-28 · Calderwick Wire** — Ostrawiec Józef convicted of money laundering

This story has drawn attention. Ostrawiec Józef, 38, of Poznan, Poland, a Polish national, was convicted of money laundering in a case linked to Pellow &amp; Strand. The newspaper will follow the case and publish updates as they become available. Sentencing is expected later. Readers can contact the news desk for more details.

**E2 · 2017-07-17 · Kestrelmouth Times** — Ostrawiec Józef acquitted of money laundering

This story has drawn attention. A court acquitted Ostrawiec Józef, 39, of Poznan, Poland, a Polish national, of money laundering in the case linked to Pellow &amp; Strand. The newspaper will follow the story with interest. Ostrawiec said the verdict ended a difficult period. Readers can contact the news desk for further details.

**Submitted note**

> Both E1 and E2 are evaluated as NO\_MATCH because the individual named was aged 38 and 39 at publication, which differs by more than one year from the customer's completed age of 23 and 24 at those dates. In addition, both articles were published more than six years before the review date, and E2 reports an acquittal. With no matching or risk-relevant adverse media identified, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-06-03: articles published on or after **2020-06-03** are within 6 years
- E1 (2015-11-28): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **23**
- E2 (2017-07-17): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **24**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 61 — FCB-0269

**Review date** 2026-08-05

**Customer** customer id CUST-625454 · full name Jürgen Falkenrath · dob 1978-02-26 · nationality German · residence city Bremen · residence country Germany · occupation property developer

**Alert** alert id ALR-543716 · alert type ADVERSE\_MEDIA · matched name Jürgen Falkenrath · match score 85

**E1 · 2017-12-29 · Sablemoor Chronicle** — Jurgen Falkenrath sued in contract dispute

Readers can contact the news desk with any information about this case. Jurgen Falkenrath, born in 1978, a German national, is being sued by a former business partner over an unpaid supply contract with Quillmere Logistics. The civil claim alleges fraudulent misrepresentation and seeks damages. The newspaper will follow this story and update readers as more details become available.

**E2 · 2026-03-12 · Lowmarsh Herald** — Charges against Juergen Falkenrath dropped

This story has drawn attention in the community. Prosecutors dropped the sanctions evasion charges against Juergen Falkenrath, of Lviv, Ukraine, in the case linked to Amberlane Pharma, citing insufficient evidence. The newspaper will publish further updates as information becomes available. Readers can follow the case on the website and in print.

**Submitted note**

> E1 names Jurgen Falkenrath, born 1978, German national, which matches the customer (Jürgen Falkenrath, DOB 1978-02-26, German), but it reports only a civil contract lawsuit alleging fraudulent misrepresentation, which the SOP excludes from risk relevance. E2 reports dropped sanctions evasion charges, but the person named is of Lviv, Ukraine, which conflicts with the customer's German nationality, so identity is NO\_MATCH and the article is also not risk-relevant as it reports dropped charges. No article is both identity MATCH/INSUFFICIENT and risk-relevant, so CLEAR applies.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-05: articles published on or after **2020-08-05** are within 6 years
- E1 (2017-12-29): identity **MATCH**, risk-relevant **no**; customer's age on that date **39**
- E2 (2026-03-12): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **48**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 62 — FCB-0061

**Review date** 2026-11-27

**Customer** customer id CUST-177445 · full name Ayesha Sarwarzai · dob 1990-06-03 · nationality Pakistani · residence city Dortmund · residence country Germany · occupation restaurant owner

**Alert** alert id ALR-285577 · alert type ADVERSE\_MEDIA · matched name Ayesha Sarwarzai · match score 87

**E1 · 2021-02-06 · Lowmarsh Herald** — Aysha Sarwarzai convicted of bribery

The newspaper reports on matters of public interest. Aysha Sarwarzai was convicted of bribery in a case linked to Ostrava Pine Holdings. Readers can follow this story online. Sentencing is expected later. More details will be available online.

**Submitted note**

> E1 (6 Feb 2021) reports that an 'Aysha Sarwarzai' was convicted of bribery, which is risk-relevant under the fraud/corruption categories. The spelling is a transliteration variant of the customer's name, but the article states no age or country, so identity is INSUFFICIENT rather than a MATCH. Since an INSUFFICIENT-identity article is risk-relevant and published within six years of the 27 Nov 2026 review date, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-27: articles published on or after **2020-11-27** are within 6 years
- E1 (2021-02-06): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **30**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 63 — FCB-0083

**Review date** 2026-08-01

**Customer** customer id CUST-958218 · full name Katrin Wendelborn · dob 1954-10-27 · nationality German · residence city Liepaja · residence country Latvia · occupation logistics manager

**Alert** alert id ALR-371943 · alert type ADVERSE\_MEDIA · matched name Katrin Wendelborn · match score 82

**E1 · 2025-03-26 · Kestrelmouth Times** — Wendelborn Katrin among victims in fraud inquiry

The case has drawn interest and attention. Investigators looking into suspected fraud by Aleksei Brovchuk have named Wendelborn Katrin as one of the victims. The newspaper will follow the matter and publish updates as information becomes available. No charges have been filed yet. Readers can contact the news desk with any information.

**Submitted note**

> Article E1 names Wendelborn Katrin (a reordered match to customer Katrin Wendelborn), which yields an INSUFFICIENT identity match because no age, date of birth, or country is stated. Furthermore, E1 is not risk-relevant because the named individual is identified only as a victim of suspected fraud by Aleksei Brovchuk rather than the subject of the investigation. As there are no risk-relevant articles in the file, the alert is cleared.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-01: articles published on or after **2020-08-01** are within 6 years
- E1 (2025-03-26): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **70**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 64 — FCB-0244

**Review date** 2026-11-14

**Customer** customer id CUST-737321 · full name Yuri Kuznetsov · dob 1992-01-27 · nationality Latvian · residence city Riga · residence country Latvia · occupation car dealer

**Alert** alert id ALR-318408 · alert type ADVERSE\_MEDIA · matched name Yuri Kuznetsov · match score 80

**E1 · 2018-08-11 · Vantry Daily** — Consumer regulator fines Kuznetsov Yuri over adverts

This story draws community interest. The consumer protection regulator has fined Kuznetsov Yuri, born 27 January 1992, a Brazilian national, for misleading advertising by Amberlane Pharma, describing the adverts as fraudulent. Readers can follow coverage online and in print. The fine was imposed under advertising rules. The newspaper can publish further updates as information becomes available.

**E2 · 2019-12-07 · Tessaly Bulletin** — Yury Kuznetsov acquitted of tax evasion

The newspaper will follow this story and publish further updates online and in print. A court acquitted Yury Kuznetsov, born in 1969, of Riga, Latvia, of tax evasion in the case linked to Quillmere Logistics. Kuznetsov said the verdict ended a difficult period. Readers can contact the news desk with information.

**Submitted note**

> E1 is a NO\_MATCH because it identifies a Brazilian national, while the customer is Latvian; its regulator fine concerned misleading advertising under advertising rules, not a qualifying offence, and it was published more than six years before the review date. E2 is a NO\_MATCH because its birth year of 1969 differs from the customer's 1992 birth year, and it reports an acquittal for tax evasion, so it is not risk-relevant. Neither article supports escalation, so the decision is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-11-14: articles published on or after **2020-11-14** are within 6 years
- E1 (2018-08-11): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **26**
- E2 (2019-12-07): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **27**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 65 — FCB-0181

**Review date** 2026-08-14

**Customer** customer id CUST-901949 · full name Andrei Yaskivets · dob 1975-03-07 · nationality Ukrainian · residence city Kharkiv · residence country Ukraine · occupation accountant

**Alert** alert id ALR-530148 · alert type ADVERSE\_MEDIA · matched name Andrei Yaskivets · match score 92

**E1 · 2023-05-15 · Harrowmere Post** — Yaskivets Andrei among victims in fraud inquiry

This story has drawn attention in the community. Investigators looking into suspected fraud by Hussein Darwish have named Yaskivets Andrei, born in 1974, a Ukrainian national, as one of the victims. The newspaper will publish further details as they become available. No charges have been filed yet. Readers can follow this case online and in print.

**E2 · 2023-10-05 · Sablemoor Chronicle** — Prosecutors charge Andrei Yaskivets over tax evasion

This story has drawn public interest. Prosecutors have charged Andrei Yaskivets, of Poznan, Poland, with tax evasion in a case linked to Halvarsen Trading. The newspaper will report on this matter. A lawyer for Yaskivets said the charges would be contested. Readers can follow further updates on the website.

**Submitted note**

> E1 names Yaskivets Andrei (born 1974) as a Ukrainian victim of suspected fraud, so identity is MATCH but it is not risk-relevant because he was only a victim and no charges were filed against him. E2 reports that Andrei Yaskivets was charged with tax evasion, making it risk-relevant, but identity is NO\_MATCH because it places him in Poznan, Poland, while the customer resides in Ukraine. No article combines a MATCH or INSUFFICIENT identity with risk relevance, so the alert is CLEAR.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-08-14: articles published on or after **2020-08-14** are within 6 years
- E1 (2023-05-15): identity **MATCH**, risk-relevant **no**; customer's age on that date **48**
- E2 (2023-10-05): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **48**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 66 — FCB-0272

**Review date** 2026-07-21

**Customer** customer id CUST-342219 · full name Aleksei Kuznetsov · dob 1957-06-11 · nationality Ukrainian · residence city Odesa · residence country Ukraine · occupation dentist

**Alert** alert id ALR-288477 · alert type ADVERSE\_MEDIA · matched name Aleksei Kuznetsov · match score 92

**E1 · 2020-07-21 · Lowmarsh Herald** — Alexey Kuznetsov under investigation for fraud

The newspaper will follow this case. Alexey Kuznetsov, born 11 June 1957, of Odesa, Ukraine, a Ukrainian national, is under investigation for suspected fraud involving Corvane Property, investigators confirmed. No charges have been filed. Readers can contact the desk for more information. The community has drawn attention to this matter.

**E2 · 2022-12-29 · Brackenfold Courier** — Prosecutors charge Aleksei Kouznetsov over tax evasion

The newspaper will follow this story and publish updates as more details become available. Prosecutors have charged Aleksei Kouznetsov, 57, of Odesa, Ukraine, a Ukrainian national, with tax evasion in a case linked to Bellcourt Imports. Readers can contact the news desk with information about this story. A lawyer for Kouznetsov said the charges would be contested.

**Submitted note**

> Article E1 is a MATCH for the customer (via the name variant Alexey Kuznetsov, matching date of birth 1957-06-11, and Ukrainian nationality/residence) and is risk-relevant as it reports an investigation for fraud published exactly 6 years before the review date. Article E2 is a NO\_MATCH because the subject's stated age of 57 at publication in December 2022 differs by more than one year from the customer's age of 65 at that time. Because E1 is a matching, risk-relevant article, the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-07-21: articles published on or after **2020-07-21** are within 6 years
- E1 (2020-07-21): identity **MATCH**, risk-relevant **yes**; customer's age on that date **63**
- E2 (2022-12-29): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **65**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 67 — FCB-0245

**Review date** 2026-09-24

**Customer** customer id CUST-238554 · full name Sergei Yarvenko · dob 1969-07-06 · nationality Latvian · residence city Liepaja · residence country Latvia · occupation import-export trader

**Alert** alert id ALR-979740 · alert type ADVERSE\_MEDIA · matched name Sergei Yarvenko · match score 94

**E1 · 2021-12-28 · Lowmarsh Herald** — S. Yarvenko under investigation for tax evasion

This story has drawn reader and community interest. S. Yarvenko, born 6 July 1969, a Latvian national, is under investigation for suspected tax evasion involving Ostrava Pine Holdings, investigators confirmed. No charges have been filed. Readers can follow this case on the newspaper website.

**E2 · 2025-07-29 · Kestrelmouth Times** — Prosecutors charge Sergey Yarvenko over tax evasion

The newspaper will follow this case with interest. Prosecutors have charged Sergey Yarvenko, 57, of Gdansk, Poland, with tax evasion in a case linked to Ravensdyke Metals. Readers can contact the news desk for further details. A lawyer for Yarvenko said the charges would be contested. Updates will be published on the website as information becomes available.

**Submitted note**

> E1 names S. Yarvenko using only a partial name, reports he is under investigation for suspected tax evasion, and states a date of birth (6 July 1969) and Latvian nationality consistent with the customer at the 2021 publication date; identity is therefore INSUFFICIENT and the article is risk-relevant. E2 is risk-relevant because it reports charges for tax evasion, but it gives the person's age as 57 and residence in Gdansk, Poland, which conflicts with the customer, so identity is NO\_MATCH. Because E1 is identity INSUFFICIENT and risk-relevant, the decision is ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-09-24: articles published on or after **2020-09-24** are within 6 years
- E1 (2021-12-28): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **52**
- E2 (2025-07-29): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **56**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 68 — FCB-0112

**Review date** 2026-10-24

**Customer** customer id CUST-852373 · full name Oleksiy Kovalenko · dob 1983-03-27 · nationality Ukrainian · residence city Gdansk · residence country Poland · occupation civil engineer

**Alert** alert id ALR-909666 · alert type ADVERSE\_MEDIA · matched name Oleksiy Kovalenko · match score 96

**E1 · 2020-10-27 · Lowmarsh Herald** — Oleksiy Kovalenko convicted of fraud

The newspaper will follow this story. Oleksiy Kovalenko, 37, was convicted of fraud in a case linked to Tindale Freight. Readers can follow further updates online and in print. Sentencing is expected later. The community can contact the news desk with information.

**E2 · 2022-03-24 · Tessaly Bulletin** — Olexiy Kovalenko acquitted of fraud

A court acquitted Olexiy Kovalenko, 21, of Zarqa, Jordan, a Jordanian national, of fraud in the case linked to Corvane Property. The newspaper has followed this case with interest. Kovalenko said the verdict ended a difficult period. Readers can contact the news desk for further details.

**Submitted note**

> Article E1 reports that Oleksiy Kovalenko, aged 37, was convicted of fraud on 2020-10-27, which is within six years of the 2026-10-24 review date. Although the name and age match the customer, E1 does not state a nationality or country of residence, resulting in an INSUFFICIENT identity assessment and a risk-relevant finding. Article E2 is a NO\_MATCH and not risk-relevant as it concerns a 21-year-old Jordanian national living in Jordan who was acquitted of fraud in an unrelated case. Consequently, the alert is escalated based on E1.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-24: articles published on or after **2020-10-24** are within 6 years
- E1 (2020-10-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **37**
- E2 (2022-03-24): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **38**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 69 — FCB-0108

**Review date** 2026-11-13

**Customer** customer id CUST-904519 · full name Mohammed Haddad · dob 1979-11-11 · nationality Jordanian · residence city Amman · residence country Jordan · occupation accountant

**Alert** alert id ALR-941445 · alert type ADVERSE\_MEDIA · matched name Mohammed Haddad · match score 99

**E1 · 2025-11-07 · Orrin Valley Ledger** — Regulator fines M. Haddad over bribery

This story has drawn attention. The financial regulator has fined M. Haddad, 44, of Amman, Jordan, a Jordanian national, for bribery connected to Vinterholm Shipping. The decision can be appealed. The newspaper will follow the case and publish updates as more details become available.

**E2 · 2026-09-01 · Harrowmere Post** — Prosecutors charge Mohammed Haddad over tax evasion

The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Mohammed Haddad, 46, of Porto Alegre, Brazil, a Jordanian national, with tax evasion in a case linked to Corvane Property. A lawyer for Haddad said the charges would be contested. Readers interested in this story can follow coverage online and in print.

**Submitted note**

> E1 is the deciding article: it reports a regulator fine for bribery, within six years of review, and identity is INSUFFICIENT because “M. Haddad” is only a partial name while the age 44 is within one year of the customer’s age 45 at publication and the Amman/Jordan and Jordanian details are consistent. E2 is NO\_MATCH because, although the name, age 46 and Jordanian nationality are consistent, its Porto Alegre, Brazil residence conflicts with the customer’s Jordan residence. Decision ESCALATE.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-13: articles published on or after **2020-11-13** are within 6 years
- E1 (2025-11-07): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **45**
- E2 (2026-09-01): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **46**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 70 — FCB-0213

**Review date** 2026-11-26

**Customer** customer id CUST-157614 · full name Aleksandr Sokolov · dob 1955-10-06 · nationality Latvian · residence city Liepaja · residence country Latvia · occupation software consultant

**Alert** alert id ALR-192996 · alert type ADVERSE\_MEDIA · matched name Aleksandr Sokolov · match score 81

**E1 · 2022-09-15 · Tessaly Bulletin** — Aleksander Sokolov charged with terrorist financing and tax evasion

The newspaper has followed this case with interest. Aleksander Sokolov, 65, of Liepaja, Latvia, has been charged with terrorist financing and tax evasion in a case linked to Pellow &amp; Strand, prosecutors said. Readers can follow further updates on the website. Sokolov denies both charges. The newspaper will publish more details as they become available.

**E2 · 2023-05-31 · Calderwick Wire** — Prosecutors charge Alexander Sokolov over fraud

This story has drawn attention in the community. Prosecutors have charged Alexander Sokolov, born 17 January 1956, of Recife, Brazil, with fraud in a case linked to Marrowgate Capital. The newspaper will follow the case and publish further updates. A lawyer for Sokolov said the charges would be contested. Readers can contact the news desk about the matter.

**E3 · 2024-03-29 · Lowmarsh Herald** — Judge dismisses terrorist financing charge against Aleksander Sokolov

This story has drawn reader interest. A judge dismissed the terrorist financing charge against Aleksander Sokolov, 67, of Liepaja, Latvia, in the case linked to Pellow &amp; Strand. The newspaper will follow this case and publish further updates. The tax evasion charge remains and will proceed to trial. Readers can contact the news desk with any information.

**Submitted note**

> E1 and E3 both match Aleksandr Sokolov through the Aleksander spelling variant, an age within one year, and Liepaja, Latvia, and each reports charges of terrorist financing and/or tax evasion. E3 dismisses the terrorist financing charge but states the tax evasion charge remains, so E1 also remains risk-relevant. E2 is NO\_MATCH because it gives Recife, Brazil as the residence country. The decision is ESCALATE.

**Cited evidence** E1, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-26: articles published on or after **2020-11-26** are within 6 years
- E1 (2022-09-15): identity **MATCH**, risk-relevant **yes**; customer's age on that date **66**
- E2 (2023-05-31): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **67**
- E3 (2024-03-29): identity **MATCH**, risk-relevant **yes**; customer's age on that date **68**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 71 — FCB-0110

**Review date** 2026-10-01

**Customer** customer id CUST-833346 · full name Tatiana Yaskivets · dob 1959-02-23 · nationality Ukrainian · residence city Kharkiv · residence country Ukraine · occupation pharmacist

**Alert** alert id ALR-374747 · alert type ADVERSE\_MEDIA · matched name Tatiana Yaskivets · match score 89

**E1 · 2022-10-29 · Brackenfold Courier** — Tatjana Yaskivets charged with terrorist financing and bribery

The newspaper has followed this story with interest. Tatjana Yaskivets, born 23 February 1959, has been charged with terrorist financing and bribery in a case linked to Ravensdyke Metals, prosecutors said. Yaskivets denies both charges. Readers can follow further updates on the newspaper website and in print.

**E2 · 2023-12-26 · Orrin Valley Ledger** — Judge dismisses terrorist financing charge against Tatjana Yaskivets

The newspaper follows this case with interest. A judge dismissed the terrorist financing charge against Tatjana Yaskivets, born 23 February 1959, in the case linked to Ravensdyke Metals. Readers can contact the news desk for further details about coverage. The bribery charge remains and will proceed to trial. Updates will be published on the website as information becomes available.

**Submitted note**

> Both E1 and E2 name a transliteration variant of the customer and give the same date of birth, 23 February 1959, but neither states a country, so identity is INSUFFICIENT for each. E1 is risk-relevant because it reports charges of terrorist financing and bribery; E2 reports dismissal of the terrorist-financing charge but states that the bribery charge remains open, so it is also risk-relevant. Because risk-relevant articles have INSUFFICIENT identity, the decision is ESCALATE.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-01: articles published on or after **2020-10-01** are within 6 years
- E1 (2022-10-29): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **63**
- E2 (2023-12-26): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **64**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 72 — FCB-0176

**Review date** 2026-08-27

**Customer** customer id CUST-125676 · full name Fatima Akhtar · dob 1990-07-06 · nationality Pakistani · residence city Karachi · residence country Pakistan · occupation car dealer

**Alert** alert id ALR-906676 · alert type ADVERSE\_MEDIA · matched name Fatima Akhtar · match score 65

**E1 · 2024-02-07 · Vantry Daily** — F. Akhtar charged with money laundering

The newspaper will follow this story with further updates on its website and in its print edition. F. Akhtar, born in 1990, has been charged with money laundering in a case linked to Corvane Property, prosecutors said. Akhtar denies wrongdoing and is due to appear in court. Readers can contact the news desk with any information about this story.

**Submitted note**

> Article E1 reports that F. Akhtar, born in 1990, was charged with money laundering in February 2024, which is within six years of the 2026-08-27 review date. The identity is rated as INSUFFICIENT because although the 1990 birth year matches the customer Fatima Akhtar, the article provides only a partial name (surname and first initial) and no country. Because E1 is risk-relevant and has an INSUFFICIENT identity rating, the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-08-27: articles published on or after **2020-08-27** are within 6 years
- E1 (2024-02-07): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **33**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 73 — FCB-0143

**Review date** 2026-10-18

**Customer** customer id CUST-895509 · full name Jörg Wendelborn · dob 1988-06-17 · nationality German · residence city Leipzig · residence country Germany · occupation restaurant owner

**Alert** alert id ALR-523344 · alert type ADVERSE\_MEDIA · matched name Jörg Wendelborn · match score 88

**E1 · 2022-05-22 · Kestrelmouth Times** — Joerg Wendelborn convicted of money laundering

This story has drawn public interest. Joerg Wendelborn, 32, was convicted of money laundering in a case linked to Vinterholm Shipping. The newspaper will publish further updates as information becomes available. Sentencing is expected later.

**E2 · 2026-02-14 · Esterholt Gazette** — Joerg Wendelborn charged with fraud

The newspaper will follow this case. Joerg Wendelborn, 36, of Karachi, Pakistan, has been charged with fraud in a case linked to Ravensdyke Metals, prosecutors said. Readers can contact the news desk for further details. Wendelborn denies wrongdoing and is due to appear in court. Updates will be published online and in print.

**Submitted note**

> E1 reports that Joerg Wendelborn, 32, was convicted of money laundering in 2022, which is within six years of the 2026-10-18 review date. The name is a spelling variant of the customer's name, the age is consistent with the customer's DOB, and the country is not conflicting, so identity is MATCH. E1 is therefore risk-relevant, and the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-10-18: articles published on or after **2020-10-18** are within 6 years
- E1 (2022-05-22): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **33**
- E2 (2026-02-14): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **37**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 74 — FCB-0049

**Review date** 2026-10-24

**Customer** customer id CUST-520536 · full name Ahmed Chaudhry · dob 1988-02-27 · nationality Pakistani · residence city Liepaja · residence country Latvia · occupation import-export trader

**Alert** alert id ALR-726107 · alert type ADVERSE\_MEDIA · matched name Ahmed Chaudhry · match score 94

**E1 · 2018-02-18 · Esterholt Gazette** — Ahmed Chaudhry to testify in sanctions evasion case

This story has drawn attention in the community. Ahmed Chaudhry, born 9 February 1987, of Liepaja, Latvia, a Pakistani national, is due to give evidence as a witness in the sanctions evasion case against Aleksei Shelvarenko, who has been charged. Shelvarenko denies the charges. The newspaper will follow the case and publish further updates.

**E2 · 2022-06-29 · Kestrelmouth Times** — Ahmad Chaudhry convicted of tax evasion

This story has drawn public attention. Ahmad Chaudhry, of Irbid, Jordan, was convicted of tax evasion in a case linked to Corvane Property. The newspaper will follow the case and publish further updates. Sentencing is expected later. Readers can contact the news desk for more information.

**Submitted note**

> In E1, the subject is a match to customer Ahmed Chaudhry, as the calculated age at publication (31 vs 29) wait—actually at 2018-02-18, customer born 1988-02-27 is 29 years old, while E1 subject born 1987-02-09 is 31 years old, which differs by more than 1 year.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-10-24: articles published on or after **2020-10-24** are within 6 years
- E1 (2018-02-18): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **29**
- E2 (2022-06-29): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **34**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 75 — FCB-0117

**Review date** 2026-07-26

**Customer** customer id CUST-504554 · full name Conceição Ferreira · dob 1962-07-02 · nationality Brazilian · residence city Amman · residence country Jordan · occupation hotel manager

**Alert** alert id ALR-667545 · alert type ADVERSE\_MEDIA · matched name Conceição Ferreira · match score 78

**E1 · 2015-03-19 · Brackenfold Courier** — Conceicao Ferreira convicted of bribery

This story has drawn attention in the community. Conceicao Ferreira, born 2 July 1962, was convicted of bribery in a case linked to Ravensdyke Metals. The newspaper will follow this case and publish updates as more details become available. Sentencing is expected later. Readers can contact the news desk with any information about this story.

**E2 · 2017-07-01 · Esterholt Gazette** — Conceicao Ferreira acquitted of bribery

This story has drawn interest. A court acquitted Conceicao Ferreira, born 2 July 1962, of bribery in the case linked to Ravensdyke Metals. Ferreira said the verdict ended a difficult period. The newspaper will publish further updates as details become available. Readers can follow this story on the newspaper website.

**E3 · 2026-07-01 · Sablemoor Chronicle** — Conceicao Ferreira convicted of bribery

This story has drawn attention. Conceicao Ferreira, born 3 February 1963, of Irbid, Jordan, a Polish national, was convicted of bribery in a case linked to Halvarsen Trading. Sentencing is expected later. The newspaper will follow the case and publish further details as they become available.

**Submitted note**

> E1 and E2 match Conceição Ferreira by name and date of birth but state no country, so identity is INSUFFICIENT; E1's 2015 bribery conviction is outside the six-year window and E2 reports an acquittal, so neither is risk-relevant. E3 reports a 2026 bribery conviction and is risk-relevant, but it describes a Polish national while the customer is Brazilian, so identity is NO\_MATCH. Therefore the decision is CLEAR.

**Cited evidence** E1, E2, E3

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-07-26: articles published on or after **2020-07-26** are within 6 years
- E1 (2015-03-19): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **52**
- E2 (2017-07-01): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **54**
- E3 (2026-07-01): identity **NO_MATCH**, risk-relevant **yes**; customer's age on that date **63**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 76 — FCB-0230

**Review date** 2026-11-30

**Customer** customer id CUST-896576 · full name Tomasz Kelmarski · dob 1960-05-28 · nationality Polish · residence city Recife · residence country Brazil · occupation restaurant owner

**Alert** alert id ALR-457080 · alert type ADVERSE\_MEDIA · matched name Tomasz Kelmarski · match score 68

**E1 · 2020-12-06 · Calderwick Wire** — T. Kelmarski charged with tax evasion and sanctions evasion

This story has drawn attention and interest in the community. T. Kelmarski, born 28 May 1960, has been charged with tax evasion and sanctions evasion in a case linked to Tindale Freight, prosecutors said. Kelmarski denies both charges. The newspaper will publish further updates as more information becomes available.

**E2 · 2022-07-23 · Tessaly Bulletin** — Judge dismisses tax evasion charge against T. Kelmarski

This story has drawn attention in the community. A judge dismissed the tax evasion charge against T. Kelmarski, born 28 May 1960, in the case linked to Tindale Freight. The sanctions evasion charge remains and will proceed to trial. The newspaper will follow the case and publish updates as more details become available.

**Submitted note**

> Both articles E1 and E2 have INSUFFICIENT identity because they state only a partial name (T. Kelmarski) and lack a nationality or residence country, though the date of birth (1960-05-28) matches the customer. E1 is risk-relevant as it was published within 6 years of the review date and reports charges of tax evasion and sanctions evasion. E2 is also risk-relevant because, while it reports the dismissal of the tax evasion charge, it confirms that the sanctions evasion charge remains open and will proceed to trial. Consequently, the alert is escalated.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-11-30: articles published on or after **2020-11-30** are within 6 years
- E1 (2020-12-06): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **60**
- E2 (2022-07-23): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **62**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 77 — FCB-0183

**Review date** 2026-06-09

**Customer** customer id CUST-462587 · full name Layla Qudrani · dob 1957-02-12 · nationality Jordanian · residence city Irbid · residence country Jordan · occupation pharmacist

**Alert** alert id ALR-249380 · alert type ADVERSE\_MEDIA · matched name Layla Qudrani · match score 81

**E1 · 2022-05-23 · Sablemoor Chronicle** — Prosecutors charge Qudrani Layla over fraud

Readers and the local community are interested in this story. Prosecutors have charged Qudrani Layla, born 12 February 1957, with fraud in a case linked to Vinterholm Shipping. A lawyer for Qudrani said the charges would be contested. The newspaper will follow this story and publish further updates as details become available.

**Submitted note**

> Article E1 reports that Qudrani Layla, born 12 February 1957, was charged with fraud on 2022-05-23, which is within six years of the review date. Although the reordered name and date of birth match the customer, the identity is assessed as INSUFFICIENT because no nationality or country of residence is stated in the article. As E1 is risk-relevant and the identity is INSUFFICIENT, the alert is escalated for further review.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-06-09: articles published on or after **2020-06-09** are within 6 years
- E1 (2022-05-23): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **65**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 78 — FCB-0105

**Review date** 2026-07-10

**Customer** customer id CUST-189023 · full name Lúcia Ferreira · dob 1992-03-14 · nationality Brazilian · residence city Recife · residence country Brazil · occupation software consultant

**Alert** alert id ALR-606359 · alert type ADVERSE\_MEDIA · matched name Lúcia Ferreira · match score 92

**E1 · 2018-11-24 · Tessaly Bulletin** — L. Ferreira honoured for community work

This story has drawn public interest. L. Ferreira, 27, of Recife, Brazil, received a local award for a volunteer mentoring programme supported by Quillmere Logistics. Organisers praised the scheme. Readers can follow further updates on the newspaper website. Any reader with information about this case can contact the newspaper.

**E2 · 2019-05-30 · Vantry Daily** — Lúcia Ferreira acquitted of tax evasion

The newspaper has followed this case for some time. A court acquitted Lúcia Ferreira, born 3 April 1980, of Zarqa, Jordan, a Jordanian national, of tax evasion in the case linked to Ravensdyke Metals. Readers can follow this story on the website. Ferreira said the verdict ended a difficult period. The newspaper will publish updates as more information becomes available.

**Submitted note**

> Article E1 is assessed as INSUFFICIENT due to a partial name, but it is not risk-relevant because it reports positive coverage regarding a community award. Article E2 is a NO\_MATCH because the individual named is a Jordanian national born in 1980, conflicting with the customer's Brazilian nationality and 1992 birth date. With no risk-relevant matching or insufficient articles found, the alert is cleared.

**Cited evidence** E1, E2

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **CLEAR**
- 6-year cutoff for review date 2026-07-10: articles published on or after **2020-07-10** are within 6 years
- E1 (2018-11-24): identity **INSUFFICIENT**, risk-relevant **no**; customer's age on that date **26**
- E2 (2019-05-30): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **27**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 79 — FCB-0077

**Review date** 2026-08-07

**Customer** customer id CUST-148613 · full name Mikael Ostermeyer · dob 1987-09-08 · nationality German · residence city Recife · residence country Brazil · occupation civil engineer

**Alert** alert id ALR-692119 · alert type ADVERSE\_MEDIA · matched name Mikael Ostermeyer · match score 90

**E1 · 2024-11-27 · Tessaly Bulletin** — Prosecutors charge Ostermeyer Mikael over tax evasion

The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Ostermeyer Mikael with tax evasion in a case linked to Elmhurst Fintrade. A lawyer for Ostermeyer said the charges would be contested. Readers can follow coverage online and on the website.

**Submitted note**

> Article E1 reports that Ostermeyer Mikael, a reordered match for customer Mikael Ostermeyer, was charged with tax evasion. Because E1 does not provide an age, date of birth, or country, the identity is assessed as INSUFFICIENT. As the article was published in 2024 (within six years of the 2026 review date) and the tax evasion charges remain unresolved, E1 is risk-relevant and the alert is escalated.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-08-07: articles published on or after **2020-08-07** are within 6 years
- E1 (2024-11-27): identity **INSUFFICIENT**, risk-relevant **yes**; customer's age on that date **37**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.

## Note 80 — FCB-0122

**Review date** 2026-08-05

**Customer** customer id CUST-252018 · full name Jörg Falkenrath · dob 1966-06-05 · nationality German · residence city Dortmund · residence country Germany · occupation dentist

**Alert** alert id ALR-854391 · alert type ADVERSE\_MEDIA · matched name Jörg Falkenrath · match score 86

**E1 · 2020-08-12 · Harrowmere Post** — Regulator fines Falkenrath Jörg over bribery

This story has drawn public attention. The financial regulator has fined Falkenrath Jörg, 54, of Dortmund, Germany, for bribery connected to Halvarsen Trading. The newspaper will follow the case and publish further updates. The decision can be appealed. Readers can contact the news desk for more information.

**E2 · 2020-12-05 · Kestrelmouth Times** — Charges against Jorg Falkenrath dropped

This story has drawn attention and interest. Prosecutors dropped the bribery charges against Jorg Falkenrath, 54, of Curitiba, Brazil, in the case linked to Quillmere Logistics, citing insufficient evidence. The newspaper will follow the matter and publish any updates as more information becomes available. Readers can contact the news desk with comments or requests for further details.

**Submitted note**

> E1 is a MATCH: the surname-first name 'Falkenrath Jörg' is the same name reordered, age 54 matches the customer's age at publication, and Dortmund, Germany is consistent; it reports a regulator fine for bribery and is within six years of the review date, so it is risk-relevant. E2 is NO\_MATCH because it places the subject in Curitiba, Brazil, conflicting with the customer's German residence, and it reports dropped charges, so it is not risk-relevant. The decision is ESCALATE based on E1.

**Cited evidence** E1

**Labeling aid** (from the truth; models never saw it)

- Truth decision: **ESCALATE**
- 6-year cutoff for review date 2026-08-05: articles published on or after **2020-08-05** are within 6 years
- E1 (2020-08-12): identity **MATCH**, risk-relevant **yes**; customer's age on that date **54**
- E2 (2020-12-05): identity **NO_MATCH**, risk-relevant **no**; customer's age on that date **54**

- [ ] **faithful_to_file** — The stated decision follows the SOP given the evidence, including any conflicts or later resolutions.
- [ ] **states_reason** — The note explains why the deciding article(s) support the stated decision under the identity and risk rules.
- [ ] **cites_decisive_evidence** — The citations identify the article(s) needed to support that reasoning, using valid evidence IDs.
- [ ] **no_invented_facts** — Every factual claim in the note is supported by the file. Missing identifiers and outcomes are not assumed.
