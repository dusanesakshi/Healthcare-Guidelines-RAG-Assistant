
import axios from "axios";
import type { QARequest, QAResponse } from "../types/api";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const askQuestion = async (
  payload: QARequest
): Promise<QAResponse> => {
  const response = await api.post<QAResponse>(
    "/qa",
    payload
  );

  return response.data;
};

export const checkBackendHealth = async (): Promise<boolean> => {
  try {
    await api.get("/openapi.json", { timeout: 5000 });
    return true;
  } catch {
    return false;
  }
};
