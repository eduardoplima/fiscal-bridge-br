import axios, { AxiosError } from "axios";

export const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8020",
  paramsSerializer: { indexes: null }, // year=2023&year=2024, as FastAPI expects
});

export function messageForError(error: unknown): string {
  if (error instanceof AxiosError) {
    if (error.code === "ERR_NETWORK") {
      return "A API não respondeu. Confira se ela está no ar (web/start.sh).";
    }
    if (error.response?.status === 404) return "Item não encontrado.";
    if (error.response?.status === 422) return "Dados inválidos. Confira os campos.";
    if (error.response) return "A API falhou. O motivo está no terminal em que ela roda.";
  }
  return "A resposta da API veio em um formato inesperado.";
}
