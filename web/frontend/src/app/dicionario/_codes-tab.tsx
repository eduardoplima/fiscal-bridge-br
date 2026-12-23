"use client";

import { useDeferredValue, useState } from "react";

import { Chip, Loaded } from "@/components/app/page-parts";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useCodeSearch } from "@/hooks/use-dictionary";
import { formatInteger, formatYears, KIND } from "@/lib/format";
import { cn } from "@/lib/utils";

const PAGE = 50;
const KINDS = [
  ["", "Todos"],
  ["account", "Contas (PCASP)"],
  ["revenue", "Natureza da receita"],
  ["expenditure", "Natureza da despesa"],
] as const;

export function CodesTab() {
  const [filter, setFilter] = useState({ kind: "", q: "", changed: false, offset: 0 });
  const deferred = useDeferredValue(filter);
  const query = useCodeSearch({ ...deferred, limit: PAGE });
  const change = (part: Partial<typeof filter>) =>
    setFilter((old) => ({ ...old, offset: 0, ...part }));

  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted-foreground">
        Títulos copiados do leiaute oficial da MSC de cada ano.
      </p>
      <div className="flex flex-wrap items-center gap-2">
        <Input
          type="search"
          aria-label="Buscar por código ou título"
          placeholder="Código ou parte do título"
          className="w-80"
          maxLength={100}
          value={filter.q}
          onChange={(e) => change({ q: e.target.value })}
        />
        {KINDS.map(([value, label]) => (
          <Chip key={value} active={filter.kind === value} onClick={() => change({ kind: value })}>
            {label}
          </Chip>
        ))}
        <Chip active={filter.changed} onClick={() => change({ changed: !filter.changed })}>
          Só os que mudaram de título
        </Chip>
      </div>
      <Loaded query={query}>
        {(data) => (
          <div className={cn("rounded-lg border bg-card", query.isPlaceholderData && "opacity-60")}>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Código</TableHead>
                  <TableHead>Tipo</TableHead>
                  <TableHead>Título e anos</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map((c) => (
                  <TableRow key={`${c.type}-${c.code}`}>
                    <TableCell className="align-top font-mono">{c.code}</TableCell>
                    <TableCell className="align-top">{KIND[c.type]}</TableCell>
                    <TableCell>
                      {c.titles.map((t) => (
                        <div key={t.years[0]}>
                          {t.title}{" "}
                          <span className="text-xs text-muted-foreground">
                            {formatYears(t.years)}
                          </span>
                        </div>
                      ))}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <div className="flex flex-wrap items-center justify-between gap-2 border-t px-4 py-3 text-sm">
              <span className="text-muted-foreground">
                {data.total === 0
                  ? "Nenhum código encontrado."
                  : `${formatInteger(filter.offset + 1)} a ${formatInteger(Math.min(filter.offset + PAGE, data.total))} de ${formatInteger(data.total)}`}
              </span>
              <div className="flex gap-2">
                <Button
                  size="sm"
                  variant="outline"
                  disabled={filter.offset === 0}
                  onClick={() => change({ offset: filter.offset - PAGE })}
                >
                  Anterior
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  disabled={filter.offset + PAGE >= data.total}
                  onClick={() => change({ offset: filter.offset + PAGE })}
                >
                  Próxima
                </Button>
              </div>
            </div>
          </div>
        )}
      </Loaded>
    </div>
  );
}
