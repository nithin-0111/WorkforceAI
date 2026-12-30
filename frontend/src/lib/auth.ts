export type AuthUser = {
  id: number;
  email: string;
  role: "ADMIN" | "HR" | "MANAGER" | "EMPLOYEE";
  is_active: boolean;
  employee_id: number | null;
};

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "");

export function authUrl(path: string): string {
  if (!apiBase) throw new Error("NEXT_PUBLIC_API_BASE_URL is not configured.");
  return `${apiBase}${path}`;
}

export async function getCsrfToken(): Promise<string> {
  const response = await fetch(authUrl("/auth/csrf"), { credentials: "include", cache: "no-store" });
  if (!response.ok) throw new Error("Could not start a secure session. Please try again.");
  const body: { csrf_token: string } = await response.json();
  return body.csrf_token;
}

export async function getCurrentUser(): Promise<AuthUser | null> {
  const response = await fetch(authUrl("/auth/me"), { credentials: "include", cache: "no-store" });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error("The authentication service is unavailable.");
  return response.json();
}

export async function logout(): Promise<void> {
  const csrfToken = await getCsrfToken();
  const response = await fetch(authUrl("/auth/logout"), {
    method: "POST",
    credentials: "include",
    headers: { "X-CSRF-Token": csrfToken },
  });
  if (!response.ok) throw new Error("Could not sign out. Please try again.");
}
