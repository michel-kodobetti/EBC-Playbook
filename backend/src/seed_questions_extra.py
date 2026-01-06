# Questions supplémentaires (Phase: quiz par thème et par niveau)
# Objectif: garantir au moins 10 questions par (level, category)

EXTRA_QUESTIONS = [
    # -----------------
    # LEVEL 1 (facile) - DEFENSE (compléter pour atteindre 10)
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
    # LEVEL 1 (facile) - OFFENSE (compléter pour atteindre 10)
    # -----------------
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, l’idée générale c’est…",
        "choices": ["passe + coupe + lecture", "attendre sans bouger", "jouer uniquement en iso", "faire une zone press"],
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
    # LEVEL 3 (Boss) - INBOUND (compléter pour atteindre 10)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, une passe qui avance te fait faire quoi ?",
        "choices": ["couper", "reculer", "attendre", "trapper"],
        "answer": "A",
        "explanation": "Passe qui avance (ou même niveau) = je coupe.",
    },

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
    # LEVEL 3 (Boss) - OFFENSE (il en manquait)
    # -----------------
    {
        "level": 3,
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
        "explanation": "Si pas de tir rapide: on s’équilibre (trailers, opposé) et on enchaîne en attaque placée.",
    },

        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, si tu reçois la balle, le playbook dit de…",
        "choices": [
            "décider avant de recevoir",
            "dribbler 10 fois pour fixer",
            "regarder le coach avant d’agir",
            "attendre que tout le monde soit placé",
        ],
        "answer": "A",
        "explanation": "Consigne: décider avant de recevoir, et limiter les dribbles.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "Le playbook conseille de limiter les dribbles à…",
        "choices": ["1-2", "3-4", "6-7", "autant que tu veux"],
        "answer": "B",
        "explanation": "Limite recommandée: 3-4 dribbles max.",
    },
    {
        "level": 3,
        "type": "true_false",
        "play_name": "Poste haut",
        "prompt": "Au poste haut, l’intérieur ne passe à 1 que si 1 est 100% seul.",
        "answer": True,
        "explanation": "Oui. Sinon, le poste haut joue son 1c1.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Poste haut",
        "prompt": "Dans l’option Poste haut, après la passe au poste haut, le passeur doit…",
        "choices": ["couper en sprint", "rester en tête de raquette", "retourner en défense", "aller au corner opposé sans regarder"],
        "answer": "A",
        "explanation": "Passe au poste haut = le passeur coupe en sprint.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Petits en haut",
        "prompt": "Dans Petits en haut, après l’écran, 2 et 3 vont plutôt…",
        "choices": ["dans le corner", "au poste bas", "au milieu", "en défense"],
        "answer": "A",
        "explanation": "Ils coupent dans le corner, sauf chemin direct pour marquer.",
    },
    {
        "level": 3,
        "type": "true_false",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, le rebondeur peut garder la balle et dribbler longtemps si personne n’est libre.",
        "answer": False,
        "explanation": "Non. Le playbook insiste sur 1-2 dribbles max avant de lâcher.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, si un ailier n’est pas servi, il doit ensuite…",
        "choices": ["rester au corner", "se rendre dispo (remonter)", "sortir du terrain", "aller au rebond offensif"],
        "answer": "B",
        "explanation": "S’il descend au corner, il remonte ensuite pour se rendre dispo.",
    },

    # -----------------
    # LEVEL 3 (Boss) - DEFENSE (compléter pour atteindre 10)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Lecca",
        "prompt": "En Lecca, jusqu’à quelle ligne X1 oriente et gêne les passes ?",
        "choices": ["jusqu’à la ligne des lancers", "jusqu’à la médiane", "jusqu’au corner", "jusqu’au banc"],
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
        "choices": ["aller au rebond offensif", "protéger l’axe et la passe de sortie", "coller le tireur", "faire faute"],
        "answer": "B",
        "explanation": "X1 protège l’axe et coupe la passe de sortie.",
    },

    # -----------------
    # LEVEL 2 - OFFENSE (compléter pour atteindre 10)
    # -----------------
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Poste haut",
        "prompt": "Dans l’option Poste haut, quand la balle ne va pas vite dans l’aile, on cherche…",
        "choices": ["un intérieur au poste haut", "un trap", "une remise", "un tir forcé"],
        "answer": "A",
        "explanation": "Option: intérieur au poste haut.",
    },
    {
        "level": 2,
        "type": "true_false",
        "play_name": "Petits en haut",
        "prompt": "Dans Petits en haut, 4 et 5 doivent arrondir leur course après l’écran.",
        "answer": True,
        "explanation": "Oui, pour ne pas se gêner.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "Sur contre-attaque, les ailiers occupent…",
        "choices": ["les 2 couloirs + 1 axe", "la raquette", "le poste bas", "le banc"],
        "answer": "A",
        "explanation": "3 ailiers: 2 couloirs, 1 axe.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, une passe qui avance te fait…",
        "choices": ["couper", "reculer", "rester", "faire un trap"],
        "answer": "A",
        "explanation": "Passe qui avance = je coupe.",
    },
    {
        "level": 2,
        "type": "true_false",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, la consigne c’est de dribbler le plus possible.",
        "answer": False,
        "explanation": "Non: limiter les dribbles.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Attaque placée complète",
        "prompt": "Si ta passe recule, tu dois…",
        "choices": ["te rapprocher du ballon", "t’écarter et renverser", "couper direct", "aller au rebond offensif"],
        "answer": "B",
        "explanation": "Passe qui recule = je m’écarte et on renverse.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, le rebondeur doit faire combien de dribbles max avant de lâcher si possible ?",
        "choices": ["1-2", "5-6", "0", "10"],
        "answer": "A",
        "explanation": "1-2 dribbles max.",
    },

    # -----------------
    # LEVEL 1 - OFFENSE (compléter pour atteindre 10)
    # -----------------
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Poste haut",
        "prompt": "Poste haut sert surtout quand la balle ne va pas vite…",
        "choices": ["dans l’aile", "au corner", "au poste bas", "en défense"],
        "answer": "A",
        "explanation": "Option utilisée si la balle ne va pas vite dans l’aile.",
    },
    {
        "level": 1,
        "type": "true_false",
        "play_name": "Attaque placée complète",
        "prompt": "En attaque placée complète, 'passe-coupe' fait partie des idées clés.",
        "answer": True,
        "explanation": "Oui: mouvement passe + coupe + lecture.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Contre-attaque",
        "prompt": "En contre-attaque, qui sécurise la balle au départ ?",
        "choices": ["le rebondeur", "l’arbitre", "le coach", "le banc"],
        "answer": "A",
        "explanation": "Le rebondeur sécurise puis passe vite.",
    },

    # -----------------
    # LEVEL 2 - INBOUND (compléter pour atteindre 10)
    # -----------------
    {
        "level": 2,
        "type": "true_false",
        "play_name": "7-5",
        "prompt": "Sur 7-5, après l’action, 5 anticipe le repli.",
        "answer": True,
        "explanation": "Oui, c’est dans la consigne: 5 anticipe le repli.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Spéciale fond",
        "prompt": "Sur Spéciale fond, qui monte vers la zone des lancers pour utiliser l’écran de 5 ?",
        "choices": ["1", "2", "3", "4"],
        "answer": "C",
        "explanation": "3 monte vers les lancers et utilise l’écran de 5.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Spéciale côté",
        "prompt": "Spéciale côté: si le Plan A ne marche pas, le Plan B c’est…",
        "choices": ["poste bas", "trap", "zone press", "contre-attaque"],
        "answer": "A",
        "explanation": "Plan B = jouer poste bas.",
    },
    {
        "level": 2,
        "type": "true_false",
        "play_name": "Remise côté",
        "prompt": "Sur remise côté, 1 est à l’opposé au départ.",
        "answer": True,
        "explanation": "Oui.",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Remise côté",
        "prompt": "Remise côté: après la passe, le remiseur doit sprinter plutôt vers…",
        "choices": ["la ligne de fond ou les lancers", "le banc", "le rond central", "le corner opposé"],
        "answer": "A",
        "explanation": "Consigne: sprinter dans le terrain (fond ou lancers).",
    },
    {
        "level": 2,
        "type": "mcq",
        "play_name": "Spéciale côté",
        "prompt": "Spéciale côté: celui qui n’a pas eu la balle (entre 1 et 3) va…",
        "choices": ["à l’opposé pour libérer l’espace", "au rebond offensif", "au milieu", "en défense"],
        "answer": "A",
        "explanation": "Il va à l’opposé pour libérer l’espace.",
    },
    {
        "level": 2,
        "type": "true_false",
        "play_name": "Spéciale fond",
        "prompt": "Sur Spéciale fond, 4 et 5 posent leurs écrans en même temps.",
        "answer": True,
        "explanation": "Oui.",
    },

    # -----------------
    # LEVEL 1 - INBOUND (compléter pour atteindre 10)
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
        "prompt": "Sur 7-5, 4 et 5 posent des écrans pour aider le shooteur.",
        "answer": True,
        "explanation": "Oui.",
    },
    {
        "level": 1,
        "type": "mcq",
        "play_name": "Remise côté",
        "prompt": "Sur remise côté, le remiseur est quel numéro dans le playbook ?",
        "choices": ["2", "5", "1", "4"],
        "answer": "A",
        "explanation": "Le playbook présente 2 comme remiseur sur cette action.",
    },

    # -----------------
    # LEVEL 3 - INBOUND (compléter pour atteindre 10)
    # -----------------
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Spéciale côté",
        "prompt": "Spéciale côté: si 2 reçoit la balle, la Phase 3 dit que 3 doit…",
        "choices": ["poser un écran à 2", "aller au rebond offensif", "revenir en défense", "faire un trap"],
        "answer": "A",
        "explanation": "Phase 3: 3 pose un écran à 2.",
    },
    {
        "level": 3,
        "type": "true_false",
        "play_name": "Remise côté",
        "prompt": "Sur remise côté, 2 doit sprinter dans le terrain après la passe.",
        "answer": True,
        "explanation": "Oui.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "7-5",
        "prompt": "Sur 7-5, après l’action, 4 fait plutôt…",
        "choices": ["rebond / ouvre poste bas", "repli immédiat", "trap", "sortie du terrain"],
        "answer": "A",
        "explanation": "Après l’action: 4 rebond / ouvre poste bas.",
    },
    {
        "level": 3,
        "type": "mcq",
        "play_name": "Spéciale fond",
        "prompt": "Spéciale fond: 5 se libère en utilisant l’écran de…",
        "choices": ["4", "3", "2", "1"],
        "answer": "A",
        "explanation": "5 utilise l’écran de 4.",
    },
]
