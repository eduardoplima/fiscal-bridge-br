# fiscal-bridge-br

**What can each control see? Classification reliability from municipal commitments to fiscal statistics.**

Research code for a paper in preparation for the Biennial CIGAR Conference 2027 (Rome). It measures how far the
classification of municipal accounting records in Brazil supports fiscal statistics, and which errors each level of
control is able to detect.

> **Status, December 2026:** work in progress. The results are preliminary, rest on one annotator and are not peer
> reviewed. Current draft: [abstract](docs/abstract.md).

## The problem

Fiscal statistics are built from records that governments classify themselves. Each payment gets a code: personnel,
third-party services, investment. If the code is wrong, the total is still right, so a check of totals finds nothing.

Labour is where this matters most. Brazil's Fiscal Responsibility Law (Complementary Law 101/2000) limits personnel
expenditure, and its article 18, § 1º, also counts the outsourcing that replaces public servants. A contract for labour
recorded as an ordinary service stays outside that figure.

**Question:** how far does the classification of municipal records support fiscal statistics, and which errors does each
level of control see?

| Control | Compares | Can see | Cannot see |
|---|---|---|---|
| Totals | total expenditure in two reports | missing expenditure | any exchange between codes |
| Groups | personnel, other current, investment… | a wrong group | a wrong element in the right group |
| Elements | the detailed code | a wrong element | the same error in both reports |
| Text | what the commitment says was contracted | labour under a service code | what the text does not say |

## Data

The study covers the 167 municipalities of Rio Grande do Norte (RN), 2023 to 2025. The texts are from 2024.

