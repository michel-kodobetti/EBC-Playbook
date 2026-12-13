# Architecture

## Vue d’ensemble

```text
Navigateur web (ordinateur / téléphone)
                |
                | HTTPS JSON
                v
FastAPI REST + authentification locale
                |
                v
MongoDB (users, teams, plays, questions, attempts)
```

## Frontend

- Expo Router fournit les écrans et la navigation par onglets.
- React Native Web affiche les composants dans le navigateur.
- TanStack Query charge les fiches et utilise un cache en mémoire.
- Zustand conserve le quiz en cours.
- AsyncStorage conserve les caches et sessions ; ce stockage n'est pas chiffré sur le web.
- Les écrans métier sont dans `frontend/app/`.
- Les API et modèles sont dans `frontend/src/features/`.

## Backend

- `backend/server.py` contient les routes FastAPI.
- `backend/src/auth.py` fournit les tokens locaux et contient une vérification Firebase côté serveur. Le frontend ne propose pas encore de connexion Firebase complète.
- `backend/src/seed_data.py` contient les fiches initiales.
- `backend/src/seed_questions.py` et `seed_questions_extra.py` contiennent les questions.

## Modèles métier

- `Play`: système, catégorie, objectif, règles, rôles, mots-clés et sources.
- `Question`: niveau, type, réponse, explication et système associé.
- `QuizAttempt`: tentative, score, durée, réponses, catégorie et série.
- `User`: compte, rôle, équipe et données Firebase.
- `Team`: équipe, code d’adhésion et propriétaire.
