# API

Préfixe : `/api`

## Comptes

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`
- `POST /teams`

Les endpoints protégés utilisent `Authorization: Bearer <token>`.

## Contenu

- `GET /plays`
- `GET /plays/{play_id}`
- `POST /plays` — coach/admin
- `PUT /plays/{play_id}` — coach/admin
- `DELETE /plays/{play_id}` — coach/admin
- `POST /questions` — coach/admin

## Quiz

- `GET /quizzes/generate`
- `POST /quizzes/generate` — `{ "level": 1, "category": "defense", "mode": "theme", "seen": ["énoncé déjà affiché"] }` ; `category` et `mode` sont facultatifs. Retourne jusqu'à 10 questions distinctes et `cycle_restarted`, vrai lorsque le thème ou le niveau était épuisé.
- `POST /questions/reveal`
- `POST /quiz-attempts`
- `GET /quiz-attempts`

## Progression

- `GET /learning-path`
- `GET /progress/overview`

## Exemples

```json
{
  "email": "joueur@example.com",
  "password": "motdepasse-sécurisé",
  "display_name": "Alex",
  "role": "player",
  "team_code": "U15A"
}
```