| Source | Content | Access |
|---|---|---|
| SIAI, court of accounts of RN (TCE/RN) | commitments: code, amount, text | restricted, used with authorisation; **not in this repository** |
| [Siconfi](https://siconfi.tesouro.gov.br), National Treasury | annual accounts (DCA, Annex I-D) by group and element | public API |

A *commitment* (*empenho*) is the act that reserves budget for an expense. Amounts are net: commitments plus
reinforcements minus cancellations.

## Method

### 1. Comparison of the two reports

The same expenditure is compared by municipality, group and element. A difference is not evidence of error or intent.
Code: [`compare_siai_siconfi.py`](scripts/compare_siai_siconfi.py).

### 2. Error-insertion experiment

In real data nobody knows where all the errors are, so the misses of a control cannot be counted. The experiment
inserts errors of known type and size in a copy of the data and counts the alarms.

- **Errors:** omitted expenditure, wrong group, wrong element, and the same wrong group in both reports.
- **Alarm:** the largest difference in a line, over total expenditure, calibrated on the natural differences of the
  municipalities without the known error, for a fixed rate of false alarms.
- **Result:** the smallest error detected in 80% of the cases, with a bootstrap interval over municipalities.
- **Real case:** a group of municipalities that sends personnel elements in another group. It is kept out of the
  calibration and used as a check.

Code: [`detection_experiment.py`](scripts/detection_experiment.py). Results: [2023](docs/detection-2023.md),
[2024](docs/detection-2024.md), [2025](docs/detection-2025.md).

### 3. Reading the texts

An error shared by both reports is invisible to any comparison. The text of the commitment may still show it.

- **Sample:** 300 commitments of 2024 from three elements of third-party services (36, natural persons; 37, hired
  labour; 39, legal entities), by monetary unit sampling within each element. Each real has the same chance of selection.
- **Blind annotation:** the annotator sees the text, the creditor and the budget function, but not the code, the
  municipality, the amount or any prediction of a model.
- **Categories:** labour, service with a delivery, not a service, insufficient text. Labour also gets an activity: typical
  of public service, support, or unknown. Rules: [annotation guide](docs/annotation-guide.md).
- **Estimate:** labels are weighted by the inverse of the selection probability, which gives amounts in BRL with a 95%
  interval. The minimum counts texts of labour; the maximum adds the insufficient texts.
- **Precision:** the target is a margin of 5 points, with a stopping rule written before the first estimate. All the
  300 items support the abstract. The margin covers the draw of the sample, not the consistency of the annotator.

Code: [`annotation_sample.py`](scripts/annotation_sample.py), [`estimate_labour.py`](scripts/estimate_labour.py).
Results: [300 items](docs/labour-estimate-300.md).

### 4. Planned for the full paper

- Language models, BERT models and a keyword rule, one of them named as the main one before any result, compared to see
  whether the estimate depends on the classifier. The main one is applied to a second sample of 5,000 commitments, and the
  human labels correct its error in the estimate. The keyword rule tells whether a model is needed at all.
- 30 to 40 commitments checked against the contract, to learn how often the text tells the truth.
- The link from the texts to the aggregate: how much personnel expenditure would grow if the labour found in the texts
  counted as personnel. First version, state total: [scenarios](docs/personnel-scenarios-2024.md). The
  rules of GFSM, IPSAS and Brazil on contracted labour: [bridge](docs/standards-bridge.md).

## Preliminary results

Filled by [`render_abstract.py`](scripts/render_abstract.py) from the reports above.

<!-- results:start -->

| 2024, municipalities of RN | Result |
|---|---|
| Difference between the two reports, total expenditure | 1.7% |
| Difference in personnel expenditure | 16.0% |
| The same, after moving back personnel elements sent in another group | 2.0% |
| Smallest wrong group detected by comparing groups (80% of cases, 10% false alarms) | 13.7% of expenditure (95% interval 8.3% to 23.5%) |
| The same error in both reports | not detected by any comparison |
| Third-party services whose text describes labour | BRL 1.6 billion, 33% (95% interval 1.3 to 1.9 billion) |
| Third-party services whose text does not say what was contracted | 18% of the amount |
| Declared in the element for outsourcing that counts as personnel | BRL 0.26 billion |

<!-- results:end -->

## Limits

- The labels describe texts. They prove neither a wrong code nor a breach of the limit of the law.
- The inserted errors are simulated, one at a time. A "false alarm" may be a real error that nobody has checked.
- The sample looks for labour outside personnel, not for the opposite error.
- One state, and texts of one year. The study covers classification, not whether the expense took place.
- One annotator, with no measure of agreement or of consistency. The share of labour falls from block to block of the annotation,
  although the items are in random order: see the last table of the [estimate](docs/labour-estimate-300.md).
- A language model (Claude) suggested or confirmed the labels of 33 items, most of them in a review after the 300 labels;
  the estimate is also reported without them ([annotation guide](docs/annotation-guide.md)).

## Repository

| Path | Content |
|---|---|
| `scripts/` | collection, comparison, experiment, sampling, estimates |
| `codebook/` | categories and rules, including the [annotation labels](codebook/annotation_labels.csv) and the [prompt](codebook/classifier_prompt.txt) of the model |
| `docs/` | reports made by code, annotation guide, [decisions](docs/decisions.md), literature protocol |
| `web/` | local annotation and review application ([README](web/README.md)) |
| `tests/` | unit tests with small, invented fixtures |
| `data/` | derived tables of the earlier work; raw and intermediate data stay out of Git |

## Running

Python 3 and [uv](https://docs.astral.sh/uv/); Node.js and pnpm for the web application. The SIAI steps need access to the
database of the court.

```bash
python3 scripts/compare_siai_siconfi.py 2023 2024 2025  # comparison of the two reports
python3 scripts/detection_experiment.py 2024            # error-insertion experiment
python3 scripts/annotation_sample.py margin             # margin of error by number of items
python3 scripts/estimate_labour.py 300                  # estimate from the labels
uv run --python 3.12 --with torch --with transformers python scripts/train_bert.py run  # BERT models, on this machine
python3 scripts/classify_commitments.py test            # language models on invented texts (needs Azure)
python3 scripts/classify_commitments.py evaluate        # every classifier against the labels
python3 scripts/personnel_scenarios.py                  # personnel expenditure if contracted labour counted
python3 scripts/render_abstract.py                      # abstract and the results above
web/start.sh                                            # annotation, http://127.0.0.1:3020
uv run --with openpyxl --with xlrd --with duckdb python -m unittest discover tests
```

Without the restricted data, the tests run and the method can be read and reused, but the figures cannot be recomputed.

## Data protection

No commitment text, credential, database schema or result by municipality is published here. Texts may name people: they
stay on a local machine, with the numbers of natural persons (CPF) masked before annotation.

## Methodological references

Horvitz and Thompson ([1952](https://doi.org/10.1080/01621459.1952.10483446)) on unequal probability sampling; Neyman
([1938](https://doi.org/10.1080/01621459.1938.10503378)) on two-phase sampling; ISA 530 on audit sampling; Grimmer and
Stewart ([2013](https://doi.org/10.1093/pan/mps028)) on validating automatic text analysis; Egami et al.
([2023](https://doi.org/10.52202/075280-3000)) and Angelopoulos et al. ([2023](https://arxiv.org/abs/2301.09633)) on
correcting model predictions with human labels.

## Earlier work in this repository

Until 2026-12-24 the project mapped the accounts of the 27 states to GFSM 2014 and reconciled the resulting primary balance
with the one reported under the law. That work is on hold; its code, data and documents are kept: [codebook](docs/codebook.md),
[data sources](docs/data-sources.md), [prior work](docs/prior-work.md). Its figures are provisional and must not be cited.

## Author

Eduardo P. Lima

## License

To be defined. Until then, all rights are reserved.
