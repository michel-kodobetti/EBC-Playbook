PLAYBOOK_VIDEO_URL = "https://www.youtube.com/watch?v=KHCQGIg7NeY&feature=youtu.be"
PLAYBOOK_PDF_NAME = "Playbook U15M 2025-2026"

# Timestamp (en secondes) où chaque système commence dans la vidéo.
# Si tu veux, tu pourras me donner les autres timings et je les ajoute.
VIDEO_START_SEC_BY_NAME = {
    # Défenses
    "Repli défensif": 0,
    "Lecca": 3 * 60 + 55,  # 3:55
    "Rouge": 6 * 60 + 38,  # 6:38
    "Bleu": 8 * 60 + 9,  # 8:09
    "Vert": 10 * 60 + 51,  # 10:51 (défense individuelle)

    # Attaques
    "Contre-attaque": 19 * 60 + 8,  # 19:08
    "Attaque placée complète": 26 * 60 + 31,  # 26:31
    "Petits en haut": 36 * 60 + 18,  # 36:18

    # Remises
    "Spéciale fond": 38 * 60 + 48,  # 38:48 (dans la vidéo: "Spéciale fond 2")
    "7-5": 40 * 60 + 28,  # 40:28
    "Remise côté": 41 * 60 + 5,  # 41:05
    "Côté 1": 41 * 60 + 5,  # compat si jamais l'ancien nom existe encore
    "Spéciale côté": 42 * 60 + 21,  # 42:21
}

# Source: PDF fourni par l'utilisateur (Playbook U15M 2025-2026)
# Objectif: fournir une base de contenus (Phase A) sans inventer de nouveaux systèmes.

