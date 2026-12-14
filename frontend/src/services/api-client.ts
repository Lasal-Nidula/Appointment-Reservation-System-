import axios, { type AxiosError } from "axios";

import { ApiError, type ApiErrorEnvelope } from "@/lib/api-error";
import { authToken } from "@/lib/auth-token";
import { env } from "@/lib/env";

/**
 * Single Axios instance for the whole application.
 * Feature modules call domain services; they never create their own clients.
 */
export const apiClient = axios.create({
  baseURL: env.apiBaseUrl,
  timeout: 15_000,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config) => {
  const token = authToken.getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorEnvelope>) => {
    if (!axios.isAxiosError(error)) {
      return Promise.reject(error);
    }

    const payload = error.response?.data?.error;
    return Promise.reject(
      new ApiError(payload?.message ?? error.message ?? "Network request failed", {
        status: error.response?.status,
        code: payload?.code ?? "network_error",
        details: payload?.details,
        requestId: payload?.request_id,
      }),
    );
  },
);
