import { apiPost } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";
import { generateDemoQuiz } from "../demo/data";
import { saveDemoAttempt } from "../demo/progress";
import { prepareSessionQuiz, seenPrompts } from "./session-logic";
import { readQuizSession, writeQuizSession } from "./session";
import type {
  GenerateQuizResponse,
  SubmitAttemptBody,
  SubmitAttemptResponse,
  QuizCategory,
} from "./types";

export async function generateQuiz(
  level: 1 | 2 | 3,
  category?: QuizCategory,
  mode?: "theme"
) {
  const session = readQuizSession();
  const seen = seenPrompts(session, level);
  const result = IS_DEMO
    ? generateDemoQuiz(level, category, seen)
    : await apiPost<GenerateQuizResponse>("/api/quizzes/generate", { level, category, mode, seen });
  const prepared = prepareSessionQuiz(session, level, category ?? null, result.quiz.questions, !!result.cycle_restarted);
  writeQuizSession(prepared.session);
  return { ...result, quiz: { ...result.quiz, questions: prepared.questions } };
}

export async function submitAttempt(body: SubmitAttemptBody) {
  if (IS_DEMO) return saveDemoAttempt(body);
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
