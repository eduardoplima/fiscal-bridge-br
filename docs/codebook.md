# GFS codebook

Version 0.1, 2026-12-23. **Proposal: not reviewed by the authors and not validated against human annotation.**

- `codebook/categories.csv`: the GFSM 2014 categories in use, and whether each enters the primary balance.
- `codebook/rules.csv`: one row per rule, with pattern, category, alternative, source and note.
- `data/derived/rule_mapping.csv`: the rule applied to each of the codes, with its value (`scripts/map_rules.py`).

## Basis

- Unit: nature of revenue and of expenditure. Intra-budgetary codes are eliminated and have no category.
- Cash basis: Statement of Sources and Uses of Cash (GFSM 2014, 4.32-4.34, Table 4.2).
- Primary balance: GFSM 2014, Table 4A.1, primary cash balance. Two versions exist: excluding interest expense
  (CSD + C24), or excluding net interest (CSD + C24 - C1411). The second is used in `categories.csv`, since RREO
  Annex 6 also excludes interest revenue. To be confirmed by the authors.

## How rules work

A pattern matches the start of the code, `.` stands for any digit, and the pattern with most digits wins. A tie is an
error. Expense of earlier years (element 92) takes the rule of its original element, given by digits 7-8.

## Sources, in order

1. Annex 3 of the Treasury manual (MEF 2015, "Annex 3" in the rules). It lists only the largest accounts per category
   and uses older codes, matched here by title. A seed, not a gold standard.
2. GFSM 2014, by paragraph, where Annex 3 is silent.

When both speak and disagree, the rule follows one and shows the other as the alternative or in the note.

## Codes whose title does not settle the category

- Generic objects (elements 00 and 99, and 92 without the original element) go to a real but broad category:
  2 (expense) or 2M (expenditure). They count in the balance and stay out of the detail.
- `13999901` and `29999901` are generic revenue. The funding source tells what they are in most cases
  (`scripts/check_generic_revenue.py`, `data/derived/generic_revenue_by_source.csv`).

## Open questions that change the primary balance

`open_question_affects` in the mapping is `balance` for these, and `category` for the ones that only move an amount
between categories.

1. **Employee pension contributions (1215).** GFSM 5.95 excludes contributions that create a pension liability from
   revenue. Annex 3 records them as revenue (1211). GFSM 6.106 makes the benefits an expense on a cash basis, but no
   equally explicit cash rule was found for contributions. Proposed: revenue, 1221.
2. **Judicial deposits inside `29999901` (sources 757 and 758).** Deposits used by the state must be returned to the
   winner of the case, which suggests a liability (33) and not revenue. Neither manual names this case. Needs a rule
   by funding source. The rules file still has 1442 for the whole code.
3. **Oil royalties inside `13999901` (source 704, Rio de Janeiro).** The source points to compensation for natural
   resources, which is primary revenue and not interest. Proposed: keep as revenue.
4. **Capital increases in state companies (4.5.90.65).** Equity (3205) if a realistic return is expected, capital
   transfer (2822) if not (GFSM Box 6.3). Annex 6 counts them as primary expenditure. Proposed: equity.
5. **Charges on debt other than interest (3.2.90.22).** Fees are use of goods and services (GFSM 9.8). Annex 6
   excludes them. Proposed: 22.
