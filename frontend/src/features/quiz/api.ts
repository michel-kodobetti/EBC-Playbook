import { apiGet, apiPost } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";
import { generateDemoQuiz, scoreDemoQuiz } from "../demo/data";
import type {
  GenerateQuizResponse,
  SubmitAttemptBody,
  SubmitAttemptResponse,
} from "./types";

export async function generateQuiz(
  level: 1 | 2 | 3,
  category?: string,
  mode?: "theme"
) {
  if (IS_DEMO) return generateDemoQuiz(level, category);
  const qs = new URLSearchParams({ level: String(level) });
  if (category) qs.set("category", category);
  if (mode) qs.set("mode", mode);
  return apiGet<GenerateQuizResponse>(`/api/quizzes/generate?${qs.toString()}`);
}

export async function submitAttempt(body: SubmitAttemptBody) {
  if (IS_DEMO) return scoreDemoQuiz(body.question_ids, body.answers, body.duration_sec);
  try {
    return await apiPost<SubmitAttemptResponse>("/api/quiz-attempts", body);
  } catch (error) {
    const message = error instanceof Error ? error.message : "";
    if (message.includes("Failed to fetch") || message.includes("Network") || message.includes("fetch")) {
      const { queueAttempt } = await import("./offline");
      await queueAttempt(body);
      throw new Error("Connexion indisponible: tentative mise en attente");
    }
    throw error;
  }
}
