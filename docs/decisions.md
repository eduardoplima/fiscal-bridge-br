# Decisions

## 2026-12-26: test of a new topic, climate tags in Brazil and the European Union

Decided by Eduardo, as a feasibility test and not yet as the topic of the paper. The work on labour in municipal
commitments is kept unchanged as an alternative.

- Question: do official climate tags, given by code from the top down, agree with the description of the project? What
  share of the tagged amount has climate content, what share of the untagged has it, and what share cannot be verified?
- Two cases of equal weight: federal agreements in Brazil (Transferegov) and EU cohesion policy (Kohesio). Same guide,
  same sample sizes, error measured on both sides. The two totals are not compared: the definitions differ.
- Clustering of text embeddings may help to find untagged climate projects. The error is measured only on an independent
  random sample, labelled without seeing the cluster or the official tag.
- Criteria fixed before the test: the Brazilian list of tagged actions exists; at least 80% of the amount of the
  agreements links to a budget action; at least half of the texts on each side allow a decision; the literature has not
  already done this test.
- First two criteria met. SOF/MPO publishes the tag by action for 2010-2023, and `scripts/build_climate_br.py` links
  95.3% of the amount signed in those years to an action. An action outside the SOF list counts as untagged.
- Limit: only 0.4% of the amount has climate as its main purpose; 12.6% has it as a positive secondary purpose.

## 2026-12-26: BERT models with labour split by activity

Decided by Eduardo while the first training was running, before any BERT result was seen.

- Reason: the rule on personnel (`docs/standards-bridge.md`) makes labour in a typical activity the scenario of most interest,
  and the first training does not tell the activity.
- Same models, parts, seeds and settings, with labour split in typical and support activity, on all the labels and with no
  learning curve. The items of labour whose activity the text does not tell are left out of the training.
- Few examples of each activity: a weaker result is expected. The rule for more labels still looks only at the first training.
- Urban cleaning: the labels do not change. Whether it counts as personnel is a question for the scenarios.

## 2026-12-26: several classifiers, one of them the main one

Decided by Eduardo before any of these models was run on the labels. It replaces "one language model, no BERT" below.

- The question is not which model is best, but whether the estimated amount of labour depends on the classifier.
- Language models on Azure, same prompt: DeepSeek-V4-Flash, GPT-4.1 and GPT-5.1. **The main one is DeepSeek-V4-Flash**, for
  its open weights, whatever the results. They are prepared and run only when Eduardo says so.
- BERT, trained locally: BERTimbau base (general Portuguese), LegalBert-pt (legal) and GovBERT-BR (government).
- Cross-validation in 5 parts by municipality, with identical texts in the same part, 5 seeds. Learning rate 3e-5 and 10
  epochs, as in decicontas.br, with no search for better settings.
- Learning curve with 25%, 50%, 75% and 100% of the training labels. **Rule set before training:** if the last step still
  adds 2 points or more of macro-F1, on average over seeds and the three models, 300 more items are proposed, 600 in total,
  with the same design. Otherwise the labels stop at 300.

## 2026-12-26: one annotator, one model, a second sample

Decided by Eduardo. It replaces the blind second reading and the second annotator in the entries below.

- No second reading and no second annotator. The paper states that agreement and consistency were not measured.
- One language model, DeepSeek-V4-Flash on Azure AI Foundry, and one keyword rule. No BERT.
- The model classifies a second sample of 5,000 commitments instead of all of them: less text leaves the machine, for a
  small loss of precision.
- The first 30 items may be used to write the prompt; the other 270 evaluate both classifiers. The keyword rule follows
  the annotation guide, but it was written after counts of labels by keyword had been seen on all the items, so its
  result may be somewhat optimistic.

## 2026-12-26: the abstract uses the 300 items

Decided by Eduardo, after seeing both estimates. It replaces the choice of the first 100, made before any estimate.

- Reason: 300 was always the planned size, and the estimate is more precise. It is also lower than that of the first 100,
  so the change does not favour the finding. The report of the first 100 is in the history of Git.
