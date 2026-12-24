# Search strings

Written by `scripts/pilot_search.py`; edit the script, not this file. How to use them: [literature-review.md](literature-review.md).

The pilot run is pending, so there are no counts and no check of the known papers yet.

| String | Purpose | Records |
|---|---|---:|
| S1 | Core: NLP on public spending and external audit | pending |
| S2 | Family: legal and governmental resources in Portuguese | pending |
| S3 | Satellite: automatic coding of short descriptions | pending |
| S4 | Satellite: statistical inference with machine labels | pending |

## S1. Core: NLP on public spending and external audit

**Scopus, advanced search**

```
TITLE-ABS-KEY(("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND ("public procurement" OR "government procurement" OR "public spending" OR "public expenditure" OR "public expenditures" OR "public expenses" OR "government spending" OR "government expenditure" OR "public contracts" OR "bidding documents" OR "bidding notices" OR "public bidding" OR "court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "government accounting" OR "public sector accounting") AND (dataset OR corpus OR benchmark OR annotated OR annotation OR labeled OR Portuguese OR Brazil OR Brazilian)) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND ("public procurement" OR "government procurement" OR "public spending" OR "public expenditure" OR "public expenditures" OR "public expenses" OR "government spending" OR "government expenditure" OR "public contracts" OR "bidding documents" OR "bidding notices" OR "public bidding" OR "court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "government accounting" OR "public sector accounting") AND (dataset OR corpus OR benchmark OR annotated OR annotation OR labeled OR Portuguese OR Brazil OR Brazilian)
```

**ACM Digital Library, edit query**

```
(Title:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Abstract:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Keyword:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks")) AND (Title:("public procurement" OR "government procurement" OR "public spending" OR "public expenditure" OR "public expenditures" OR "public expenses" OR "government spending" OR "government expenditure" OR "public contracts" OR "bidding documents" OR "bidding notices" OR "public bidding" OR "court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "government accounting" OR "public sector accounting") OR Abstract:("public procurement" OR "government procurement" OR "public spending" OR "public expenditure" OR "public expenditures" OR "public expenses" OR "government spending" OR "government expenditure" OR "public contracts" OR "bidding documents" OR "bidding notices" OR "public bidding" OR "court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "government accounting" OR "public sector accounting") OR Keyword:("public procurement" OR "government procurement" OR "public spending" OR "public expenditure" OR "public expenditures" OR "public expenses" OR "government spending" OR "government expenditure" OR "public contracts" OR "bidding documents" OR "bidding notices" OR "public bidding" OR "court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "government accounting" OR "public sector accounting")) AND (Title:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled OR Portuguese OR Brazil OR Brazilian) OR Abstract:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled OR Portuguese OR Brazil OR Brazilian) OR Keyword:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled OR Portuguese OR Brazil OR Brazilian))
```

## S2. Family: legal and governmental resources in Portuguese

**Scopus, advanced search**

```
TITLE-ABS-KEY(("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND (legal OR judicial OR legislative OR governmental OR government OR "public sector") AND (Portuguese OR Brazil OR Brazilian) AND (dataset OR corpus OR benchmark OR annotated OR annotation OR labeled)) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND (legal OR judicial OR legislative OR governmental OR government OR "public sector") AND (Portuguese OR Brazil OR Brazilian) AND (dataset OR corpus OR benchmark OR annotated OR annotation OR labeled)
```

**ACM Digital Library, edit query**

```
(Title:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Abstract:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Keyword:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks")) AND (Title:(legal OR judicial OR legislative OR governmental OR government OR "public sector") OR Abstract:(legal OR judicial OR legislative OR governmental OR government OR "public sector") OR Keyword:(legal OR judicial OR legislative OR governmental OR government OR "public sector")) AND (Title:(Portuguese OR Brazil OR Brazilian) OR Abstract:(Portuguese OR Brazil OR Brazilian) OR Keyword:(Portuguese OR Brazil OR Brazilian)) AND (Title:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled) OR Abstract:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled) OR Keyword:(dataset OR corpus OR benchmark OR annotated OR annotation OR labeled))
```

## S3. Satellite: automatic coding of short descriptions

**Scopus, advanced search**

```
TITLE-ABS-KEY(("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND ("chart of accounts" OR "account classification" OR "transaction classification" OR "expense classification" OR "expenditure classification" OR "ledger accounts" OR "occupation coding" OR "commodity classification" OR "tariff classification" OR "Harmonized System")) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") AND ("chart of accounts" OR "account classification" OR "transaction classification" OR "expense classification" OR "expenditure classification" OR "ledger accounts" OR "occupation coding" OR "commodity classification" OR "tariff classification" OR "Harmonized System")
```

**ACM Digital Library, edit query**

```
(Title:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Abstract:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks") OR Keyword:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "neural network" OR "neural networks")) AND (Title:("chart of accounts" OR "account classification" OR "transaction classification" OR "expense classification" OR "expenditure classification" OR "ledger accounts" OR "occupation coding" OR "commodity classification" OR "tariff classification" OR "Harmonized System") OR Abstract:("chart of accounts" OR "account classification" OR "transaction classification" OR "expense classification" OR "expenditure classification" OR "ledger accounts" OR "occupation coding" OR "commodity classification" OR "tariff classification" OR "Harmonized System") OR Keyword:("chart of accounts" OR "account classification" OR "transaction classification" OR "expense classification" OR "expenditure classification" OR "ledger accounts" OR "occupation coding" OR "commodity classification" OR "tariff classification" OR "Harmonized System"))
```

## S4. Satellite: statistical inference with machine labels

**Scopus, advanced search**

```
TITLE-ABS-KEY(("prediction-powered inference" OR "design-based supervised learning" OR "misclassification bias" OR "measurement error") AND ("language model" OR "language models" OR "text classification" OR "automated annotation" OR "text as data")) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("prediction-powered inference" OR "design-based supervised learning" OR "misclassification bias" OR "measurement error") AND ("language model" OR "language models" OR "text classification" OR "automated annotation" OR "text as data")
```

**ACM Digital Library, edit query**

```
(Title:("prediction-powered inference" OR "design-based supervised learning" OR "misclassification bias" OR "measurement error") OR Abstract:("prediction-powered inference" OR "design-based supervised learning" OR "misclassification bias" OR "measurement error") OR Keyword:("prediction-powered inference" OR "design-based supervised learning" OR "misclassification bias" OR "measurement error")) AND (Title:("language model" OR "language models" OR "text classification" OR "automated annotation" OR "text as data") OR Abstract:("language model" OR "language models" OR "text classification" OR "automated annotation" OR "text as data") OR Keyword:("language model" OR "language models" OR "text classification" OR "automated annotation" OR "text as data"))
```

## In Portuguese: SOL (SBC), BDTD and CAPES catalogue

Run one at a time. If the form does not accept parentheses, search the pairs of terms separately.

```
("processamento de linguagem natural" OR "classificação de textos" OR "entidades nomeadas") AND ("gasto público" OR "despesa pública" OR "despesas públicas" OR empenho OR empenhos)
```

```
("processamento de linguagem natural" OR "classificação de textos" OR "entidades nomeadas") AND ("tribunal de contas" OR "tribunais de contas" OR licitação OR licitações)
```

```
("aprendizado de máquina" OR "modelos de linguagem") AND ("despesa de pessoal" OR "notas de empenho")
```
