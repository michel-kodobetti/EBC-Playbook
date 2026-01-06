# Questions supplémentaires (Phase: quiz par thème et par niveau)
# Objectif: garantir au moins 10 questions par (level, category)
# NB: Ce fichier sert surtout de "réserve": le backend complète ensuite la DB si besoin.

EXTRA_QUESTIONS = [
    # -----------------
    # LEVEL 1 (facile) - DEFENSE (top-up)
    # -----------------
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Repli défensif",
        "prompt": "En repli défensif, le mot-clé que 1 et 2 crient, c’est…",
        "choices": ["RAQUETTE", "TRAP", "SWITCH", "CORNER"],
        "answer": "A",
        "explanation": "1 et 2 crient 'RAQUETTE' pour organiser le retour et protéger le panier.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "Repli défensif",
        "prompt": "En repli, on reprend son joueur seulement une fois dans la raquette.",
        "answer": True,
        "explanation": "Oui: d’abord protéger la raquette, ensuite seulement on reprend son joueur.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Rouge",
        "prompt": "Rouge correspond à quelle défense ?",
        "choices": ["Zone 1-3-1 agressive", "Zone Press 1-2-2", "Individuelle", "Zone 2-3"],
        "answer": "A",
        "explanation": "Rouge = 1-3-1 agressive.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "Bleu",
        "prompt": "En Bleu, l’objectif est d’envoyer la balle dans le corner.",
        "answer": True,
        "explanation": "Oui: corner = trap.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Vert",
        "prompt": "En Vert (individuelle), la priorité numéro 1 est de protéger…",
        "choices": ["la raquette", "le rond central", "le banc", "la médiane"],
        "answer": "A",
        "explanation": "Le playbook insiste: priorité raquette.",
    },

    # -----------------
    # LEVEL 1 (facile) - OFFENSE (top-up)
    # -----------------
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, l’idée générale c’est…",
        "choices": [
            "passe + coupe + lecture",
            "attendre sans bouger",
            "jouer uniquement en iso",
            "faire une zone press",
        ],
        "answer": "A",
        "explanation": "Mouvement continu: passe + coupe + lecture.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Petits en haut",
        "prompt": "Petits en haut sert surtout à libérer quels joueurs ?",
        "choices": ["4 et 5", "1 et 2", "2 et 3", "1 et 5"],
        "answer": "A",
        "explanation": "Objectif: libérer 4 et 5.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "Poste haut",
        "prompt": "Dans Poste haut, si tu passes au poste haut, tu coupes en sprint.",
        "answer": True,
        "explanation": "Oui.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, on cherche d’abord…",
        "choices": ["un tir rapide", "un trap", "un poste bas", "un temps-mort"],
        "answer": "A",
        "explanation": "Objectif: marquer vite en transition.",
    },

    # -----------------
    # LEVEL 1 (facile) - INBOUND (top-up)
    # -----------------
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Spéciale fond",
        "prompt": "Spéciale fond est une remise…",
        "choices": ["de fond", "de côté", "du milieu", "après temps mort uniquement"],
        "answer": "A",
        "explanation": "C’est une remise de fond.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Spéciale côté",
        "prompt": "Spéciale côté est une remise…",
        "choices": ["de côté", "de fond", "du milieu", "après rebond"],
        "answer": "A",
        "explanation": "C’est une remise de côté.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "7-5",
        "prompt": "Sur 7-5, l’objectif principal est de donner la balle au meilleur shooteur.",
        "answer": True,
        "explanation": "Oui: 7-5 sert à donner la balle au meilleur shooteur.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "Remise côté",
        "prompt": "Sur Remise côté, l’objectif est de trouver un lay-up facile pour le remiseur.",
        "answer": True,
        "explanation": "Oui, c’est l’objectif annoncé.",
    },


    # -----------------
    # LEVEL 2 (moyen) - DEFENSE (top-up)
    # -----------------
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Bleu",
        "prompt": "En Bleu, l’objectif principal est…",
        "choices": ["envoyer la balle au corner", "protéger la médiane", "coller le shooteur", "faire faute"],
        "answer": "A",
        "explanation": "Bleu: objectif = corner pour trapper.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Rouge",
        "prompt": "En Rouge, X4 doit surtout…",
        "choices": ["être dernier rempart", "trapper au corner", "jouer meneur", "aller au rebond offensif"],
        "answer": "A",
        "explanation": "X4 protège le cercle (dernier rempart).",
    },
    {
        "level": 2,
        "type": "true_false",
        "play_name": "Lecca",
        "prompt": "En Lecca, l’objectif est de récupérer la balle haut pour courir.",
        "answer": True,
        "explanation": "Oui: traps + interceptions haut.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Vert",
        "prompt": "En individuelle (Vert), à une passe tu dois…",
        "choices": ["défendre à mi-chemin", "partir au rebond offensif", "rester dos à la balle", "piéger au corner"],
        "answer": "A",
        "explanation": "À une passe: mi-chemin (voir joueur + balle).",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Repli défensif",
        "prompt": "En repli, le premier défenseur proche du porteur doit…",
        "choices": ["stopper le porteur le plus haut possible", "aller au rebond offensif", "rester au milieu", "faire faute tout de suite"],
        "answer": "A",
        "explanation": "Le plus proche stoppe le porteur le plus haut possible.",
    },

    # -----------------
    # LEVEL 3 (Boss) - INBOUND (top-up)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Remise côté",
        "prompt": "Remise côté: quel joueur est à l’opposé au départ ?",
        "choices": ["1", "2", "4", "5"],
        "answer": "A",
        "explanation": "Le playbook dit: 1 à l’opposé au départ.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Spéciale côté",
        "prompt": "Spéciale côté: le Plan B sert à jouer…",
        "choices": ["poste bas", "trap au corner", "contre-attaque", "zone press"],
        "answer": "A",
        "explanation": "Plan B = poste bas.",
    },

    # -----------------
    # LEVEL 3 (Boss) - OFFENSE (top-up)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, si tu n’as pas de tir rapide, tu fais quoi ensuite ?",
        "choices": [
            "tu cries 'TRAP'",
            "tu t’équilibres et tu enchaînes en attaque placée",
            "tu fais une remise",
            "tu restes au milieu sans bouger",
        ],
        "answer": "B",
        "explanation": "Si pas de tir rapide: on s’équilibre et on enchaîne en attaque placée.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, une passe qui avance te fait faire quoi ?",
        "choices": ["couper", "reculer", "attendre", "trapper"],
        "answer": "A",
        "explanation": "Passe qui avance (ou même niveau) = je coupe.",
    },

    # -----------------
    # LEVEL 3 (Boss) - DEFENSE (top-up)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Lecca",
        "prompt": "En Lecca, jusqu’à quelle ligne X1 oriente et gêne les passes ?",
        "choices": [
            "jusqu’à la ligne des lancers",
            "jusqu’à la médiane",
            "jusqu’au corner",
            "jusqu’au banc",
        ],
        "answer": "B",
        "explanation": "X1 oriente jusqu’à la médiane.",
    },
    {
        "level": 3,
        "type": "true_false",
        "play_name": "Rouge",
        "prompt": "En Rouge, X1 oriente vers le milieu pour protéger les lignes de touche.",
        "answer": False,
        "explanation": "Non: Rouge oriente vers les lignes de touche (main faible).",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Vert",
        "prompt": "En Vert, à deux passes ou plus, tu te places plutôt…",
        "choices": ["un pied dans la raquette", "collé à ton joueur", "dos au panier", "au milieu de terrain"],
        "answer": "A",
        "explanation": "Consigne: à deux passes ou plus = un pied dans la raquette.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Bleu",
        "prompt": "En Bleu, pendant le trap au corner, X1 doit surtout…",
        "choices": [
            "aller au rebond offensif",
            "protéger l’axe et la passe de sortie",
            "coller le tireur",
            "faire faute",
        ],
        "answer": "B",
        "explanation": "X1 protège l’axe et coupe la passe de sortie.",
    },
]
