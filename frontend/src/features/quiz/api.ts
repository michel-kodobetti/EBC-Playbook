import { apiGet, BACKEND_URL } from "../../lib/api";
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
  const qs = new URLSearchParams({ level: String(level) });
  if (category) qs.set("category", category);
  if (mode) qs.set("mode", mode);
  return apiGet<GenerateQuizResponse>(`/api/quizzes/generate?${qs.toString()}`);
}

export async function submitAttempt(body: SubmitAttemptBody) {
  const res = await fetch(`${BACKEND_URL}/api/quiz-attempts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || "Erreur"}`);
  }
  return (await res.json()) as SubmitAttemptResponse;
}
