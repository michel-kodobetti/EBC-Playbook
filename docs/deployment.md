# Déploiement web

## Démo GitHub Pages

La démo est un site statique indépendant de l'API, publié à l'adresse [EBC Playbook](https://michel-kodobetti.github.io/EBC-Playbook/). Elle utilise les fiches et les questions du playbook, sans compte : les résultats, badges et parcours sont calculés et enregistrés dans le navigateur et ne sont ni synchronisés ni partagés entre appareils. Ils persistent normalement après fermeture de la page dans le même navigateur, mais l'effacement des données du site les supprime ; la navigation privée peut également les supprimer. La mémoire des questions déjà posées est, elle, limitée à l'onglet. Le nombre de questions peut être inférieur à dix pour certains thèmes. Les données et réponses sont publiques : ne pas ajouter de données personnelles.

Les joueurs n'ont besoin que d'un navigateur et d'une connexion pour accéder à la démo ; ils n'ont pas à installer Node.js ou MongoDB. Node.js sert à construire et tester le frontend, y compris dans GitHub Actions. MongoDB sert à la version connectée, pas à la démo.

Les données de la démo sont générées depuis les fichiers `backend/src/seed_data.py`, `seed_questions.py` et `seed_questions_extra.py`. Après toute modification de ces fichiers, exécuter `python frontend/scripts/generate-demo-data.py` depuis la racine et inclure le fichier TypeScript généré. Le workflow vérifie qu'il est à jour.

Chaque fiche et chaque question du playbook fourni présente un schéma extrait du PDF : lorsqu'aucun schéma précis n'est associé à une question, celui de son système sert de référence. Les associations sont définies dans `frontend/src/features/quiz/illustration-map.ts`. Les images peuvent être régénérées avec PyMuPDF et `python frontend/scripts/extract-playbook-illustrations.py <chemin-vers-le-PDF>`. Les schémas issus du créateur de jeux du document original ont été réalisés avec The Hoops Geek Play Creator. Vérifier les associations et les droits d'utilisation avant de changer de playbook.

La notation des textes est adaptée à l'affichage dans `frontend/src/features/playbook/player-notation.ts` : nos joueurs sont X1 à X5, sans modifier les identifiants de quiz ni les données enregistrées. Les schémas offensifs d'origine utilisent parfois des chiffres seuls pour nos joueurs ; une légende l'indique. Pour un autre playbook ou des textes modifiés, revoir explicitement ces correspondances et les schémas.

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
