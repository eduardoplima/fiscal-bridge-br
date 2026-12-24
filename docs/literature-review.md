# Literature review: protocol

Opened on 2026-12-24. A basic review to choose the next paper, in the line of LeNER-Br, LexCare.br and
decicontas.br: a public annotated dataset, encoders against LLMs, statistical inference and practical use. **The topic
is not fixed.** The review may change the task, the text or the question. The strings are in
[search-strings.md](search-strings.md). The method follows the mapping of the decicontas.br dissertation
(Petersen et al., 2008), which covered legal NER but not public spending.

## Questions

1. Which tasks have been studied on texts of public spending and external audit, and on which texts?
2. Which datasets are public? Who annotated them, with what agreement and under which licence?
3. Which models and metrics were compared, and was uncertainty reported?
4. Does any study carry the model error into an amount, an indicator or a decision?
5. What is missing that a new dataset could supply?

## Order of work

The topic is **public expenditure, preferably with courts of accounts**. The strings were narrowed on 2026-12-24 at
Eduardo's request: the first version also covered procurement in any country, legal corpora, coding of short texts and
statistical inference.

1. **S1, courts of accounts:** screen every record.
2. **S2, public expenditure in Brazil:** screen every record.
3. **In Portuguese:** SOL, BDTD and CAPES. Dissertations matter here: one of the closest works is one.
4. **One round of citations**, backward and forward, from the papers judged closest. The legal corpora (LeNER-Br and
   its family) come from the earlier mapping, and statistical methods from citations; neither needs a string.

Export BibTeX to `data/raw/literature/` (not committed), one file per database and string, such as `scopus_S1.bib`.
Record the date of each search and the number of records.

## Criteria

Include: studies that process texts of public expenditure or of external audit.

Exclude: duplicates; before 2015; fewer than four pages; languages other than English, Portuguese and Spanish;
studies without text processing.

Two changes from the earlier protocol: preprints and dissertations are accepted, marked as such; reviews are kept
aside as a source of citations.

## What to record for each study

Reference; status (reviewed, preprint, dissertation); source text; public body; task; labels; size; annotators and
agreement; models; metric; uncertainty; data link and licence; relation to the LeNER-Br family; what it leaves open.

## When the paper is decided

After S1 and S2 are read, write down the answers to question 5, with the studies that support each one. Only then choose the
task (NER, classification or both), the text and the title. A gap counts only if no study found covers it, and the
paper must say where it was looked for.

## Known before the search

Known from their abstracts, and HelBERT only from a search summary; none was read in full. To be checked in the review.

| Work | What it did |
|---|---|
| [Auditing personnel expenses, 2023](https://doi.org/10.1109/compsac57700.2023.00064) and the [UFG dissertation](https://repositorio.bc.ufg.br/bitstreams/24ff145b-3ebc-40b3-80c3-6c05a7ea9762/download) | Classes of personnel expense from the description, to find wrong codes; TCM of Goiás |
| [Semi-supervised classification, 2026](https://doi.org/10.1109/compsac69091.2026.00047) | The same problem with few labels |
| [Descriptive sufficiency, 2026](https://doi.org/10.5753/kdmile.2026.31129) | Whether liquidation records are described well enough; Mato Grosso |
| [COVID-19 expenses, 2023](https://doi.org/10.1145/3592813.3592909) | Objects of contracts by class; TCE of Piauí |
| [Purpose of public spending, 2019](https://doi.org/10.1109/icmla.2019.00049) | Expenditure by purpose, to find omitted records |
| [BidCorpus, 2024](https://doi.org/10.1016/j.dib.2024.111202), [LiPSet, 2024](https://journals-sol.sbc.org.br/index.php/jidm/article/view/3460) | Public datasets of bidding documents |
| [HelBERT, 2026](https://doi.org/10.5753/jbcs.2026.5511) | Encoder trained on procurement texts |

BidCorpus, LiPSet and HelBERT are about procurement, which the strings do not target; they are kept from here.

The first two rows cover much of an idea considered here: finding personnel cost recorded under other codes.

To confirm in the review, not to claim: entity spans in commitment notes, a public dataset of commitment notes, LLMs
against encoders on them, and the effect of model error on amounts in BRL.

## Possible source

The [open data API of TCE/RN](https://apidadosabertos.tce.rn.gov.br/swagger/ui/index) publishes the commitments of
the municipalities with their description, but without the element of expenditure. Some descriptions contain names
and numbers in the format of a CPF, so they need anonymisation before release or use with an external LLM. The licence
was not found.
