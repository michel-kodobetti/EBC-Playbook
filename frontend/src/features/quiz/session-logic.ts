import type { QuestionPublic, QuizCategory } from "./types";

type Level = 1 | 2 | 3;
export type SeenQuestion = { level: Level; category: string | null; prompt: string };
export type PreviousQuiz = { level: Level; category: string | null; prompts: string[] };
export type QuizSession = { seen: SeenQuestion[]; previous: PreviousQuiz[] };

export function emptyQuizSession(): QuizSession {
  return { seen: [], previous: [] };
}

export function seenPrompts(session: QuizSession, level: Level): string[] {
  return session.seen.filter((item) => item.level === level).map((item) => item.prompt);
}

export function recordShownQuestion(
  session: QuizSession,
  level: Level,
  question: QuestionPublic,
  category: QuizCategory | null,
): QuizSession {
  if (session.seen.some((item) => item.level === level && item.prompt === question.prompt)) return session;
  return {
    ...session,
    seen: [...session.seen, { level, category: question.play_category ?? category, prompt: question.prompt }],
  };
}

export function prepareSessionQuiz(
  session: QuizSession,
  level: Level,
  category: QuizCategory | null,
  questions: QuestionPublic[],
  restarted: boolean,
): { session: QuizSession; questions: QuestionPublic[] } {
  const previous = session.previous.find((item) => item.level === level && item.category === category);
  const ordered = [...questions];
  if (ordered.length > 1 && previous?.prompts.length === ordered.length &&
      ordered.every((question, index) => question.prompt === previous.prompts[index])) {
    [ordered[0], ordered[1]] = [ordered[1], ordered[0]];
  }
  return {
    questions: ordered,
    session: {
      seen: restarted
        ? session.seen.filter((item) => item.level !== level || (category !== null && item.category !== category))
        : session.seen,
      previous: [
        ...session.previous.filter((item) => item.level !== level || item.category !== category),
        { level, category, prompts: ordered.map((question) => question.prompt) },
      ],
    },
  };
}
