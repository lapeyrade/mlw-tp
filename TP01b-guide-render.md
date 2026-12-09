# TP01b. Déployer votre API sur Render Free

Ouvrez ce guide après l’étape 8 du [notebook TP01a](TP01a-tester-et-deployer-une-api.ipynb),
quand votre API locale renvoie le score de référence et les trois statuts
attendus (200, 401 et 422). Vous allez déployer cette même API sur Render,
puis rejouer les tests du notebook avec votre URL HTTPS.

Les captures proviennent de la documentation Render. Les noms de services,
réglages et valeurs illustrés sont ceux de leurs exemples. Utilisez les
valeurs indiquées dans le texte et les tableaux de ce guide.

## Avant d’ouvrir Render

- Préparez votre propre dépôt Git distant. Placez à sa racine votre fichier
  `api.py` complété, votre `modele-credit.json`, puis `pyproject.toml`,
  `uv.lock`, `.python-version` et `.gitignore`. Vérifiez que le commit poussé
  sur la branche contient ces fichiers. Render doit avoir accès à ce dépôt.

  Si vous commencez avec le dossier du cours, créez un **nouveau dépôt privé**
  dans GitHub, sans README initial. Dans le terminal, depuis `mlw-tp`, créez
  un dossier voisin qui contiendra uniquement votre service. Si vous avez déjà
  un dépôt pour votre API, passez directement au test local.

  Sous Windows, exécutez ces commandes dans PowerShell.

  ```powershell
  New-Item -ItemType Directory ../mlw-api-tp01 -ErrorAction Stop
  Copy-Item api.py, modele-credit.json, pyproject.toml, uv.lock, .python-version, .gitignore -Destination ../mlw-api-tp01
  ```

  Sous Linux ou macOS, utilisez le terminal.

  ```sh
  mkdir ../mlw-api-tp01 && cp api.py modele-credit.json pyproject.toml uv.lock .python-version .gitignore ../mlw-api-tp01/
  ```

  **Sur les deux systèmes**, remplacez `VOTRE-COMPTE/VOTRE-DEPOT` par le
  nom de votre dépôt privé. La commande `diff` doit afficher les six fichiers.
  Après le push, ouvrez la branche `main` sur GitHub pour les retrouver.

  ```sh
  git -C ../mlw-api-tp01 init -b main
  git -C ../mlw-api-tp01 add api.py modele-credit.json pyproject.toml uv.lock .python-version .gitignore
  git -C ../mlw-api-tp01 diff --cached --stat
  git -C ../mlw-api-tp01 commit -m "Déployer mon API de crédit"
  git -C ../mlw-api-tp01 remote add origin https://github.com/VOTRE-COMPTE/VOTRE-DEPOT.git
  git -C ../mlw-api-tp01 push -u origin main
  ```

