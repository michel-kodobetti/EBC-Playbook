# Personnaliser pour un autre plan de jeu

## Modifier les systèmes

1. Ajouter ou remplacer les entrées dans `backend/src/seed_data.py`.
2. Utiliser les catégories `defense`, `offense` et `inbound`.
3. Fournir `name`, `title`, `objective`, `key_rules`, `roles`, `keywords`.
4. Ajouter une URL vidéo et un temps de départ si disponible.
5. Redémarrer le backend pour que les données absentes soient ajoutées.

## Modifier les questions

Les questions peuvent être créées dans les fichiers de seed ou via `POST /api/questions` par un compte coach/admin.

Chaque question contient :

- `level`: 1, 2 ou 3
- `type`: `mcq` ou `true_false`
- `play_id`
- `prompt`
- `answer`
- `choices` pour les QCM
- `explanation`

Chaque combinaison niveau/catégorie doit idéalement contenir au moins dix questions.

## Modifier les couleurs et le nom

- Nom et icône : `frontend/app.json`.
- Couleurs : `frontend/src/theme/colors.ts`.
- Onglets : `frontend/app/_layout.tsx`.
- Identifiants natifs : `ios.bundleIdentifier` et `android.package`.

## Rebranding

Remplacer `frontend`, `com.example.ebcplaybook` et les noms de l’application uniquement après avoir réservé les identifiants iOS/Android auprès des boutiques.
