# Search strings

Written by `scripts/pilot_search.py`; edit the script, not this file. How to use them: [literature-review.md](literature-review.md).

The pilot run is pending, so there are no counts and no check of the known papers yet.

| String | Purpose | Records |
|---|---|---:|
| S1 | Courts of accounts: any text processing in external audit | pending |
| S2 | Public expenditure in Brazil | pending |

## S1. Courts of accounts: any text processing in external audit

**Scopus, advanced search**

```
TITLE-ABS-KEY(("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") AND ("court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "court of auditors" OR "supreme audit institution" OR "supreme audit institutions" OR "Tribunal de Contas" OR "Tribunais de Contas")) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") AND ("court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "court of auditors" OR "supreme audit institution" OR "supreme audit institutions" OR "Tribunal de Contas" OR "Tribunais de Contas")
```

**ACM Digital Library, edit query**

```
(Title:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") OR Abstract:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") OR Keyword:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning")) AND (Title:("court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "court of auditors" OR "supreme audit institution" OR "supreme audit institutions" OR "Tribunal de Contas" OR "Tribunais de Contas") OR Abstract:("court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "court of auditors" OR "supreme audit institution" OR "supreme audit institutions" OR "Tribunal de Contas" OR "Tribunais de Contas") OR Keyword:("court of accounts" OR "courts of accounts" OR "audit court" OR "audit courts" OR "court of auditors" OR "supreme audit institution" OR "supreme audit institutions" OR "Tribunal de Contas" OR "Tribunais de Contas"))
```

## S2. Public expenditure in Brazil

**Scopus, advanced search**

```
TITLE-ABS-KEY(("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") AND ("public expenditure" OR "public expenditures" OR "public spending" OR "public expenses" OR "government expenditure" OR "government expenditures" OR "government spending" OR "personnel expenditure" OR "personnel expenses" OR "budget execution") AND (Brazil OR Brazilian OR Portuguese)) AND PUBYEAR > 2014
```

**IEEE Xplore, command search**

```
("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") AND ("public expenditure" OR "public expenditures" OR "public spending" OR "public expenses" OR "government expenditure" OR "government expenditures" OR "government spending" OR "personnel expenditure" OR "personnel expenses" OR "budget execution") AND (Brazil OR Brazilian OR Portuguese)
```

**ACM Digital Library, edit query**

```
(Title:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") OR Abstract:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning") OR Keyword:("natural language processing" OR "text classification" OR "text mining" OR "named entity recognition" OR "information extraction" OR "language model" OR "language models" OR BERT OR "machine learning")) AND (Title:("public expenditure" OR "public expenditures" OR "public spending" OR "public expenses" OR "government expenditure" OR "government expenditures" OR "government spending" OR "personnel expenditure" OR "personnel expenses" OR "budget execution") OR Abstract:("public expenditure" OR "public expenditures" OR "public spending" OR "public expenses" OR "government expenditure" OR "government expenditures" OR "government spending" OR "personnel expenditure" OR "personnel expenses" OR "budget execution") OR Keyword:("public expenditure" OR "public expenditures" OR "public spending" OR "public expenses" OR "government expenditure" OR "government expenditures" OR "government spending" OR "personnel expenditure" OR "personnel expenses" OR "budget execution")) AND (Title:(Brazil OR Brazilian OR Portuguese) OR Abstract:(Brazil OR Brazilian OR Portuguese) OR Keyword:(Brazil OR Brazilian OR Portuguese))
```

## In Portuguese: SOL (SBC), BDTD and CAPES catalogue

Run one at a time. If the form does not accept parentheses, search the pairs of terms separately.

```
("processamento de linguagem natural" OR "classificação de textos" OR "mineração de textos" OR "aprendizado de máquina" OR "modelos de linguagem") AND ("tribunal de contas" OR "tribunais de contas")
```

```
("processamento de linguagem natural" OR "classificação de textos" OR "mineração de textos" OR "aprendizado de máquina" OR "modelos de linguagem") AND ("despesa pública" OR "despesas públicas" OR "gasto público" OR "gastos públicos" OR "despesa de pessoal" OR "nota de empenho" OR "notas de empenho")
```
