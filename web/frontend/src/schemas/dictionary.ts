import { z } from "zod";

export const titleSchema = z.object({ title: z.string(), years: z.array(z.number()) });

export const tablesSchema = z.array(
  z.object({
    name: z.string(),
    path: z.string(),
    rows: z.number(),
    fields: z.array(
      z.object({
        name: z.string(),
        type: z.string(),
        description: z.string(),
        source: z.string(),
        empty: z.number(),
        distinct_values: z.number(),
        examples: z.string(),
      }),
    ),
  }),
);

export const codeSearchSchema = z.object({
  total: z.number(),
  items: z.array(
    z.object({
      type: z.enum(["account", "revenue", "expenditure"]),
      code: z.string(),
      titles: z.array(titleSchema),
    }),
  ),
});

export const categoriesSchema = z.array(
  z.object({
    gfs: z.string(),
    name: z.string(),
    primary: z.boolean(),
    source: z.string(),
    codes: z.number(),
    value_brl: z.number(),
  }),
);

export type DictionaryTable = z.infer<typeof tablesSchema>[number];
