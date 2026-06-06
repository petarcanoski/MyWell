import { apiClient } from "@/services/api-client";
import type {
  AwardXpResponse,
  DailyChallenge,
  GamificationAction,
  UserProgress,
} from "@/types/gamification";

export function getUserProgress(token: string): Promise<UserProgress> {
  return apiClient<UserProgress>("/api/v1/gamification/progress", {
    method: "GET",
    token,
  });
}

export function getTodayChallenge(token: string): Promise<DailyChallenge> {
  return apiClient<DailyChallenge>("/api/v1/gamification/challenge/today", {
    method: "GET",
    token,
  });
}

export function awardXp(token: string, action: GamificationAction): Promise<AwardXpResponse> {
  return apiClient<AwardXpResponse>("/api/v1/gamification/award", {
    method: "POST",
    token,
    body: JSON.stringify({ action }),
  });
}

