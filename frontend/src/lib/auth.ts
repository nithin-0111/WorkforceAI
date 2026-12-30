export type AuthUser = {
  id: number;
  email: string;
  role: "ADMIN" | "HR" | "MANAGER" | "EMPLOYEE";
  is_active: boolean;
  employee_id: number | null;
};

export type Employee = {
  id: number;
  employee_number: string;
  first_name: string;
  last_name: string;
  email: string;
  job_title: string;
  department_id: number;
  department_name: string | null;
  hire_date: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  skills: { id: number; skill_name: string; years_experience: number }[];
};

export type Department = {
  id: number;
  name: string;
  description: string | null;
  is_active: boolean;
  employee_count: number;
};

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "");

export function authUrl(path: string): string {
  if (!apiBase) throw new Error("NEXT_PUBLIC_API_BASE_URL is not configured.");
  return `${apiBase}${path}`;
}

export async function apiGet<T>(
  path: string,
  options: { signal?: AbortSignal } = {},
): Promise<{ data: T; total: number | null }> {
  let response: Response;
  try {
    response = await fetch(authUrl(path), {
      credentials: "include",
      cache: "no-store",
      signal: options.signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError("Could not connect to the WorkforceAI API.", 0);
  }
  if (!response.ok) {
    let message = response.status === 403 ? "You do not have permission to view this information." : "The request could not be completed.";
    try {
      const body = await response.json() as { detail?: unknown };
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // Keep the status-specific message when the response is not JSON.
    }
    throw new ApiError(message, response.status);
  }
  return {
    data: await response.json() as T,
    total: response.headers.has("X-Total-Count") ? Number(response.headers.get("X-Total-Count")) : null,
  };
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
