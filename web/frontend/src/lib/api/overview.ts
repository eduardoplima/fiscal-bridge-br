import { apiClient } from "@/lib/api-client";
import { overviewSchema } from "@/schemas/overview";

export async function getOverview(years: number[]) {
  const { data } = await apiClient.get("/api/v1/overview", { params: { year: years } });
  return overviewSchema.parse(data);
}
