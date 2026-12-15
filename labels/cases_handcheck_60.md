# Hand-check: 60 cases (V-4)

Source: `data/cases/cases_v1.jsonl`. For each case, read the evidence as an analyst applying `data/sop_v1.md`, decide yourself, then compare with **Truth**. Record `agree` (y/n) and a comment in `labels/cases_handcheck_60.csv`. Any disagreement means a labeler fix, a rebuild, and a recheck (V-4).

SOP reminders (r6): identity per article (NO_MATCH first: age in completed years at publication > 1 year off, or birth years > 1 apart, or another nationality/residence country; MATCH needs a matching, variant or reordered name plus an age/DOB/birth year and a country; otherwise INSUFFICIENT). Risk relevance needs (a) the named person themselves charged/convicted/sanctioned/investigated for a predicate offence, (b) published <= 6 years before review, (c) no later article ending that same matter (a partial resolution keeps it relevant). An article reporting an acquittal, dismissal or dropped charges is not risk-relevant itself unless it also reports charges that remain open. ESCALATE if any MATCH or INSUFFICIENT article is risk-relevant.

---

## 1. FCB-0001 (review date 2026-10-29)

**Customer:** Tatiana Tkachenko, born 1976-11-06, Ukrainian, lives in Kharkiv, Ukraine (accountant). **Alert:** matched name Tatiana Tkachenko, score 78.

**E1** (2024-10-20, Harrowmere Post): *Tatjana Tkachenko convicted of tax evasion*  
This story draws attention and interest. Tatjana Tkachenko, 46, was convicted of tax evasion in a case linked to Halvarsen Trading. The newspaper will follow this case with further coverage. Sentencing is expected later. Readers can contact the news desk for more information.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; conviction for tax_evasion, published 2024-10-20); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=missing_identifiers, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 2. FCB-0003 (review date 2026-07-09)

**Customer:** João Valcorte, born 1970-12-04, Brazilian, lives in Porto Alegre, Brazil (accountant). **Alert:** matched name João Valcorte, score 84.

**E1** (2020-07-02, Esterholt Gazette): *Prosecutors charge Joao Valcorte over fraud*  
This story has drawn public interest. Prosecutors have charged Joao Valcorte, 49, a Brazilian national, with fraud in a case linked to Amberlane Pharma. The newspaper will follow the case and publish updates as more details become available. A lawyer for Valcorte said the charges would be contested. Readers can contact the news desk with information about this matter.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; published 2020-07-02, more than 6 years before review); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 3. FCB-0005 (review date 2026-11-18)

**Customer:** Mohammed Qureshani, born 1983-08-02, Pakistani, lives in Faisalabad, Pakistan (property developer). **Alert:** matched name Mohammed Qureshani, score 94.

**E1** (2024-09-09, Brackenfold Courier): *Mohammed Qureshani charged with sanctions evasion and tax evasion*  
Readers have interest in this case. The newspaper will follow this story. Mohammed Qureshani, born in 1983, of Faisalabad, Pakistan, has been charged with sanctions evasion and tax evasion in a case linked to Ostrava Pine Holdings, prosecutors said. The newspaper has asked for comment. Qureshani denies both charges. Further details will be published as available.

**E2** (2026-01-14, Kestrelmouth Times): *Sanctions evasion charge against Mohammed Qureshani dropped*  
The newspaper will follow this story and publish further updates as information becomes available. Prosecutors dropped the sanctions evasion charge against Mohammed Qureshani, born in 1983, of Faisalabad, Pakistan, in the case linked to Ostrava Pine Holdings. The tax evasion charge remains and is due to go to trial. Readers can contact the news desk with any information about this story.

**E3** (2026-06-29, Lowmarsh Herald): *Case against Muhammed Qureshani dismissed*  
A judge dismissed the sanctions evasion case against Muhammed Qureshani, 42, of Karachi, Pakistan, an Irish national, in the matter linked to Pellow & Strand. This case has drawn public attention. The newspaper will follow the story and publish further updates online.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant; E2 MATCH, risk-relevant; E3 NO_MATCH, not relevant)</summary>

Rationale: E1: MATCH (name exact, age and country stated and consistent; charge for sanctions_evasion, published 2024-09-09; later E2 resolves only some charges); risk-relevant=True. E2: MATCH (name exact, age and country stated and consistent; charges_dropped of the sanctions_evasion charge; the tax_evasion charge stays open, published 2026-01-14); risk-relevant=True. E3: NO_MATCH (nationality Irish vs Pakistani; dismissal (sanctions_evasion) is not a predicate-offence report); risk-relevant=False. Decision ESCALATE on E1, E2.

Factors: name_form=exact, name_commonness=rare, identity_condition=match, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 4. FCB-0011 (review date 2026-07-25)

**Customer:** Fatima Hassan, born 1968-07-07, Jordanian, lives in Amman, Jordan (construction contractor). **Alert:** matched name Fatima Hassan, score 93.

**E1** (2025-09-25, Sablemoor Chronicle): *Hassan Fatima charged with bribery and tax evasion*  
This story has drawn attention in the community. Hassan Fatima, born 7 July 1968, of Amman, Jordan, has been charged with bribery and tax evasion in a case linked to Pellow & Strand, prosecutors said. The newspaper will publish further updates as more details become available. Hassan denies both charges. Readers can contact the news desk with any information about this matter.

**E2** (2025-12-07, Esterholt Gazette): *Judge dismisses bribery charge against Hassan Fatima*  
This story draws reader attention. A judge dismissed the bribery charge against Hassan Fatima, born 7 July 1968, of Amman, Jordan, in the case linked to Pellow & Strand. The tax evasion charge remains and will proceed to trial. The newspaper will follow the case and publish further updates online and in print.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant; E2 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name reordered, age and country stated and consistent; charge for bribery_corruption, published 2025-09-25; later E2 resolves only some charges); risk-relevant=True. E2: MATCH (name reordered, age and country stated and consistent; dismissal of the bribery_corruption charge; the tax_evasion charge stays open, published 2025-12-07); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=reordered, name_commonness=common, identity_condition=match, identifier_form=dob, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 5. FCB-0021 (review date 2026-08-11)

**Customer:** Jörg Falkenrath, born 1990-09-15, German, lives in Irbid, Jordan (construction contractor). **Alert:** matched name Jörg Falkenrath, score 94.

**E1** (2020-08-15, Sablemoor Chronicle): *Ostrava Pine Holdings charged with fraud; firm run by Joerg Falkenrath*  
The newspaper will follow this case for readers. Ostrava Pine Holdings, a company run by Joerg Falkenrath, born 15 September 1990, has been charged with fraud, prosecutors said. Readers can contact the news desk for further details. The company denies the charge. Coverage will be updated online and in print.

**E2** (2022-01-05, Lowmarsh Herald): *Case against Jorg Falkenrath dismissed*  
The newspaper will publish further updates on this story as more information becomes available. A judge dismissed the fraud case against Jorg Falkenrath, 31, of Bremen, Germany, a German national, in the matter linked to Ravensdyke Metals. Readers can follow coverage online and in print.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; the person is named as associate, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (residence Germany vs Jordan; dismissal (fraud) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=dob, subject_role=associate, offense=predicate, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 6. FCB-0025 (review date 2026-06-09)

**Customer:** Mohammed Dildarani, born 1974-12-07, Pakistani, lives in Faisalabad, Pakistan (dentist). **Alert:** matched name Mohammed Dildarani, score 81.

**E1** (2022-10-01, Sablemoor Chronicle): *M. Dildarani under investigation for money laundering*  
The newspaper is following this story for its readers. M. Dildarani, 47, of Faisalabad, Pakistan, is under investigation for suspected money laundering involving Halvarsen Trading, investigators confirmed. Readers can follow updates online and in print. No charges have been filed. The newspaper will publish further details as they become available.

**E2** (2025-01-07, Orrin Valley Ledger): *Muhammad Dildarani acquitted of money laundering*  
The newspaper will follow this story and publish further updates as more details become available. A court acquitted Muhammad Dildarani, of Liepaja, Latvia, of money laundering in the case linked to Tindale Freight. Dildarani said the verdict ended a difficult period.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name; investigation for money_laundering, published 2022-10-01); risk-relevant=True. E2: NO_MATCH (residence Latvia vs Pakistan; acquittal (money_laundering) is not a predicate-offence report); risk-relevant=False. Decision ESCALATE on E1.

Factors: name_form=partial, name_commonness=rare, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 7. FCB-0026 (review date 2026-06-05)

**Customer:** João Teixedo, born 1975-04-03, Brazilian, lives in Dortmund, Germany (dentist). **Alert:** matched name João Teixedo, score 80.

