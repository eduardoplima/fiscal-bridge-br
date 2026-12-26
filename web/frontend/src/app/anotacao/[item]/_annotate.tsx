"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";

import { CategoryGuide } from "@/components/annotation/category-guide";
import { TextCanvas } from "@/components/annotation/text-canvas";
import { Loaded, Notice } from "@/components/app/page-parts";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useItem, useSaveLabel, useScheme } from "@/hooks/use-annotation";
import { messageForError } from "@/lib/api-client";
import { formatDateTime } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Item, LabelInput, Option, Scheme } from "@/schemas/annotation";

const QUEUE = "/anotacao";

export function AnnotateItem({ number }: { number: number }) {
  const scheme = useScheme();
  const item = useItem(number);
  return (
    <Loaded query={scheme}>
      {(s) => <Loaded query={item}>{(i) => <Annotate key={i.item} item={i} scheme={s} />}</Loaded>}
    </Loaded>
  );
}

function Annotate({ item, scheme }: { item: Item; scheme: Scheme }) {
  const router = useRouter();
  const save = useSaveLabel(item.item);
  const saved: LabelInput = {
    object: item.label?.object ?? "",
    activity: item.label?.activity ?? "",
    spans: item.label?.spans ?? [],
    note: item.label?.note ?? "",
  };
  const [draft, setDraft] = useState<LabelInput>(saved);
  const [leavingTo, setLeavingTo] = useState<string | null>(null);

  const labour = draft.object === scheme.labour;
  // What would be saved: activity and passages belong to labour only.
  const label = labour ? draft : { ...draft, activity: "", spans: [] };
  const changed = JSON.stringify(label) !== JSON.stringify(saved);
  const complete = label.object !== "" && (!labour || label.activity !== "");

  function go(to: string) {
    if (changed) setLeavingTo(to);
    else router.push(to);
  }

  function finish() {
    if (save.isPending) return;
    if (!complete) {
      toast.error(label.object ? "Escolha a atividade." : "Escolha o objeto.");
      return;
    }
    save.mutate(label, {
      onSuccess: (after) => {
        toast.success(`Item ${item.item} registrado.`);
        router.push(after.next_pending === null ? QUEUE : `${QUEUE}/${after.next_pending}`);
      },
      onError: (e) => toast.error(messageForError(e)),
    });
  }

  function onKey(e: KeyboardEvent) {
    const target = e.target as HTMLElement;
    if (target.matches("input, textarea, select")) {
      if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        finish();
      }
      return;
    }
    if (e.repeat || e.metaKey || e.ctrlKey || e.altKey) return;
    const key = e.key.toLowerCase();
    const object = scheme.objects.find((o) => o.key === key);
    const activity = labour ? scheme.activities.find((o) => o.key === key) : undefined;
    if (object) setDraft({ ...draft, object: object.value });
    else if (activity) setDraft({ ...draft, activity: activity.value });
    else if (key === "arrowleft" && item.previous) go(`${QUEUE}/${item.previous}`);
    else if (key === "arrowright" && item.next) go(`${QUEUE}/${item.next}`);
    // On other buttons and links Enter keeps its own meaning.
    else if (key === "enter" && !target.closest("a, summary, button:not([role=radio])")) finish();
    else return;
    e.preventDefault();
  }

  const handler = useRef(onKey);
  useEffect(() => {
    handler.current = onKey;
  });
  useEffect(() => {
    const listen = (e: KeyboardEvent) => handler.current(e);
    window.addEventListener("keydown", listen);
    return () => window.removeEventListener("keydown", listen);
  }, []);

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">
            Item {item.item} de {item.total}
          </h1>
          <p className="text-sm text-muted-foreground">
            {item.done} concluídos
            {item.label ? ` · este foi anotado em ${formatDateTime(item.label.annotated_at)}` : ""}
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            size="sm"
            variant="outline"
            disabled={!item.previous}
            onClick={() => go(`${QUEUE}/${item.previous}`)}
          >
            <ChevronLeft className="size-4" aria-hidden /> Anterior
          </Button>
          <Button
            size="sm"
            variant="outline"
            disabled={!item.next}
            onClick={() => go(`${QUEUE}/${item.next}`)}
          >
            Próximo <ChevronRight className="size-4" aria-hidden />
          </Button>
          <Button size="sm" variant="ghost" onClick={() => go(QUEUE)}>
            Voltar à fila
          </Button>
        </div>
      </div>

      {leavingTo ? (
        <Notice>
          <div className="flex flex-wrap items-center gap-3">
            <span>Há mudanças não salvas neste item.</span>
            <Button size="sm" variant="outline" onClick={() => router.push(leavingTo)}>
              Descartar e sair
            </Button>
            <Button size="sm" onClick={() => setLeavingTo(null)}>
              Continuar aqui
            </Button>
          </div>
        </Notice>
      ) : null}

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(20rem,2fr)]">
        <div className="flex min-w-0 flex-col gap-4">
          <TextCanvas
            text={item.text}
            spans={draft.spans}
            enabled={labour}
            onChange={(spans) => setDraft({ ...draft, spans })}
          />
          <p className="text-sm text-muted-foreground" aria-live="polite">
            {labour
              ? `Opcional: selecione no texto o que indica mão de obra; clique no trecho para remover. Trechos marcados: ${draft.spans.length}.`
              : "Marcado como mão de obra, o texto permite selecionar o trecho que indica isso."}
          </p>
          <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1 text-sm">
            <dt className="text-muted-foreground">Credor</dt>
            <dd className="break-words">
              {item.creditor_type}
              {item.creditor_name ? ` · ${item.creditor_name}` : ""}
            </dd>
            <dt className="text-muted-foreground">Função</dt>
            <dd>{item.budget_function || "não informada"}</dd>
          </dl>
          <CategoryGuide scheme={scheme} />
        </div>

        <div className="flex flex-col gap-5 rounded-md border bg-card p-5">
          <Options
            title="O que foi contratado?"
            options={scheme.objects}
            value={draft.object}
            onChange={(object) => setDraft({ ...draft, object })}
          />
          {labour ? (
            <Options
              title="Que atividade?"
              options={scheme.activities}
              value={draft.activity}
              onChange={(activity) => setDraft({ ...draft, activity })}
            />
          ) : null}
          <label className="flex flex-col gap-2 text-sm font-semibold">
            Observação
            <Textarea
              value={draft.note}
              maxLength={2000}
              placeholder="Segundo objeto, dúvida…"
              className="font-normal"
              onChange={(e) => setDraft({ ...draft, note: e.target.value })}
            />
          </label>
          <Button onClick={finish} disabled={save.isPending}>
            Concluir e ir para o próximo
          </Button>
          <p className="text-xs text-muted-foreground">
            Teclado: letra ou número da opção, Enter conclui, ← e → navegam. Na observação, Ctrl ou
            ⌘ + Enter conclui.
          </p>
        </div>
      </div>
    </>
  );
}

function Options({
  title,
  options,
  value,
  onChange,
}: {
  title: string;
  options: Option[];
  value: string;
  onChange: (value: string) => void;
}) {
  return (
    <div role="radiogroup" aria-label={title} className="flex flex-col gap-2">
      <h2 className="text-sm font-semibold">{title}</h2>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={value === o.value}
          onClick={() => onChange(o.value)}
          className={cn(
            "flex items-start gap-3 rounded-md border px-3 py-2 text-left text-sm transition-colors focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none",
            value === o.value
              ? "border-primary bg-accent text-accent-foreground"
              : "hover:bg-accent/50",
          )}
        >
          <kbd className="mt-0.5 rounded border bg-muted px-1.5 text-xs text-muted-foreground uppercase">
            {o.key}
          </kbd>
          <span>
            <span className="block font-medium">{o.value}</span>
            <span className="block text-xs text-muted-foreground">{o.definition}</span>
          </span>
        </button>
      ))}
    </div>
  );
}
