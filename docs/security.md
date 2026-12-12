# Sécurité

## Règles obligatoires

- Ne jamais mettre `JWT_SECRET` dans le frontend.
- Ne jamais publier une clé privée Firebase.
- Utiliser uniquement HTTPS en production.
- Restreindre `CORS_ORIGINS` aux domaines autorisés.
- Ne pas accepter les données arbitraires de joueur sans authentification.
- Limiter les routes de coach/admin.
- Ajouter des limites de taille aux requêtes.
- Sauvegarder MongoDB régulièrement.

## Authentification

Le backend prend actuellement en charge :

1. JWT local pour le développement rapide.
2. Vérification Firebase Admin lorsque `GOOGLE_APPLICATION_CREDENTIALS` ou `FIREBASE_PROJECT_ID` est configuré.

Avant publication, Firebase doit devenir la source principale de comptes ou l’authentification locale doit être renforcée par email vérifié, expiration courte, rotation de secret et protection anti-brute-force.
