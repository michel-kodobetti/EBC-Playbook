# Tests

## Backend

Les scripts `backend_test.py` et `deployment_readiness_test.py` sont des scripts d'intégration historiques : ils dépendent respectivement d'un chemin absolu `/app/frontend/.env` et d'une URL distante codée en dur. Ne pas les lancer contre un service partagé sans avoir d'abord configuré un environnement de test isolé.

## Frontend

```powershell
cd frontend
npm run test:demo
npm run lint
npx tsc --noEmit
npm run build:demo
```

Les tests de la démo nécessitent Node.js 22. Le build de démo ignore les fichiers `.env` et n'appelle pas l'API.

## Validation manuelle minimale

- Création de compte joueur.
- Création de compte coach.
- Recherche et filtrage des fiches.
- Ouverture d’une fiche et d’une vidéo.
- Génération d’un quiz mix.
- Génération d’un quiz par thème.
- Correction question par question.
- Soumission complète.
- Affichage du résultat, des badges et de l’historique.
- Tester également avec une largeur de fenêtre de téléphone.