- The share of labour falls from block to block of the annotation, more than chance would easily explain. Part comes from
  more medical texts in the first block. The report shows the blocks and the README states the limit.
- A blind second reading of 140 items (201 to 300, and 20 from each other block) is left for the full paper. Eduardo sees
  no prediction of a model before finishing it.

## 2026-12-26: maintenance

Decided by Eduardo, after the 300 labels. Maintenance or repair of an asset is a service with a delivery; a team, post or
professional made available for it is labour, support activity; maintenance of nothing in particular is an insufficient
text: rule 5 of `docs/annotation-guide.md`.

## 2026-12-26: cleaning and waste

Decided by Eduardo. Cleaning is labour, support activity; collection, transport and disposal of waste is a service with a
delivery. The report shows the estimate with no cleaning as labour and with both as labour, because the choice is
debatable: rule 4 of `docs/annotation-guide.md`, `docs/labour-estimate-300.md`.

## 2026-12-26: target precision and stopping rule of the annotation

Decided by Eduardo, with 79 items labelled and before any estimate of the amount.

- Target: 95% margin of 5 points of the amount of elements 36, 37 and 39 in 2024, for the share with text of labour.
  It is a usual margin and is smaller, in BRL, than the amount declared in element 34.
- Eduardo labels the 300 items. One language model classifies all the commitments, and the labels correct its error.
- If the margin of the corrected estimate is above 5 points, 116 more items of element 39 are drawn and labelled, 416 in
  total, which meets the target without a model. Only the margin decides, never the value of the estimate.
- The items used to write the prompt do not evaluate the model.
- The 300 were drawn before this target was set; the paper says so. The abstract uses the first 100, with their margin.
- Sizes and margins: `python3 scripts/annotation_sample.py margin`. Worst case (share of 50%), normal approximation.

## 2026-12-26: design of the paper on controls

Decided by Eduardo.

- Question: how far does the classification of municipal accounting records support fiscal statistics, and which errors
  does each level of control see? It covers the classification of personnel and services in RN, not reliability at large.
- Part 1, experiment: known errors are inserted in the SIAI totals of 2024, to measure from which size the comparison of
  totals, groups and elements detects them. The municipalities whose system sends personnel in group 3 are the real case.
- Part 2, estimate: amount with text of labour outside personnel, with its confidence interval, from the labels of
  Eduardo, one language model and a keyword rule. The amount declared in element 34 is the point of comparison.
- Part 3: 30 to 40 commitments checked against the contract. Part 4: scenarios for the personnel limit of the LRF, in
  aggregate only. Both are for the full paper.
- The abstract uses parts 1 and 2 with the first 100 items, a number fixed before any estimate. The full paper uses 300.
  Predictions of a model are seen only after the last label.
- The sample size of 300 was a choice of effort, with no prior calculation. Its margin was computed afterwards:
  `python3 scripts/annotation_sample.py margin`.
- Three annotation rules were added (insufficient text, artistic performances, rental): `docs/annotation-guide.md`.
- Left out unless the interval is too wide: a second sample, more items of elements 36 and 37, several models.
- Methods behind the design; existence checked, full texts not read yet: monetary unit sampling (ISA 530), Horvitz and
  Thompson 1952, Neyman 1938, Grimmer and Stewart 2013, Egami et al. 2023, Angelopoulos et al. 2023.

## 2026-12-25: annotation of commitment texts

Decided by Eduardo. The limits of the pilot (counts and totals only, no text, no annotation) are lifted.

- Question: do commitments booked as third-party services describe labour, and how much of the amount?
- Both reports can carry the same code, so a comparison between them cannot show this. The text may.
- Sample: 300 commitments of 2024, elements 36, 37 and 39 of group 3, monetary unit sampling within each element.
- Eduardo annotates alone, without seeing element, municipality, amount or any prediction: `docs/annotation-guide.md`.
- The annotation is done in the local web application, based on the CGAD dataset module of `~/Dev/ccd/web`. For labour,
  the passage that shows it can be marked; this is optional.
