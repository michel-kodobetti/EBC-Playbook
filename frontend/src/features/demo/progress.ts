import AsyncStorage from "@react-native-async-storage/async-storage";
import type { QuizAttempt } from "../progress/history";
import type { SubmitAttemptBody } from "../quiz/types";
import { calculateDemoOverview, calculateDemoPath, recordDemoAttempt } from "./progress-logic";
import type { DemoAttempt } from "./progress-logic";

const STORAGE_KEY = "ebc-demo-attempts-v1";

async function readAttempts(): Promise<DemoAttempt[]> {
  const saved = await AsyncStorage.getItem(STORAGE_KEY);
  if (saved === null) return [];
  const value: unknown = JSON.parse(saved);
  if (!Array.isArray(value) || !value.every((a) =>
    a && typeof a._id === "string" && [1, 2, 3].includes(a.level) &&
    typeof a.score === "number" && typeof a.total === "number" && a.total > 0 &&
    Number.isFinite(a.score) && a.score >= 0 && a.score <= a.total &&
    typeof a.duration_sec === "number" && Number.isFinite(a.duration_sec) &&
    typeof a.streak_after === "number" && Number.isFinite(a.streak_after) &&
    Array.isArray(a.question_ids) && a.question_ids.length === a.total
  )) throw new Error("Historique de démonstration invalide");
  return value;
}

export async function saveDemoAttempt(body: SubmitAttemptBody) {
  const recorded = recordDemoAttempt(body, await readAttempts());
  await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(recorded.attempts));
  return recorded.response;
}

export async function getDemoAttempts(limit: number): Promise<{ attempts: QuizAttempt[] }> {
  return { attempts: (await readAttempts()).slice(0, limit) };
}

export async function getDemoOverview() {
  return calculateDemoOverview(await readAttempts());
}

export async function getDemoPath() {
  return calculateDemoPath(await readAttempts());
}
