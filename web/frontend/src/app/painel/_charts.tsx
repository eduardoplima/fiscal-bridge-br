"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatBRL, formatBRLShort, formatInteger, formatPercent } from "@/lib/format";
import type { Overview } from "@/schemas/overview";

const TICK = { fill: "var(--muted-foreground)", fontSize: 12 };
const TOP = 10;

function TooltipBox({ title, rows }: { title: string; rows: [string, string, string?][] }) {
  return (
    <div className="max-w-sm rounded-md border bg-popover px-3 py-2 text-xs text-popover-foreground shadow-md">
      <div className="mb-1 text-muted-foreground">{title}</div>
      {rows.map(([label, value, color]) => (
        <div key={label} className="flex items-center gap-2">
          {color ? <span className="h-0.5 w-3" style={{ background: color }} /> : null}
          <span className="font-semibold tabular-nums">{value}</span>
          <span className="text-muted-foreground">{label}</span>
        </div>
      ))}
    </div>
  );
}

export function ClassChart({ data }: { data: Overview }) {
  const classes = [...new Set(data.rows_by_class.map((r) => r.account_class))].sort();
  const rows = classes.map((c) => {
    const years = data.rows_by_class.filter((r) => r.account_class === c);
    return { label: `Classe ${c}`, years, rows: years.reduce((sum, y) => sum + y.rows, 0) };
  });
  return (
    <>
      <div style={{ height: rows.length * 34 + 30 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={rows} layout="vertical" margin={{ left: 0, right: 84 }}>
            <CartesianGrid horizontal={false} stroke="var(--border)" />
            <XAxis
              type="number"
              tick={TICK}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v: number) => (v === 0 ? "0" : `${formatInteger(v / 1e6)} mi`)}
            />
            <YAxis
              type="category"
              dataKey="label"
              width={70}
              tick={TICK}
              axisLine={{ stroke: "var(--input)" }}
              tickLine={false}
            />
            <Tooltip
              cursor={{ fill: "var(--muted)" }}
              content={({ active, payload }) => {
                const row = payload?.[0]?.payload as (typeof rows)[number] | undefined;
                if (!active || !row) return null;
                return (
                  <TooltipBox
                    title={`${row.label}: ${formatInteger(row.rows)} linhas`}
                    rows={row.years.map((y) => [String(y.year), formatInteger(y.rows)])}
                  />
                );
              }}
            />
            <Bar
              dataKey="rows"
              fill="var(--chart-1)"
              maxBarSize={20}
              isAnimationActive={false}
              radius={[0, 4, 4, 0]}
            >
              <LabelList
                dataKey="rows"
                position="right"
                fill="var(--foreground)"
                fontSize={12}
                formatter={(v) => formatInteger(Number(v))}
              />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <details className="mt-3 text-sm">
        <summary className="text-primary">Ver tabela por ano</summary>
        <Table className="mt-2">
          <TableHeader>
            <TableRow>
              <TableHead>Classe</TableHead>
              {data.years.map((y) => (
                <TableHead key={y} className="text-right">
                  {y}
                </TableHead>
              ))}
            </TableRow>
          </TableHeader>
          <TableBody>
            {rows.map((r) => (
              <TableRow key={r.label}>
                <TableCell>{r.label}</TableCell>
                {data.years.map((y) => (
                  <TableCell key={y} className="text-right tabular-nums">
                    {formatInteger(r.years.find((x) => x.year === y)?.rows ?? 0)}
                  </TableCell>
                ))}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </details>
    </>
  );
}

type Category = Overview["categories"][number];

export function GfsChart({ rows }: { rows: Category[] }) {
  const total = rows.reduce((sum, r) => sum + r.value_brl, 0);
  const bar = (label: string, title: string, items: Category[]) => {
    const value = items.reduce((sum, r) => sum + r.value_brl, 0);
    const open = items.reduce((sum, r) => sum + r.open_value_brl, 0);
    // The value goes on the last visible segment: a segment of zero width shows no label.
    const labels = open > 0 ? { openLabel: value } : { settledLabel: value };
    return { label, title, value, open, settled: value - open, ...labels };
  };
  const bars = rows.slice(0, TOP).map((r) => bar(`${r.gfs} ${r.name}`, `${r.gfs} ${r.name}`, [r]));
  const rest = rows.slice(TOP);
  if (rest.length > 0) {
    bars.push(bar(`Outras ${rest.length} categorias`, `Outras ${rest.length} categorias`, rest));
  }
  return (
    <>
      <div className="mb-2 flex flex-wrap gap-4 text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5">
          <span className="size-3 rounded-sm bg-chart-1" /> Sem dúvida registrada
        </span>
        <span className="flex items-center gap-1.5">
          <span className="size-3 rounded-sm bg-chart-2" /> Regra com alternativa em aberto
        </span>
      </div>
      <div style={{ height: bars.length * 34 + 30 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={bars} layout="vertical" margin={{ left: 0, right: 90 }}>
            <CartesianGrid horizontal={false} stroke="var(--border)" />
            <XAxis
              type="number"
              tick={TICK}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v: number) => (v === 0 ? "0" : `${formatInteger(v / 1e9)} bi`)}
            />
            <YAxis
              type="category"
              dataKey="label"
              width={210}
              tick={TICK}
              axisLine={{ stroke: "var(--input)" }}
              tickLine={false}
              tickFormatter={(v: string) => (v.length > 32 ? `${v.slice(0, 31)}…` : v)}
            />
            <Tooltip
              cursor={{ fill: "var(--muted)" }}
              content={({ active, payload }) => {
                const row = payload?.[0]?.payload as (typeof bars)[number] | undefined;
                if (!active || !row) return null;
                return (
                  <TooltipBox
                    title={row.title}
                    rows={[
                      ["sem dúvida registrada", formatBRLShort(row.settled), "var(--chart-1)"],
                      ["com alternativa em aberto", formatBRLShort(row.open), "var(--chart-2)"],
                      ["do total", formatPercent(row.value / total)],
                    ]}
                  />
                );
              }}
            />
            <Bar
              dataKey="settled"
              stackId="v"
              fill="var(--chart-1)"
              stroke="var(--card)"
              strokeWidth={1}
              maxBarSize={20}
              isAnimationActive={false}
            >
              <LabelList
                dataKey="settledLabel"
                position="right"
                fill="var(--foreground)"
                fontSize={12}
                formatter={(v) => (v == null ? "" : formatBRLShort(Number(v)))}
              />
            </Bar>
            <Bar
              dataKey="open"
              stackId="v"
              fill="var(--chart-2)"
              stroke="var(--card)"
              strokeWidth={1}
              maxBarSize={20}
              isAnimationActive={false}
            >
              <LabelList
                dataKey="openLabel"
                position="right"
                fill="var(--foreground)"
                fontSize={12}
                formatter={(v) => (v == null ? "" : formatBRLShort(Number(v)))}
              />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <details className="mt-3 text-sm">
        <summary className="text-primary">Ver as {rows.length} categorias em tabela</summary>
        <div className="mt-2 max-h-96 overflow-y-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>GFS</TableHead>
                <TableHead>Categoria</TableHead>
                <TableHead className="text-right">Códigos</TableHead>
                <TableHead className="text-right">Valor</TableHead>
                <TableHead className="text-right">Com alternativa</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {rows.map((r) => (
                <TableRow key={r.gfs}>
                  <TableCell className="tabular-nums">{r.gfs}</TableCell>
                  <TableCell>{r.name}</TableCell>
                  <TableCell className="text-right tabular-nums">
                    {formatInteger(r.codes)}
                  </TableCell>
                  <TableCell className="text-right whitespace-nowrap tabular-nums">
                    {formatBRL(r.value_brl)}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">
                    {formatPercent(r.value_brl ? r.open_value_brl / r.value_brl : 0)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </details>
    </>
  );
}
