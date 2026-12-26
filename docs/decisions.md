# Decisions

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