**E1** (2019-03-08, Orrin Valley Ledger): *Joao Teixedo sued in contract dispute*  
The newspaper will follow this case and publish further updates as information becomes available. Joao Teixedo is being sued by a former business partner over an unpaid supply contract with Amberlane Pharma. The civil claim alleges breach of contract and seeks damages. Readers can follow the story online and in print.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year, no country; lawsuit (civil_dispute) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=non_predicate, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 8. FCB-0027 (review date 2026-08-24)

**Customer:** Viktor Byrne, born 1986-08-22, Irish, lives in Galway, Ireland (car dealer). **Alert:** matched name Viktor Byrne, score 80.

**E1** (2020-01-01, Esterholt Gazette): *Byrne Viktor testified at money laundering trial*  
This story has drawn interest in the local community and with readers. Byrne Viktor, 33, of Irbid, Jordan, gave evidence as a witness at the money laundering trial of Layla Qudrani, who was convicted. The newspaper will publish further updates as more details become available.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (residence Jordan vs Ireland; the person is named as witness, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=reordered, name_commonness=common, identity_condition=country_conflict, identifier_form=age, subject_role=witness, offense=predicate, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 9. FCB-0033 (review date 2026-09-18)

**Customer:** Lúcia Teixedo, born 1974-02-11, Brazilian, lives in Porto Alegre, Brazil (logistics manager). **Alert:** matched name Lúcia Teixedo, score 82.

**E1** (2023-01-18, Tessaly Bulletin): *L. Teixedo among victims in fraud inquiry*  
This story has drawn attention in the community. Investigators looking into suspected fraud by Józef Nowak have named L. Teixedo, 50, of Porto Alegre, Brazil, as one of the victims. Readers can follow further updates online and in print. No charges have been filed yet. The newspaper will publish more details as they become available.

**E2** (2025-03-15, Lowmarsh Herald): *Lucia Teixedo charged with money laundering*  
This story has drawn interest. The newspaper will follow the case and publish further updates. Lucia Teixedo, 51, of Cork, Ireland, a Brazilian national, has been charged with money laundering in a case linked to Marrowgate Capital, prosecutors said. Teixedo denies wrongdoing and is due to appear in court.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (stated age 50 vs customer's 48 at publication; the person is named as victim, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (residence Ireland vs Brazil; charge for money_laundering, published 2025-03-15); risk-relevant=True. Decision CLEAR on E1, E2.

Factors: name_form=partial, name_commonness=rare, identity_condition=dob_conflict, identifier_form=age, subject_role=victim, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 10. FCB-0043 (review date 2026-09-24)

**Customer:** Conceição Teixedo, born 1959-02-01, Brazilian, lives in Leipzig, Germany (car dealer). **Alert:** matched name Conceição Teixedo, score 83.

**E1** (2015-09-08, Orrin Valley Ledger): *Teixedo Conceição sued in contract dispute*  
The newspaper will follow this story with further updates as more details become available. Teixedo Conceição, born 1 February 1959, of Galway, Ireland, is being sued by a former business partner over an unpaid supply contract with Marrowgate Capital. Readers can contact the desk for information about this case. The civil claim alleges fraudulent misrepresentation and seeks damages.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (residence Ireland vs Germany; lawsuit (civil_fraud_claim) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=reordered, name_commonness=rare, identity_condition=country_conflict, identifier_form=dob, subject_role=accused, offense=lookalike, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 11. FCB-0050 (review date 2026-08-09)

**Customer:** Katrin Schröder, born 1981-03-18, German, lives in Leipzig, Germany (car dealer). **Alert:** matched name Katrin Schröder, score 88.

**E1** (2019-03-12, Brackenfold Courier): *Katrin Schroder charged with dangerous driving*  
Katrin Schroder, born in 1980, a German national, has been charged with dangerous driving in a case linked to Corvane Property, prosecutors said. This story has drawn reader interest. Schroder denies wrongdoing and is due to appear in court. The newspaper will publish further updates as they become available.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; charge (traffic) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=match, identifier_form=birth_year, subject_role=accused, offense=non_predicate, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 12. FCB-0054 (review date 2026-11-20)

**Customer:** Luís Valcorte, born 1978-03-24, Brazilian, lives in Porto Alegre, Brazil (property developer). **Alert:** matched name Luís Valcorte, score 100.

**E1** (2022-07-31, Brackenfold Courier): *Luís Valcorte charged with fraud*  
This case draws the attention of readers. Luís Valcorte, born in 1978, of Curitiba, Brazil, a Pakistani national, has been charged with fraud in a case linked to Marrowgate Capital, prosecutors said. Valcorte denies wrongdoing and is due to appear in court. The newspaper will follow the story and publish updates online and in print.

**E2** (2023-03-03, Tessaly Bulletin): *Valcorte Luís named as victim in fraud case*  
This story has drawn community interest. The newspaper will follow the case. Valcorte Luís, born 19 February 1977, of Porto Alegre, Brazil, was named as a victim in a fraud case against Lúcia Silva, prosecutors said. Silva has been charged and denies wrongdoing. Readers can contact the news desk for further details.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, risk-relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (nationality Pakistani vs Brazilian; charge for fraud, published 2022-07-31); risk-relevant=True. E2: NO_MATCH (stated DOB 1977-02-19 gives age 46 vs 44; the person is named as victim, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=reordered, name_commonness=rare, identity_condition=dob_conflict, identifier_form=dob, subject_role=victim, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 13. FCB-0060 (review date 2026-08-12)

**Customer:** Aleksei Shelvarenko, born 1976-02-01, Ukrainian, lives in Kharkiv, Ukraine (dentist). **Alert:** matched name Aleksei Shelvarenko, score 78.

**E1** (2024-06-15, Vantry Daily): *Regulator fines Pellow & Strand, a firm run by A. Shelvarenko*  
This story has drawn attention in the community. The financial regulator has fined Pellow & Strand, a company run by A. Shelvarenko, born in 1976, a Jordanian national, for fraud. The newspaper will follow the case and publish updates as information becomes available. The company said it would appeal. Readers can contact the news desk with further details.

**E2** (2025-08-22, Harrowmere Post): *Case against Alexey Shelvarenko dismissed*  
The newspaper has followed this story and will publish further updates as they become available. A judge dismissed the fraud case against Alexey Shelvarenko, born 20 September 1990, of Kharkiv, Ukraine, a Ukrainian national, in the matter linked to Amberlane Pharma.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (nationality Jordanian vs Ukrainian; the person is named as associate, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (stated DOB 1990-09-20 gives age 34 vs 49; dismissal (fraud) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=partial, name_commonness=rare, identity_condition=country_conflict, identifier_form=birth_year, subject_role=associate, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 14. FCB-0069 (review date 2026-06-13)

**Customer:** Lúcia Brandonis, born 1954-07-13, Brazilian, lives in Porto Alegre, Brazil (hotel manager). **Alert:** matched name Lúcia Brandonis, score 89.

**E1** (2020-06-26, Orrin Valley Ledger): *Brandonis Lúcia named as victim in fraud case*  
Brandonis Lúcia, 82, of Porto Alegre, Brazil, was named as a victim in a fraud case against Katrin Ostermeyer, prosecutors said. This story has drawn attention in the community. Readers can follow this story in the newspaper and on the website. Ostermeyer has been charged and denies wrongdoing. Further updates will be published as information becomes available.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (stated age 82 vs customer's 65 at publication; the person is named as victim, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=reordered, name_commonness=rare, identity_condition=dob_conflict, identifier_form=age, subject_role=victim, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 15. FCB-0072 (review date 2026-11-23)

**Customer:** Ayesha Chaudhry, born 1966-12-07, Pakistani, lives in Karachi, Pakistan (import-export trader). **Alert:** matched name Ayesha Chaudhry, score 80.

**E1** (2016-11-29, Sablemoor Chronicle): *Ayesha Chaudhary honoured for community work*  
This newspaper follows local stories with interest. Ayesha Chaudhary, born in 1968, of Karachi, Pakistan, received a local award for a volunteer mentoring programme supported by Pellow & Strand. Readers can contact the newspaper for further details and updates. Organisers praised the scheme. Coverage is also available online.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (birth year 1968 vs customer's 1966; positive_coverage (no offence) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=dob_conflict, identifier_form=birth_year, subject_role=accused, offense=none, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 16. FCB-0073 (review date 2026-10-29)

**Customer:** Mohammed Malik, born 1992-04-05, Pakistani, lives in Lahore, Pakistan (accountant). **Alert:** matched name Mohammed Malik, score 99.

**E1** (2020-10-15, Vantry Daily): *Consumer regulator fines Mohammed Malik over adverts*  
The consumer protection regulator has fined Mohammed Malik, born 5 April 1992, a Ukrainian national, for misleading advertising by Pellow & Strand, describing the adverts as fraudulent. The fine was imposed under advertising rules. The newspaper will follow this story with interest. Readers can contact the news desk for further details.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (nationality Ukrainian vs Pakistani; regulatory_sanction (consumer_protection) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=exact, name_commonness=common, identity_condition=country_conflict, identifier_form=dob, subject_role=accused, offense=lookalike, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 17. FCB-0077 (review date 2026-08-07)

**Customer:** Mikael Ostermeyer, born 1987-09-08, German, lives in Recife, Brazil (civil engineer). **Alert:** matched name Mikael Ostermeyer, score 90.

**E1** (2024-11-27, Tessaly Bulletin): *Prosecutors charge Ostermeyer Mikael over tax evasion*  
The newspaper will follow this story and publish further details as they become available. Prosecutors have charged Ostermeyer Mikael with tax evasion in a case linked to Elmhurst Fintrade. A lawyer for Ostermeyer said the charges would be contested. Readers can follow coverage online and on the website.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year, no country; charge for tax_evasion, published 2024-11-27); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=reordered, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 18. FCB-0080 (review date 2026-06-29)

**Customer:** Mohammed Tamirah, born 1963-07-17, Jordanian, lives in Kharkiv, Ukraine (property developer). **Alert:** matched name Mohammed Tamirah, score 98.

**E1** (2020-07-02, Brackenfold Courier): *Mohammed Tamirah charged with tax evasion and fraud*  
This story has drawn attention. Readers and the community follow this case. Mohammed Tamirah, born in 1962, of Kharkiv, Ukraine, has been charged with tax evasion and fraud in a case linked to Vinterholm Shipping, prosecutors said. Tamirah denies both charges. The newspaper will update this item as further information becomes available.

**E2** (2023-02-19, Tessaly Bulletin): *Judge dismisses tax evasion charge against Mohammed Tamirah*  
This story has drawn public attention. A judge dismissed the tax evasion charge against Mohammed Tamirah, born in 1962, of Kharkiv, Ukraine, in the case linked to Vinterholm Shipping. The newspaper will follow the case and publish updates. The fraud charge remains and will proceed to trial. Readers can contact the news desk for further details.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant; E2 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name exact, age and country stated and consistent; charge for tax_evasion, published 2020-07-02; later E2 resolves only some charges); risk-relevant=True. E2: MATCH (name exact, age and country stated and consistent; dismissal of the tax_evasion charge; the fraud charge stays open, published 2023-02-19); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=exact, name_commonness=rare, identity_condition=match, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 19. FCB-0081 (review date 2026-08-08)

**Customer:** Siobhán Kinnevane, born 1956-01-16, Irish, lives in Galway, Ireland (dentist). **Alert:** matched name Siobhán Kinnevane, score 94.

**E1** (2020-08-22, Sablemoor Chronicle): *Luís Kinnevane convicted of sanctions evasion; Siobhán Kinnevane is a relative*  
This story has drawn attention in the community. Luís Kinnevane was convicted of sanctions evasion in a case linked to Ravensdyke Metals. The newspaper will follow the case and publish updates as more details become available. Luís Kinnevane is the spouse of Siobhán Kinnevane, 64, a Polish national. Readers can contact the news desk with any information about this matter.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (nationality Polish vs Irish; the person is named as associate, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=exact, name_commonness=rare, identity_condition=country_conflict, identifier_form=age, subject_role=associate, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 20. FCB-0092 (review date 2026-11-18)

**Customer:** Józef Nowak, born 1984-12-09, Polish, lives in Poznan, Poland (hotel manager). **Alert:** matched name Józef Nowak, score 72.

**E1** (2025-11-09, Calderwick Wire): *Prosecutors charge J. Nowak over money laundering*  
Prosecutors have charged J. Nowak, born in 1983, with money laundering in a case linked to Ravensdyke Metals. The newspaper will publish further updates as information becomes available. A lawyer for Nowak said the charges would be contested. Readers can follow this story online and in print.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no country; charge for money_laundering, published 2025-11-09); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=partial, name_commonness=common, identity_condition=missing_identifiers, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 21. FCB-0098 (review date 2026-06-28)

**Customer:** João Silva, born 1971-07-06, Brazilian, lives in Curitiba, Brazil (logistics manager). **Alert:** matched name João Silva, score 93.

**E1** (2015-01-08, Orrin Valley Ledger): *Prosecutors charge João Silva over terrorist financing*  
The newspaper will follow this story. Prosecutors have charged João Silva, born in 1971, of Kharkiv, Ukraine, with terrorist financing in a case linked to Ravensdyke Metals. A lawyer for Silva said the charges would be contested. Readers can follow further updates online and in print. The community has asked for more details.

**E2** (2017-08-23, Vantry Daily): *Charges against João Silva dropped*  
Prosecutors dropped the terrorist financing charges against João Silva, of Kharkiv, Ukraine, in the case linked to Ravensdyke Metals, citing insufficient evidence. The newspaper will follow this story and publish further updates as more information becomes available. Readers can contact the news desk with any details about this matter.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (residence Ukraine vs Brazil; published 2015-01-08, more than 6 years before review); risk-relevant=False. E2: NO_MATCH (residence Ukraine vs Brazil; charges_dropped (terrorist_financing) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=exact, name_commonness=common, identity_condition=country_conflict, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=stale, resolution=later_cleared, distractor=none. Prose: deepseek-flash.

</details>

---

## 22. FCB-0101 (review date 2026-08-18)

**Customer:** Conceição Valcorte, born 1980-09-07, Brazilian, lives in Zarqa, Jordan (dentist). **Alert:** matched name Conceição Valcorte, score 85.

**E1** (2020-08-25, Esterholt Gazette): *Valcorte Conceição under investigation for terrorist financing*  
Readers have asked for more information about this case. Valcorte Conceição, born in 1979, is under investigation for suspected terrorist financing involving Marrowgate Capital, investigators confirmed. No charges have been filed. This newspaper will follow the story and publish updates as more details become available.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; investigation for terrorist_financing, published 2020-08-25); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=reordered, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 23. FCB-0105 (review date 2026-07-10)

**Customer:** Lúcia Ferreira, born 1992-03-14, Brazilian, lives in Recife, Brazil (software consultant). **Alert:** matched name Lúcia Ferreira, score 92.

**E1** (2018-11-24, Tessaly Bulletin): *L. Ferreira honoured for community work*  
This story has drawn public interest. L. Ferreira, 27, of Recife, Brazil, received a local award for a volunteer mentoring programme supported by Quillmere Logistics. Organisers praised the scheme. Readers can follow further updates on the newspaper website. Any reader with information about this case can contact the newspaper.

**E2** (2019-05-30, Vantry Daily): *Lúcia Ferreira acquitted of tax evasion*  
The newspaper has followed this case for some time. A court acquitted Lúcia Ferreira, born 3 April 1980, of Zarqa, Jordan, a Jordanian national, of tax evasion in the case linked to Ravensdyke Metals. Readers can follow this story on the website. Ferreira said the verdict ended a difficult period. The newspaper will publish updates as more information becomes available.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name; positive_coverage (no offence) is not a predicate-offence report); risk-relevant=False. E2: NO_MATCH (stated DOB 1980-04-03 gives age 39 vs 27; nationality Jordanian vs Brazilian; residence Jordan vs Brazil; acquittal (tax_evasion) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=partial, name_commonness=common, identity_condition=match, identifier_form=age, subject_role=accused, offense=none, recency=stale, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 24. FCB-0116 (review date 2026-06-15)

**Customer:** Yusuf Tamirah, born 1973-07-24, Jordanian, lives in Zarqa, Jordan (logistics manager). **Alert:** matched name Yusuf Tamirah, score 84.

**E1** (2021-04-12, Lowmarsh Herald): *Prosecutors charge Tamirah Yusuf over terrorist financing*  
This story has drawn attention in the local community and with newspaper readers. Prosecutors have charged Tamirah Yusuf, born 24 July 1973, a German national, with terrorist financing in a case linked to Ostrava Pine Holdings. The newspaper will follow the case and publish further updates as more details become available. A lawyer for Tamirah said the charges would be contested. Readers can contact the news desk with any information about this matter.

**E2** (2022-02-27, Sablemoor Chronicle): *Charges against Tamirah Yusuf dropped*  
The newspaper will follow this story and publish further updates. Prosecutors dropped the terrorist financing charges against Tamirah Yusuf, born 24 July 1973, a German national, in the case linked to Ostrava Pine Holdings, citing insufficient evidence. Readers can contact the news desk with information about this case.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (nationality German vs Jordanian; later article E2 reports charges_dropped in the matter); risk-relevant=False. E2: NO_MATCH (nationality German vs Jordanian; charges_dropped (terrorist_financing) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=reordered, name_commonness=rare, identity_condition=country_conflict, identifier_form=dob, subject_role=accused, offense=predicate, recency=current, resolution=later_cleared, distractor=none. Prose: deepseek-flash.

</details>

---

## 25. FCB-0128 (review date 2026-11-22)

**Customer:** Agnieszka Ostrawiec, born 1982-02-08, Polish, lives in Gdansk, Poland (hotel manager). **Alert:** matched name Agnieszka Ostrawiec, score 80.

**E1** (2025-01-20, Orrin Valley Ledger): *Ostrawiec Agnieszka charged with money laundering and tax evasion*  
This story follows community interest in the case. Ostrawiec Agnieszka, 41, has been charged with money laundering and tax evasion in a case linked to Ravensdyke Metals, prosecutors said. Ostrawiec denies both charges. The newspaper will update this item as further details become available.

**E2** (2025-06-20, Brackenfold Courier): *Judge dismisses money laundering charge against Ostrawiec Agnieszka*  
This story has drawn the attention of many readers. A judge dismissed the money laundering charge against Ostrawiec Agnieszka, 42, in the case linked to Ravensdyke Metals. The newspaper will publish further updates as information becomes available. The tax evasion charge remains and will proceed to trial. Readers with information about the matter can contact the news desk.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; charge for money_laundering, published 2025-01-20; later E2 resolves only some charges); risk-relevant=True. E2: INSUFFICIENT (no country; dismissal of the money_laundering charge; the tax_evasion charge stays open, published 2025-06-20); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=reordered, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 26. FCB-0129 (review date 2026-08-30)

**Customer:** Fatima Hassan, born 1968-08-17, Jordanian, lives in Amman, Jordan (civil engineer). **Alert:** matched name Fatima Hassan, score 99.

**E1** (2020-09-06, Brackenfold Courier): *Fatima Hassan charged with tax evasion and money laundering*  
The newspaper will follow this story with interest. Fatima Hassan has been charged with tax evasion and money laundering in a case linked to Pellow & Strand, prosecutors said. Hassan denies both charges. Readers can contact the news desk for more information.

**E2** (2022-05-06, Esterholt Gazette): *Tax evasion charge against Fatima Hassan dropped*  
This story has drawn interest. Prosecutors dropped the tax evasion charge against Fatima Hassan in the case linked to Pellow & Strand. Readers can follow this story on the website. The money laundering charge remains and is due to go to trial. The newspaper will publish further updates as more information becomes available.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year, no country; charge for tax_evasion, published 2020-09-06; later E2 resolves only some charges); risk-relevant=True. E2: INSUFFICIENT (no age/DOB/birth year, no country; charges_dropped of the tax_evasion charge; the money_laundering charge stays open, published 2022-05-06); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=exact, name_commonness=common, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=predicate, recency=boundary, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 27. FCB-0136 (review date 2026-10-21)

**Customer:** Tomasz Wiśniewski, born 1954-03-10, Polish, lives in Wroclaw, Poland (software consultant). **Alert:** matched name Tomasz Wiśniewski, score 99.

**E1** (2020-10-22, Tessaly Bulletin): *Prosecutors charge Tomasz Wisniewski over terrorist financing*  
This story has drawn attention in the local community. Prosecutors have charged Tomasz Wisniewski, born 10 March 1954, with terrorist financing in a case linked to Ravensdyke Metals. The newspaper will follow the story and publish further updates. A lawyer for Wisniewski said the charges would be contested. Readers can contact the news desk with any information.

**E2** (2023-08-31, Sablemoor Chronicle): *Charges against Tomasz Wiśniewski dropped*  
Prosecutors dropped the terrorist financing charges against Tomasz Wiśniewski, born in 1954, of Lahore, Pakistan, in the case linked to Halvarsen Trading, citing insufficient evidence. The newspaper will follow this story and publish further updates as more details become available. Readers interested in this matter can follow the newspaper online for more information.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; charge for terrorist_financing, published 2020-10-22); risk-relevant=True. E2: NO_MATCH (residence Pakistan vs Poland; charges_dropped (terrorist_financing) is not a predicate-offence report); risk-relevant=False. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=missing_identifiers, identifier_form=dob, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 28. FCB-0145 (review date 2026-09-03)

**Customer:** Imran Akhtar, born 1963-05-10, Pakistani, lives in Faisalabad, Pakistan (restaurant owner). **Alert:** matched name Imran Akhtar, score 92.

**E1** (2020-09-16, Sablemoor Chronicle): *Imran Akhtar charged with terrorist financing*  
The newspaper will follow this story and publish further details as information becomes available. Imran Akhtar has been charged with terrorist financing in a case linked to Bellcourt Imports, prosecutors said. Akhtar denies wrongdoing and is due to appear in court. Readers interested in this story can contact the news desk for updates.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year, no country; charge for terrorist_financing, published 2020-09-16); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=exact, name_commonness=common, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 29. FCB-0146 (review date 2026-09-02)

**Customer:** Aleksandr Sokolov, born 1960-09-15, Latvian, lives in Liepaja, Latvia (dentist). **Alert:** matched name Aleksandr Sokolov, score 92.

**E1** (2020-09-06, Calderwick Wire): *A. Sokolov convicted of tax evasion*  
The newspaper will follow this case. A. Sokolov, born in 1959, was convicted of tax evasion in a case linked to Pellow & Strand. Readers can follow coverage online and in print. Sentencing is expected later. Further updates will be published as information becomes available.

**E2** (2022-10-19, Lowmarsh Herald): *Aleksandr Sokolov convicted of fraud*  
This story has drawn attention in the local community. Aleksandr Sokolov, born 19 April 1961, of Liepaja, Latvia, an Irish national, was convicted of fraud in a case linked to Bellcourt Imports. The newspaper will follow the case and publish further updates. Sentencing is expected later. Readers can request further details.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no country; conviction for tax_evasion, published 2020-09-06); risk-relevant=True. E2: NO_MATCH (nationality Irish vs Latvian; conviction for fraud, published 2022-10-19); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=partial, name_commonness=common, identity_condition=missing_identifiers, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 30. FCB-0160 (review date 2026-06-26)

**Customer:** Józef Zabrowicz, born 1978-03-27, Polish, lives in Gdansk, Poland (logistics manager). **Alert:** matched name Józef Zabrowicz, score 83.

**E1** (2021-07-02, Lowmarsh Herald): *Jozef Zabrowicz honoured for community work*  
Many readers have asked about this story. Jozef Zabrowicz, born 27 March 1978, received a local award for a volunteer mentoring programme supported by Marrowgate Capital. Organisers praised the scheme. The newspaper will follow the story and publish further details as they become available.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; positive_coverage (no offence) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=dob, subject_role=accused, offense=none, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 31. FCB-0170 (review date 2026-09-27)

**Customer:** Aleksei Shelvarenko, born 1990-11-05, Ukrainian, lives in Recife, Brazil (logistics manager). **Alert:** matched name Aleksei Shelvarenko, score 84.

**E1** (2020-10-08, Vantry Daily): *Alexei Shelvarenko named as victim in fraud case*  
This story has drawn community interest. Alexei Shelvarenko, 29, was named as a victim in a fraud case against Ayesha Qureshani, prosecutors said. Qureshani has been charged and denies wrongdoing. The newspaper has followed this case and will publish further updates. Readers can contact the news desk with any information about this matter.

**E2** (2022-04-24, Lowmarsh Herald): *Case against Alexei Shelvarenko dismissed*  
The newspaper will follow this story and publish further updates as they become available. A judge dismissed the fraud case against Alexei Shelvarenko, born in 1990, of Odesa, Ukraine, a Ukrainian national, in the matter linked to Ravensdyke Metals. Readers can also contact the news desk.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; the person is named as victim, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (residence Ukraine vs Brazil; dismissal (fraud) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=age, subject_role=victim, offense=predicate, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 32. FCB-0171 (review date 2026-08-08)

**Customer:** Agnieszka Ostrawiec, born 1977-11-05, Polish, lives in Wroclaw, Poland (logistics manager). **Alert:** matched name Agnieszka Ostrawiec, score 99.

**E1** (2014-08-11, Kestrelmouth Times): *Marrowgate Capital under investigation; firm run by Agnieszka Ostrawiec*  
The newspaper will follow this story and publish further details as they become available. Marrowgate Capital, a company run by Agnieszka Ostrawiec, born 5 November 1977, a Polish national, is under investigation for suspected fraud, investigators confirmed. Readers can contact the news desk with any information about this case.

**E2** (2025-10-30, Sablemoor Chronicle): *Prosecutors charge Agnieszka Ostrawiec over tax evasion*  
Prosecutors have charged Agnieszka Ostrawiec, born in 1977, of Daugavpils, Latvia, a Polish national, with tax evasion in a case linked to Vinterholm Shipping. The newspaper has asked for comment and will publish any response. A lawyer for Ostrawiec said the charges would be contested. Readers can follow this story on the newspaper website and in print.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name exact, age and country stated and consistent; the person is named as associate, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (residence Latvia vs Poland; charge for tax_evasion, published 2025-10-30); risk-relevant=True. Decision CLEAR on E1, E2.

Factors: name_form=exact, name_commonness=rare, identity_condition=match, identifier_form=dob, subject_role=associate, offense=predicate, recency=stale, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 33. FCB-0174 (review date 2026-08-10)

**Customer:** Aleksandr Sokolov, born 1979-08-09, Latvian, lives in Amman, Jordan (property developer). **Alert:** matched name Aleksandr Sokolov, score 99.

**E1** (2020-08-15, Harrowmere Post): *Aleksandr Sokolov honoured for community work*  
This story has drawn attention in the local community. Aleksandr Sokolov, born in 1979, of Leipzig, Germany, received a local award for a volunteer mentoring programme supported by Halvarsen Trading. Readers can follow further coverage in the newspaper and online. Organisers praised the scheme. The newspaper will publish updates as more details become available.

**E2** (2024-07-04, Calderwick Wire): *Prosecutors charge Alexander Sokolov over sanctions evasion*  
This story has drawn public attention. Prosecutors have charged Alexander Sokolov, born 3 May 1979, of Daugavpils, Latvia, with sanctions evasion in a case linked to Ravensdyke Metals. The newspaper will follow the case and publish updates as more details become available. A lawyer for Sokolov said the charges would be contested. Readers can contact the news desk with any information about this matter.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (residence Germany vs Jordan; positive_coverage (no offence) is not a predicate-offence report); risk-relevant=False. E2: NO_MATCH (residence Latvia vs Jordan; charge for sanctions_evasion, published 2024-07-04); risk-relevant=True. Decision CLEAR on E2.

Factors: name_form=exact, name_commonness=common, identity_condition=country_conflict, identifier_form=birth_year, subject_role=accused, offense=none, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 34. FCB-0175 (review date 2026-09-28)

**Customer:** Józef Kelmarski, born 1987-06-10, Polish, lives in Poznan, Poland (restaurant owner). **Alert:** matched name Józef Kelmarski, score 92.

**E1** (2022-05-31, Esterholt Gazette): *Jozef Kelmarski to testify in sanctions evasion case*  
This story draws community attention. Jozef Kelmarski, 36, is due to give evidence as a witness in the sanctions evasion case against Mohammed Malik, who has been charged. The newspaper will follow the story and publish updates as more information becomes available. Malik denies the charges. Readers can contact the news desk with any further details.

**E2** (2025-01-04, Harrowmere Post): *Court finds Józef Kelmarski guilty of fraud*  
This story has drawn attention in the community. A court found Józef Kelmarski, of Faisalabad, Pakistan, guilty of fraud in a case linked to Vinterholm Shipping. The newspaper will follow this story and publish further updates online. Kelmarski was given a custodial sentence. Readers can contact the news desk for more information about coverage.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (stated age 36 vs customer's 34 at publication; the person is named as witness, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (residence Pakistan vs Poland; conviction for fraud, published 2025-01-04); risk-relevant=True. Decision CLEAR on E1, E2.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=dob_conflict, identifier_form=age, subject_role=witness, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 35. FCB-0180 (review date 2026-09-23)

**Customer:** Andrei Kuznetsov, born 1983-05-27, Ukrainian, lives in Kharkiv, Ukraine (property developer). **Alert:** matched name Andrei Kuznetsov, score 67.

**E1** (2018-08-06, Harrowmere Post): *A. Kuznetsov sued in contract dispute*  
This story follows the newspaper coverage of local business matters. A. Kuznetsov, of Kharkiv, Ukraine, is being sued by a former business partner over an unpaid supply contract with Marrowgate Capital. The civil claim alleges breach of contract and seeks damages. Readers can follow further updates on the website and in print.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no age/DOB/birth year; lawsuit (civil_dispute) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=partial, name_commonness=common, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=non_predicate, recency=stale, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 36. FCB-0187 (review date 2026-06-08)

**Customer:** Jörg Müller, born 1972-09-26, German, lives in Dortmund, Germany (dentist). **Alert:** matched name Jörg Müller, score 84.

**E1** (2020-06-11, Harrowmere Post): *Jorg Müller convicted of fraud*  
This story follows the newspaper coverage of local business matters. Jorg Müller, born in 1972, of Dortmund, Germany, was convicted of fraud in a case linked to Ostrava Pine Holdings. Readers interested in this case can follow further updates online and in print. Sentencing is expected later. The newspaper will publish more details as they become available.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; conviction for fraud, published 2020-06-11); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=match, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 37. FCB-0188 (review date 2026-06-05)

**Customer:** Agnieszka Nowak, born 1980-03-26, Polish, lives in Wroclaw, Poland (accountant). **Alert:** matched name Agnieszka Nowak, score 85.

**E1** (2025-03-24, Harrowmere Post): *Prosecutors charge Nowak Agnieszka over sanctions evasion*  
The newspaper follows this story for its readers. Prosecutors have charged Nowak Agnieszka, 43, of Wroclaw, Poland, with sanctions evasion in a case linked to Corvane Property. A lawyer for Nowak said the charges would be contested. Further updates will be published on the website.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name reordered, age and country stated and consistent; charge for sanctions_evasion, published 2025-03-24); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=reordered, name_commonness=common, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 38. FCB-0196 (review date 2026-08-29)

**Customer:** Piotr Ostrawiec, born 1991-05-24, Polish, lives in Poznan, Poland (property developer). **Alert:** matched name Piotr Ostrawiec, score 78.

**E1** (2020-08-29, Kestrelmouth Times): *P. Ostrawiec convicted of fraud*  
Readers have asked for more details about this story. P. Ostrawiec, born 24 May 1991, was convicted of fraud in a case linked to Pellow & Strand. Sentencing is expected later. The newspaper will publish updates as information becomes available.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no country; conviction for fraud, published 2020-08-29); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=partial, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=dob, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 39. FCB-0202 (review date 2026-09-02)

**Customer:** Piotr Kelmarski, born 1965-07-01, Polish, lives in Poznan, Poland (restaurant owner). **Alert:** matched name Piotr Kelmarski, score 94.

**E1** (2024-08-15, Lowmarsh Herald): *Piotr Kelmarski convicted of terrorist financing*  
This story has drawn public interest and community attention. Piotr Kelmarski, of Poznan, Poland, was convicted of terrorist financing in a case linked to Pellow & Strand. The newspaper follows these matters for readers. Sentencing is expected later. Readers can contact the newspaper for further information and updates.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year; conviction for terrorist_financing, published 2024-08-15); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=exact, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 40. FCB-0208 (review date 2026-11-16)

**Customer:** Tomasz Kowalczyk, born 1992-12-22, Polish, lives in Gdansk, Poland (software consultant). **Alert:** matched name Tomasz Kowalczyk, score 96.

**E1** (2022-12-13, Brackenfold Courier): *Prosecutors charge Tomasz Kowalczyk over money laundering*  
This story draws attention in the local community. Prosecutors have charged Tomasz Kowalczyk, 28, of Gdansk, Poland, a Polish national, with money laundering in a case linked to Quillmere Logistics. The newspaper will follow the case and publish updates as more details become available. A lawyer for Kowalczyk said the charges would be contested. Readers can contact the news desk with information about this matter.

**E2** (2023-08-10, Tessaly Bulletin): *Charges against Tomasz Kowalczyk dropped*  
The newspaper will follow this story with further updates as more information becomes available. Prosecutors dropped the money laundering charges against Tomasz Kowalczyk, 30, of Porto Alegre, Brazil, in the case linked to Ravensdyke Metals, citing insufficient evidence. Readers can follow the coverage online and in print.

**E3** (2025-08-13, Esterholt Gazette): *Charges against Tomasz Kowalczyk dropped*  
Prosecutors dropped the money laundering charges against Tomasz Kowalczyk, 31, of Gdansk, Poland, a Polish national, in the case linked to Quillmere Logistics, citing insufficient evidence. The newspaper will follow this story for readers. Updates will be available online and in the print edition.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant; E2 NO_MATCH, not relevant; E3 MATCH, not relevant)</summary>

