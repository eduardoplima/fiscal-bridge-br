# fiscal-bridge-br

Bridging micro and macro public-sector accounting in Brazil: from government
accounts (PCASP/Siconfi) to Government Finance Statistics (GFSM 2014).

> **Status:** on hold since 2026-12-24. The new work compares municipal expenditure reported to
> the court of accounts and to the Treasury: see [decisions](docs/decisions.md). The text below describes the work done until then.

## Research questions

1. How accurately can public-sector accounts be mapped to GFS categories, and
   what is the classification error in monetary terms (BRL)?
2. How far does a GFS-based primary balance differ from the one Brazilian states
   report under the Fiscal Responsibility Law (LRF), and which categories explain
   the gap?
3. Does the change of measure alter the fiscal diagnosis of the states: the sign of
   the balance (surplus or deficit) and their ranking?

The second question is the core of the paper. The first is its method, and the third
its consequence.

## Approach

1. **Collect** state-level accounting data (Matriz de Saldos Contábeis, MSC) and
   reported primary balances (RREO) from Siconfi.
2. **Classify** accounts into GFS categories, comparing code-based rules, TF-IDF,
   embeddings, a fine-tuned Portuguese BERT and an LLM.
3. **Validate** against a manually annotated sample, reporting per-category
   metrics, inter-annotator agreement and value-weighted error.
4. **Reconcile** the GFS-based and reported primary balances by state and year,
   separating the gap by cause: classification, perimeter, intra-government flows and
   accounting basis.
5. **Compare** the diagnosis under both measures: changes of sign and of ranking, with
   the classification error carried into the balances.

## Scope

- **Units:** the 26 Brazilian states and the Federal District
- **Period:** 2023 to 2025
- **Out of scope:** municipalities, the determinants of the primary balance (left for
  future research) and the estimation of GDP

## Data sources

| Source | Use |
|---|---|
| [Siconfi](https://siconfi.tesouro.gov.br) (National Treasury) | MSC and RREO |
| [Manual de Estatísticas Fiscais](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/28680_1720938/Manual_Estatisticas_Fiscais.pdf) (National Treasury) | Example account-to-GFS mappings (Annex 3) |
| GFSM 2014 (IMF) | Target classification |
| IBGE | State GDP and population, as context |

## Reproducibility

- Every reported number is computed by code from versioned or documented data.
- Automatic classifications are treated as hypotheses until validated.
- Raw data, credentials and third-party documents are not committed.

## Web application

`web/start.sh` opens a local page with what was collected, the data dictionary and the
open questions of the codebook. See [web/README.md](web/README.md).

## Author

- Eduardo P. Lima

## License

To be defined.
