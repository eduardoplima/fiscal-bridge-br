"use client";

import { SortableHead, useClientSort } from "@/components/sortable-table";
import { Table, TableBody, TableCell, TableHeader, TableRow } from "@/components/ui/table";
import { formatBRLShort, formatInteger } from "@/lib/format";
import type { Overview } from "@/schemas/overview";

type Row = Overview["context"][number];

const brl = (n: number | null, scale = 1) =>
  n === null ? (
    <span className="text-muted-foreground">não publicado</span>
  ) : (
    formatBRLShort(n * scale)
  );

export function ContextTable({ rows }: { rows: Row[] }) {
  const { sorted, sort, toggle } = useClientSort(rows, {
    name: (r: Row) => r.name,
    year: (r: Row) => r.year,
    gdp: (r: Row) => r.gdp_brl_million,
    population: (r: Row) => r.population,
    gross: (r: Row) => r.gross_debt_brl,
    net: (r: Row) => r.net_debt_brl,
    revenue: (r: Row) => r.net_current_revenue_brl,
  });
  const head = { sort, onClick: toggle, align: "right" as const };
  return (
    <div className="max-h-[28rem] overflow-y-auto">
      <Table>
        <TableHeader>
          <TableRow>
            <SortableHead label="Unidade" col="name" sort={sort} onClick={toggle} />
            <SortableHead label="Ano" col="year" sort={sort} onClick={toggle} />
            <SortableHead label="PIB" col="gdp" {...head} />
            <SortableHead label="População" col="population" {...head} />
            <SortableHead label="Dívida consolidada" col="gross" {...head} />
            <SortableHead label="Dívida consolidada líquida" col="net" {...head} />
            <SortableHead label="Receita corrente líquida" col="revenue" {...head} />
          </TableRow>
        </TableHeader>
        <TableBody>
          {sorted.map((r) => (
            <TableRow key={`${r.uf}-${r.year}`} className="tabular-nums">
              <TableCell>{r.name}</TableCell>
              <TableCell>{r.year}</TableCell>
              <TableCell className="text-right">{brl(r.gdp_brl_million, 1e6)}</TableCell>
              <TableCell className="text-right">
                {r.population === null ? "não publicado" : formatInteger(r.population)}
              </TableCell>
              <TableCell className="text-right">{brl(r.gross_debt_brl)}</TableCell>
              <TableCell className="text-right">{brl(r.net_debt_brl)}</TableCell>
              <TableCell className="text-right">{brl(r.net_current_revenue_brl)}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
