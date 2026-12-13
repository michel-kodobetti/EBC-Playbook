const test = require("node:test");
const assert = require("node:assert/strict");
const {
  generateDemoQuiz,
  getDemoPlay,
  getDemoPlays,
  revealDemoQuestion,
  scoreDemoQuiz,
} = require("../src/features/demo/data.ts");
const {
  recordDemoAttempt,
  calculateDemoOverview,
  calculateDemoPath,
} = require("../src/features/demo/progress-logic.ts");
const { illustratedQuestions, illustratedPlays, getQuestionIllustrationId } = require("../src/features/quiz/illustration-map.ts");
const { formatPlayerNotation } = require("../src/features/playbook/player-notation.ts");
const { playbookData } = require("../src/features/demo/playbook-data.ts");
const { colors } = require("../src/theme/colors.ts");
const { emptyQuizSession, seenPrompts, recordShownQuestion, prepareSessionQuiz } = require("../src/features/quiz/session-logic.ts");

function contrast(first, second) {
  const luminance = (hex) => {
    const components = hex.match(/[0-9a-f]{2}/gi).map((part) => parseInt(part, 16) / 255);
    const linear = components.map((value) =>
      value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
    );
    return linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722;
  };
  const values = [luminance(first), luminance(second)].sort((a, b) => b - a);
  return (values[0] + 0.05) / (values[1] + 0.05);
}

test("le menu sélectionné et les libellés restent lisibles", () => {
  assert.ok(contrast(colors.bg, colors.primary) >= 4.5);
  assert.ok(contrast(colors.primary, colors.card) >= 4.5);
  assert.ok(contrast(colors.muted, colors.card) >= 4.5);
});

test("chaque schéma est associé à une question réelle et unique", () => {
  for (const prompt of Object.keys(illustratedQuestions)) {
    assert.equal(playbookData.questions.filter((q) => q.prompt === prompt).length, 1, prompt);
  }
  assert.equal(illustratedQuestions["En Bleu, quand la balle arrive dans le corner, le trap se fait avec…"], "bleu-trap");
  for (const play of playbookData.plays) {
    assert.ok(illustratedPlays[play.name], play.name);
  }
  for (const question of playbookData.questions) {
    assert.ok(getQuestionIllustrationId(question.prompt, question.play_name), question.prompt);
  }
  assert.equal(getQuestionIllustrationId("question inconnue", "Noir"), "noir-placement");
  assert.equal(getQuestionIllustrationId("question inconnue", "système inconnu"), undefined);
});

test("la notation concerne nos joueurs sans changer les dispositifs ou les adversaires", () => {
  assert.equal(formatPlayerNotation("Libérer 4 et 5 grâce à un écran dans le dos."), "Libérer X4 et X5 grâce à un écran dans le dos.");
  assert.equal(formatPlayerNotation("1 et 2", true), "X1 et X2");
  assert.equal(formatPlayerNotation("1-2-2", true), "1-2-2");
  assert.equal(formatPlayerNotation("Sur 7-5, le shooteur passe entre…"), "Sur 7-5, le shooteur passe entre…");
  const opponent = "En Bleu, sur trap au corner, X1 doit intercepter la possible passe en retrait vers 1.";
  assert.equal(formatPlayerNotation(opponent), opponent);
  assert.equal(formatPlayerNotation("Le poste haut ne passe à 1 que si 1 est 100% seul, sinon il joue son 1c1."),
    "Le poste haut ne passe à X1 que si X1 est 100% seul, sinon il joue son 1c1.");
});

test("les vrais systèmes et questions sont disponibles pour chaque niveau et thème", () => {
  const play = getDemoPlays().find((item) => item.name === "Repli défensif");
  assert.ok(play);
  assert.equal(getDemoPlay(play._id).name, play.name);
  for (const level of [1, 2, 3]) {
    assert.equal(generateDemoQuiz(level).quiz.questions.length, 10);
    for (const category of ["defense", "offense", "inbound"]) {
      const questions = generateDemoQuiz(level, category).quiz.questions;
      assert.ok(questions.length > 0 && questions.length <= 10);
      assert.ok(questions.every((q) => q.level === level && q.play_category === category));
      assert.ok(questions.every((q) => !("answer" in q)));
      assert.equal(new Set(questions.map((q) => q._id)).size, questions.length);
    }
  }
  assert.equal(generateDemoQuiz(2, "offense").quiz.questions.length, 3);
  assert.throws(() => generateDemoQuiz(4), /Niveau/);
  assert.throws(() => generateDemoQuiz(1, "inconnu"), /Thème/);
  assert.throws(() => getDemoPlay("absent"), /introuvable/);
});

test("la correction et le score utilisent les réponses du playbook", () => {
  const questions = generateDemoQuiz(2, "offense").quiz.questions;
  const answers = questions.map((question) => ({
    question_id: question._id,
    value: revealDemoQuestion(question._id).correct_answer,
  }));
  answers[0].value = typeof answers[0].value === "boolean" ? !answers[0].value : "Z";
  const ids = questions.map((question) => question._id);
  const result = scoreDemoQuiz(ids, answers, 25).result;
  assert.equal(result.score, questions.length - 1);
  assert.equal(result.total, questions.length);
  assert.equal(result.duration_sec, 25);
  assert.equal(result.corrections[0].correct, false);
  assert.equal(result.corrections[1].correct, true);
  assert.throws(() => scoreDemoQuiz([ids[0], ids[0]], answers, 1), /invalides/);
  assert.throws(() => scoreDemoQuiz([ids[0]], [], 1), /manquante/);
  assert.throws(() => revealDemoQuestion("absent"), /introuvable/);
});

