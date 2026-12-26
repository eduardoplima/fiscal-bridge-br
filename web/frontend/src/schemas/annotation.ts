import { z } from "zod";

const optionSchema = z.object({
  value: z.string(),
  key: z.string(),
  definition: z.string(),
  purpose: z.string(),
  examples: z.string(),
  caution: z.string(),
});

export const schemeSchema = z.object({
  objects: z.array(optionSchema),
  activities: z.array(optionSchema),
  labour: z.string(),
});

const spanSchema = z.object({ start: z.number(), end: z.number() });

export const queueSchema = z.object({
  total: z.number(),
  done: z.number(),
  next_pending: z.number().nullable(),
  items: z.array(
    z.object({
      item: z.number(),
      excerpt: z.string(),
      object: z.string().nullable(),
      activity: z.string().nullable(),
    }),
  ),
});

export const itemSchema = z.object({
  item: z.number(),
  text: z.string(),
  creditor_type: z.string(),
  creditor_name: z.string(),
  budget_function: z.string(),
  label: z
    .object({
      annotated_at: z.string(),
      annotator: z.string(),
      object: z.string(),
      activity: z.string(),
      spans: z.array(spanSchema),
      note: z.string(),
    })
    .nullable(),
  previous: z.number().nullable(),
  next: z.number().nullable(),
  next_pending: z.number().nullable(),
  total: z.number(),
  done: z.number(),
});

export type Option = z.infer<typeof optionSchema>;
export type Scheme = z.infer<typeof schemeSchema>;
export type Span = z.infer<typeof spanSchema>;
export type Queue = z.infer<typeof queueSchema>;
export type Item = z.infer<typeof itemSchema>;
export type LabelInput = { object: string; activity: string; spans: Span[]; note: string };
