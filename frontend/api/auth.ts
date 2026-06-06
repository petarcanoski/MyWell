import { apiClient } from "@/services/api-client";
import type { AuthLoginInput, AuthRegisterInput, AuthTokens, UserProfile } from "@/types/auth";

export function register(payload: AuthRegisterInput) {
  return apiClient<UserProfile>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function login(payload: AuthLoginInput) {
  return apiClient<AuthTokens>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function me(token: string) {
  return apiClient<UserProfile>("/api/v1/auth/me", {
    method: "GET",
    token,
  });
}

