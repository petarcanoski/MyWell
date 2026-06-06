export interface StressQuestion {
  id: string;
  prompt: string;
}

export interface StressAssessmentInput {
  answers: number[];
}

export interface StressAssessmentResult {
  id: string;
  user_id: string;
  score: number;
  max_score: number;
  percentage: number;
  level: "low" | "moderate" | "high";
  recommendation: string;
  actions: string[];
  created_at: string;
}

export interface StressHistory {
  total_assessments: number;
  average_score: number;
  latest_level: "low" | "moderate" | "high" | null;
  entries: StressAssessmentResult[];
}