- Testez d’abord l’API avec la [procédure locale](README.md#démarrer-en-local).
  Ouvrez `http://127.0.0.1:8000/health` dans le navigateur. Vous devez voir
  `status: ok` et `version_modele: credit-v1` dans la réponse JSON.

- Préparez un jeton distinct pour le service Render. Générez-le depuis votre
  terminal et gardez-le pour la saisie de la variable d’environnement.

  ```sh
  uv run python -c "from secrets import token_urlsafe; print(token_urlsafe(24))"
  ```

## 1. Créer un Web Service

1. Ouvrez le [tableau de bord Render](https://dashboard.render.com/) et
   sélectionnez votre espace de travail.
2. Cliquez **New**, en haut à droite, puis **Web Service**.

![Menu New du tableau de bord Render avec Web Service parmi les types de services.](figures/render/01-nouveau-service.jpg)

[Capture Render, premier déploiement](https://render.com/docs/your-first-deploy#1-connect-your-repo)

## 2. Sélectionner le dépôt

1. Choisissez **Git Provider**. Si GitHub est proposé dans la liste des
   fournisseurs, sélectionnez-le.
2. Repérez votre dépôt contenant votre API. Si le dépôt manque, vérifiez quel
   compte Git est connecté et que l’intégration Render a accès à ce dépôt.
3. Cliquez **Connect** sur la ligne de ce dépôt pour ouvrir le formulaire.

![Liste des dépôts. Bouton Connect à droite du dépôt à utiliser.](figures/render/02-source-git.png)

[Capture Render, connecter un dépôt](https://render.com/docs/your-first-deploy#1-connect-your-repo)

## 3. Renseigner le service et les commandes

Complétez la partie supérieure du formulaire. `uv.lock` à la racine permet
au runtime Python de Render d’utiliser `uv`. Le runtime utilise la branche
sélectionnée et fournit le port au démarrage.

| Champ | Valeur |
| --- | --- |
| **Name** | Un nom disponible, par exemple `mlw-tp01-vos-initiales`. |
| **Language** ou **Runtime** | Python 3. |
| **Branch** | La branche qui contient le TP, généralement `main`. |
| **Region** | Une région disponible pour votre espace de travail. |
| **Root Directory** | Laissez vide si les fichiers sont à la racine du dépôt. |
| **Build Command** | `uv sync --locked --no-dev` |
| **Start Command** | `uv run --no-sync uvicorn api:app --host 0.0.0.0 --port $PORT` |

Le *build* installe les dépendances décrites dans `uv.lock`. Le *start* ouvre
le serveur FastAPI. `$PORT` est la valeur fournie par Render au service.

![Champs Build Command et Start Command dans les paramètres d’un service Render.](figures/render/03-commandes.png)

La capture sert à repérer les deux champs. Remplacez les commandes `npm` visibles par les commandes `uv` du tableau.

[Capture et explications Render, commandes de déploiement](https://render.com/docs/deploys#build-command)

## 4. Sélectionner Free

1. Descendez jusqu’à **Instance Type** ou **Compute**.
2. Cliquez **Free**. Vérifiez la sélection avant d’aller plus bas.

![Plan de calcul Free sélectionné pour un Web Service Render.](figures/render/04-offre-free.png)

[Capture Render, offre gratuite](https://render.com/docs/free)

## 5. Ajouter le jeton du service

1. Repérez **Environment Variables** dans le formulaire. Cliquez **Add
   Environment Variable** ou **Add variable**, selon l’écran affiché.
2. Saisissez `TP01_API_TOKEN` dans le champ **Key**.
3. Collez le jeton généré dans **Value**. Gardez cette valeur pour le
   notebook. Dans le code et dans les supports partagés, conservez seulement
   le nom de la variable.

Sur un service déjà créé, ces champs sont dans **Environment**. Après une
modification du jeton, utilisez **Save and deploy** pour l’appliquer au service.

![Liste des variables d’environnement et de leurs valeurs dans le tableau de bord Render.](figures/render/05-environnement.png)

[Capture Render, variables d’environnement et secrets](https://render.com/docs/configure-environment-variables)

## 6. Configurer le contrôle de santé

1. Dépliez **Advanced** en bas du formulaire.
2. Dans **Health Check Path**, saisissez `/health`.
3. Si le service existe déjà, ouvrez **Settings**, puis **Health Checks**
   pour définir ou vérifier le même chemin.

Render interroge cette route sans envoyer de jeton. L’API renvoie `200` si sa
configuration est prête et `503` si la variable `TP01_API_TOKEN` manque.

![Champ Health Check Path dans les paramètres du service Render.](figures/render/06-health-check.png)

Sur votre service de crédit, vérifiez que le champ enregistré contient exactement `/health`.

[Capture Render, contrôle de santé](https://render.com/docs/health-checks)

## 7. Déployer et lire les logs

1. Vérifiez que l’instance est **Free** et cliquez **Deploy Web Service**.
2. Dans **Deploys** ou **Events**, ouvrez le déploiement en cours.
3. Suivez le journal. Cherchez d’abord la réussite du build, puis le lancement
   d’Uvicorn. Attendez l’état **Live** avant de distribuer l’URL du service.

![Journal Render montrant les étapes du build d’un service Python.](figures/render/07-journal.png)

[Capture Render, suivi du déploiement](https://render.com/docs/your-first-deploy#5-monitor-your-deploy)

## 8. Vérifier et documenter votre API

1. Copiez l’URL HTTPS `https://…onrender.com` affichée en haut du service.
2. Ajoutez `/health` dans la barre d’adresse. Attendez le JSON avec
   `"status": "ok"` et `"version_modele": "credit-v1"`.
3. Ouvrez `/docs` pour voir le contrat interactif. Les deux opérations
   s’appellent `GET /health` et `POST /predict`.
4. Dans le [notebook TP01a](TP01a-tester-et-deployer-une-api.ipynb), passez en mode
   `render`, indiquez l’URL sans suffixe `/health` et saisissez le jeton à
   l’invite. Relancez les tests de l’étape 8 : DEMO-001 doit obtenir le
   même score qu’en local avec `credit-v1` (HTTP `200`). Vérifiez aussi
   l’absence de jeton (`401`) et le dossier avec un revenu nul (`422`).
5. Notez votre URL et les statuts obtenus dans votre fiche de recette.
   Revenez à l’étape 10 du TP01a et gardez le service en ligne pour tester
   votre fichier `verifier_api.py` avec la même commande qu’en local. Après
   ces vérifications, suspendez le service. Vous pourrez faire le
   [TP02](TP02-evaluer-et-expliquer-le-modele-credit.ipynb) en local.

![Lien HTTPS onrender.com sous le nom du service.](figures/render/08-url.png)

[Capture Render, ouvrir l’URL du service](https://render.com/docs/your-first-deploy#6-open-your-app)

## Si un appel échoue

| Observation | Contrôle à faire |
| --- | --- |
| Première requête lente ou page de chargement | Après 15 minutes sans trafic, le service Free se met en veille. Ouvrez `/health`, attendez le JSON puis relancez votre cellule. |
| Build en échec | Vérifiez la branche, le chemin racine et la présence de `uv.lock`. Lisez la première erreur du journal. |
| `modele-credit.json` introuvable | Vérifiez que le fichier produit pendant l’entraînement figure dans le commit déployé, à côté de `api.py`. |
| Service incapable de démarrer | Vérifiez `api:app`, l’hôte `0.0.0.0` et `$PORT` dans la commande de démarrage. |
| `/health` répond `503` | Vérifiez `TP01_API_TOKEN` et le redéploiement de la configuration. |
| `/predict` répond `401` | Vérifiez le jeton et l’en-tête `Authorization: Bearer …`. |
| `/predict` répond `422` | Comparez le JSON envoyé au contrat affiché dans `/docs`. |

Si le service distant ne répond pas, reprenez le notebook en mode `local`
avec la procédure du [README](README.md#démarrer-en-local).

[Limites de l’offre gratuite Render](https://render.com/docs/free)
