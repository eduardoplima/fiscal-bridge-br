"use client";

import { parseAsStringLiteral, useQueryState } from "nuqs";

import { PageTitle } from "@/components/app/page-parts";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { CodeIssuesTab } from "./_code-issues-tab";
import { PaidExpenditureTab } from "./_paid-expenditure-tab";
import { RulesTab } from "./_rules-tab";

const TABS = ["categoria", "rreo", "titulos"] as const;

export function Divergences() {
  const [tab, setTab] = useQueryState("aba", parseAsStringLiteral(TABS).withDefault("categoria"));
  return (
    <>
      <PageTitle title="Divergências">
        Códigos com mais de uma categoria GFS possível, diferenças entre a MSC e o RREO publicado, e
        códigos com problema de título.
      </PageTitle>
      <Tabs value={tab} onValueChange={(v) => setTab(v as (typeof TABS)[number])}>
        <TabsList>
          <TabsTrigger value="categoria">Categoria GFS</TabsTrigger>
          <TabsTrigger value="rreo">MSC × RREO</TabsTrigger>
          <TabsTrigger value="titulos">Títulos dos códigos</TabsTrigger>
        </TabsList>
        <TabsContent value="categoria">
          <RulesTab />
        </TabsContent>
        <TabsContent value="rreo">
          <PaidExpenditureTab />
        </TabsContent>
        <TabsContent value="titulos">
          <CodeIssuesTab />
        </TabsContent>
      </Tabs>
    </>
  );
}
