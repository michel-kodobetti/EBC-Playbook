export type IllustrationId =
  | "repli-tir" | "repli-rebond" | "lecca-placement" | "lecca-mediane" | "rouge-deux-arrieres"
  | "bleu-placement" | "bleu-trap" | "individuelle-axe" | "individuelle-aide" | "noir-placement"
  | "contre-attaque-sortie" | "contre-attaque-ailier" | "attaque-passe-coupe"
  | "poste-haut-coupe" | "petits-en-haut" | "speciale-fond" | "7-5-ecran" | "7-5-shooteur"
  | "remise-cote-positions" | "remise-cote-coupe"
  | "speciale-cote-phase1" | "speciale-cote-phase3";

export const illustratedPlays: Record<string, IllustrationId> = {
  "Repli défensif": "repli-tir",
  Lecca: "lecca-placement",
  Rouge: "rouge-deux-arrieres",
  Bleu: "bleu-placement",
  Noir: "noir-placement",
  Vert: "individuelle-axe",
  "Contre-attaque": "contre-attaque-sortie",
  "Attaque placée complète": "attaque-passe-coupe",
  "Poste haut": "poste-haut-coupe",
  "Petits en haut": "petits-en-haut",
  "Spéciale fond": "speciale-fond",
  "7-5": "7-5-shooteur",
  "Remise côté": "remise-cote-positions",
  "Spéciale côté": "speciale-cote-phase1",
};

export function getQuestionIllustrationId(prompt: string, playName: string): IllustrationId | undefined {
  if (Object.prototype.hasOwnProperty.call(illustratedQuestions, prompt)) return illustratedQuestions[prompt];
  return Object.prototype.hasOwnProperty.call(illustratedPlays, playName) ? illustratedPlays[playName] : undefined;
}

export const illustratedQuestions: Record<string, IllustrationId> = {
  "Au moment du tir de ton équipe, qui anticipe le repli (au-dessus des lancers) ?": "repli-tir",
  "En repli défensif, le mot-clé que 1 et 2 crient, c’est…": "repli-tir",
  "En repli, quand l’adversaire prend le rebond, que font les autres joueurs (pas le plus proche) ?": "repli-rebond",
  "En repli, le premier défenseur proche du porteur doit…": "repli-rebond",
  "En Lecca, X5 est le dernier rempart: il ne doit pas se jeter.": "lecca-placement",
  "En Lecca, le rôle principal de X3 (côté opposé) est…": "lecca-placement",
  "En Lecca, jusqu’à quelle ligne X1 oriente et gêne les passes ?": "lecca-mediane",
  "En Rouge (1-3-1 agressive), X4 est le dernier rempart.": "rouge-deux-arrieres",
  "En Rouge, X4 doit surtout…": "rouge-deux-arrieres",
  "En Rouge, X1 doit surtout orienter la balle vers…": "rouge-deux-arrieres",
  "En Rouge, quand l’adversaire joue avec 2 arrières, qui recule vite sous les lancers pour protéger le cercle ?": "rouge-deux-arrieres",
  "En Rouge, X1 oriente vers le milieu pour protéger les lignes de touche.": "rouge-deux-arrieres",
  "En Bleu, quand la balle arrive dans le corner, le trap se fait avec…": "bleu-trap",
  "En Bleu, sur trap au corner, X1 doit intercepter la possible passe en retrait vers 1.": "bleu-trap",
  "En Bleu, X5 doit faire un closeout propre (sans se jeter) au corner.": "bleu-trap",
  "En Bleu, pendant le trap au corner, X1 doit surtout…": "bleu-trap",
  "En défense individuelle (Vert), à une passe tu dois plutôt défendre…": "individuelle-axe",
  "En Vert (individuelle), à deux passes ou plus, tu dois avoir un pied dans la raquette.": "individuelle-axe",
  "En individuelle (Vert), à une passe tu dois…": "individuelle-axe",
  "En Vert, à deux passes ou plus, tu te places plutôt…": "individuelle-axe",
  "En individuelle (Vert), si tu aides parce que le défenseur du porteur est en retard, tu cries…": "individuelle-aide",
  "En contre-attaque, si le rebondeur est bloqué, qui vient aider pour la sortie de balle ?": "contre-attaque-sortie",
  "Si un ailier arrive trop en avance en contre-attaque, il peut descendre dans le corner puis remonter pour se rendre dispo.": "contre-attaque-ailier",
  "En attaque placée complète, si ta passe avance (ou même niveau), tu dois…": "attaque-passe-coupe",
  "En attaque placée complète, une passe qui avance te fait faire quoi ?": "attaque-passe-coupe",
  "Dans Poste haut, si tu passes au poste haut, tu coupes en sprint.": "poste-haut-coupe",
  "Dans Petits en haut, le but c’est de libérer 4 et 5 avec un écran dans le dos.": "petits-en-haut",
  "Petits en haut sert surtout à libérer quels joueurs ?": "petits-en-haut",
  "Spéciale fond sert surtout à libérer quel joueur ?": "speciale-fond",
  "Dans Spéciale fond, qui fait l’écran sur le défenseur de 5 ?": "speciale-fond",
  "Sur 7-5, le shooteur passe entre…": "7-5-shooteur",
  "Sur 7-5, si le shooteur ne reçoit pas, 3 reste en priorité pour le rebond offensif.": "7-5-ecran",
  "Sur remise côté, la priorité du remiseur (2) est de jouer avec…": "remise-cote-coupe",
  "Sur remise côté, après la passe, le remiseur (2) doit…": "remise-cote-coupe",
  "Remise côté: quel joueur est à l’opposé au départ ?": "remise-cote-positions",
  "Spéciale côté: qui fait l’écran à 1 en Phase 1 ?": "speciale-cote-phase1",
  "Spéciale côté: si 2 a tiré, 4 et 5 jouent le rebond offensif.": "speciale-cote-phase3",
  "Spéciale côté: le Plan B sert à jouer…": "speciale-cote-phase3",
};
