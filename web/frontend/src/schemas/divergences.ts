import { z } from "zod";

import { titleSchema } from "@/schemas/dictionary";

const kind = z.enum(["revenue", "expenditure"]);

export const AUTHORS = ["Eduardo", "Ana Clara"] as const;

const categorySchema = z.object({
  gfs: z.string(),
  name: z.string(),
  primary: z.boolean(),
  source: z.string(),
});

export const decisionSchema = z.object({
  decided_at: z.string(),
  author: z.string(),
  type: kind,
  pattern: z.string(),
  proposed_gfs: z.string(),
  decided_gfs: z.string(),
  rationale: z.string(),
});

export const openRulesSchema = z.object({
  years: z.array(z.number()),
  mapped_codes: z.number(),
  categories: z.array(categorySchema),
  items: z.array(
    z.object({
      type: kind,
      pattern: z.string(),
      proposed: categorySchema,
      alternative: categorySchema,
      affects: z.enum(["balance", "category"]),
      source: z.string(),
      note: z.string(),
      value_brl: z.number(),
      codes: z.array(
        z.object({ code: z.string(), description: z.string(), value_brl: z.number() }),
      ),
      funding_sources: z.array(
        z.object({
          code: z.string(),
          source: z.string(),
          name: z.string(),
          value_brl: z.number(),
        }),
      ),
      decision: decisionSchema.nullable(),
      rule_changed: z.boolean(),
      history: z.array(decisionSchema),
    }),
  ),
});

export const paidExpenditureSchema = z.array(
  z.object({
    uf: z.number(),
    name: z.string(),
    year: z.number(),
    published: z.number().nullable(),
    diff_with_intra: z.number().nullable(),
    diff_without_intra: z.number().nullable(),
    status: z.enum(["with_intra", "without_intra", "both", "no_match", "not_comparable"]),
  }),
);

export const codeIssuesSchema = z.array(
  z.object({
    type: kind,
    code: z.string(),
    issue: z.enum(["no_description", "title_changed"]),
    intra: z.boolean(),
    titles: z.array(titleSchema),
    units: z.number(),
    years: z.array(z.number()),
    value_brl: z.number(),
  }),
);

export type Category = z.infer<typeof categorySchema>;
export type OpenRules = z.infer<typeof openRulesSchema>;
export type OpenRule = OpenRules["items"][number];
export type PaidExpenditure = z.infer<typeof paidExpenditureSchema>[number];
export type CodeIssue = z.infer<typeof codeIssuesSchema>[number];
export type DecisionInput = {
  author: string;
  type: OpenRule["type"];
  pattern: string;
  decided_gfs: string;
  rationale: string;
};
