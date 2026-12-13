import { BACKEND_URL } from "../../lib/api";
import type { QuestionType } from "./types";
import { IS_DEMO } from "../demo/mode";
import { revealDemoQuestion } from "../demo/data";

export type RevealResponse = {
  question_id: string;
  correct_answer: string | boolean;
  explanation?: string;
  type: QuestionType;
  choices?: string[];
  play_name?: string;
};

export async function revealQuestion(questionId: string): Promise<RevealResponse> {
  if (IS_DEMO) return revealDemoQuestion(questionId);
  const res = await fetch(`${BACKEND_URL}/api/questions/reveal`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question_id: questionId }),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || "Erreur"}`);
  }
  return (await res.json()) as RevealResponse;
}
