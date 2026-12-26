# Web application

A local page over the files in `data/` and `codebook/`, for the authors. It has four screens, in Portuguese:

- **Painel** — what was collected: coverage by unit and year, rows by account class, double entry, value by proposed
  GFS category, and state context.
- **Dicionário de dados** — every table and field, the official titles of accounts and natures by year, and the GFS
  categories.
- **Divergências** — rules with a second possible category, where a decision can be recorded; paid primary expenditure,
  MSC against RREO; codes without a title or with a title that changed.
- **Anotação** — blind annotation of the texts of commitments, with the keyboard and optional marked passages. See
  `docs/annotation-guide.md`.

## Run

```bash
web/start.sh      # then open http://127.0.0.1:3020
```

It needs `uv`, `pnpm` and the files in `data/interim` (built by `scripts/build_interim.py`). The API is on port 8020. Both
listen only on this computer; there is no login and no database.

## Structure

Modules are split the same way on both sides: `backend/app/<module>/{router,schemas,service}.py` (FastAPI) and
`frontend/src/{app,components,hooks,lib/api,schemas}` (Next.js, TanStack Query, Zod).

- `backend/app/data.py` reads the CSV and Parquet files; it never writes, and rereads a file when it changes.
- Every number comes from the API. Some totals and shares are added up in the page from its rows.
- After rebuilding the data, run `uv run scripts/build_data_dictionary.py` to refresh the field profile.

## Decisions

A decision is one line added to `codebook/decisions.csv`. The last line for a rule holds; the earlier ones are its
history. The app never edits `codebook/rules.csv`, the mapping or git, so a decision has **no effect** on the mapping
until it is applied to the rules by hand. Applying them is not implemented.

The categories shown are hypotheses. Whoever annotates the validation sample must not use the rules tab beforehand.

`FISCAL_DECISIONS_FILE=/some/copy.csv web/start.sh` writes to another file, for trying things out.

## Annotation

The API reads `data/raw/tce/annotation2024_items.csv` and never the key file with element, municipality and amount. It
appends each label to `annotation2024_labels.csv`, beside it. Both are ignored by Git. To try the screen without touching
the real labels, set `FISCAL_ANNOTATION_ITEMS_FILE` and `FISCAL_ANNOTATION_LABELS_FILE`.

## Tests

```bash
(cd web/backend && uv run pytest)
(cd web/frontend && pnpm lint && pnpm build)
```
