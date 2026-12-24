# What already exists

Checked on 2026-12-24 with about ten web searches and by reading the documents below. **Not a systematic literature
review**: SciELO, Scopus, Web of Science and the CAPES catalogue were not searched one by one. Do not claim novelty yet.

| Source | What it has | What it does not have |
|---|---|---|
| Treasury, [Boletim EFGG 2025 IV](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/54232_1694623/Boletim_EFGG_2025_IV.pdf), pp. 30-37 | GFSM 2014 statistics for the state governments as one sector, from the MSC since 2019; revenue on a cash basis, expenditure when verified; a cash statement in the tables of its site | Figures by state; a reconciliation with the RREO |
| IMF, [Country Report 26/191](https://www.imf.org/-/media/files/publications/cr/2026/english/1braea2026001.pdf), Table 8 | States under GFSM 2014, aggregate, with one line of discrepancy to the national primary balance | Figures by state; causes of the discrepancy |
| IMF, [technical report, April 2025](https://www.imf.org/-/media/files/publications/tar/2025/english/tarea2025042-print-pdf.pdf), Table AA and section F | Discrepancy above and below the line for the state sector, 2017-2023; pension schemes named as a main cause | Figures by state; comparison with the RREO |
| IMF, [Country Report 19/302](https://www.imf.org/-/media/files/publications/cr/2019/1braea2019003.pdf), p. 42 | States that there are no reconciliation notes on the fiscal indicators of states and municipalities | |
| IFI, [RAF 109, February 2026](https://www12.senado.leg.br/ifi/pdf/raf109_fev2026.pdf), pp. 14-26 | RREO primary balance of each state, 2023-2025, with and without RPPS; notes differences between MSC and RREO | GFSM 2014 |
| Orair, Gobetti and Siqueira, [Treasury prize monograph](http://sisweb.tesouro.gov.br/apex/cosis_monografias.obtem_monografia?p_id=611), appendix | GFSM primary balance of the state sector, 2002-2015, with adjustments and discrepancy | Figures by state |
| Jesus and Jorge, [Spanish Accounting Review 19(1)](https://www.elsevier.es/en-revista-revista-contabilidad-spanish-accounting-review-368-articulo-accounting-basis-adjustments-deficit-reliability-S113848911500014X) | Adjustments from government to national accounts: central government of Portugal, Spain and Italy | Subnational governments |

Not found: a GFSM 2014 primary balance for each state, its reconciliation with the RREO, or a study of language models
applied to this mapping. Not read, because the site was unavailable: the Tesouro Transparente pages of the EFGG
series, of the Boletim de Finanças dos Entes Subnacionais and of the PAF statistics. The last two have fiscal data by
state under a third methodology and must be read before the abstract.

## Consequences for the open questions

- **Pension contributions:** the Treasury bulletin (p. 32) adds employer contributions to the RPPS to the revenue of
  social contributions, and IMF Table 8 shows social contributions as revenue of the states. Both support the proposal
  to treat employee contributions as revenue.
- **Balance to compare:** the target of the budget guidelines law uses the balance without RPPS (IFI, p. 23, citing
  MDF 13). The agreed comparison is with RPPS. It differs from the other one in many states.
- **Basis:** the Treasury's main series records expenditure when verified; ours is on a cash basis. Its cash statement
  is the one to compare with.

## Provisional gap

`scripts/provisional_gap.py` computes the gap by unit and year with the current rules, which are neither reviewed nor
validated. Figures: `data/derived/provisional_gap.csv`, `provisional_gap_codes.csv`, `provisional_gap_scenarios.csv`.
They are a feasibility check and must not be cited.
