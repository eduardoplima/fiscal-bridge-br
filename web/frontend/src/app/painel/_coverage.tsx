"use client";

import { useState } from "react";

import { Chip, Section } from "@/components/app/page-parts";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatInteger } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Overview } from "@/schemas/overview";

export function Coverage({ data }: { data: Overview }) {
  const [key, setKey] = useState("c6");
  const cells = new Map(
    data.coverage.filter((c) => c.dataset === key).map((c) => [`${c.uf}-${c.year}`, c]),
  );
  const blocks = data.years.length > 3 ? 2 : 3; // five years do not fit in three columns
  const size = Math.ceil(data.units.length / blocks);
  const max = Math.max(1, ...[...cells.values()].map((c) => c.rows));
  const expected = data.units.length * data.years.length;
  const missing = expected - cells.size;
  const incomplete = [...cells.values()].filter((c) => c.months !== null && c.months < 11).length;

  return (
    <Section
      title="Cobertura: linhas por unidade e ano"
      hint="Quanto mais forte a cor, mais linhas. Ter linhas não garante que o conteúdo esteja completo."
    >
      <div className="mb-3 flex flex-wrap gap-2">
        {data.datasets.map((d) => (
          <Chip key={d.key} active={d.key === key} onClick={() => setKey(d.key)}>
            {d.label}
          </Chip>
        ))}
      </div>
      <p className="mb-3 text-sm">
        {formatInteger(cells.size)} de {formatInteger(expected)} combinações de unidade e ano têm
        dados; {missing === 0 ? "nenhuma falta" : `faltam ${missing}`}.
        {key === "c6_months"
          ? incomplete === 0
            ? " Todas têm os 11 meses."
            : ` ${incomplete} têm menos de 11 meses.`
          : null}{" "}
        Total: {formatInteger(data.datasets.find((d) => d.key === key)?.rows ?? 0)} linhas.
      </p>
      <div className={cn("grid gap-x-8", blocks === 2 ? "lg:grid-cols-2" : "lg:grid-cols-3")}>
        {Array.from({ length: blocks }, (_, block) => {
          return (
            <Table key={block}>
              <TableHeader>
                <TableRow>
                  <TableHead>Unidade</TableHead>
                  {data.years.map((y) => (
                    <TableHead key={y} className="text-right">
                      {y}
                    </TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.units.slice(block * size, (block + 1) * size).map((u) => (
                  <TableRow key={u.uf}>
                    <TableCell className="py-1 whitespace-nowrap">{u.name}</TableCell>
                    {data.years.map((y) => {
                      const cell = cells.get(`${u.uf}-${y}`);
                      const share = cell ? 4 + 36 * (cell.rows / max) : 0;
                      return (
                        <TableCell
                          key={y}
                          className="border-2 border-card py-1 text-right text-xs tabular-nums"
                          style={{
                            background: `color-mix(in srgb, var(--chart-1) ${share}%, transparent)`,
                          }}
                        >
                          {cell ? (
                            formatInteger(cell.rows)
                          ) : (
                            <span className="font-medium text-destructive">sem dados</span>
                          )}
                        </TableCell>
                      );
                    })}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          );
        })}
      </div>
    </Section>
  );
}
