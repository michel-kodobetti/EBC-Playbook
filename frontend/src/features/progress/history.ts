import { apiGet } from "../../lib/api";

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
  const qs = new URLSearchParams({ user_id: userId, limit: String(limit) });
  return apiGet<{ attempts: QuizAttempt[] }>(`/api/quiz-attempts?${qs.toString()}`);
}
