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

La démo actuelle n'utilise aucun compte et expose publiquement ses questions et réponses. Ses résultats locaux ne sont pas adaptés à un classement fiable.

Avant toute publication de la version connectée, choisir et sécuriser l'authentification, les sessions et les autorisations côté serveur. Corriger notamment la sélection de rôles privilégiés à l'inscription et la protection incomplète des données utilisateur. Une authentification locale exige notamment vérification des emails, expiration et renouvellement sécurisés des sessions et protection contre les attaques par force brute.

Pour les futures données joueurs, définir les informations accessibles à chacun, limiter leur collecte, prévoir suppression et sauvegardes, et examiner les obligations applicables aux mineurs. Un futur classement doit vérifier scores et temps côté serveur autant que possible : le navigateur et les réponses qu'il envoie ne sont pas une source fiable.
