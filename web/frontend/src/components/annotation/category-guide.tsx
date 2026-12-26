import { ChevronRight } from "lucide-react";

import type { Option, Scheme } from "@/schemas/annotation";

/** What each category is for, with examples. The text comes from codebook/annotation_labels.csv. */
export function CategoryGuide({ scheme }: { scheme: Scheme }) {
  return (
    <details className="group rounded-md border bg-card">
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-md px-5 py-3 text-sm font-semibold focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none [&::-webkit-details-marker]:hidden">
        <ChevronRight
          className="size-4 transition-transform group-open:rotate-90 motion-reduce:transition-none"
          aria-hidden
        />
        Guia das categorias
      </summary>
      <div className="flex flex-col gap-6 border-t px-5 py-4">
        <p className="text-sm">
          Aponte no texto as palavras que justificam o rótulo. Se não houver, é texto insuficiente.
        </p>
        <Section title="O que foi contratado?" options={scheme.objects} />
        <Section title="Que atividade? (só para mão de obra)" options={scheme.activities} />
      </div>
    </details>
  );
}

function Section({ title, options }: { title: string; options: Option[] }) {
  return (
    <section className="flex flex-col gap-4">
      <h2 className="text-sm font-semibold text-muted-foreground">{title}</h2>
      {options.map((o) => (
        <div key={o.value} className="flex flex-col gap-1 text-sm">
          <h3 className="font-semibold">
            {o.value}{" "}
            <kbd className="ml-1 rounded border bg-muted px-1.5 text-xs font-normal text-muted-foreground uppercase">
              {o.key}
            </kbd>
          </h3>
          <p>{o.definition}</p>
          <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1">
            <Row term="Para que serve" text={o.purpose} />
            <Row term="Exemplos" text={o.examples} />
            <Row term="Atenção" text={o.caution} />
          </dl>
        </div>
      ))}
    </section>
  );
}

function Row({ term, text }: { term: string; text: string }) {
  if (!text) return null;
  return (
    <>
      <dt className="text-muted-foreground">{term}</dt>
      <dd>{text}</dd>
    </>
  );
}
