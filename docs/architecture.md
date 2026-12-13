# Architecture

## Démo web actuelle

La démo GitHub Pages est un site statique interactif : les fiches, questions, réponses et schémas sont livrés au navigateur. Les quiz, corrections, résultats, badges et parcours y sont calculés sans API ni base de données. Le contenu et les réponses sont publics.

Les résultats des quiz terminés sont stockés localement dans le navigateur via AsyncStorage. Ils persistent normalement après fermeture de la page, mais restent propres au navigateur et à l'appareil ; l'effacement des données du site ou la navigation privée peuvent les supprimer. Il n'y a pas de compte, de synchronisation entre appareils ni de classement partagé.

Les questions déjà affichées sont mémorisées par niveau dans `sessionStorage` jusqu'à la fermeture de l'onglet. Ce stockage est distinct de la progression : un quiz peut être plus court lorsqu'il reste peu de questions inédites, et un thème épuisé recommence. Les corrections apparaissent à la fin.

## Version connectée existante

L'architecture ci-dessous décrit le code connecté existant, non utilisé par la démo et non prêt pour une publication auprès des joueurs.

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
- Les questions déjà affichées sont mémorisées par niveau pendant la session : `sessionStorage` sur le web (jusqu'à fermeture de l'onglet), mémoire de l'application sur mobile.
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

## Évolutions envisagées après le MVP

- Associer les résultats à un compte et les synchroniser entre appareils, avec une session persistante sécurisée sur chaque appareil.
- Permettre l'accès aux données partagées et un classement, sous réserve de définir les informations visibles, les autorisations et les critères de classement, notamment le rôle de la rapidité.
- Choisir l'hébergement et l'authentification : le backend FastAPI/MongoDB est une piste existante, un service géré en est une autre. Ne pas exposer le backend actuel sans correction des problèmes décrits dans [Sécurité](security.md).
- Étudier une éventuelle importation de la progression locale vers un compte ; elle n'est pas automatique et reste à définir.

Le classement nécessitera des résultats vérifiés côté serveur et des mesures adaptées contre la falsification ; un chronométrage ou un score fourni uniquement par le navigateur ne constitue pas une preuve fiable.
