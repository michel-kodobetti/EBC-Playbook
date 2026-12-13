import { apiGet } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";
import { getDemoOverview } from "../demo/progress";

export type ProgressOverview = {
  user_id: string;
  badges: string[];
  streak: { current: number; best: number };
  stats: {
    attempts: number;
    avg_score: number;
    best_score: number;
    avg_time_sec: number;
    total_questions: number;
    by_level: Record<
      "1" | "2" | "3",
      { attempts: number; avg_score: number; accuracy: number }
    >;
  };
};

export async function getProgressOverview(userId: string) {
  if (IS_DEMO) return getDemoOverview();
  const qs = new URLSearchParams({ user_id: userId });
  return apiGet<ProgressOverview>(`/api/progress/overview?${qs.toString()}`);
}
