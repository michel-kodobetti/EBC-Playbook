import { apiGet } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";
import { getDemoPath } from "../demo/progress";

export type LearningStep =
  | {
      type: "learn";
      title: string;
      reason: string;
      play_id: string;
    }
  | {
      type: "quiz";
      title: string;
      reason: string;
      level: 1 | 2 | 3;
      category?: "defense" | "offense" | "inbound";
      mode?: "mixed" | "theme";
    };

export type LearningPathResponse = {
  user_id: string;
  current_level: 1 | 2 | 3;
  next_steps: LearningStep[];
};

export async function getLearningPath(userId: string) {
  if (IS_DEMO) return getDemoPath();
  const qs = new URLSearchParams({ user_id: userId });
  return apiGet<LearningPathResponse>(`/api/learning-path?${qs.toString()}`);
}
