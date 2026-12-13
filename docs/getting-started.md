# Installation locale

## Prérequis

- Node.js 20.19 ou plus récent.
- npm 10 ou plus récent.
- Python 3.11 ou plus récent.
- MongoDB local ou MongoDB Atlas.
- VS Code.

## Backend

Depuis la racine du projet, créer `backend/.env` :

```dotenv
MONGO_URL=mongodb://127.0.0.1:27017
DB_NAME=ebc_playbook
CORS_ORIGINS=http://localhost:8081
```

Le service MongoDB doit être démarré. Dans un terminal PowerShell :

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:JWT_SECRET = "secret-de-test-local-uniquement"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload
```

Laisser ce terminal ouvert. L'API répond sur `http://127.0.0.1:8000/api/`. La route `/api/health` ne vérifie pas actuellement la connexion MongoDB.

## Frontend

Créer `frontend/.env.local` :

```dotenv
EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8000
```

Dans un second terminal à la racine :

```powershell
cd frontend
npm install
npm run web
```

Ouvrir l'adresse indiquée par Expo dans le navigateur. Si le port diffère de 8081, ajouter l'origine correspondante à `CORS_ORIGINS` et redémarrer l'API. Pour utiliser un navigateur sur un autre appareil, configurer l'adresse réseau du serveur et les règles de pare-feu ; `127.0.0.1` désigne toujours l'appareil courant.

## Tester dans VS Code

1. Démarrer MongoDB.
2. Démarrer le backend.
3. Démarrer l'interface web.
4. Ouvrir l'application dans un navigateur.
5. Créer un compte depuis l’onglet Compte.
6. Parcourir les fiches, lancer un quiz et vérifier la progression.

Cette configuration est réservée à des essais locaux : les comptes et les données ne sont pas suffisamment protégés pour une publication.
