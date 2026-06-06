import { apiClient } from "@/services/api-client";
import type { StressAssessmentInput, StressAssessmentResult, StressHistory } from "@/types/stress";

export function assessStress(token: string, payload: StressAssessmentInput): Promise<StressAssessmentResult> {
  return apiClient<StressAssessmentResult>("/api/v1/stress/assess", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function getLatestStressAssessment(token: string): Promise<StressAssessmentResult | null> {
  return apiClient<StressAssessmentResult | null>("/api/v1/stress/latest", {
    method: "GET",
    token,
  });
}

export function getStressHistory(token: string, limit: number = 10): Promise<StressHistory> {
  return apiClient<StressHistory>(`/api/v1/stress/history?limit=${limit}`, {
    method: "GET",
    token,
  });
}

