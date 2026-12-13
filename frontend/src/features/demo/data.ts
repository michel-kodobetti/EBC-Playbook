import type { Play, PlayCategory } from "../playbook/types";
import type {
  AnswerIn,
  AnswerValue,
  GenerateQuizResponse,
  QuestionPublic,
  SubmitAttemptResponse,
} from "../quiz/types";

type DemoQuestion = QuestionPublic & {
  answer: AnswerValue;
};

const plays: Play[] = [
  {
    _id: "demo-defense",
    category: "defense",
    name: "Mur bleu",
    title: "Exemple de repli défensif",
    objective: "Revenir ensemble pour protéger le panier.",
    key_rules: ["Revenir rapidement en défense.", "Communiquer pour identifier le porteur."],
    roles: ["Le joueur le plus proche ralentit le porteur.", "Les autres protègent la zone proche du panier."],
    keywords: ["repli", "communication"],
  },
  {
    _id: "demo-offense",
    category: "offense",
    name: "Étoile",
    title: "Exemple de circulation offensive",
    objective: "Créer une occasion grâce aux passes et aux déplacements.",
    key_rules: ["Garder des espaces entre les joueurs.", "Après une passe, se déplacer pour offrir une solution."],
    roles: ["Le porteur cherche une passe disponible.", "Les partenaires proposent des solutions."],
    keywords: ["passe", "espace"],
  },
  {
    _id: "demo-inbound",
    category: "inbound",
    name: "Flèche",
    title: "Exemple de remise en jeu",
    objective: "Remettre le ballon en jeu avec une solution simple.",
    key_rules: ["Se démarquer avant de recevoir.", "Privilégier une passe sûre."],
    roles: ["Le remiseur observe ses partenaires.", "Les receveurs se démarquent."],
    keywords: ["remise", "démarquage"],
  },
];

const questions: DemoQuestion[] = [
  {
    _id: "d1", level: 1, type: "mcq", play_id: "demo-defense",
    play_name: "Mur bleu", play_category: "defense",
    prompt: "Quel est l'objectif du Mur bleu ?",
    choices: ["Protéger le panier", "Rester en attaque", "Quitter le terrain"],
    answer: "A", explanation: "L'équipe revient pour protéger le panier.",
  },
  {
    _id: "d2", level: 1, type: "true_false", play_id: "demo-defense",
    play_name: "Mur bleu", play_category: "defense",
    prompt: "Les joueurs reviennent ensemble en défense.",
    answer: true, explanation: "Le repli est un effort collectif.",
  },
  {
    _id: "d3", level: 1, type: "mcq", play_id: "demo-defense",
    play_name: "Mur bleu", play_category: "defense",
    prompt: "Que fait le joueur le plus proche du porteur ?",
    choices: ["Il l'ignore", "Il le ralentit", "Il attend en attaque"],
    answer: "B", explanation: "Il ralentit le porteur pendant le repli de ses partenaires.",
  },
  {
    _id: "a1", level: 1, type: "mcq", play_id: "demo-offense",
    play_name: "Étoile", play_category: "offense",
    prompt: "Que cherche à créer Étoile ?",
    choices: ["Une occasion de marquer", "Une sortie de terrain", "Une pause"],
    answer: "A", explanation: "Les passes et déplacements servent à créer une occasion.",
  },
  {
    _id: "a2", level: 1, type: "true_false", play_id: "demo-offense",
    play_name: "Étoile", play_category: "offense",
    prompt: "Après une passe, on peut se déplacer pour aider son équipe.",
    answer: true, explanation: "Le déplacement propose une nouvelle solution.",
  },
  {
    _id: "a3", level: 1, type: "mcq", play_id: "demo-offense",
    play_name: "Étoile", play_category: "offense",
    prompt: "Que font les partenaires du porteur ?",
    choices: ["Ils restent immobiles", "Ils proposent des solutions", "Ils sortent du terrain"],
    answer: "B", explanation: "Les partenaires se rendent disponibles.",
  },
  {
    _id: "r1", level: 1, type: "mcq", play_id: "demo-inbound",
    play_name: "Flèche", play_category: "inbound",
    prompt: "Quel type de passe privilégier sur Flèche ?",
    choices: ["Une passe sûre", "Une passe au hasard", "Une passe sans regarder"],
    answer: "A", explanation: "La priorité est de remettre le ballon en jeu en sécurité.",
  },
  {
    _id: "r2", level: 1, type: "true_false", play_id: "demo-inbound",
    play_name: "Flèche", play_category: "inbound",
    prompt: "Les receveurs cherchent à se démarquer.",
    answer: true, explanation: "Se démarquer aide le remiseur à trouver une solution.",
  },
  {
    _id: "r3", level: 1, type: "mcq", play_id: "demo-inbound",
    play_name: "Flèche", play_category: "inbound",
    prompt: "Que fait le remiseur avant sa passe ?",
    choices: ["Il ferme les yeux", "Il observe ses partenaires", "Il quitte le terrain"],
    answer: "B", explanation: "Observer les partenaires permet de choisir une passe.",
  },
];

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

export function generateDemoQuiz(level: 1 | 2 | 3, category?: string): GenerateQuizResponse {
  if (level !== 1) throw new Error("Seul le niveau 1 est disponible dans la démo");
  if (category && !["defense", "offense", "inbound"].includes(category)) {
    throw new Error("Thème de démonstration inconnu");
  }
  const selected = category
    ? questions.filter((question) => question.play_category === category)
    : questions;
  return {
    quiz: {
      level,
      questions: selected.map(({ answer: _answer, ...question }) => question),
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
    return {
      question_id: id,
      correct: answersById.get(id) === question.answer,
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
