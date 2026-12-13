import { apiGet } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";
import { getDemoAttempts } from "../demo/progress";

export type QuizAttempt = {
  _id: string;
  user_id: string;
  level: number;
  created_at: string;
  score: number;
  duration_sec: number;
  streak_after: number;
  question_ids: string[];
};

export async function getQuizAttempts(userId: string, limit = 50) {
  if (IS_DEMO) return getDemoAttempts(limit);
  const qs = new URLSearchParams({ user_id: userId, limit: String(limit) });
  return apiGet<{ attempts: QuizAttempt[] }>(`/api/quiz-attempts?${qs.toString()}`);
}
