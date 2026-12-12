# Tests

## Backend

```powershell
cd backend
python -m pytest ..\backend_test.py
python -m pytest ..\deployment_readiness_test.py
```

Les scripts actuels vérifient les niveaux, thèmes, soumissions, erreurs, progression et parcours.

## Frontend

```powershell
cd frontend
npm run lint
npx tsc --noEmit
```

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
- Mode hors ligne avec tentative mise en attente.
- Reconnexion et synchronisation de la tentative.
