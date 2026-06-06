export interface HabitCheckInInput {
  date?: string;
  sleep_hours: number;
  water_glasses: number;
  activity_minutes: number;
  screen_time_minutes: number;
}

export interface HabitEntry {
  id: string;
  user_id: string;
  date: string;
  sleep_hours: number;
  water_glasses: number;
  activity_minutes: number;
  screen_time_minutes: number;
}

export interface HabitHistory {
  total_entries: number;
  average_sleep_hours: number;
  average_water_glasses: number;
  average_activity_minutes: number;
  average_screen_time_minutes: number;
  entries: HabitEntry[];
}

export interface HabitStats {
  total_entries: number;
  current_streak_days: number;
  longest_streak_days: number;
  latest_entry: HabitEntry | null;
}