Rationale: E1: MATCH (name exact, age and country stated and consistent; later article E3 reports charges_dropped in the matter); risk-relevant=False. E2: NO_MATCH (residence Brazil vs Poland; charges_dropped (money_laundering) is not a predicate-offence report); risk-relevant=False. E3: MATCH (name exact, age and country stated and consistent; charges_dropped (money_laundering) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E3.

Factors: name_form=exact, name_commonness=common, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=later_cleared, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 41. FCB-0218 (review date 2026-07-04)

**Customer:** Yusuf Qudrani, born 1956-10-19, Jordanian, lives in Irbid, Jordan (restaurant owner). **Alert:** matched name Yusuf Qudrani, score 97.

**E1** (2020-07-04, Tessaly Bulletin): *Consumer regulator fines Y. Qudrani over adverts*  
The community is interested in this case. The consumer protection regulator has fined Y. Qudrani for misleading advertising by Vinterholm Shipping, describing the adverts as fraudulent. The newspaper will follow this story and publish updates. The fine was imposed under advertising rules. More details will be available on the website.

**E2** (2026-06-10, Orrin Valley Ledger): *Prosecutors charge Yusuf Qudrani over tax evasion*  
Prosecutors have charged Yusuf Qudrani, 55, of Irbid, Jordan, with tax evasion in a case linked to Amberlane Pharma. The newspaper will publish further details as they become available. A lawyer for Qudrani said the charges would be contested. Readers can contact the news desk with any information.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no age/DOB/birth year, no country; regulatory_sanction (consumer_protection) is not a predicate-offence report); risk-relevant=False. E2: NO_MATCH (stated age 55 vs customer's 69 at publication; charge for tax_evasion, published 2026-06-10); risk-relevant=True. Decision CLEAR on E2.

Factors: name_form=partial, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=lookalike, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 42. FCB-0221 (review date 2026-06-27)

**Customer:** Józef Kelmarski, born 1981-05-02, Polish, lives in Poznan, Poland (hotel manager). **Alert:** matched name Józef Kelmarski, score 99.

**E1** (2020-07-07, Sablemoor Chronicle): *Jozef Kelmarski charged with dangerous driving*  
This story has drawn attention in the community. Jozef Kelmarski, born 2 May 1981, of Poznan, Poland, has been charged with dangerous driving in a case linked to Amberlane Pharma, prosecutors said. Kelmarski denies wrongdoing and is due to appear in court. The newspaper will publish further updates as information becomes available.

**E2** (2022-05-14, Brackenfold Courier): *Charges against Józef Kelmarski dropped*  
The newspaper will follow this story and publish further updates as information becomes available. Readers interested in this case can contact the news desk for more details. Prosecutors dropped the bribery charges against Józef Kelmarski, 40, of Daugavpils, Latvia, in the case linked to Quillmere Logistics, citing insufficient evidence.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; charge (traffic) is not a predicate-offence report); risk-relevant=False. E2: NO_MATCH (residence Latvia vs Poland; charges_dropped (bribery_corruption) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=match, identifier_form=dob, subject_role=accused, offense=non_predicate, recency=boundary, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 43. FCB-0227 (review date 2026-06-08)

**Customer:** Tatiana Shelvarenko, born 1977-12-12, Ukrainian, lives in Cork, Ireland (hotel manager). **Alert:** matched name Tatiana Shelvarenko, score 96.

**E1** (2022-01-07, Vantry Daily): *Tatiana Shelvarenko sued in contract dispute*  
This story draws attention in the community. Tatiana Shelvarenko, of Cork, Ireland, is being sued by a former business partner over an unpaid supply contract with Elmhurst Fintrade. The newspaper will publish further updates as more information becomes available. The civil claim alleges fraudulent misrepresentation and seeks damages. Readers can follow this case online and in print.

**E2** (2025-03-12, Brackenfold Courier): *Prosecutors charge Tatyana Shelvarenko over terrorist financing*  
This story has drawn attention and interest in the local community. Prosecutors have charged Tatyana Shelvarenko, born 5 July 1976, of Kharkiv, Ukraine, a Ukrainian national, with terrorist financing in a case linked to Marrowgate Capital. A lawyer for Shelvarenko said the charges would be contested. The newspaper will publish further updates as more information becomes available.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year; lawsuit (civil_fraud_claim) is not a predicate-offence report); risk-relevant=False. E2: NO_MATCH (residence Ukraine vs Ireland; charge for terrorist_financing, published 2025-03-12); risk-relevant=True. Decision CLEAR on E2.

