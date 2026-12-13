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

## Validation manuelle du MVP publié

- Sur ordinateur et téléphone, ouvrir la démo, rechercher et filtrer les fiches, puis ouvrir une fiche et son schéma.
- Terminer un quiz mixte et un quiz par thème : vérifier les schémas, le passage à la question suivante et le récapitulatif des corrections à la fin.
- Vérifier l'absence de doublons dans un quiz et entre quiz de même niveau durant l'onglet, sauf après épuisement des questions disponibles.
- Vérifier le résultat et la progression, fermer puis rouvrir la page dans le même navigateur : la progression doit rester disponible.
- Vérifier que la progression n'est pas partagée avec un autre navigateur ou appareil ; la mémoire des questions vues repart à la fermeture de l'onglet.
- Tester la lisibilité et la navigation à une largeur de téléphone.

## Version connectée

Tester séparément les comptes, les autorisations, les tentatives et la synchronisation dans un environnement isolé. Le backend actuel n'est pas prêt à être publié auprès des joueurs ; voir [Sécurité](security.md).
