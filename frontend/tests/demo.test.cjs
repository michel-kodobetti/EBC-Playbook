const test = require("node:test");
const assert = require("node:assert/strict");
const {
  generateDemoQuiz,
  getDemoPlay,
  getDemoPlays,
  revealDemoQuestion,
  scoreDemoQuiz,
} = require("../src/features/demo/data.ts");

test("les fiches et les quiz fictifs respectent les thèmes affichés", () => {
  assert.equal(getDemoPlays().length, 3);
  for (const category of ["defense", "offense", "inbound"]) {
    const plays = getDemoPlays(category);
    assert.equal(plays.length, 1);
    assert.equal(getDemoPlay(plays[0]._id).category, category);
    const quiz = generateDemoQuiz(1, category).quiz;
    assert.equal(quiz.questions.length, 3);
    assert.ok(quiz.questions.every((question) => question.play_category === category));
    assert.ok(quiz.questions.every((question) => !("answer" in question)));
  }
  assert.equal(generateDemoQuiz(1).quiz.questions.length, 9);
  assert.throws(() => generateDemoQuiz(2), /niveau 1/);
  assert.throws(() => getDemoPlay("absent"), /introuvable/);
});

test("la correction et le score utilisent les réponses de la démo", () => {
  const questions = generateDemoQuiz(1, "defense").quiz.questions;
  const answers = questions.map((question) => ({
    question_id: question._id,
    value: revealDemoQuestion(question._id).correct_answer,
  }));
  answers[0].value = "C";
  const result = scoreDemoQuiz(questions.map((question) => question._id), answers, 25).result;
  assert.equal(result.score, 2);
  assert.equal(result.total, 3);
  assert.equal(result.duration_sec, 25);
  assert.equal(result.corrections[0].correct, false);
  assert.equal(result.corrections[0].correct_answer, "A");
  assert.equal(result.corrections[1].correct, true);
  assert.throws(() => scoreDemoQuiz(["d1", "d1"], answers, 1), /invalides/);
  assert.throws(() => scoreDemoQuiz(["d1"], [], 1), /manquante/);
  assert.throws(() => revealDemoQuestion("absent"), /introuvable/);
});