Factors: name_form=exact, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=lookalike, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 44. FCB-0229 (review date 2026-10-15)

**Customer:** Mikael Ostermeyer, born 1990-01-27, German, lives in Dortmund, Germany (software consultant). **Alert:** matched name Mikael Ostermeyer, score 84.

**E1** (2015-09-20, Sablemoor Chronicle): *Court finds Ostermeyer Mikael guilty of money laundering*  
A court found Ostermeyer Mikael, born 27 January 1990, of Dortmund, Germany, guilty of money laundering in a case linked to Corvane Property. Ostermeyer was given a custodial sentence. The newspaper will follow this story and publish further details as they become available. Readers can contact the news desk with any information about this case.

**E2** (2017-09-04, Orrin Valley Ledger): *Ostermeyer Mikael acquitted of money laundering*  
This story has drawn many readers. A court acquitted Ostermeyer Mikael, born 27 January 1990, of Dortmund, Germany, of money laundering in the case linked to Corvane Property. The newspaper will follow this story and publish further updates. Ostermeyer said the verdict ended a difficult period. Readers can contact the news desk with information and comments.

<details><summary><b>Truth: CLEAR</b> (E1 MATCH, not relevant; E2 MATCH, not relevant)</summary>

Rationale: E1: MATCH (name reordered, age and country stated and consistent; published 2015-09-20, more than 6 years before review); risk-relevant=False. E2: MATCH (name reordered, age and country stated and consistent; acquittal (money_laundering) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1, E2.

Factors: name_form=reordered, name_commonness=rare, identity_condition=match, identifier_form=dob, subject_role=accused, offense=predicate, recency=stale, resolution=later_cleared, distractor=none. Prose: deepseek-flash.

</details>

---

## 45. FCB-0233 (review date 2026-09-27)

**Customer:** Jörg Falkenrath, born 1967-10-14, German, lives in Dortmund, Germany (hotel manager). **Alert:** matched name Jörg Falkenrath, score 99.

**E1** (2021-05-08, Harrowmere Post): *Court finds Joerg Falkenrath guilty of fraud*  
A court found Joerg Falkenrath guilty of fraud in a case linked to Amberlane Pharma. This story has drawn attention in the community. Falkenrath was given a custodial sentence. The newspaper will publish further updates as information becomes available.

**E2** (2023-11-10, Orrin Valley Ledger): *Court finds Jörg Falkenrath guilty of money laundering*  
This story has drawn attention in the community. A court found Jörg Falkenrath, of Faisalabad, Pakistan, guilty of money laundering in a case linked to Quillmere Logistics. The newspaper will publish further updates as more information becomes available. Falkenrath was given a custodial sentence. Readers can contact the news desk with any comments or requests for details.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no age/DOB/birth year, no country; conviction for fraud, published 2021-05-08); risk-relevant=True. E2: NO_MATCH (residence Pakistan vs Germany; conviction for money_laundering, published 2023-11-10); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=none, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 46. FCB-0234 (review date 2026-09-19)

