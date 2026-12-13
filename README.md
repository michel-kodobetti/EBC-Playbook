# EBC Playbook

Application web responsive pour apprendre un plan de jeu de basket avec des fiches, des quiz, des parcours et une progression. Elle est utilisable depuis un navigateur sur ordinateur ou téléphone.

## Stack

- Expo / React Native / Expo Router
- FastAPI
- MongoDB
- GitHub Actions

## Démarrage rapide

Lire [docs/getting-started.md](docs/getting-started.md).

## Démo web

La [démo publique](https://michel-kodobetti.github.io/EBC-Playbook/) utilise les fiches et questions du playbook. Elle n'utilise ni API ni compte : les résultats et la progression sont calculés et enregistrés dans le navigateur. Les données du playbook et les réponses sont publiques. Les étapes de publication sont décrites dans [docs/deployment.md](docs/deployment.md).

La progression reste normalement disponible après fermeture de la page, dans le même navigateur et sur le même appareil. Elle n'est pas synchronisée entre appareils et disparaît si les données du site sont effacées. La mémoire des questions déjà posées, elle, est limitée à l'onglet.

Le MVP est à tester sous cette forme. Des comptes, une progression partagée entre appareils et un classement sont envisagés ensuite ; les critères du classement et la solution technique restent à définir.

## Documentation développeur

La documentation est dans [docs/README.md](docs/README.md).

En dehors de la démo, l'interface web nécessite l'API FastAPI et MongoDB. La version connectée n'est pas prête à être exposée publiquement : l'authentification et l'autorisation doivent être sécurisées avant toute utilisation par des joueurs.

## Skills repository

Les procédures réutilisables sont disponibles dans `.github/skills/` :

- `expo-mobile-app`
- `firebase-account-auth`
- `fastapi-mongo-api`
- `offline-sync`
- `mobile-deployment`
