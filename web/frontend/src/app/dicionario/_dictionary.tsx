"use client";

import { parseAsStringLiteral, useQueryState } from "nuqs";

import { PageTitle } from "@/components/app/page-parts";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { CategoriesTab } from "./_categories-tab";
import { CodesTab } from "./_codes-tab";
import { TablesTab } from "./_tables-tab";

const TABS = ["tabelas", "codigos", "categorias"] as const;

export function Dictionary() {
  const [tab, setTab] = useQueryState("aba", parseAsStringLiteral(TABS).withDefault("tabelas"));
  return (
    <>
      <PageTitle title="Dicionário de dados">
        O que cada tabela e cada código significa, e de onde veio a definição.
      </PageTitle>
      <Tabs value={tab} onValueChange={(v) => setTab(v as (typeof TABS)[number])}>
        <TabsList>
          <TabsTrigger value="tabelas">Tabelas e campos</TabsTrigger>
          <TabsTrigger value="codigos">Códigos oficiais</TabsTrigger>
          <TabsTrigger value="categorias">Categorias GFS</TabsTrigger>
        </TabsList>
        <TabsContent value="tabelas">
          <TablesTab />
        </TabsContent>
        <TabsContent value="codigos">
          <CodesTab />
        </TabsContent>
        <TabsContent value="categorias">
          <CategoriesTab />
        </TabsContent>
      </Tabs>
    </>
  );
}