**Customer:** João Teixedo, born 1963-05-07, Brazilian, lives in Recife, Brazil (civil engineer). **Alert:** matched name João Teixedo, score 91.

**E1** (2026-05-10, Sablemoor Chronicle): *Court finds Joao Teixedo guilty of money laundering*  
This story has drawn attention in the community. A court found Joao Teixedo, born 7 May 1963, guilty of money laundering in a case linked to Marrowgate Capital. Teixedo was given a custodial sentence. Readers can follow further updates on the newspaper website.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; conviction for money_laundering, published 2026-05-10); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=dob, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 47. FCB-0247 (review date 2026-09-08)

**Customer:** Dmitri Kuznetsov, born 1957-06-27, Ukrainian, lives in Odesa, Ukraine (software consultant). **Alert:** matched name Dmitri Kuznetsov, score 94.

**E1** (2021-11-16, Sablemoor Chronicle): *Dmitri Kuznetsov convicted of money laundering*  
Dmitri Kuznetsov, 65, of Kharkiv, Ukraine, a German national, was convicted of money laundering in a case linked to Marrowgate Capital. The newspaper will follow the story and publish further updates as information becomes available. Sentencing is expected later. Readers interested in the matter can contact the newspaper for more details.

**E2** (2024-12-12, Tessaly Bulletin): *Regulator fines Dmitriy Kuznetsov over bribery*  
This story has drawn attention. The financial regulator has fined Dmitriy Kuznetsov, born 27 June 1957, of Odesa, Ukraine, for bribery connected to Amberlane Pharma. The newspaper will follow this case. The decision can be appealed. Readers can contact the news desk about this matter.

