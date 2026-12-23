import { apiClient } from "@/lib/api-client";
import { categoriesSchema, codeSearchSchema, tablesSchema } from "@/schemas/dictionary";

export type CodeSearchParams = {
  kind: string;
  q: string;
  changed: boolean;
  limit: number;
  offset: number;
};

export async function getTables() {
  return tablesSchema.parse((await apiClient.get("/api/v1/dictionary/tables")).data);
}

export async function searchCodes(params: CodeSearchParams) {
  return codeSearchSchema.parse((await apiClient.get("/api/v1/dictionary/codes", { params })).data);
}

export async function getCategories() {
  return categoriesSchema.parse((await apiClient.get("/api/v1/dictionary/categories")).data);
}
