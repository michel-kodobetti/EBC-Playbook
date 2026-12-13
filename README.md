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

Une démo autonome utilisant les fiches et questions du playbook est prévue pour GitHub Pages à l'adresse `https://michel-kodobetti.github.io/EBC-Playbook/`. Elle n'utilise ni API ni compte : le parcours et la progression sont simulés et enregistrés uniquement dans le navigateur. Les données du playbook et les réponses sont publiques. Les étapes de publication sont décrites dans [docs/deployment.md](docs/deployment.md).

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
