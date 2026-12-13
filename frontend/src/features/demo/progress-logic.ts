import type { LearningPathResponse, LearningStep } from "../path/api";
import type { ProgressOverview } from "../progress/api";
import type { QuizAttempt } from "../progress/history";
import type { QuizCategory, SubmitAttemptBody, SubmitAttemptResponse } from "../quiz/types";
import { getDemoPlays, scoreDemoQuiz } from "./data.ts";

export type DemoAttempt = QuizAttempt & { category?: QuizCategory; total: number };

function badgesFor(attempts: DemoAttempt[]): string[] {
  const passed = attempts.filter((a) => a.score / a.total >= 0.7);
  const badges = [3, 10, 20]
    .filter((threshold) => passed.length >= threshold)
    .map((threshold) => `Victoires x${threshold}`);
  const categories: [QuizCategory, string][] = [
    ["defense", "Boss Défense"],
    ["offense", "Boss Attaque"],
    ["inbound", "Boss Remises"],
  ];
  for (const [category, badge] of categories) {
    if (passed.filter((a) => a.level === 3 && a.category === category).length >= 2) badges.push(badge);
  }
  return badges;
}

export function recordDemoAttempt(
  body: SubmitAttemptBody,
  attempts: DemoAttempt[],
): { attempts: DemoAttempt[]; response: SubmitAttemptResponse } {
  const scored = scoreDemoQuiz(body.question_ids, body.answers, body.duration_sec);
  const oldBadges = badgesFor(attempts);
  const previous = attempts[0];
  const result = scored.result;
  const streak = result.score / result.total >= 0.7 ? (previous?.streak_after ?? 0) + 1 : 0;
  const attempt: DemoAttempt = {
    _id: `${Date.now()}-${Math.random().toString(36).slice(2)}`,
    user_id: "demo",
    level: body.level,
    category: body.category,
    created_at: new Date().toISOString(),
    score: result.score,
    total: result.total,
    duration_sec: body.duration_sec,
    streak_after: streak,
    question_ids: body.question_ids,
  };
  const updated = [attempt, ...attempts];
  return {
    attempts: updated,
    response: { result: { ...result, streak, new_badges: badgesFor(updated).filter((b) => !oldBadges.includes(b)) } },
  };
}

export function calculateDemoOverview(attempts: DemoAttempt[]): ProgressOverview {
  const count = attempts.length;
  const meanScore = (items: DemoAttempt[]) =>
    items.length ? items.reduce((sum, a) => sum + (a.score / a.total) * 10, 0) / items.length : 0;
  const levelStats = (level: number) => {
    const items = attempts.filter((a) => a.level === level);
    const total = items.reduce((sum, a) => sum + a.total, 0);
    return {
      attempts: items.length,
      avg_score: meanScore(items),
      accuracy: total ? items.reduce((sum, a) => sum + a.score, 0) / total : 0,
    };
  };
  return {
    user_id: "demo",
    badges: badgesFor(attempts),
    streak: {
      current: attempts[0]?.streak_after ?? 0,
      best: Math.max(0, ...attempts.map((a) => a.streak_after)),
    },
    stats: {
      attempts: count,
      avg_score: meanScore(attempts),
      best_score: Math.max(0, ...attempts.map((a) => (a.score / a.total) * 10)),
      avg_time_sec: count ? attempts.reduce((sum, a) => sum + a.duration_sec, 0) / count : 0,
      total_questions: attempts.reduce((sum, a) => sum + a.total, 0),
      by_level: { "1": levelStats(1), "2": levelStats(2), "3": levelStats(3) },
    },
  };
}

export function calculateDemoPath(attempts: DemoAttempt[]): LearningPathResponse {
  if (!attempts.length) {
    const play = getDemoPlays().find((item) => item.name === "Repli défensif");
    if (!play) throw new Error("Fiche de repli défensif introuvable");
    return {
      user_id: "demo",
      current_level: 1,
      next_steps: [
        { type: "learn", title: "Mission 1 : apprends le repli défensif", reason: "Commence par un essentiel.", play_id: play._id },
        { type: "quiz", title: "Mission 2 : quiz Rookie (mix)", reason: "Teste tes connaissances.", level: 1, mode: "mixed" },
      ],
    };
  }
  const overview = calculateDemoOverview(attempts);
  const level1 = overview.stats.by_level["1"];
  const level2 = overview.stats.by_level["2"];
  let level: 1 | 2 | 3 = 1;
  if (level1.attempts >= 2 && level1.accuracy >= 0.8) level = 2;
  if (level2.attempts >= 2 && level2.accuracy >= 0.8) level = 3;
  const categories: QuizCategory[] = ["defense", "offense", "inbound"];
  const attempted = categories.filter((category) => attempts.some((a) => a.category === category));
  const average = (category: QuizCategory) => {
    const items = attempts.filter((a) => a.category === category).slice(0, 5);
    return items.reduce((sum, a) => sum + a.score / a.total, 0) / items.length;
  };
  const focus = attempted.sort((a, b) => average(a) - average(b))[0] ?? "defense";
  const focusLevel = level === 3 && attempted.includes(focus) && average(focus) < 0.6 ? 2 : level;
  const plays = getDemoPlays(focus);
  const play = plays[Math.floor(Math.random() * plays.length)];
  if (!play) throw new Error("Aucune fiche disponible pour le parcours");
  const label = { defense: "Défense", offense: "Attaque", inbound: "Remises" }[focus];
  const steps: LearningStep[] = [
    { type: "learn", title: `Mission : revois ${play.name}`, reason: `Travaille le thème ${label}.`, play_id: play._id },
    { type: "quiz", title: `Mission : quiz ${label} (niveau ${focusLevel})`, reason: "Réponds aux questions, puis découvre la correction à la fin.", level: focusLevel, category: focus, mode: "theme" },
  ];
  return { user_id: "demo", current_level: level, next_steps: steps };
}