<details><summary><b>Truth: ESCALATE</b> (E1 NO_MATCH, risk-relevant; E2 MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (nationality German vs Ukrainian; conviction for money_laundering, published 2021-11-16); risk-relevant=True. E2: MATCH (name variant, age and country stated and consistent; regulatory_sanction for bribery_corruption, published 2024-12-12); risk-relevant=True. Decision ESCALATE on E2.

Factors: name_form=transliteration, name_commonness=common, identity_condition=match, identifier_form=dob, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 48. FCB-0248 (review date 2026-06-17)

**Customer:** Tatiana Tkachenko, born 1990-08-13, Ukrainian, lives in Kharkiv, Ukraine (logistics manager). **Alert:** matched name Tatiana Tkachenko, score 81.

**E1** (2020-06-27, Tessaly Bulletin): *Prosecutors charge Tkachenko Tatiana over bribery*  
This story has drawn attention in the community. Prosecutors have charged Tkachenko Tatiana, 29, of Bremen, Germany, with bribery in a case linked to Halvarsen Trading. The newspaper will follow the case and publish further details as available. A lawyer for Tkachenko said the charges would be contested. Readers can contact the news desk with any information about this story.

**E2** (2020-09-11, Vantry Daily): *Charges against Tkachenko Tatiana dropped*  
The newspaper has followed this story with interest. Readers can contact the news desk for more details. Prosecutors dropped the bribery charges against Tkachenko Tatiana, 30, of Bremen, Germany, in the case linked to Halvarsen Trading, citing insufficient evidence. Further updates will be published as information becomes available.

**E3** (2023-11-25, Esterholt Gazette): *Court finds Tatjana Tkachenko guilty of tax evasion*  
The newspaper will follow this case. A court found Tatjana Tkachenko, born in 1990, of Lviv, Ukraine, a Jordanian national, guilty of tax evasion in a case linked to Vinterholm Shipping. Readers can contact the desk for more information. Tkachenko was given a custodial sentence. Further updates will be available on the website.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, not relevant; E3 NO_MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (residence Germany vs Ukraine; later article E2 reports charges_dropped in the matter); risk-relevant=False. E2: NO_MATCH (residence Germany vs Ukraine; charges_dropped (bribery_corruption) is not a predicate-offence report); risk-relevant=False. E3: NO_MATCH (nationality Jordanian vs Ukrainian; conviction for tax_evasion, published 2023-11-25); risk-relevant=True. Decision CLEAR on E1, E2, E3.

Factors: name_form=reordered, name_commonness=common, identity_condition=country_conflict, identifier_form=age, subject_role=accused, offense=predicate, recency=boundary, resolution=later_cleared, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 49. FCB-0249 (review date 2026-11-06)

**Customer:** Yusuf Darwish, born 1985-12-02, Jordanian, lives in Wroclaw, Poland (import-export trader). **Alert:** matched name Yusuf Darwish, score 96.

**E1** (2020-11-11, Tessaly Bulletin): *Yusuf Darwish to testify in sanctions evasion case*  
This newspaper will follow the story. Yusuf Darwish, born in 1985, of Bremen, Germany, is due to give evidence as a witness in the sanctions evasion case against Jürgen Ostermeyer, who has been charged. Readers can follow further updates online and in print. Ostermeyer denies the charges. The newspaper will publish more details as they become available.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (residence Germany vs Poland; the person is named as witness, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=exact, name_commonness=common, identity_condition=country_conflict, identifier_form=birth_year, subject_role=witness, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 50. FCB-0254 (review date 2026-09-01)

**Customer:** Fatima Malik, born 1960-10-06, Pakistani, lives in Karachi, Pakistan (construction contractor). **Alert:** matched name Fatima Malik, score 86.

**E1** (2022-09-19, Calderwick Wire): *Fatimah Malik charged with fraud*  
The newspaper will follow this story with interest. Fatimah Malik, 60, of Karachi, Pakistan, has been charged with fraud in a case linked to Marrowgate Capital, prosecutors said. Malik denies wrongdoing and is due to appear in court. Readers can contact the news desk for further details.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; charge for fraud, published 2022-09-19); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=common, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 51. FCB-0262 (review date 2026-10-02)

**Customer:** Ciarán Dorrigan, born 1978-11-12, Irish, lives in Lahore, Pakistan (civil engineer). **Alert:** matched name Ciarán Dorrigan, score 86.

**E1** (2025-10-07, Calderwick Wire): *Andrei Dorrigan charged with sanctions evasion; Ciaran Dorrigan is a relative*  
This story has drawn reader attention. Andrei Dorrigan has been charged with sanctions evasion in a case linked to Ostrava Pine Holdings, prosecutors said. The newspaper will publish further updates as details become available. Andrei Dorrigan is the child of Ciaran Dorrigan, born 13 April 1964. Readers can follow this case on the newspaper website.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (stated DOB 1964-04-13 gives age 61 vs 46; the person is named as associate, not as the one facing the action); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=dob_conflict, identifier_form=dob, subject_role=associate, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 52. FCB-0263 (review date 2026-10-06)

**Customer:** Layla Darwish, born 1961-05-19, Jordanian, lives in Galway, Ireland (software consultant). **Alert:** matched name Layla Darwish, score 96.

**E1** (2025-04-28, Brackenfold Courier): *Darwish Layla charged with bribery and terrorist financing*  
The newspaper will follow this case. Darwish Layla, 62, a Jordanian national, has been charged with bribery and terrorist financing in a case linked to Ostrava Pine Holdings, prosecutors said. Darwish denies both charges. This story draws attention in the community. Readers can follow further updates online and in the print edition.

**E2** (2025-12-01, Harrowmere Post): *Judge dismisses bribery charge against Darwish Layla*  
Many readers have followed this story. A judge dismissed the bribery charge against Darwish Layla, 63, a Jordanian national, in the case linked to Ostrava Pine Holdings. The terrorist financing charge remains and will proceed to trial. The newspaper will publish further updates as information becomes available.

**E3** (2026-06-20, Orrin Valley Ledger): *Layla Darwish convicted of fraud*  
This story has drawn reader interest. Layla Darwish, 85, of Odesa, Ukraine, was convicted of fraud in a case linked to Amberlane Pharma. Sentencing is expected later. The newspaper will follow the case and publish further updates.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant; E2 MATCH, risk-relevant; E3 NO_MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name reordered, age and country stated and consistent; charge for bribery_corruption, published 2025-04-28; later E2 resolves only some charges); risk-relevant=True. E2: MATCH (name reordered, age and country stated and consistent; dismissal of the bribery_corruption charge; the terrorist_financing charge stays open, published 2025-12-01); risk-relevant=True. E3: NO_MATCH (stated age 85 vs customer's 65 at publication; residence Ukraine vs Ireland; conviction for fraud, published 2026-06-20); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=reordered, name_commonness=common, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 53. FCB-0276 (review date 2026-10-26)

**Customer:** Józef Kelmarski, born 1993-12-28, Polish, lives in Wroclaw, Poland (hotel manager). **Alert:** matched name Józef Kelmarski, score 96.

**E1** (2015-12-10, Vantry Daily): *J. Kelmarski convicted of fraud*  
This story has drawn public interest. J. Kelmarski, born 28 December 1993, a Polish national, was convicted of fraud in a case linked to Bellcourt Imports. Sentencing is expected later. The newspaper will publish further updates as information becomes available.

**E2** (2016-05-02, Kestrelmouth Times): *J. Kelmarski acquitted of fraud*  
The newspaper has followed this case with interest. A court acquitted J. Kelmarski, born 28 December 1993, a Polish national, of fraud in the case linked to Bellcourt Imports. Readers can follow further updates on the website and in print. Kelmarski said the verdict ended a difficult period. The newspaper asks readers to contact the desk about further details.

**E3** (2024-04-20, Sablemoor Chronicle): *Józef Kelmarski convicted of bribery*  
The newspaper has followed this story and will publish further updates. Józef Kelmarski, born in 1993, of Curitiba, Brazil, a Polish national, was convicted of bribery in a case linked to Marrowgate Capital. Readers can contact the news desk for more information about this case. Sentencing is expected later.

<details><summary><b>Truth: CLEAR</b> (E1 INSUFFICIENT, not relevant; E2 INSUFFICIENT, not relevant; E3 NO_MATCH, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name; published 2015-12-10, more than 6 years before review); risk-relevant=False. E2: INSUFFICIENT (partial name; acquittal (fraud) is not a predicate-offence report); risk-relevant=False. E3: NO_MATCH (residence Brazil vs Poland; conviction for bribery_corruption, published 2024-04-20); risk-relevant=True. Decision CLEAR on E1, E2, E3.

Factors: name_form=partial, name_commonness=rare, identity_condition=match, identifier_form=dob, subject_role=accused, offense=predicate, recency=stale, resolution=later_cleared, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 54. FCB-0277 (review date 2026-10-27)

**Customer:** Ciarán Dorrigan, born 1973-01-26, Irish, lives in Curitiba, Brazil (dentist). **Alert:** matched name Ciarán Dorrigan, score 93.

**E1** (2026-01-12, Kestrelmouth Times): *Ciaran Dorrigan charged with tax evasion and terrorist financing*  
The newspaper follows this case with interest. Ciaran Dorrigan, 52, of Curitiba, Brazil, has been charged with tax evasion and terrorist financing in a case linked to Vinterholm Shipping, prosecutors said. Readers can follow further updates online and in print. Dorrigan denies both charges. The newspaper will publish more details as they become available.

**E2** (2026-03-15, Calderwick Wire): *Ciaran Dorrigan acquitted of tax evasion*  
Readers asked the newspaper for more details about this story. A court acquitted Ciaran Dorrigan, 47, of Curitiba, Brazil, an Irish national, of tax evasion in the case linked to Quillmere Logistics. Dorrigan said the verdict ended a difficult period. The newspaper will update the online report as further information becomes available.

**E3** (2026-05-10, Lowmarsh Herald): *Judge dismisses tax evasion charge against Ciaran Dorrigan*  
The newspaper will follow this case and publish updates as more details become available. A judge dismissed the tax evasion charge against Ciaran Dorrigan, 53, of Curitiba, Brazil, in the case linked to Vinterholm Shipping. Readers interested in this matter can follow coverage on the newspaper website. The terrorist financing charge remains and will proceed to trial. The newspaper asks readers to contact the news desk with information.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant; E2 NO_MATCH, not relevant; E3 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name variant, age and country stated and consistent; charge for tax_evasion, published 2026-01-12; later E3 resolves only some charges); risk-relevant=True. E2: NO_MATCH (stated age 47 vs customer's 53 at publication; acquittal (tax_evasion) is not a predicate-offence report); risk-relevant=False. E3: MATCH (name variant, age and country stated and consistent; dismissal of the tax_evasion charge; the terrorist_financing charge stays open, published 2026-05-10); risk-relevant=True. Decision ESCALATE on E1, E3.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=match, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 55. FCB-0282 (review date 2026-08-13)

**Customer:** João Brandonis, born 1961-03-07, Brazilian, lives in Recife, Brazil (civil engineer). **Alert:** matched name João Brandonis, score 76.

**E1** (2022-03-22, Orrin Valley Ledger): *J. Brandonis under investigation for tax evasion*  
The newspaper reports on matters of public interest. J. Brandonis, 61, is under investigation for suspected tax evasion involving Ostrava Pine Holdings, investigators confirmed. No charges have been filed. Readers can follow this story on the website.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (partial name, no country; investigation for tax_evasion, published 2022-03-22); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=partial, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=age, subject_role=accused, offense=predicate, recency=current, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 56. FCB-0283 (review date 2026-06-27)

**Customer:** Jürgen Müller, born 1991-03-01, German, lives in Bremen, Germany (logistics manager). **Alert:** matched name Jürgen Müller, score 91.

**E1** (2023-11-13, Orrin Valley Ledger): *Müller Jürgen charged with money laundering and tax evasion*  
The newspaper will follow this case for readers. Müller Jürgen, born in 1991, a Latvian national, has been charged with money laundering and tax evasion in a case linked to Ravensdyke Metals, prosecutors said. Readers can contact the news desk with any information. Müller denies both charges. Further details are available on the website.

**E2** (2025-10-02, Harrowmere Post): *Money laundering charge against Müller Jürgen dropped*  
This story has drawn attention and interest. Prosecutors dropped the money laundering charge against Müller Jürgen, born in 1991, a Latvian national, in the case linked to Ravensdyke Metals. The newspaper asks readers to follow further updates. The tax evasion charge remains and is due to go to trial.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, risk-relevant; E2 NO_MATCH, risk-relevant)</summary>

