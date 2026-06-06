import { apiClient } from "@/services/api-client";
import type { HabitCheckInInput, HabitEntry, HabitHistory, HabitStats } from "@/types/habit";

export function createHabitCheckIn(token: string, payload: HabitCheckInInput): Promise<HabitEntry> {
  return apiClient<HabitEntry>("/api/v1/habits/check-in", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function getTodayHabitCheckIn(token: string): Promise<HabitEntry | null> {
  return apiClient<HabitEntry | null>("/api/v1/habits/today", {
    method: "GET",
    token,
  });
}

export function getHabitHistory(token: string, days: number = 30): Promise<HabitHistory> {
  return apiClient<HabitHistory>(`/api/v1/habits/history?days=${days}`, {
    method: "GET",
    token,
  });
}

export function getHabitStats(token: string): Promise<HabitStats> {
  return apiClient<HabitStats>("/api/v1/habits/stats", {
    method: "GET",
    token,
  });
}

