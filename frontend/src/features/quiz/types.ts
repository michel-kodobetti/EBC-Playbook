export type QuestionType = "mcq" | "true_false";

export type QuestionPublic = {
  _id: string;
  level: number;
  type: QuestionType;
  play_id?: string;
  play_name: string;
  play_category?: string;
  prompt: string;
  choices?: string[];
  explanation?: string;
};

export type QuizPublic = {
  level: number;
  questions: QuestionPublic[];
};

export type GenerateQuizResponse = { quiz: QuizPublic; cycle_restarted?: boolean };

export type AnswerValue = string | boolean;

export type AnswerIn = {
  question_id: string;
  value: AnswerValue;
};

export type QuizCategory = "defense" | "offense" | "inbound";

export type SubmitAttemptBody = {
  user_id: string;
  level: number;
  category?: QuizCategory;
  question_ids: string[];
  answers: AnswerIn[];
  duration_sec: number;
};

export type Correction = {
  question_id: string;
  correct: boolean;
  correct_answer: AnswerValue;
  prompt: string;
  type: QuestionType;
  choices?: string[];
  explanation?: string;
  play_name?: string;
};

export type SubmitAttemptResponse = {
  result: {
    score: number;
    total: number;
    duration_sec: number;
    streak: number;
    new_badges: string[];
    corrections: Correction[];
  };
};
