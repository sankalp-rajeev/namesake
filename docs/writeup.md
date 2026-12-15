# Can an AI follow a compliance procedure? A small, open benchmark

*Namesake v0 · Sankalp Rajeev · December 2026*

When a bank customer's name appears in a news story about financial crime, an analyst must decide: is this our customer, and does the story matter? Most such alerts are false alarms, which makes the review an obvious job for a language model. Namesake asks a narrow question first: **given the written procedure, does a model follow it?**

## What Namesake is

Namesake is 300 fictional alert files, each a customer profile plus one to three short news articles. A published procedure says how to decide: is the article about the same person (name, age, country)? Does it matter (the person themselves charged, convicted, sanctioned or investigated for a financial crime, within six years, and not later dropped or acquitted)? If any relevant article could be about the customer, escalate to a human; otherwise clear the alert.

The correct answer for every file is **computed by code from the procedure**, never by a model, so the answer key can be checked line by line. The files target judgments reviewers get wrong: transliterated or reordered names, ages worked out from dates of birth, articles days either side of the six-year line, people named only as victims or witnesses, and same-name strangers. I hand-checked 60 files against the procedure before any model ran.

Four setups read every file three times: Gemini Flash (`gemini-3.8-flash`), Gemini Argon (`gemini-4-argon`), DeepSeek V4.1 Flash, and the same DeepSeek model with its step-by-step "thinking" switched off.

## What I found

**Gemini is nearly perfect, and DeepSeek is close behind.** Decision accuracy was 99.7% for Gemini Flash (95% interval 99.0–100.0%), 99.2% for Gemini Argon (98.3–99.9%) and 96.9% for DeepSeek (95.0–98.4%). The two Gemini models can't be told apart statistically.

**Turning thinking off costs accuracy, mostly on arithmetic.** Without thinking, the same DeepSeek model scored 91.4% (89.0–93.7%), a drop of 5.4 points (interval 2.8 to 8.2). The losses concentrate where dates must be subtracted: on files whose articles state an age it was right 87.0% of the time, against 97.2% to 100.0% for the others. It also broke the answer format 12 times in 900, which no other setup did, and it changed its decision between runs on 11.3% of files, against 0.0% to 3.0% for the rest.

**Cost is the biggest difference.** Per 1,000 alerts: Gemini Argon $11.77, Gemini Flash $11.44, DeepSeek $1.57, DeepSeek without thinking $0.57. DeepSeek gives up two to three points of accuracy for about a seventh of Gemini's price; switching thinking off saves another dollar and loses about five more points. Which trade is acceptable depends on what a missed escalation costs; each step is now measured.

## Checking the checker

The written note matters too. An AI grader scored notes against four rules: the decision follows the procedure, the note gives the reason, it cites the deciding article, and it invents nothing. To test the grader, I labeled 80 notes myself, 20 per setup, without seeing its scores; an independent second review of the same notes, by an AI assistant, agreed with every label. The grader agreed with me on 97.5% of notes, a Cohen's kappa of 0.82 (interval 0.47–1.00). The interval is wide because only six of my labels were failures, so the grader is trustworthy for overall pass rates, not for fine distinctions. On a 400-note sample, 98.0% of Gemini Flash's notes passed, 94.0% of Gemini Argon's, 96.0% of DeepSeek's, and 74.0% of DeepSeek's without thinking, which mostly lost points for missing reasons and invented facts.

The labels caught a failure that accuracy hides: notes that stop mid-thought, with leftover reasoning like "wait — let me re-verify" and no decision. Gemini Argon did this too, so it is not only a symptom of switching thinking off.

Midway through grading, Google's automated enforcement suspended the project, most likely mistaking high-volume grading of another provider's answers for distillation; an appeal is filed. DeepSeek became the grader of record, the earlier Gemini grades are reported separately as partial, and the client now halts on the first suspension response instead of calling for another ninety seconds.

## A lesson about building test data

My first plan had a model rewrite each article freely, with a validator checking that the facts survived. In a stress test, 662 of 750 rewrites that changed the correct answer still passed, and 43% of honest rewrites were rejected: a rewrite can keep every name and number and still flip the meaning. So Namesake's fact sentences are written verbatim from templates, and the model only adds neutral background.

## What this does not show

- Synthetic, fictional data; one alert type; English only.
- "Correct" means correct under this procedure, not any bank's policy; no compliance expert reviewed the cases.
- Two judgment calls are fixed by the answer key: when two articles concern "the same matter", and whether an article's country is compared with the customer's residence or nationality.
- The grader of record shares a family with two setups; per-setup agreement with my labels measures that risk.

## Related work

Taktile's KYBench evaluates frontier models on real adverse-media investigations with expert annotation; OpenSanctions Pairs studies name matching. Namesake is narrower: open, reproducible files with controlled difficulty factors, so it can say which conditions cause failures.

## References

- Dataset: https://huggingface.co/datasets/srajeev7638/namesake-v1
- Code, results and report: https://github.com/sankalp-rajeev/namesake
- Taktile KYBench (April 2026): https://labs.taktile.com/benchmarks/kybench
- OpenSanctions Pairs (2026)
