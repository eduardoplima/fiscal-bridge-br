"use client";

import { Loaded, Section } from "@/components/app/page-parts";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useCodeIssues } from "@/hooks/use-divergences";
import { formatBRL, formatYears, KIND } from "@/lib/format";
import type { CodeIssue } from "@/schemas/divergences";

export function CodeIssuesTab() {
  const query = useCodeIssues();
  return (
    <Loaded query={query}>
      {(rows) => {
        const changed = rows.filter((r) => r.issue === "title_changed");
        const untitled = rows.filter((r) => r.issue === "no_description");
        const own = untitled.filter((r) => !r.intra);
        const intra = untitled.filter((r) => r.intra);
        return (
          <div className="flex flex-col gap-6">
            <Section
              title={`Título que mudou entre os anos (${changed.length})`}
              hint="O mesmo código pode ter passado a significar outra coisa. Diferenças só de maiúsculas ou ponto final não contam."
            >
              <Issues rows={changed} titles />
            </Section>
            <Section
              title={`Sem título no leiaute oficial (${own.length})`}
              hint="Usados pelos estados, mas ausentes das tabelas da MSC. Ficam sem título; nada foi preenchido."
            >
              <Issues rows={own} />
            </Section>
            <Section
              title={`Sem título, intraorçamentários (${intra.length})`}
              hint="São eliminados na medida GFS e não precisam de categoria."
            >
              <details className="text-sm">
                <summary className="text-primary">Ver os códigos</summary>
                <div className="mt-2 max-h-96 overflow-y-auto">
                  <Issues rows={intra} />
                </div>
              </details>
            </Section>
          </div>
        );
      }}
    </Loaded>
  );
}

function Issues({ rows, titles }: { rows: CodeIssue[]; titles?: boolean }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Código</TableHead>
          <TableHead>Tipo</TableHead>
          {titles ? <TableHead>Títulos</TableHead> : null}
          <TableHead>Anos em uso</TableHead>
          <TableHead className="text-right">Unidades</TableHead>
          <TableHead className="text-right">Valor no período</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((r) => (
          <TableRow key={`${r.type}-${r.code}`}>
            <TableCell className="align-top font-mono">{r.code}</TableCell>
            <TableCell className="align-top">{KIND[r.type]}</TableCell>
            {titles ? (
              <TableCell>
                {r.titles.map((t) => (
                  <div key={t.years[0]}>
                    {t.title}{" "}
                    <span className="text-xs text-muted-foreground">{formatYears(t.years)}</span>
                  </div>
                ))}
              </TableCell>
            ) : null}
            <TableCell className="align-top">{formatYears(r.years)}</TableCell>
            <TableCell className="text-right align-top tabular-nums">{r.units}</TableCell>
            <TableCell className="text-right align-top whitespace-nowrap tabular-nums">
              {formatBRL(r.value_brl)}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
