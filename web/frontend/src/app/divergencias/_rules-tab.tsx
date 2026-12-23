"use client";

import { parseAsString, useQueryState } from "nuqs";
import { useState } from "react";

import { Chip, Loaded, Notice, StatCard } from "@/components/app/page-parts";
import { Badge } from "@/components/ui/badge";
import { useOpenRules } from "@/hooks/use-divergences";
import { formatBRLShort, formatInteger, formatYears, KIND } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { OpenRule, OpenRules } from "@/schemas/divergences";

import { RuleDetail } from "./_rule-detail";

const ruleKey = (r: OpenRule) => `${r.type}:${r.pattern}`;

export function RulesTab() {
  const query = useOpenRules();
  return (
    <div className="flex flex-col gap-4">
      <Notice>
        As categorias daqui são propostas por regras e ainda não foram validadas. Quem for anotar a
        amostra de validação não deve consultar esta aba antes de anotar.
      </Notice>
      <Loaded query={query}>{(data) => <Rules data={data} />}</Loaded>
    </div>
  );
}

function Rules({ data }: { data: OpenRules }) {
  const [selected, setSelected] = useQueryState("regra", parseAsString);
  const [type, setType] = useState<OpenRule["type"] | null>(null);
  const [affects, setAffects] = useState<OpenRule["affects"] | null>(null);
  const [decided, setDecided] = useState<boolean | null>(null);

  const shown = data.items.filter(
    (r) =>
      (type === null || r.type === type) &&
      (affects === null || r.affects === affects) &&
      (decided === null || (r.decision !== null) === decided),
  );
  const rule = data.items.find((r) => ruleKey(r) === selected);
  const balance = data.items.filter((r) => r.affects === "balance");
  const sum = (rules: OpenRule[]) => rules.reduce((total, r) => total + r.value_brl, 0);
  const codes = data.items.reduce((total, r) => total + r.codes.length, 0);
  const period = formatYears(data.years);

  return (
    <>
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard
          label="Regras com dúvida"
          value={formatInteger(data.items.length)}
          hint={`Atingem ${formatInteger(codes)} dos ${formatInteger(data.mapped_codes)} códigos`}
        />
        <StatCard
          label="Mudam o resultado primário"
          value={formatInteger(balance.length)}
          hint={`${formatBRLShort(sum(balance))}, receitas e despesas somadas, ${period}`}
        />
        <StatCard
          label="Mudam só a categoria"
          value={formatInteger(data.items.length - balance.length)}
          hint={`${formatBRLShort(sum(data.items) - sum(balance))}, receitas e despesas somadas, ${period}`}
        />
        <StatCard
          label="Decididas"
          value={formatInteger(data.items.filter((r) => r.decision).length)}
          hint="Ainda não aplicadas às regras"
        />
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <Chip
          active={type === "revenue"}
          onClick={() => setType(type === "revenue" ? null : "revenue")}
        >
          Receita
        </Chip>
        <Chip
          active={type === "expenditure"}
          onClick={() => setType(type === "expenditure" ? null : "expenditure")}
        >
          Despesa
        </Chip>
        <span className="mx-1 h-6 w-px bg-border" />
        <Chip
          active={affects === "balance"}
          onClick={() => setAffects(affects === "balance" ? null : "balance")}
        >
          Muda o resultado
        </Chip>
        <Chip
          active={affects === "category"}
          onClick={() => setAffects(affects === "category" ? null : "category")}
        >
          Só a categoria
        </Chip>
        <span className="mx-1 h-6 w-px bg-border" />
        <Chip
          active={decided === false}
          onClick={() => setDecided(decided === false ? null : false)}
        >
          Pendentes
        </Chip>
        <Chip active={decided === true} onClick={() => setDecided(decided === true ? null : true)}>
          Decididas
        </Chip>
      </div>

      <div className="grid items-start gap-4 lg:grid-cols-[400px_minmax(0,1fr)]">
        <section
          aria-label="Regras com dúvida"
          className="max-h-[75vh] overflow-y-auto rounded-lg border bg-card"
        >
          {shown.length === 0 ? (
            <p className="p-4 text-sm text-muted-foreground">Nenhuma regra com esses filtros.</p>
          ) : null}
          {shown.map((r) => (
            <button
              key={ruleKey(r)}
              type="button"
              aria-pressed={r === rule}
              onClick={() => setSelected(ruleKey(r))}
              className={cn(
                "flex w-full flex-col gap-1 border-b px-4 py-3 text-left last:border-b-0 hover:bg-muted",
                r === rule && "bg-accent",
              )}
            >
              <span className="flex items-baseline justify-between gap-2">
                <span className="text-sm font-medium">
                  {KIND[r.type]} <span className="font-mono">{r.pattern}</span>
                </span>
                <span className="text-sm whitespace-nowrap tabular-nums">
                  {formatBRLShort(r.value_brl)}
                </span>
              </span>
              <span className="text-xs text-muted-foreground">
                {r.codes[0]?.description || "Sem código usado no período"}
                {r.codes.length > 1 ? ` e mais ${r.codes.length - 1}` : ""}
              </span>
              <span className="flex flex-wrap items-center gap-1.5 text-xs">
                <span className="font-mono">
                  {r.proposed.gfs} ou {r.alternative.gfs}
                </span>
                {r.affects === "balance" ? <Badge variant="warning">Muda o resultado</Badge> : null}
                {r.decision ? (
                  <Badge variant="success">Decidida: {r.decision.decided_gfs}</Badge>
                ) : null}
              </span>
            </button>
          ))}
        </section>
        {rule ? (
          <RuleDetail
            key={ruleKey(rule)}
            rule={rule}
            categories={data.categories}
            period={period}
          />
        ) : (
          <p className="rounded-lg border bg-card p-6 text-sm text-muted-foreground">
            Escolha uma regra na lista para ver as duas categorias, os códigos atingidos e registrar
            a decisão.
          </p>
        )}
      </div>
    </>
  );
}