- The sample tests feasibility. If labour is rare, or the texts are too poor, the idea is dropped.
- According to Eduardo, TCE/RN imports the files as they are sent, so the wrong group comes in the file.

## 2026-12-25: pilot of 2024, SIAI against Siconfi

Decided by Eduardo, as an exception to the rule of collecting nothing before the review.

- Question: does the same municipal expenditure tell the same story to the court of accounts and to the Treasury?
- Sources: commitments sent to TCE/RN (SIAI, Annex 14) and the annual accounts in Siconfi (DCA, Annex I-D), for the
  167 municipalities of RN, by group and element of expenditure. Counts and totals only, no text and no model.
- Extended to 2023 and 2025 on the same day, by Eduardo.
- The pilot decides whether there is a divergence worth explaining. The direction of the paper stays open.
- A divergence is not evidence of error or intent: scope, period and duplicated files come first.
- Eduardo states that he has the authorisation of TCE/RN to use the data.

## 2026-12-24: new direction, single author

Decided by Eduardo.

- The project moved away from Ana Clara de Miranda's field, so Eduardo continues alone.
- The next paper follows the line of LeNER-Br, LexCare.br and decicontas.br. Its topic stays open until the literature
  review is done: `docs/literature-review.md`.
- The RREO-GFS reconciliation stops here. Its code, data and documents are kept unchanged.

## 2026-12-23: basis of the GFS measure

Agreed by Eduardo. These start the codebook.

- Unit of classification: the nature of revenue and of expenditure (8-digit codes in the MSC), not the PCASP account.
- Published balance to compare: RREO Annex 6 with RPPS.
- Intra-budgetary flows are eliminated in the GFS measure: revenue categories 7 and 8, expenditure modality 91.
- Cash basis: revenue collected; expenditure paid in the year plus carry-overs paid, as in Annex 6.

## 2026-12-23: reconciliation as the core, no determinants, period 2023-2025

Decided by Eduardo. Replaces the paper period (2021-2025) of the decision below.

- Core question: how far the primary balance of the states differs between the RREO and GFSM 2014, what explains
  the gap, and whether it changes the fiscal diagnosis (sign and ranking).
- The determinants of the primary balance leave the paper and stay as future research. Three to five years give
  a fixed-effects panel little variation within each state, and state GDP for 2025 is not published.
- Pilot and paper: 2023-2025, at most 81 unit-year observations (27 x 3). Without the panel there is no need for
  2021 and 2022, whose Annex 6 follows other rules and whose MSC has more failures. Those data are kept.
- The dissertation remains motivation; its model is not re-estimated.

## 2026-12-22: period 2023-2025 for the pilot, 2021-2025 for the paper

Paper period superseded on 2026-12-23. Decided by Eduardo. Replaces the one-year pilot first planned, and an earlier choice of 2021-2025 for both.

- Pilot: at most 81 unit-year observations (27 x 3). Annex 6 has one set of rules in these years and the MSC
  matches the RREO in more units. The pilot does not estimate determinants.
- Paper: 2021-2025, with the RREO balance recomputed under one rule for the five years.
- Ceará 2021 and Roraima 2022 are treated as missing, since their MSC cannot classify paid expenditure.

- Data: December MSC, class 6, ending balance, and RREO Annex 6, period 6, for the 27 units.
- Paper: at most 135 unit-year observations (27 x 5), or 133 without the two missing ones.
- Each year needs its own MSC layout and its own edition of the RREO mapping, since codes and rules
  change. `scripts/rreo6.py` implements only the 2023 rules; do not apply it to other years unchecked.
- The period differs from the dissertation (2015-2024), so the RREO model must be re-estimated on this sample.

## Open

- The codebook questions that change the primary balance: see `docs/codebook.md`.
- Primary balance excluding interest expense only, or net interest (proposed: net, as in Annex 6).
- Whether to recompute the RREO balance under one rule: the Annex 6 rules also changed in 2024 and 2025.
- Units that publish paid expenditure without intra-budgetary amounts after 2022: Rio de Janeiro 2023 and 2024,
  Amapá 2024.
