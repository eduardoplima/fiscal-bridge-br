# Annotation guide: labour in commitments for third-party services

Version 0.1, 2026-12-25. **Proposal: the categories were not yet tested on real items by Eduardo.**

Annotation is done in the local web application, screen "Anotação" (`web/start.sh`). The annotator sees the text, the
type of creditor (PF or PJ), the name of a legal entity and the budget function. Element, municipality and amount are
hidden, although some texts name the municipality. The definition of each value is in `codebook/annotation_labels.csv`,
which the screen shows beside the option. Read only what is on the screen, and do not ask a model.

| Column | Values | Question |
|---|---|---|
| OBJETO | mão de obra, serviço com entrega, não é serviço, texto insuficiente | What does the text say was contracted? |
| ATIVIDADE | atividade típica, atividade de apoio, não dá para saber | Only for labour: which activity? |
| Passage | none, one or more | Only for labour, optional: which words show it? |
| OBSERVAÇÃO | free text | Second object, doubt |

With more than one object, mark the main one and write the other in the note.

Labels are appended to `data/raw/tce/annotation2024_labels.csv`; the last line of an item holds and the earlier ones are
its history. Passages are positions in the text of `annotation2024_items.csv`. **Neither file is in Git: keep a backup of
the labels.** The first 30 items are a trial of the categories.

## What a label means

It describes the text. It does not say that the code is wrong, nor that the amount is personnel expenditure. LRF
(Complementary Law 101/2000), art. 18, § 1º, books as "Outras Despesas de Pessoal" the outsourcing of labour that
replaces public servants or employees. A commitment text rarely shows replacement, so the count of labour is a set of
candidates to examine, not a measure of breach.

## Open

- Criteria of the Manual de Demonstrativos Fiscais (RGF, Annex 1) for outsourcing, support activities and health
  services: the manual could not be opened on 2026-12-25. `# TODO(verify)` before the final annotation.
- Rulings of TCE/RN on the same point.
- Agreement: one annotator gives no agreement between people. Eduardo can label part of the items again after some
  weeks, which measures only his own consistency.

## Sample

Monetary unit sampling within element 36 (60 items), 37 (40) and 39 (200): each real has the same chance, and
commitments above the interval enter with certainty. Net amount = commitment + reinforcements - cancellations in 2024.
Element 37 is hired labour by its own title and works as a reference. Shares of the amount are estimated with the
weight 1/probability, by element. The sample says little about the many commitments of small amount.
