const AUTH_STORAGE_KEY = "authState";

/**
 * Read the JWT saved at login (see shared/store/authSlice.ts).
 */
export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    const saved = localStorage.getItem(AUTH_STORAGE_KEY);
    return saved ? JSON.parse(saved).token ?? null : null;
  } catch {
    return null;
  }
}

/**
 * fetch() that sends the logged-in user's token.
 * If the backend rejects the token (expired, or the account was deleted),
 * the saved login is cleared and the user is sent to the login page.
 */
export async function authFetch(input: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = getAuthToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(input, { ...init, headers });

  if (response.status === 401 && typeof window !== "undefined") {
    localStorage.removeItem(AUTH_STORAGE_KEY);
    window.location.href = "/login";
  }

  return response;
}
