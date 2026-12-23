import { apiClient } from "@/lib/api-client";
import {
  codeIssuesSchema,
  type DecisionInput,
  decisionSchema,
  openRulesSchema,
  paidExpenditureSchema,
} from "@/schemas/divergences";

export async function getOpenRules() {
  return openRulesSchema.parse((await apiClient.get("/api/v1/divergences/rules")).data);
}

export async function postDecision(input: DecisionInput) {
  return decisionSchema.parse((await apiClient.post("/api/v1/divergences/decisions", input)).data);
}

export async function getPaidExpenditure() {
  const { data } = await apiClient.get("/api/v1/divergences/paid-expenditure");
  return paidExpenditureSchema.parse(data);
}

export async function getCodeIssues() {
  return codeIssuesSchema.parse((await apiClient.get("/api/v1/divergences/codes")).data);
}
