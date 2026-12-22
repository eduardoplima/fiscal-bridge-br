# fiscal-bridge-br

Bridging micro and macro public-sector accounting in Brazil: from government
accounts (PCASP/Siconfi) to Government Finance Statistics (GFSM 2014).

> **Status:** early stage. No results yet.

## Research questions

1. How accurately can public-sector accounts be mapped to GFS categories, and
   what is the classification error in monetary terms (BRL)?
2. How far does a GFS-based primary balance differ from the one Brazilian states
   report under the Fiscal Responsibility Law (LRF), and which categories explain
   the gap?
3. Do the determinants of the primary balance change with the measure used?

## Approach

1. **Collect** state-level accounting data (Matriz de Saldos Contábeis, MSC) and
   reported primary balances (RREO) from Siconfi.
2. **Classify** accounts into GFS categories, comparing code-based rules, TF-IDF,
   embeddings, a fine-tuned Portuguese BERT and an LLM.
3. **Validate** against a manually annotated sample, reporting per-category
   metrics, inter-annotator agreement and value-weighted error.
4. **Reconcile** the GFS-based and reported primary balances by state and year.
5. **Estimate** panel models with both measures over the same period, propagating
   classification error to the coefficients.

## Scope

- **Units:** the 26 Brazilian states and the Federal District
- **Period:** from 2019, subject to MSC availability and completeness
- **Out of scope:** municipalities and the estimation of GDP

## Data sources

| Source | Use |
|---|---|
| [Siconfi](https://siconfi.tesouro.gov.br) (National Treasury) | MSC and RREO |
| [Manual de Estatísticas Fiscais](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/28680_1720938/Manual_Estatisticas_Fiscais.pdf) (National Treasury) | Example account-to-GFS mappings (Annex 3) |
| GFSM 2014 (IMF) | Target classification |
| IBGE and Atlas Brasil | Panel covariates |

## Reproducibility

- Every reported number is computed by code from versioned or documented data.
- Automatic classifications are treated as hypotheses until validated.
- Raw data, credentials and third-party documents are not committed.

## Authors

- Eduardo P. Lima
- Ana Clara de Miranda

## License

To be defined.
