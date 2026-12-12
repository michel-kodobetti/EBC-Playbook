# Déploiement iOS et Android

## 1. Identifiants

Choisir une fois et ne plus les modifier :

- iOS `bundleIdentifier`
- Android `package`
- nom public
- icône
- splash screen

## 2. Backend

Déployer `backend/` sur un hébergement Python compatible, puis configurer :

- `MONGO_URL`
- `DB_NAME`
- `JWT_SECRET`
- `CORS_ORIGINS`
- `GOOGLE_APPLICATION_CREDENTIALS` ou `FIREBASE_PROJECT_ID`

## 3. Frontend

Définir `EXPO_PUBLIC_BACKEND_URL` vers l’URL HTTPS publique.

## 4. Build Android

Avec EAS ou une autre procédure de build, exécuter :

```powershell
cd frontend
npx eas build --platform android
```

## 5. Build iOS

Sur macOS :

```bash
cd frontend
npx eas build --platform ios
```

La signature iOS nécessite un compte Apple Developer.

## 6. Publication

- Android: Google Play Console.
- iOS: App Store Connect.
- Prévoir les captures d’écran, politiques de confidentialité, mentions légales et informations d’âge.
