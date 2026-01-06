import { create } from "zustand";
import type { AnswerValue, QuestionPublic, SubmitAttemptResponse } from "./types";

export type QuizState = {
  level: 1 | 2 | 3 | null;
  category: "defense" | "offense" | "inbound" | null;
  startedAtMs: number | null;
  questions: QuestionPublic[];
  index: number;
  answers: Record<string, AnswerValue>;
  revealed: Record<string, boolean>; // question_id -> revealed
  result: SubmitAttemptResponse["result"] | null;

  start: (level: 1 | 2 | 3, questions: QuestionPublic[], category?: QuizState["category"]) => void;
  answer: (questionId: string, value: AnswerValue) => void;
  reveal: (questionId: string) => void;
  next: () => void;
  prev: () => void;
  finish: (result: SubmitAttemptResponse["result"]) => void;
  reset: () => void;
};

export const useQuizStore = create<QuizState>((set, get) => ({
  level: null,
  category: null,
  startedAtMs: null,
  questions: [],
  index: 0,
  answers: {},
  revealed: {},
  result: null,

  start: (level, questions, category) =>
    set({
      level,
      category: category ?? null,
      questions,
      index: 0,
      answers: {},
      revealed: {},
      startedAtMs: Date.now(),
      result: null,
    }),

  answer: (questionId, value) =>
    set((s) => ({ answers: { ...s.answers, [questionId]: value } })),

  reveal: (questionId) =>
    set((s) => ({ revealed: { ...s.revealed, [questionId]: true } })),

  next: () => {
    const s = get();
    const nextIndex = Math.min(s.index + 1, s.questions.length - 1);
    set({ index: nextIndex });
  },

  prev: () => {
    const s = get();
    const prevIndex = Math.max(s.index - 1, 0);
    set({ index: prevIndex });
  },

  finish: (result) => set({ result }),

  reset: () =>
    set({
      level: null,
      category: null,
      startedAtMs: null,
      questions: [],
      index: 0,
      answers: {},
      revealed: {},
      result: null,
    }),
}));
