const DEFAULT_API_BASE_URL = "/api/v1";

function normalizeApiBaseUrl(value: string | undefined): string {
  const candidate = value?.trim() || DEFAULT_API_BASE_URL;
  return candidate.endsWith("/") ? candidate.slice(0, -1) : candidate;
}

/** Validated, typed runtime environment. */
export const env = {
  appName: "BookSync",
  apiBaseUrl: normalizeApiBaseUrl(import.meta.env.VITE_API_BASE_URL),
  isDevelopment: import.meta.env.DEV,
} as const;
