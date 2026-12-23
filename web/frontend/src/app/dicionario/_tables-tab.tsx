"use client";

import { parseAsString, useQueryState } from "nuqs";

import { Loaded, Section } from "@/components/app/page-parts";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useTables } from "@/hooks/use-dictionary";
import { formatInteger, formatPercent } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { DictionaryTable } from "@/schemas/dictionary";

const ABOUT: Record<string, string> = {
  msc: "Matriz de Saldos Contábeis de dezembro, classe 6 (execução do orçamento), saldo final",
  msc_months: "Matriz de janeiro a novembro, classe 6, saldo final",
  msc_patrimonial: "Matriz de dezembro, classes 1 a 4, saldo final",
  msc_orcamentaria: "Matriz de dezembro, classe 5, saldo final",
  msc_controle: "Matriz de dezembro, classes 7 e 8, saldo final",
  rreo6: "RREO Anexo 6, 6º bimestre: resultado primário publicado",
  rgf2: "RGF Anexo 2, 3º quadrimestre: dívida consolidada",
  descriptions: "Títulos oficiais das contas e naturezas, por ano",
  manifest: "Origem de cada resposta da API guardada",
  nature_inventory: "Naturezas de receita e despesa a classificar",
  rule_mapping: "Categoria GFS proposta para cada natureza (hipótese)",
  generic_revenue_by_source: "Receitas de título genérico, por fonte de recursos",
  paid_expenditure_check: "Despesa primária paga: MSC contra RREO",
  double_entry_check: "Conferência de partidas dobradas",
  state_context: "PIB, população, dívida e receita por estado",
};

export function TablesTab() {
  const query = useTables();
  const [name, setName] = useQueryState("tabela", parseAsString.withDefault("msc"));
  return (
    <Loaded query={query}>
      {(tables) => {
        const table = tables.find((t) => t.name === name) ?? tables[0];
        return (
          <div className="grid items-start gap-6 lg:grid-cols-[300px_minmax(0,1fr)]">
            <nav className="overflow-hidden rounded-lg border bg-card" aria-label="Tabelas">
              {tables.map((t) => (
                <button
                  key={t.name}
                  type="button"
                  aria-pressed={t.name === table.name}
                  onClick={() => setName(t.name)}
                  className={cn(
                    "flex w-full flex-col border-b px-4 py-2.5 text-left last:border-b-0 hover:bg-muted",
                    t.name === table.name && "bg-accent text-accent-foreground",
                  )}
                >
                  <span className="font-mono text-sm">{t.name}</span>
                  <span className="text-xs text-muted-foreground">{ABOUT[t.name]}</span>
                </button>
              ))}
            </nav>
            <Fields table={table} />
          </div>
        );
      }}
    </Loaded>
  );
}

function Fields({ table }: { table: DictionaryTable }) {
  return (
    <Section
      title={table.name}
      hint={
        <>
          {ABOUT[table.name]}. {formatInteger(table.rows)} linhas em{" "}
          <code className="text-xs">{table.path}</code>.
        </>
      }
    >
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Campo</TableHead>
            <TableHead>Descrição e fonte</TableHead>
            <TableHead className="text-right">Vazio</TableHead>
            <TableHead className="text-right">Valores distintos</TableHead>
            <TableHead>Mais frequentes ou faixa</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {table.fields.map((f) => (
            <TableRow key={f.name} className="align-top">
              <TableCell className="align-top">
                <div className="font-mono text-sm">{f.name}</div>
                <div className="text-xs text-muted-foreground">{f.type}</div>
              </TableCell>
              <TableCell className="min-w-72 align-top">
                {f.description || (
                  <span className="text-muted-foreground italic">Sem descrição oficial</span>
                )}
                {f.source ? (
                  <div className="mt-0.5 text-xs text-muted-foreground">Fonte: {f.source}</div>
                ) : null}
              </TableCell>
              <TableCell className="text-right align-top tabular-nums">
                {formatPercent(table.rows ? f.empty / table.rows : 0)}
              </TableCell>
              <TableCell className="text-right align-top tabular-nums">
                {formatInteger(f.distinct_values)}
              </TableCell>
              <TableCell className="max-w-72 align-top text-xs break-words">{f.examples}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Section>
  );
}
