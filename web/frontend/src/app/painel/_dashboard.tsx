"use client";

import { CircleCheck } from "lucide-react";
import { parseAsStringLiteral, useQueryState } from "nuqs";

import { Loaded, Notice, PageTitle, Section, StatCard } from "@/components/app/page-parts";
import { SelectNative } from "@/components/ui/select-native";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useOverview } from "@/hooks/use-overview";
import { formatBRL, formatDateTime, formatInteger, formatPercent, formatYears } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Overview } from "@/schemas/overview";

import { ClassChart, GfsChart } from "./_charts";
import { ContextTable } from "./_context-table";
import { Coverage } from "./_coverage";

const PERIODS = {
  escopo: { label: "2023–2025 (escopo do artigo)", years: [2023, 2024, 2025] },
  tudo: { label: "2021–2025 (tudo o que foi coletado)", years: [2021, 2022, 2023, 2024, 2025] },
  "2025": { label: "2025", years: [2025] },
  "2024": { label: "2024", years: [2024] },
  "2023": { label: "2023", years: [2023] },
  "2022": { label: "2022 (fora do escopo)", years: [2022] },
  "2021": { label: "2021 (fora do escopo)", years: [2021] },
};
type Period = keyof typeof PERIODS;
const KEYS = Object.keys(PERIODS) as Period[];

export function Dashboard() {
  const [period, setPeriod] = useQueryState(
    "periodo",
    parseAsStringLiteral(KEYS).withDefault("escopo"),
  );
  const query = useOverview(PERIODS[period].years);

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <PageTitle title="Painel">
          O que foi extraído do Siconfi e das outras fontes, contado diretamente dos arquivos do
          projeto.
        </PageTitle>
        <label className="flex flex-col gap-1 text-xs text-muted-foreground">
          Período
          <SelectNative
            className="w-80 max-w-full text-foreground"
            value={period}
            onChange={(e) => setPeriod(e.target.value as Period)}
          >
            {KEYS.map((k) => (
              <option key={k} value={k}>
                {PERIODS[k].label}
              </option>
            ))}
          </SelectNative>
        </label>
      </div>
      <Loaded query={query}>
        {(data) => (
          <div
            className={cn(
              "flex flex-col gap-6 transition-opacity",
              query.isPlaceholderData && "opacity-60",
            )}
          >
            {query.isError ? (
              <Notice>
                Não foi possível atualizar o período. Os números são da consulta anterior.
              </Notice>
            ) : null}
            <Content data={data} />
          </div>
        )}
      </Loaded>
    </>
  );
}

function Content({ data }: { data: Overview }) {
  const outside = data.years.filter((y) => !data.scope.includes(y));
  return (
    <>
      {outside.length > 0 ? (
        <Notice>
          {formatYears(outside)}: dados coletados, mas fora do escopo do artigo e com problemas
          conhecidos em alguns estados.
        </Notice>
      ) : null}

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard
          label="Linhas da MSC"
          value={formatInteger(data.msc_rows)}
          hint="Todas as classes e meses coletados"
        />
        <StatCard
          label="Unidades da federação"
          value={formatInteger(new Set(data.coverage.map((c) => c.uf)).size)}
          hint={`Exercícios: ${formatYears(data.years)}`}
        />
        <StatCard
          label="Respostas da API guardadas"
          value={formatInteger(data.raw_files)}
          hint={`${formatInteger(data.raw_files_all)} somando todos os anos e tabelas auxiliares`}
        />
        <StatCard label="Última coleta" value={formatDateTime(data.last_retrieved_at)} />
      </div>

      <Coverage data={data} />

      <div className="grid gap-6 xl:grid-cols-2">
        <Section
          title="Linhas da MSC por classe de conta"
          hint="A classe 6 (execução do orçamento) tem os doze meses; as outras, só dezembro."
        >
          <ClassChart data={data} />
        </Section>
        <Section
          title="Partidas dobradas em dezembro"
          hint="Débitos iguais a créditos em cada unidade, ano e grupo de classes (1-4, 5-6, 7-8)."
        >
          <DoubleEntry data={data} />
        </Section>
      </div>

      <GfsValues data={data} />

      <Section
        title="Contexto por estado"
        hint="PIB: IBGE, Contas Regionais 2024. População: IBGE, projeções 2024. Dívida e receita corrente líquida: RGF Anexo 2, Poder Executivo, 3º quadrimestre."
      >
        <ContextTable rows={data.context} />
      </Section>
    </>
  );
}

function DoubleEntry({ data }: { data: Overview }) {
  if (data.unbalanced.length === 0) {
    return (
      <p className="flex items-center gap-2 text-sm">
        <CircleCheck className="size-5 text-emerald-600 dark:text-emerald-400" aria-hidden />
        Todas as {formatInteger(data.double_entry_checked)} conferências fecham.
      </p>
    );
  }
  return (
    <>
      <p className="mb-3 text-sm">
        {formatInteger(data.unbalanced.length)} de {formatInteger(data.double_entry_checked)}{" "}
        conferências não fecham. As causas não foram investigadas.
      </p>
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Unidade</TableHead>
            <TableHead>Ano</TableHead>
            <TableHead>Classes</TableHead>
            <TableHead className="text-right">Débitos − créditos</TableHead>
            <TableHead className="text-right">% dos débitos</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {data.unbalanced.map((u) => (
            <TableRow key={`${u.uf}-${u.year}-${u.classes}`}>
              <TableCell>{u.name}</TableCell>
              <TableCell>{u.year}</TableCell>
              <TableCell>{u.classes}</TableCell>
              <TableCell className="text-right tabular-nums">{formatBRL(u.difference)}</TableCell>
              <TableCell className="text-right tabular-nums">
                {formatPercent(u.difference / u.debits)}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </>
  );
}

function GfsValues({ data }: { data: Overview }) {
  const period = formatYears(data.mapping_years);
  return (
    <div className="flex flex-col gap-3">
      <Notice>
        Categorias GFS propostas por regras de código. São hipóteses, ainda não validadas pelos
        autores. Os valores são sempre de {period}, em caixa e sem as operações intraorçamentárias;
        não seguem o filtro de período. Os nomes estão em inglês, como no GFSM 2014.
      </Notice>
      <div className="grid gap-6 xl:grid-cols-2">
        {(["revenue", "expenditure"] as const).map((type) => (
          <Section
            key={type}
            title={`${type === "revenue" ? "Receita" : "Despesa"} por categoria GFS, ${period}`}
          >
            <GfsChart rows={data.categories.filter((c) => c.type === type)} />
          </Section>
        ))}
      </div>
    </div>
  );
}
