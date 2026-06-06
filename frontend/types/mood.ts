export interface MoodCheckInInput {
  mood: number; // 1-10
  notes?: string;
}

export interface MoodResponse {
  id: string;
  user_id: string;
  mood: number;
  notes: string | null;
  created_at: string;
}

export interface MoodHistory {
  total_entries: number;
  average_mood: number;
  last_7_day_average: number | null;
  entries: MoodResponse[];
}

export interface MoodStats {
  total_entries: number;
  average_mood: number;
  last_7_day_average: number | null;
  today_mood: MoodResponse | null;
}

// Backward compatibility
export type MoodEntryInput = MoodCheckInInput;
export type MoodEntry = MoodResponse;
