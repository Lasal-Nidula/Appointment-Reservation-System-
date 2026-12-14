const ACCESS_TOKEN_KEY = "booksync.access_token";
const REFRESH_TOKEN_KEY = "booksync.refresh_token";

function read(key: string): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(key);
}

function write(key: string, value: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(key, value);
}

function remove(key: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(key);
}

/**
 * Token storage seam owned by Student 5. When the auth module (Student 2) is
 * connected, replace these helpers with the agreed cookie/token strategy.
 */
export const authToken = {
  getAccessToken: (): string | null => read(ACCESS_TOKEN_KEY),
  getRefreshToken: (): string | null => read(REFRESH_TOKEN_KEY),
  setTokens: (accessToken: string, refreshToken?: string): void => {
    write(ACCESS_TOKEN_KEY, accessToken);
    if (refreshToken) write(REFRESH_TOKEN_KEY, refreshToken);
  },
  clear: (): void => {
    remove(ACCESS_TOKEN_KEY);
    remove(REFRESH_TOKEN_KEY);
  },
};
