import type { Play, PlayCategory } from "../playbook/types";
import type {
  AnswerIn,
  AnswerValue,
  GenerateQuizResponse,
  QuestionPublic,
  SubmitAttemptResponse,
} from "../quiz/types";
import { playbookData } from "./playbook-data.ts";

type DemoQuestion = QuestionPublic & { answer: AnswerValue };

const { plays, questions } = playbookData;

function findQuestion(id: string): DemoQuestion {
  const question = questions.find((item) => item._id === id);
  if (!question) throw new Error("Question de démonstration introuvable");
  return question;
}

export function getDemoPlays(category?: PlayCategory): Play[] {
  return category ? plays.filter((play) => play.category === category) : plays;
}

export function getDemoPlay(id: string): Play {
  const play = plays.find((item) => item._id === id);
  if (!play) throw new Error("Fiche de démonstration introuvable");
  return play;
}

export function generateDemoQuiz(level: 1 | 2 | 3, category?: string, seen: string[] = []): GenerateQuizResponse {
  if (![1, 2, 3].includes(level)) throw new Error("Niveau de démonstration inconnu");
  if (category && !["defense", "offense", "inbound"].includes(category)) {
    throw new Error("Thème de démonstration inconnu");
  }
  const eligible = questions.filter(
    (question) => question.level === level && (!category || question.play_category === category),
  );
  if (!eligible.length) throw new Error("Aucune question disponible pour ce quiz");
  const unique = [...new Map(eligible.map((question) => [question.prompt, question])).values()];
  const seenSet = new Set(seen);
  const unseen = unique.filter((question) => !seenSet.has(question.prompt));
  const cycleRestarted = unseen.length === 0;
  const selected = cycleRestarted ? unique : unseen;
  for (let i = selected.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [selected[i], selected[j]] = [selected[j], selected[i]];
  }
  return {
    cycle_restarted: cycleRestarted,
    quiz: {
      level,
      questions: selected.slice(0, 10).map(({ answer: _answer, ...question }) => question),
    },
  };
}

export function revealDemoQuestion(id: string) {
  const question = findQuestion(id);
  return {
    question_id: question._id,
    correct_answer: question.answer,
    explanation: question.explanation,
    type: question.type,
    choices: question.choices,
    play_name: question.play_name,
  };
}

export function scoreDemoQuiz(
  questionIds: string[],
  answers: AnswerIn[],
  durationSec: number,
): SubmitAttemptResponse {
  if (!questionIds.length || new Set(questionIds).size !== questionIds.length) {
    throw new Error("Questions de démonstration invalides");
  }
  const answersById = new Map(answers.map((answer) => [answer.question_id, answer.value]));
  const corrections = questionIds.map((id) => {
    const question = findQuestion(id);
    if (!answersById.has(id)) throw new Error("Une réponse est manquante");
    const value = answersById.get(id);
    const normalized = question.type === "mcq" && typeof value === "string" ? value.trim().toUpperCase() : value;
    return {
      question_id: id,
      correct: normalized === question.answer,
      correct_answer: question.answer,
      prompt: question.prompt,
      type: question.type,
      choices: question.choices,
      explanation: question.explanation,
      play_name: question.play_name,
    };
  });
  return {
    result: {
      score: corrections.filter((correction) => correction.correct).length,
      total: corrections.length,
      duration_sec: durationSec,
      streak: 0,
      new_badges: [],
      corrections,
    },
  };
}
