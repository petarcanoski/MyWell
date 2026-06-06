export interface Badge {
  id: string;
  title: string;
  description: string;
  icon: string;
  unlocked: boolean;
}

export interface UserProgress {
  xp: number;
  level: number;
  streak_days: number;
  xp_to_next_level: number;
  progress_percent: number;
  badges: Badge[];
}

export interface DailyChallenge {
  id: string;
  title: string;
  description: string;
  xp_reward: number;
  date: string;
  completed: boolean;
}

export type GamificationAction =
  | "daily_login"
  | "mood_checkin"
  | "stress_assessment"
  | "habit_checkin"
  | "challenge_complete";

export interface AwardXpResponse {
  awarded_xp: number;
  total_xp: number;
  level: number;
  newly_unlocked_badges: Badge[];
  message: string;
}

