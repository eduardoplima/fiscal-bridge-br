"use client";

import { Loaded } from "@/components/app/page-parts";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useGfsCategories } from "@/hooks/use-dictionary";
import { formatBRLShort, formatInteger } from "@/lib/format";

export function CategoriesTab() {
  const query = useGfsCategories();
  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted-foreground">
        Categorias do codebook, com o nome em inglês do GFSM 2014. Códigos e valores vêm do
        mapeamento proposto, que ainda não foi validado.
      </p>
      <Loaded query={query}>
        {(rows) => (
          <div className="rounded-lg border bg-card">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>GFS</TableHead>
                  <TableHead>Nome</TableHead>
                  <TableHead>Resultado primário</TableHead>
                  <TableHead>Fonte</TableHead>
                  <TableHead className="text-right">Códigos</TableHead>
                  <TableHead className="text-right">Valor</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rows.map((c) => (
                  <TableRow key={c.gfs}>
                    <TableCell className="font-mono">{c.gfs}</TableCell>
                    <TableCell>{c.name}</TableCell>
                    <TableCell>{c.primary ? "Entra" : "Não entra"}</TableCell>
                    <TableCell className="text-xs text-muted-foreground">{c.source}</TableCell>
                    <TableCell className="text-right tabular-nums">
                      {formatInteger(c.codes)}
                    </TableCell>
                    <TableCell className="text-right whitespace-nowrap tabular-nums">
                      {formatBRLShort(c.value_brl)}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </Loaded>
    </div>
  );
}
