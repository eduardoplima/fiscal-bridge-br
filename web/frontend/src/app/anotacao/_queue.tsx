"use client";

import Link from "next/link";
import { parseAsStringLiteral, useQueryState } from "nuqs";

import { CategoryGuide } from "@/components/annotation/category-guide";
import { Loaded, Notice, PageTitle, StatCard } from "@/components/app/page-parts";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useQueue, useScheme } from "@/hooks/use-annotation";
import { formatInteger } from "@/lib/format";

const TABS = ["pendentes", "concluidos", "todos"] as const;
/** The first items test the categories before the rest is annotated. */
const PILOT = 30;

export function AnnotationQueue() {
  const [tab, setTab] = useQueryState("aba", parseAsStringLiteral(TABS).withDefault("pendentes"));
  const queue = useQueue();
  const scheme = useScheme();
  return (
    <>
      <PageTitle title="Anotação de empenhos">
        O texto do empenho descreve mão de obra? Elemento, valor e município ficam de fora para não
        influenciar a resposta. O rótulo descreve o texto: ele não afirma erro nem despesa de
        pessoal.
      </PageTitle>
      <Loaded query={scheme}>{(s) => <CategoryGuide scheme={s} />}</Loaded>
      <Loaded query={queue}>
        {(data) => {
          if (data.total === 0) {
            return (
              <Notice>
                Não há itens. Gere-os com <code>python3 scripts/annotation_sample.py items</code>.
              </Notice>
            );
          }
          const rows = data.items.filter(
            (i) => tab === "todos" || (i.object !== null) === (tab === "concluidos"),
          );
          return (
            <>
              <div className="flex flex-wrap items-center gap-4">
                <StatCard label="Pendentes" value={formatInteger(data.total - data.done)} />
                <StatCard label="Concluídos" value={formatInteger(data.done)} />
                <StatCard
                  label="Rodada-piloto"
                  value={`${Math.min(data.done, PILOT)} de ${Math.min(PILOT, data.total)}`}
                />
                {data.next_pending !== null ? (
                  <Link
                    href={`/anotacao/${data.next_pending}`}
                    className={buttonVariants({ size: "lg" })}
                  >
                    {data.done === 0 ? "Começar" : "Continuar"}
                  </Link>
                ) : null}
              </div>

              {data.done >= PILOT && data.done < data.total ? (
                <Notice>
                  A rodada-piloto terminou. Antes de seguir, veja se as categorias funcionaram:
                  mudá-las depois exige rever o que já foi anotado.
                </Notice>
              ) : null}

              <Tabs value={tab} onValueChange={(v) => setTab(v as (typeof TABS)[number])}>
                <TabsList>
                  <TabsTrigger value="pendentes">Pendentes</TabsTrigger>
                  <TabsTrigger value="concluidos">Concluídos</TabsTrigger>
                  <TabsTrigger value="todos">Todos</TabsTrigger>
                </TabsList>
              </Tabs>

              <div className="overflow-x-auto rounded-md border bg-card">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead className="w-16 text-right">Item</TableHead>
                      <TableHead>Texto</TableHead>
                      <TableHead className="w-56">Rótulo</TableHead>
                      <TableHead className="w-24" />
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rows.length === 0 ? (
                      <TableRow>
                        <TableCell colSpan={4} className="text-center text-muted-foreground">
                          Nada por aqui.
                        </TableCell>
                      </TableRow>
                    ) : null}
                    {rows.map((i) => (
                      <TableRow key={i.item}>
                        <TableCell className="text-right tabular-nums">{i.item}</TableCell>
                        <TableCell className="min-w-64 text-sm break-words whitespace-normal">
                          {i.excerpt}
                        </TableCell>
                        <TableCell>
                          {i.object ? (
                            <div className="flex flex-wrap gap-1">
                              <Badge>{i.object}</Badge>
                              {i.activity ? <Badge variant="secondary">{i.activity}</Badge> : null}
                            </div>
                          ) : (
                            <span className="text-muted-foreground">—</span>
                          )}
                        </TableCell>
                        <TableCell>
                          <Link
                            href={`/anotacao/${i.item}`}
                            aria-label={`${i.object ? "Rever" : "Anotar"} o item ${i.item}`}
                            className="text-sm font-medium text-primary hover:underline"
                          >
                            {i.object ? "Rever" : "Anotar"}
                          </Link>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </>
          );
        }}
      </Loaded>
    </>
  );
}