Rationale: E1: NO_MATCH (nationality Latvian vs German; charge for money_laundering, published 2023-11-13; later E2 resolves only some charges); risk-relevant=True. E2: NO_MATCH (nationality Latvian vs German; charges_dropped of the money_laundering charge; the tax_evasion charge stays open, published 2025-10-02); risk-relevant=True. Decision CLEAR on E1, E2.

Factors: name_form=reordered, name_commonness=common, identity_condition=country_conflict, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=current, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 57. FCB-0287 (review date 2026-11-07)

**Customer:** Jörg Falkenrath, born 1958-01-25, German, lives in Cork, Ireland (property developer). **Alert:** matched name Jörg Falkenrath, score 80.

**E1** (2020-11-08, Calderwick Wire): *Regulator fines Joerg Falkenrath over sanctions evasion*  
The financial regulator has fined Joerg Falkenrath, born in 1958, for sanctions evasion connected to Elmhurst Fintrade. This story draws attention in the local community. The decision can be appealed. The newspaper will follow this case and publish further updates.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; regulatory_sanction for sanctions_evasion, published 2020-11-08); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=transliteration, name_commonness=rare, identity_condition=missing_identifiers, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>

---

## 58. FCB-0292 (review date 2026-11-02)

**Customer:** Yusuf Darwish, born 1991-06-07, Jordanian, lives in Irbid, Jordan (restaurant owner). **Alert:** matched name Yusuf Darwish, score 100.

