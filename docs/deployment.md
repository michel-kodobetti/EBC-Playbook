# Déploiement web

## Démo GitHub Pages

La démo est un site statique indépendant de l'API : ses fiches et quiz sont fictifs, les comptes et la progression sont désactivés et les résultats ne sont pas enregistrés. Son adresse prévue est `https://michel-kodobetti.github.io/EBC-Playbook/`. Le site sera public ; ne pas ajouter de données personnelles à la démo.

1. Sur GitHub, dans **Settings > Pages**, sélectionner **GitHub Actions** comme source. La disponibilité de Pages dépend de la visibilité du dépôt et du forfait GitHub.
2. Enregistrer et pousser les changements sur la branche `main` du dépôt `michel-kodobetti/EBC-Playbook`.
3. Dans **Actions**, suivre le workflow **Démo GitHub Pages**. Il peut aussi être lancé manuellement depuis l'onglet Actions.
4. Attendre la fin du déploiement, puis ouvrir l'adresse ci-dessus.

Le workflow construit le site en mode démo avec le sous-chemin `/EBC-Playbook`. Il inclut une redirection pour les liens directs et les rechargements de pages. Il n'active pas GitHub Pages à lui seul : il faut régler la source dans les paramètres du dépôt.

Pour construire localement avec Node.js 22 :

```powershell
cd frontend
npm ci
npm run test:demo
npm run build:demo
```

Le résultat est généré dans `frontend/dist`. Pour tester cet export, le serveur statique doit exposer ce dossier sous `/EBC-Playbook/`, pas à la racine.

## Version connectée

L'interface Expo est configurée en application monopage et peut être construite avec `npx expo export --platform web`. L'API FastAPI et MongoDB doivent être hébergés séparément : un hébergement de fichiers statiques comme GitHub Pages ne les exécute pas.

Avant le build, définir `EXPO_PUBLIC_BACKEND_URL` vers l'URL HTTPS de l'API. Côté API, configurer MongoDB et restreindre `CORS_ORIGINS` à l'origine exacte du site.

L'hébergement doit servir la page principale pour les routes de l'application, y compris au rechargement d'un lien direct. La configuration et la redirection de la démo GitHub Pages ne constituent pas un déploiement sécurisé de la version connectée.

**Ne pas publier l'application en l'état.** Le code actuel autorise notamment la sélection de rôles privilégiés à l'inscription et ne protège pas toutes les données utilisateur. Il faut revoir l'authentification, les autorisations et le stockage des sessions, puis tester le déploiement avant d'accueillir des joueurs.