PLAYS = [
    {
        "category": "defense",
        "name": "Repli défensif",
        "title": "Repli défensif",
        "objective": "Empêcher l’adversaire de marquer vite (8 secondes), protéger la raquette et gêner la sortie de balle.",
        "key_rules": [
            "Au tir: (3,4,5) vont au rebond offensif; (1,2) anticipent le repli et crient 'RAQUETTE'.",
            "Dès que l’adversaire prend le rebond: le plus proche stoppe le porteur le plus haut possible, les autres sprintent dans la raquette.",
            "On reprend son joueur seulement une fois dans la raquette.",
        ],
        "roles": [
            "1-2: repli prioritaire, communication 'RAQUETTE'.",
            "3-4-5: rebond offensif puis repli / protection raquette.",
        ],
        "keywords": ["RAQUETTE", "8 secondes", "repli", "rebond offensif"],
    },
    {
        "category": "defense",
        "name": "Lecca",
        "title": "Zone Press 1-2-2",
        "objective": "Récupérer la balle haut pour lancer des contre-attaques (traps + interceptions).",
        "key_rules": [
            "X1 gêne les lignes de passe et oriente vers le trap jusqu’à la médiane.",
            "X2 (côté ballon) ralentit et déclenche le trap; X3 (opposé) coupe les passes dangereuses.",
            "4 et 5 interceptent les longues passes; X5 est le dernier rempart (ne se jette pas).",
        ],
        "roles": [
            "X1: premier rideau, oriente, ferme le milieu à la médiane.",
            "X2/X3: deuxième rideau (trap / intercepteur).",
            "X4/X5: troisième rideau (interceptions, dernier rempart).",
        ],
        "keywords": ["zone press", "1-2-2", "trap", "interception", "médiane"],
    },
    {
        "category": "defense",
        "name": "Rouge",
        "title": "Zone 1-3-1 agressive",
        "objective": "Mettre une grosse pression et orienter vers les lignes de touche pour piéger et intercepter.",
        "key_rules": [
            "X1 oriente la balle vers la ligne de touche (main faible).",
            "X4 protège le cercle (dernier rempart, ne se jette pas).",
            "X2/X3/X5 sont intercepteurs, prêts à couper les passes au-dessus du trap.",
        ],
        "roles": [
            "X1: pression + orientation.",
            "X2/X3/X5: intercepteurs.",
            "X4: dernier rempart.",
        ],
        "keywords": ["1-3-1", "agressive", "trap", "intercepteurs", "main faible"],
    },
    {
        "category": "defense",
        "name": "Bleu",
        "title": "Zone 1-3-1",
        "objective": "Envoyer la balle dans le corner pour trapper (objectif: corner).",
        "key_rules": [
            "Objectif: corner -> trap (souvent X3 + X5).",
            "X1 protège l’axe et la passe de sortie (en retrait) pendant les traps.",
            "X4 est en aide constante sur les attaques en dribble.",
        ],
        "roles": [
            "X5: prêt à trapper et à closeout propre (sans se jeter).",
            "X3: oriente vers la ligne de fond et trap au corner.",
            "X2: protège la raquette et monte sur les passes.",
        ],
        "keywords": ["1-3-1", "corner", "trap", "closeout", "aide"],
    },
    {
        "category": "defense",
        "name": "Noir",
        "title": "Zone Box and One",
        "objective": "Couper un joueur fort adverse (individuelle) + protéger la raquette avec une zone en carré.",
        "key_rules": [
            "X1 ne défend jamais la balle: il colle le joueur ciblé et le coupe de la balle.",
            "Les 4 autres forment un carré: 2 au poste haut, 2 au poste bas.",
            "Orientation vers ligne de fond dans les ailes et aides hors raquette sur drives.",
        ],
        "roles": [
            "X1: individuelle sur le joueur clé.",
            "X2/X3: poste haut (axe + aile).",
            "X4/X5: poste bas (corner + raquette).",
        ],
        "keywords": ["box and one", "individuelle", "zone", "poste haut", "poste bas"],
    },
    {
        "category": "defense",
        "name": "Vert",
        "title": "Défense individuelle",
        "objective": "Protéger la raquette, aider intelligemment et contester chaque passe/tir.",
        "key_rules": [
            "Priorité: protéger la raquette. Après chaque passe, les 5 défenseurs bougent.",
            "À une passe: défendre à mi-chemin (voir ton joueur et la balle).",
            "À deux passes ou plus: un pied dans la raquette, prêt à aider.",
            "Sur drive: aide sur la même ligne sans reculer, puis closeout au moment de la passe.",
            "Si tu aides trop et que ton coéquipier ne peut pas revenir: crie 'SWITCH'.",
        ],
        "roles": [
            "Défenseur sur le porteur: crie 'BALLE', oriente vers la ligne de fond.",
            "Plus bas côté opposé: crie 'AIDE' et se place axe panier-panier.",
            "Sur écran porteur: annoncer tôt et 'SWITCH' si demandé.",
        ],
        "keywords": ["individuelle", "raquette", "AIDE", "BALLE", "SWITCH", "closeout"],
    },
    {
        "category": "offense",
        "name": "Contre-attaque",
        "title": "Contre-attaque",
        "objective": "Lâcher la balle vite dans l’aile pour marquer en transition.",
        "key_rules": [
            "3 rôles: Rebondeur + Meneur + 3 ailiers (2 couloirs, 1 axe).",
            "Le rebondeur lâche vite (1-2 dribbles max) vers l’ailier le mieux placé.",
            "Si pas de tir rapide: on s’équilibre (trailers, opposé) et on enchaîne en attaque placée.",
        ],
        "roles": [
            "Rebondeur: sécurise + passe vite.",
            "Meneur: solution de sortie (appel 'BALLE') si le rebondeur est bloqué.",
            "Ailiers: couloirs -> si avance: corner puis remonter se rendre dispo.",
        ],
        "keywords": ["contre-attaque", "ailiers", "rebondeur", "meneur", "trailer"],
    },
    {
        "category": "offense",
        "name": "Attaque placée complète",
        "title": "Attaque placée complète",
        "objective": "Créer du mouvement continu pour trouver un bon tir: passe + coupe + lecture.",
        "key_rules": [
            "Passe qui avance (ou même niveau): je coupe.",
            "Passe qui recule/ressort: je m’écarte et on renverse.",
            "Limiter les dribbles (3-4 max) et décider avant de recevoir.",
        ],
        "roles": [
            "Poste bas: face à la balle, position préférentielle.",
            "Porteur: lire (drive axe/drive fond/renversement) et jouer simple.",
        ],
        "keywords": ["passe-coupe", "renversement", "drive", "backdoor", "lecture"],
    },
    {
        "category": "offense",
        "name": "Poste haut",
        "title": "Attaque placée poste haut",
        "objective": "Option si la balle ne va pas vite dans l’aile: intérieur au poste haut pour jouer passe-coupe ou 1c1.",
        "key_rules": [
            "L’intérieur se démarque poste haut; 4 reste à l’opposé pour garder l’espace.",
            "Si passe au poste haut: le passeur coupe en sprint.",
            "Le poste haut ne passe à 1 que si 1 est 100% seul, sinon il joue son 1c1.",
        ],
        "roles": [
            "Poste haut: recevoir, fixer, passer si évident ou attaquer.",
            "Passeur: coupe directe après la passe.",
        ],
        "keywords": ["poste haut", "passe-coupe", "1c1", "espace"],
    },
    {
        "category": "offense",
        "name": "Petits en haut",
        "title": "Petits en haut",
        "objective": "Libérer 4 et 5 grâce à un écran dans le dos.",
        "key_rules": [
            "2 et 3 posent/participent à l’écran puis coupent dans le corner (sauf si chemin direct pour marquer).",
            "4 et 5 arrondissent leur course après l’écran pour ne pas se gêner.",
            "Objectif: recevoir près du panier avec de l’avance.",
        ],
        "roles": [
            "2-3: couper corner après l’écran (ou attaquer si ouvert).",
            "4-5: lire l’écran, arrondir la course et demander la balle.",
        ],
        "keywords": ["écran dans le dos", "corner", "libérer", "4", "5"],
    },
    {
        "category": "inbound",
        "name": "7-5",
        "title": "Remise en jeu 7-5",
        "objective": "Donner la balle au meilleur shooteur.",
        "key_rules": [
            "Le shooteur passe entre 5 et 4 (écrans) et sort pour recevoir.",
            "3 coupe en sprint après l’écran; s’il n’a pas la balle, il reste au rebond offensif.",
            "Après l’action: 5 anticipe le repli, 4 rebond / ouvre poste bas.",
        ],
        "roles": [
            "4-5: écrans + protection.",
            "Shooteur: lecture et sortie rapide.",
        ],
        "keywords": ["remise", "écran", "shooteur", "rebond offensif"],
    },
    {
        "category": "inbound",
        "name": "Remise côté",
        "title": "Remise côté",
        "objective": "Trouver un lay-up facile pour le remiseur.",
        "key_rules": [
            "Grands postes bas (4-5), petits face à la balle; 1 à l’opposé.",
            "Au signal (2 tape la balle): 1 et 5 attendent l’écran pour demander.",
            "Priorité: jouer avec 5 puis le remiseur sprinte dans le terrain.",
        ],
        "roles": [
            "2: remiseur (signal + sprint après passe).",
            "5: option prioritaire.",
            "1: option de sécurité.",
        ],
        "keywords": ["remise", "lay-up", "écran", "option"],
    },
    {
        "category": "inbound",
        "name": "Spéciale côté",
        "title": "Remise spéciale côté",
        "objective": "Plan A: libérer le meilleur tireur; Plan B: jouer poste bas.",
        "key_rules": [
            "Phase 1-2: côté classique + écrans pour libérer le tireur.",
            "Si pas de tir: Plan B -> poste bas pour jouer avec 2.",
            "Celui qui n’a pas eu la balle (entre 1 et 3) va à l’opposé pour libérer l’espace.",
        ],
        "roles": [
            "Tireur: sortir des écrans.",
            "4-5: écrans / rebond offensif selon tir.",
        ],
        "keywords": ["remise", "plan A", "plan B", "tireur", "poste bas"],
    },
    {
        "category": "inbound",
        "name": "Spéciale fond",
        "title": "Remise spéciale fond",
        "objective": "Libérer 5 avec une action 'pick the picker'.",
        "key_rules": [
            "3 monte vers les lancers et utilise l’écran de 5.",
            "4 et 5 posent leurs écrans en même temps, puis ouvrent.",
            "5 utilise l’écran de 4 pour se libérer.",
        ],
        "roles": [
            "5: cible principale.",
            "4: écran sur le défenseur de 5.",
            "3: attire/embarque son défenseur.",
        ],
        "keywords": ["remise", "pick the picker", "écran", "ouverture"],
    },
]


def add_source(play: dict) -> dict:
    play["source"] = {
        "pdf": {"name": PLAYBOOK_PDF_NAME},
        "videoUrl": PLAYBOOK_VIDEO_URL,
        "videoStartSec": VIDEO_START_SEC_BY_NAME.get(play.get("name"), 0),
    }
    return play


SEEDED_PLAYS = [add_source(p.copy()) for p in PLAYS]