test("les quiz évitent les questions déjà affichées au même niveau", () => {
  let session = emptyQuizSession();
  const first = generateDemoQuiz(1).quiz.questions;
  assert.equal(new Set(first.map((q) => q.prompt)).size, first.length);
  for (const question of first) session = recordShownQuestion(session, 1, question, null);
  const second = generateDemoQuiz(1, undefined, seenPrompts(session, 1));
  assert.equal(second.cycle_restarted, false);
  assert.ok(second.quiz.questions.every((q) => !first.some((previous) => previous.prompt === q.prompt)));
  assert.equal(seenPrompts(session, 2).length, 0);

  const partiallyViewed = recordShownQuestion(emptyQuizSession(), 1, first[0], null);
  const next = generateDemoQuiz(1, undefined, seenPrompts(partiallyViewed, 1));
  assert.ok(next.quiz.questions.every((q) => q.prompt !== first[0].prompt));
  assert.ok(first.slice(1).some((q) => !seenPrompts(partiallyViewed, 1).includes(q.prompt)));
});

test("un thème épuisé recommence dans un ordre différent sans effacer les autres thèmes", () => {
  let session = emptyQuizSession();
  const first = generateDemoQuiz(2, "offense").quiz.questions;
  const other = generateDemoQuiz(2, "defense").quiz.questions[0];
  const prepared = prepareSessionQuiz(session, 2, "offense", first, false);
  session = prepared.session;
  for (const question of first) session = recordShownQuestion(session, 2, question, "offense");
  session = recordShownQuestion(session, 2, other, "defense");
  const next = generateDemoQuiz(2, "offense", seenPrompts(session, 2));
  assert.equal(next.cycle_restarted, true);
  const restarted = prepareSessionQuiz(session, 2, "offense", first, true);
  assert.notDeepEqual(restarted.questions.map((q) => q.prompt), first.map((q) => q.prompt));
  assert.deepEqual(seenPrompts(restarted.session, 2), [other.prompt]);
  assert.equal(new Set(next.quiz.questions.map((q) => q.prompt)).size, next.quiz.questions.length);
});

test("un quiz est raccourci plutôt que répéter avant épuisement", () => {
  const first = generateDemoQuiz(2, "offense").quiz.questions;
  const remaining = generateDemoQuiz(2, "offense", first.slice(0, -1).map((q) => q.prompt));
  assert.equal(remaining.cycle_restarted, false);
  assert.deepEqual(remaining.quiz.questions.map((q) => q.prompt), [first[first.length - 1].prompt]);
});

test("la progression locale tient compte des quiz courts, des séries et du parcours", () => {
  const questions = generateDemoQuiz(1, "offense").quiz.questions;
  const body = {
    user_id: "demo",
    level: 1,
    category: "offense",
    question_ids: questions.map((q) => q._id),
    answers: questions.map((q) => ({
      question_id: q._id,
      value: revealDemoQuestion(q._id).correct_answer,
    })),
    duration_sec: 20,
  };
  assert.equal(calculateDemoPath([]).current_level, 1);
  let attempts = [];
  for (let i = 1; i <= 3; i++) {
    const recorded = recordDemoAttempt(body, attempts);
    attempts = recorded.attempts;
    assert.equal(recorded.response.result.streak, i);
    if (i === 3) assert.deepEqual(recorded.response.result.new_badges, ["Victoires x3"]);
  }
  const overview = calculateDemoOverview(attempts);
  assert.equal(overview.stats.avg_score, 10);
  assert.equal(overview.stats.total_questions, questions.length * 3);
  assert.equal(overview.streak.best, 3);
  assert.equal(calculateDemoPath(attempts).current_level, 2);
  assert.equal(calculateDemoPath(attempts).next_steps[1].category, "offense");

  const wrong = { ...body, answers: body.answers.map((a) => ({ ...a, value: "invalid" })) };
  const failed = recordDemoAttempt(wrong, attempts);
  assert.equal(failed.response.result.streak, 0);
  assert.equal(calculateDemoOverview(failed.attempts).streak.best, 3);
});

test("deux quiz Boss réussis dans un thème débloquent le badge correspondant", () => {
  const questions = generateDemoQuiz(3, "inbound").quiz.questions;
  const body = {
    user_id: "demo",
    level: 3,
    category: "inbound",
    question_ids: questions.map((q) => q._id),
    answers: questions.map((q) => ({
      question_id: q._id,
      value: revealDemoQuestion(q._id).correct_answer,
    })),
    duration_sec: 15,
  };
  const first = recordDemoAttempt(body, []);
  const second = recordDemoAttempt(body, first.attempts);
  assert.deepEqual(second.response.result.new_badges, ["Boss Remises"]);
  assert.equal(calculateDemoOverview(second.attempts).badges.includes("Boss Remises"), true);
});
