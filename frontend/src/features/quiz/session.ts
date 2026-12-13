import { Platform } from "react-native";
import { emptyQuizSession } from "./session-logic";
import type { PreviousQuiz, QuizSession, SeenQuestion } from "./session-logic";

const STORAGE_KEY = "ebc-quiz-session-v1";
let nativeSession = emptyQuizSession();

export function readQuizSession(): QuizSession {
  if (Platform.OS !== "web") return nativeSession;
  const saved = window.sessionStorage.getItem(STORAGE_KEY);
  if (saved === null) return emptyQuizSession();
  const value: unknown = JSON.parse(saved);
  if (!isQuizSession(value)) {
    throw new Error("Historique de session des quiz invalide");
  }
  return value;
}

function isEntry(value: unknown): value is { level: 1 | 2 | 3; category: string | null } {
  if (!value || typeof value !== "object" || !("level" in value) || !("category" in value) ||
      !(value.level === 1 || value.level === 2 || value.level === 3) ||
      !(value.category === null || typeof value.category === "string")) return false;
  return true;
}

function isSeenQuestion(value: unknown): value is SeenQuestion {
  return isEntry(value) && "prompt" in value && typeof value.prompt === "string";
}

function isPreviousQuiz(value: unknown): value is PreviousQuiz {
  return isEntry(value) && "prompts" in value && Array.isArray(value.prompts) &&
    value.prompts.every((item: unknown) => typeof item === "string");
}

function isQuizSession(value: unknown): value is QuizSession {
  return !!value && typeof value === "object" && "seen" in value && "previous" in value &&
    Array.isArray(value.seen) && Array.isArray(value.previous) &&
    value.seen.every(isSeenQuestion) && value.previous.every(isPreviousQuiz);
}

export function writeQuizSession(session: QuizSession): void {
  if (Platform.OS === "web") window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(session));
  else nativeSession = session;
}