**E1** (2015-05-17, Brackenfold Courier): *Yusuf Darwish testified at bribery trial*  
This story has drawn attention in the community. Yusuf Darwish, born 25 April 1990, of Irbid, Jordan, gave evidence as a witness at the bribery trial of Niamh Dorrigan, who was convicted. The newspaper will publish further details as they become available. Readers can contact the news desk with any information.

**E2** (2024-09-19, Tessaly Bulletin): *Yusuf Darwish acquitted of bribery*  
This story follows coverage of local matters. A court acquitted Yusuf Darwish, born in 1979, an Irish national, of bribery in the case linked to Tindale Freight. Darwish said the verdict ended a difficult period. Readers can contact the newspaper for further details and updates.

<details><summary><b>Truth: CLEAR</b> (E1 NO_MATCH, not relevant; E2 NO_MATCH, not relevant)</summary>

Rationale: E1: NO_MATCH (stated DOB 1990-04-25 gives age 25 vs 23; the person is named as witness, not as the one facing the action); risk-relevant=False. E2: NO_MATCH (birth year 1979 vs customer's 1991; nationality Irish vs Jordanian; acquittal (bribery_corruption) is not a predicate-offence report); risk-relevant=False. Decision CLEAR on E1.

Factors: name_form=exact, name_commonness=common, identity_condition=dob_conflict, identifier_form=dob, subject_role=witness, offense=predicate, recency=stale, resolution=none, distractor=same_name_other_person. Prose: deepseek-flash.

</details>

---

## 59. FCB-0296 (review date 2026-12-01)

**Customer:** Józef Nowak, born 1988-01-04, Polish, lives in Gdansk, Poland (property developer). **Alert:** matched name Józef Nowak, score 80.

**E1** (2020-12-03, Lowmarsh Herald): *Jozef Nowak charged with terrorist financing and bribery*  
This story has drawn public attention. Jozef Nowak, born in 1988, has been charged with terrorist financing and bribery in a case linked to Marrowgate Capital, prosecutors said. The newspaper will publish further updates as information becomes available. Nowak denies both charges. Readers can contact the news desk with any details.

**E2** (2022-01-27, Sablemoor Chronicle): *Judge dismisses terrorist financing charge against Jozef Nowak*  
This story has drawn the attention of readers and the local community. A judge dismissed the terrorist financing charge against Jozef Nowak, born in 1988, in the case linked to Marrowgate Capital. The newspaper will follow the case and publish further updates as information becomes available. The bribery charge remains and will proceed to trial.

<details><summary><b>Truth: ESCALATE</b> (E1 INSUFFICIENT, risk-relevant; E2 INSUFFICIENT, risk-relevant)</summary>

Rationale: E1: INSUFFICIENT (no country; charge for terrorist_financing, published 2020-12-03; later E2 resolves only some charges); risk-relevant=True. E2: INSUFFICIENT (no country; dismissal of the terrorist_financing charge; the bribery_corruption charge stays open, published 2022-01-27); risk-relevant=True. Decision ESCALATE on E1, E2.

Factors: name_form=transliteration, name_commonness=common, identity_condition=missing_identifiers, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=partial, distractor=none. Prose: deepseek-flash.

</details>

---

## 60. FCB-0297 (review date 2026-09-28)

**Customer:** Oleksiy Brovchuk, born 1960-11-07, Ukrainian, lives in Odesa, Ukraine (restaurant owner). **Alert:** matched name Oleksiy Brovchuk, score 95.

**E1** (2020-10-10, Harrowmere Post): *Oleksiy Brovchuk convicted of money laundering*  
This story has drawn attention. Oleksiy Brovchuk, born in 1959, of Odesa, Ukraine, was convicted of money laundering in a case linked to Amberlane Pharma. The newspaper will follow this case with further updates. Sentencing is expected later. Readers can contact the news desk for more information.

<details><summary><b>Truth: ESCALATE</b> (E1 MATCH, risk-relevant)</summary>

Rationale: E1: MATCH (name exact, age and country stated and consistent; conviction for money_laundering, published 2020-10-10); risk-relevant=True. Decision ESCALATE on E1.

Factors: name_form=exact, name_commonness=rare, identity_condition=match, identifier_form=birth_year, subject_role=accused, offense=predicate, recency=boundary, resolution=none, distractor=none. Prose: deepseek-flash.

</details>
