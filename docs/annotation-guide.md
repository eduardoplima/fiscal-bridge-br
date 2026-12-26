# Annotation guide: labour in commitments for third-party services

Version 0.4, 2026-12-26. The categories are the same as in 0.1. Rules 1 to 3 were added after Eduardo labelled the first
70 items, rule 4 after 104 and rule 5 after all 300, in line with the labels already given. Items labelled before them are to be reviewed where the label was a guess.

Annotation is done in the local web application, screen "Anotação" (`web/start.sh`). The annotator sees the text, the
type of creditor (PF or PJ), the name of a legal entity and the budget function. Element, municipality and amount are
hidden, although some texts name the municipality. The definition of each value is in `codebook/annotation_labels.csv`,
which the screen shows beside the option; its purpose, examples and cautions are in the same file and in the panel "Guia
das categorias". Read only what is on the screen, and do not ask a model.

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

## Rules

1. **Point at the words.** A label needs words in the text that justify it. The word "serviços" decides nothing. With
   only the area or generic terms ("gestão", "operacionalização", "conforme documentação anexa"), the label is *texto
   insuficiente*, even if the supplier or the custom of the area suggests an answer.
2. **Artistic performances** (show, event fee) are *serviço com entrega*, also when the artist is a natural person.
   Continuous work, such as a music teacher paid by the month, is *mão de obra*. "Serviços artísticos" alone is *texto
   insuficiente*.
3. **Rental** of real estate is *não é serviço*; of vehicles, machines, equipment or event structures, *serviço com
   entrega*; of people, *mão de obra*.

4. **Cleaning** (also sweeping, weeding and pruning) is *mão de obra*, *atividade de apoio*: any service can be counted at
   the end, but what is contracted here is mostly the work of people. **Collection, transport, treatment or disposal of
   waste** is *serviço com entrega*, since it also pays for vehicles and disposal. With both in the text, the main one
   holds and the other goes in the note; if the main one is not clear, *texto insuficiente*. Cleaning material is *não é
   serviço*. The estimate is also reported under the two opposite choices.

5. **Maintenance** or repair of an asset (vehicle, building, equipment, lighting) is *serviço com entrega*. A team, post or
   professional made available for maintenance is *mão de obra*, *atividade de apoio*. "Serviços de manutenção" without
   saying of what is *texto insuficiente*.

*Texto insuficiente* is a result: it is the amount that reading the commitment cannot settle. The estimate is a range,
from the amount labelled as labour to that amount plus the insufficient texts.

## What a label means

It describes the text. It does not say that the code is wrong, nor that the amount is personnel expenditure. LRF
(Complementary Law 101/2000), art. 18, § 1º, books as "Outras Despesas de Pessoal" the outsourcing of labour that
replaces public servants or employees. A commitment text rarely shows replacement, so the count of labour is a set of
candidates to examine, not a measure of breach.

## Help from a model

On 2026-12-26 Claude suggested the label of items 34, 35, 41, 44 and 51, and Eduardo decided; their note says so. It also
suggested *texto insuficiente* for item 63 before it was labelled. These six are not fully independent of a language
model: report the evaluation of models with and without them.

After the 300 labels, a keyword search by Claude pointed to labels at odds with the rules. Eduardo decided to change 12
rentals of real estate to *não é serviço* (items 74, 123, 127, 144, 167, 184, 224, 242, 245, 255, 276 and 285) and, by rule
5, item 22 to *serviço com entrega*. Their notes say so.

Claude then read 14 texts that Eduardo asked to see and suggested a label for each; Eduardo agreed with all. Ten changed: 3,
79, 221 and 222 to *mão de obra*; 20, 38 and 137 to *serviço com entrega*; 152, 237 and 283 to *texto insuficiente*. Items
136, 201, 249 and 262 were kept. "Limpeza urbana" or "limpeza pública" alone is *texto insuficiente*, because it may be
sweeping or waste collection.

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
