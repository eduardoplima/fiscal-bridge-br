import { apiClient } from "@/lib/api-client";
import { itemSchema, type LabelInput, queueSchema, schemeSchema } from "@/schemas/annotation";

const URL = "/api/v1/annotation";

export async function getScheme() {
  return schemeSchema.parse((await apiClient.get(`${URL}/scheme`)).data);
}

export async function getQueue() {
  return queueSchema.parse((await apiClient.get(`${URL}/items`)).data);
}

export async function getItem(item: number) {
  return itemSchema.parse((await apiClient.get(`${URL}/items/${item}`)).data);
}

export async function postLabel(item: number, label: LabelInput) {
  return itemSchema.parse((await apiClient.post(`${URL}/items/${item}`, label)).data);
}
