import { apiClient } from "@/services/api-client";
import type {
  MoodCheckInInput,
  MoodResponse,
  MoodHistory,
  MoodStats,
  MoodEntry,
  MoodEntryInput,
} from "@/types/mood";

// Create new mood check-in
export function createMoodCheckIn(
  token: string,
  payload: MoodCheckInInput
): Promise<MoodResponse> {
  return apiClient<MoodResponse>("/api/v1/mood/check-in", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

// Get today's mood check-in
export function getTodayMood(
  token: string
): Promise<MoodResponse | null> {
  return apiClient<MoodResponse | null>("/api/v1/mood/today", {
    method: "GET",
    token,
  });
}

// Get mood history (last N days)
export function getMoodHistory(
  token: string,
  days: number = 30
): Promise<MoodHistory> {
  return apiClient<MoodHistory>(`/api/v1/mood/history?days=${days}`, {
    method: "GET",
    token,
  });
}

// Get mood statistics
export function getMoodStats(token: string): Promise<MoodStats> {
  return apiClient<MoodStats>("/api/v1/mood/stats", {
    method: "GET",
    token,
  });
}

// Backward compatibility
export function createMoodEntry(
  token: string,
  payload: MoodEntryInput
): Promise<MoodEntry> {
  return createMoodCheckIn(token, payload);
}
