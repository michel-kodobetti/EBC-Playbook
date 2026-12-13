import { getQuestionIllustrationId, illustratedPlays } from "./illustration-map";
import type { IllustrationId } from "./illustration-map";

export type Illustration = { source: number; page: number; description: string };

const illustrations: Record<IllustrationId, Illustration> = {
  "repli-tir": { source: require("../../../assets/playbook/repli-tir.png"), page: 1, description: "Repli au moment du tir" },
  "repli-rebond": { source: require("../../../assets/playbook/repli-rebond.png"), page: 1, description: "Repli après le rebond adverse" },
  "lecca-placement": { source: require("../../../assets/playbook/lecca-placement.png"), page: 2, description: "Placement initial de la défense Lecca" },
  "lecca-mediane": { source: require("../../../assets/playbook/lecca-mediane.png"), page: 2, description: "Défense Lecca vers la ligne médiane" },
  "rouge-deux-arrieres": { source: require("../../../assets/playbook/rouge-deux-arrieres.png"), page: 4, description: "Défense Rouge face à deux arrières" },
  "bleu-placement": { source: require("../../../assets/playbook/bleu-placement.png"), page: 6, description: "Placement initial de la défense Bleu" },
  "bleu-trap": { source: require("../../../assets/playbook/bleu-trap.png"), page: 8, description: "Défense Bleu, ballon dans le corner" },
  "individuelle-axe": { source: require("../../../assets/playbook/individuelle-axe.png"), page: 10, description: "Défense individuelle, balle dans l'axe" },
  "individuelle-aide": { source: require("../../../assets/playbook/individuelle-aide.png"), page: 10, description: "Aide et changement en défense individuelle" },
  "noir-placement": { source: require("../../../assets/playbook/noir-placement.png"), page: 12, description: "Placement initial de la défense Noir" },
  "contre-attaque-sortie": { source: require("../../../assets/playbook/contre-attaque-sortie.png"), page: 15, description: "Sortie de balle en contre-attaque" },
  "contre-attaque-ailier": { source: require("../../../assets/playbook/contre-attaque-ailier.png"), page: 16, description: "Démarquage des ailiers en contre-attaque" },
  "attaque-passe-coupe": { source: require("../../../assets/playbook/attaque-passe-coupe.png"), page: 18, description: "Passe et coupe en attaque placée" },
  "poste-haut-coupe": { source: require("../../../assets/playbook/poste-haut-coupe.png"), page: 22, description: "Passe et coupe au poste haut" },
  "petits-en-haut": { source: require("../../../assets/playbook/petits-en-haut.png"), page: 25, description: "Écrans de Petits en haut" },
  "speciale-fond": { source: require("../../../assets/playbook/speciale-fond.png"), page: 26, description: "Écrans de la remise Spéciale fond" },
  "7-5-ecran": { source: require("../../../assets/playbook/7-5-ecran.png"), page: 27, description: "Déplacement de X3 sur 7-5" },
  "7-5-shooteur": { source: require("../../../assets/playbook/7-5-shooteur.png"), page: 27, description: "Déplacement du shooteur sur 7-5" },
  "remise-cote-positions": { source: require("../../../assets/playbook/remise-cote-positions.png"), page: 28, description: "Positions initiales de la remise côté" },
  "remise-cote-coupe": { source: require("../../../assets/playbook/remise-cote-coupe.png"), page: 28, description: "Déplacement du remiseur sur remise côté" },
  "speciale-cote-phase1": { source: require("../../../assets/playbook/speciale-cote-phase1.png"), page: 29, description: "Première phase de Spéciale côté" },
  "speciale-cote-phase3": { source: require("../../../assets/playbook/speciale-cote-phase3.png"), page: 30, description: "Troisième phase de Spéciale côté" },
};

export function getPlayIllustration(playName: string): Illustration | undefined {
  const id = Object.prototype.hasOwnProperty.call(illustratedPlays, playName) ? illustratedPlays[playName] : undefined;
  return id ? illustrations[id] : undefined;
}

export function getQuestionIllustration(prompt: string, playName: string): Illustration | undefined {
  const id = getQuestionIllustrationId(prompt, playName);
  return id ? illustrations[id] : undefined;
}
