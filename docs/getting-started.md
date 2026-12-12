# Installation locale

## Prérequis

- Node.js 20 ou plus récent.
- npm 10 ou plus récent.
- Python 3.11 ou plus récent.
- MongoDB local ou MongoDB Atlas.
- VS Code.
- Android Studio pour Android.
- macOS + Xcode pour compiler iOS.

## Backend

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
copy ..\\.env.example .env
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

Configure au minimum `MONGO_URL`, `DB_NAME` et `JWT_SECRET`.

Le test de santé est disponible sur `http://127.0.0.1:8000/api/health`.

## Frontend

```powershell
cd frontend
npm install
copy .env.example .env.local
npm run start
```

Définissez `EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8000`.

## Tester dans VS Code

1. Démarrer MongoDB.
2. Démarrer le backend.
3. Démarrer Expo.
4. Ouvrir l’application dans Expo Go ou un émulateur.
5. Créer un compte depuis l’onglet Compte.
6. Parcourir les fiches, lancer un quiz et vérifier la progression.
