"use client";

import { useState } from "react";

import { Chip, Loaded } from "@/components/app/page-parts";
import { SortableHead, useClientSort } from "@/components/sortable-table";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { usePaidExpenditure } from "@/hooks/use-divergences";
import { formatBRL } from "@/lib/format";
import type { PaidExpenditure } from "@/schemas/divergences";

type Status = PaidExpenditure["status"];

const STATUS: Record<
  Status,
  { label: string; variant: "success" | "secondary" | "warning" | "outline" }
> = {
  with_intra: { label: "Bate com intraorçamentárias", variant: "success" },
  without_intra: { label: "Bate sem intraorçamentárias", variant: "secondary" },
  both: { label: "Bate dos dois modos", variant: "success" },
  no_match: { label: "Não bate", variant: "warning" },
  not_comparable: { label: "Não comparável", variant: "outline" },
};

export function PaidExpenditureTab() {
  const query = usePaidExpenditure();
  return <Loaded query={query}>{(rows) => <Content rows={rows} />}</Loaded>;
}

const money = (n: number | null) => (n === null ? "—" : formatBRL(n));

function Content({ rows }: { rows: PaidExpenditure[] }) {
  const [status, setStatus] = useState<Status | null>("no_match");
  const [year, setYear] = useState<number | null>(null);
  const years = [...new Set(rows.map((r) => r.year))].sort();
  const present = (Object.keys(STATUS) as Status[]).filter((s) => rows.some((r) => r.status === s));
  const shown = rows.filter(
    (r) => (status === null || r.status === status) && (year === null || r.year === year),
  );
  const { sorted, sort, toggle } = useClientSort(shown, {
    name: (r: PaidExpenditure) => r.name,
    year: (r: PaidExpenditure) => r.year,
    published: (r: PaidExpenditure) => r.published,
    with: (r: PaidExpenditure) => r.diff_with_intra,
    without: (r: PaidExpenditure) => r.diff_without_intra,
  });
  const right = { sort, onClick: toggle, align: "right" as const };

  return (
    <div className="flex flex-col gap-4">
      <p className="max-w-4xl text-sm text-muted-foreground">
        Despesa primária paga em dezembro: soma da MSC menos o valor publicado no RREO Anexo 6. Bate
        quando a diferença é menor que R$ 1. As causas das diferenças não foram investigadas e nada
        foi ajustado. 2021 e 2022 estão fora do escopo do artigo.
      </p>
      <div className="rounded-lg border bg-card">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Situação (número de unidades)</TableHead>
              {years.map((y) => (
                <TableHead key={y} className="text-right">
                  {y}
                </TableHead>
              ))}
            </TableRow>
          </TableHeader>
          <TableBody>
            {present.map((s) => (
              <TableRow key={s}>
                <TableCell>{STATUS[s].label}</TableCell>
                {years.map((y) => (
                  <TableCell key={y} className="text-right tabular-nums">
                    {rows.filter((r) => r.year === y && r.status === s).length}
                  </TableCell>
                ))}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {present.map((s) => (
          <Chip key={s} active={status === s} onClick={() => setStatus(status === s ? null : s)}>
            {STATUS[s].label}
          </Chip>
        ))}
        <span className="mx-1 h-6 w-px bg-border" />
        {years.map((y) => (
          <Chip key={y} active={year === y} onClick={() => setYear(year === y ? null : y)}>
            {y}
          </Chip>
        ))}
      </div>
      <div className="rounded-lg border bg-card">
        <Table>
          <TableHeader>
            <TableRow>
              <SortableHead label="Unidade" col="name" sort={sort} onClick={toggle} />
              <SortableHead label="Ano" col="year" sort={sort} onClick={toggle} />
              <TableHead>Situação</TableHead>
              <SortableHead label="Publicado no RREO" col="published" {...right} />
              <SortableHead label="Diferença com intra" col="with" {...right} />
              <SortableHead label="Diferença sem intra" col="without" {...right} />
            </TableRow>
          </TableHeader>
          <TableBody>
            {sorted.map((r) => (
              <TableRow key={`${r.uf}-${r.year}`} className="tabular-nums">
                <TableCell>{r.name}</TableCell>
                <TableCell>{r.year}</TableCell>
                <TableCell>
                  <Badge variant={STATUS[r.status].variant}>{STATUS[r.status].label}</Badge>
                </TableCell>
                <TableCell className="text-right">{money(r.published)}</TableCell>
                <TableCell className="text-right">{money(r.diff_with_intra)}</TableCell>
                <TableCell className="text-right">{money(r.diff_without_intra)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {sorted.length === 0 ? (
          <p className="p-4 text-sm text-muted-foreground">Nenhuma unidade com esses filtros.</p>
        ) : null}
      </div>
    </div>
  );
}
