"use client";

import { type FormEvent, useState } from "react";
import { toast } from "sonner";

import { Notice, Section } from "@/components/app/page-parts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { SelectNative } from "@/components/ui/select-native";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Textarea } from "@/components/ui/textarea";
import { useRecordDecision } from "@/hooks/use-divergences";
import { messageForError } from "@/lib/api-client";
import { formatBRL, formatDateTime, KIND } from "@/lib/format";
import { AUTHORS, type Category, type OpenRule } from "@/schemas/divergences";

export function RuleDetail({
  rule,
  categories,
  period,
}: {
  rule: OpenRule;
  categories: Category[];
  period: string;
}) {
  const names = new Map(categories.map((c) => [c.gfs, c.name]));
  return (
    <div className="flex min-w-0 flex-col gap-4">
      <Section
        title={`${KIND[rule.type]}: códigos que começam com ${rule.pattern}`}
        hint={rule.pattern.includes(".") ? "O ponto vale por qualquer dígito." : undefined}
      >
        <div className="grid gap-4 md:grid-cols-2">
          <CategoryBox label="Proposta" category={rule.proposed} />
          <CategoryBox label="Alternativa" category={rule.alternative} />
        </div>
        <dl className="mt-4 grid gap-x-6 gap-y-2 text-sm sm:grid-cols-[max-content_minmax(0,1fr)]">
          <dt className="text-muted-foreground">Efeito da dúvida</dt>
          <dd>
            {rule.affects === "balance"
              ? "Muda o resultado primário: só uma das duas categorias entra nele."
              : "Muda só a categoria: o resultado primário fica igual."}
          </dd>
          <dt className="text-muted-foreground">Fonte da regra</dt>
          <dd>{rule.source}</dd>
          {rule.note ? (
            <>
              <dt className="text-muted-foreground">Observação</dt>
              <dd lang="en">{rule.note}</dd>
            </>
          ) : null}
        </dl>
      </Section>

      <DecisionForm rule={rule} categories={categories} />

      {rule.history.length > 0 ? (
        <Section title="Histórico de decisões" hint="A mais recente é a que vale.">
          <ol className="flex flex-col gap-3">
            {rule.history.map((d, i) => (
              <li key={`${d.decided_at}-${i}`} className="border-l-2 pl-3 text-sm">
                <div className="font-medium">
                  <span className="font-mono">{d.decided_gfs}</span> {names.get(d.decided_gfs)}
                </div>
                <p>{d.rationale}</p>
                <div className="text-xs text-muted-foreground">
                  {d.author}, {formatDateTime(d.decided_at)}
                </div>
              </li>
            ))}
          </ol>
        </Section>
      ) : null}

      <Section
        title={`Códigos atingidos (${rule.codes.length})`}
        hint={`Valor em caixa, ${period}.`}
      >
        {rule.codes.length === 0 ? (
          <p className="text-sm text-muted-foreground">Nenhum código desta regra foi usado.</p>
        ) : (
          <div className="max-h-96 overflow-y-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Código</TableHead>
                  <TableHead>Título oficial</TableHead>
                  <TableHead className="text-right">Valor</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rule.codes.map((c) => (
                  <TableRow key={c.code}>
                    <TableCell className="font-mono">{c.code}</TableCell>
                    <TableCell>{c.description || "Sem título oficial"}</TableCell>
                    <TableCell className="text-right whitespace-nowrap tabular-nums">
                      {formatBRL(c.value_brl)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </Section>

      {rule.funding_sources.length > 0 ? (
        <Section
          title="De que fonte de recursos vem"
          hint="O título do código é genérico; a fonte de recursos indica a origem do dinheiro. Nomes do leiaute de 2025."
        >
          <div className="max-h-96 overflow-y-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Código</TableHead>
                  <TableHead>Fonte de recursos</TableHead>
                  <TableHead className="text-right">Valor</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rule.funding_sources.map((s) => (
                  <TableRow key={`${s.code}-${s.source}`}>
                    <TableCell className="font-mono">{s.code}</TableCell>
                    <TableCell>
                      <span className="font-mono">{s.source}</span> {s.name || "Sem nome oficial"}
                    </TableCell>
                    <TableCell className="text-right whitespace-nowrap tabular-nums">
                      {formatBRL(s.value_brl)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </Section>
      ) : null}
    </div>
  );
}

function CategoryBox({ label, category }: { label: string; category: Category }) {
  return (
    <div className="rounded-md border p-4">
      <div className="flex items-center justify-between gap-2 text-xs text-muted-foreground">
        {label}
        <Badge variant={category.primary ? "secondary" : "outline"}>
          {category.primary ? "Entra no resultado primário" : "Fora do resultado primário"}
        </Badge>
      </div>
      <div className="mt-1 font-medium">
        <span className="font-mono">{category.gfs}</span> {category.name}
      </div>
      <div className="mt-1 text-xs text-muted-foreground">{category.source}</div>
    </div>
  );
}

function DecisionForm({ rule, categories }: { rule: OpenRule; categories: Category[] }) {
  const [choice, setChoice] = useState<string | null>(null);
  const [other, setOther] = useState("");
  const [author, setAuthor] = useState("");
  const [rationale, setRationale] = useState("");
  const record = useRecordDecision();
  const gfs = choice === "other" ? other : choice;
  const ready = Boolean(gfs && author && rationale.trim());

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!gfs || !ready) return;
    record.mutate(
      { author, type: rule.type, pattern: rule.pattern, decided_gfs: gfs, rationale },
      {
        onSuccess: () => {
          toast.success("Decisão gravada em codebook/decisions.csv.");
          setChoice(null);
          setOther("");
          setRationale("");
        },
        onError: (error) => toast.error(`A decisão não foi gravada. ${messageForError(error)}`),
      },
    );
  }

  const options = [
    { value: rule.proposed.gfs, text: "Proposta", category: rule.proposed },
    { value: rule.alternative.gfs, text: "Alternativa", category: rule.alternative },
  ];
  return (
    <Section
      title={rule.decision ? "Rever a decisão" : "Registrar a decisão"}
      hint="Grava em codebook/decisions.csv. As regras e os números do painel só mudam quando a decisão for aplicada às regras."
    >
      {rule.decision ? (
        <p className="mb-4 text-sm">
          Decisão atual: <strong className="font-mono">{rule.decision.decided_gfs}</strong>, por{" "}
          {rule.decision.author}. Ainda não aplicada às regras.
        </p>
      ) : null}
      {rule.rule_changed ? (
        <div className="mb-4">
          <Notice>
            A regra mudou depois desta decisão: a proposta era {rule.decision?.proposed_gfs} e agora
            é {rule.proposed.gfs}. Confira se a decisão ainda vale.
          </Notice>
        </div>
      ) : null}
      <form onSubmit={submit} className="flex flex-col gap-4 text-sm">
        <fieldset className="flex flex-col gap-2">
          <legend className="mb-2 font-medium">Categoria</legend>
          {options.map((o) => (
            <label key={o.value} className="flex items-start gap-2">
              <input
                type="radio"
                name="category"
                className="mt-1 accent-[var(--primary)]"
                checked={choice === o.value}
                onChange={() => setChoice(o.value)}
              />
              <span>
                {o.text}: <span className="font-mono">{o.category.gfs}</span> {o.category.name}
              </span>
            </label>
          ))}
          <label className="flex items-center gap-2">
            <input
              type="radio"
              name="category"
              className="accent-[var(--primary)]"
              checked={choice === "other"}
              onChange={() => setChoice("other")}
            />
            Outra categoria
          </label>
          {choice === "other" ? (
            <SelectNative
              aria-label="Outra categoria"
              value={other}
              onChange={(e) => setOther(e.target.value)}
            >
              <option value="">Escolha…</option>
              {categories
                .filter((c) => c.gfs !== rule.proposed.gfs && c.gfs !== rule.alternative.gfs)
                .map((c) => (
                  <option key={c.gfs} value={c.gfs}>
                    {c.gfs} {c.name} ({c.primary ? "entra" : "não entra"} no resultado primário)
                  </option>
                ))}
            </SelectNative>
          ) : null}
        </fieldset>
        <label className="flex flex-col gap-1.5">
          <span className="font-medium">Justificativa</span>
          <Textarea
            value={rationale}
            maxLength={4000}
            onChange={(e) => setRationale(e.target.value)}
            placeholder="Motivo e, se possível, o parágrafo do GFSM ou do manual"
          />
        </label>
        <div className="flex flex-wrap items-end gap-4">
          <label className="flex flex-col gap-1.5">
            <span className="font-medium">Quem decide</span>
            <SelectNative
              className="w-48"
              value={author}
              onChange={(e) => setAuthor(e.target.value)}
            >
              <option value="">Escolha…</option>
              {AUTHORS.map((a) => (
                <option key={a}>{a}</option>
              ))}
            </SelectNative>
          </label>
          <Button type="submit" disabled={!ready || record.isPending}>
            {record.isPending ? "Gravando…" : "Gravar decisão"}
          </Button>
        </div>
      </form>
    </Section>
  );
}
