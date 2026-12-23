import { z } from "zod";

export const overviewSchema = z.object({
  years: z.array(z.number()),
  scope: z.array(z.number()),
  raw_files: z.number(),
  raw_files_all: z.number(),
  msc_rows: z.number(),
  last_retrieved_at: z.string(),
  units: z.array(z.object({ uf: z.number(), name: z.string() })),
  datasets: z.array(z.object({ key: z.string(), label: z.string(), rows: z.number() })),
  coverage: z.array(
    z.object({
      dataset: z.string(),
      uf: z.number(),
      year: z.number(),
      rows: z.number(),
      months: z.number().nullable(),
    }),
  ),
  rows_by_class: z.array(
    z.object({ account_class: z.number(), year: z.number(), rows: z.number() }),
  ),
  double_entry_checked: z.number(),
  unbalanced: z.array(
    z.object({
      uf: z.number(),
      name: z.string(),
      year: z.number(),
      classes: z.string(),
      debits: z.number(),
      difference: z.number(),
    }),
  ),
  mapping_years: z.array(z.number()),
  categories: z.array(
    z.object({
      type: z.enum(["revenue", "expenditure"]),
      gfs: z.string(),
      name: z.string(),
      primary: z.boolean(),
      codes: z.number(),
      value_brl: z.number(),
      open_value_brl: z.number(),
    }),
  ),
  context: z.array(
    z.object({
      uf: z.number(),
      name: z.string(),
      year: z.number(),
      gdp_brl_million: z.number().nullable(),
      population: z.number().nullable(),
      gross_debt_brl: z.number().nullable(),
      net_debt_brl: z.number().nullable(),
      net_current_revenue_brl: z.number().nullable(),
    }),
  ),
});

export type Overview = z.infer<typeof overviewSchema>;
