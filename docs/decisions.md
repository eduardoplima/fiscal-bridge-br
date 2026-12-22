# Decisions

## 2026-12-22: period 2023-2025 for the pilot, 2021-2025 for the paper

Decided by Eduardo. Replaces the one-year pilot first planned, and an earlier choice of 2021-2025 for both.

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

- Unit of classification: revenue and expenditure nature is recommended.
- Published balance to compare: with or without RPPS. Only one balance exists in 2021-2022.
- Which single rule to use when recomputing the RREO balance for 2021-2025.
- Units that publish paid expenditure without intra-budgetary amounts after 2022: Rio de Janeiro 2023 and 2024,
  Amapá 2024.
- Elimination of intra-budgetary flows in the GFS measure.
- Cash or accrual basis for the GFS measure.
