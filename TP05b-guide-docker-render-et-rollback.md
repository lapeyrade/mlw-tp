# TP05b. Déployer deux versions Docker sur Render Free et tester le rollback

Ouvrez ce guide à l’étape 7 du [TP05a](TP05a-deployer-le-modele-credit-et-tester-le-rollback.ipynb).
Gardez le notebook ouvert. Vous alternerez entre le terminal, le tableau de
bord Render et **la cellule de l’étape 8**, utilisée à trois reprises.

| Moment | Action | Preuve à garder |
| --- | --- | --- |
| A | Déployer le modèle validé. | Commit A, déploiement Live, fichier `A.json`. |
| B | Introduire une erreur de poids volontaire sur le service de recette. | Commit B, déploiement Live, deux écarts dans `B.json`. |
| Retour | Restaurer le déploiement A sur la même URL. | Nouveau déploiement Live, `Retour.json`, même empreinte et mêmes scores qu’en A. |

Les captures d’interface proviennent de la documentation Render. Les noms
de services à l’écran sont des exemples. Utilisez votre dépôt privé et un
nouveau Web Service de recette distinct de celui du TP01b.

## 1. Construire l’image A et l’essayer sur le poste

Ouvrez un terminal à la racine de `mlw-tp`, puis entrez dans le dossier
indiqué par le notebook. Les commandes suivantes fonctionnent dans PowerShell
et dans Bash. Avec le corrigé, remplacez `participant` par `corrige`.

```sh
cd sorties/tp05/participant
docker version
docker build -t mlw-credit-tp05:a A
docker image inspect mlw-credit-tp05:a --format "{{.Id}}"
```

Le dernier argument de `docker build` est le **contexte**. C’est le dossier A,
qui contient le Dockerfile, le code et les poids. Si Docker indique que le
daemon est inaccessible, démarrez Docker Desktop ou le service Docker sur
la VM. Si la VM ne permet pas de lancer Docker, passez à l’étape 2 :
Render peut construire le même Dockerfile à distance.

![Construction de l’image, exécution du conteneur puis vérification des trois routes.](figures/tp05/image-et-conteneur.svg)

Lancez le conteneur avec un jeton **local** fictif. Le port 18050 du poste
transmet vers le port 10000 à l’intérieur du conteneur.

```sh
docker run --name mlw-tp05-local --rm -d -p 127.0.0.1:18050:10000 -e TP01_API_TOKEN=jeton-local-tp05 mlw-credit-tp05:a
```

1. Ouvrez [la santé locale](http://127.0.0.1:18050/health). Attendez `ok`.

2. Ouvrez [l’identité locale](http://127.0.0.1:18050/release). Retrouvez A
   et l’empreinte affichée dans le notebook.

3. Ouvrez [la documentation locale](http://127.0.0.1:18050/docs). Cliquez
   **Authorize**, saisissez le jeton local dans le champ Bearer, cliquez
   **Authorize**, **Close**, puis **POST /predict → Try it out**.

4. Collez le dossier suivant et cliquez **Execute**. Avec le modèle de
   référence, le code est 200 et le score vaut 22,5.

   ```json
   {
     "dossier_id": "DEMO-001",
     "revenu_mensuel_eur": 2400,
     "mensualite_eur": 600,
     "retards_recents": 1
   }
   ```

5. Fermez ce conteneur de TP dans le terminal.

   ```sh
   docker stop mlw-tp05-local
   ```

## 2. Pousser uniquement la livraison A dans son dépôt privé

1. Sur GitHub, cliquez **New repository**. Choisissez un nom, par exemple
   `mlw-credit-tp05`, puis **Private**. Créez-le vide et copiez son URL HTTPS.

2. Dans le terminal déjà ouvert à côté des dossiers A et B, copiez A dans
   un dossier distinct nommé `publication`. Les fichiers de A et B restent
   disponibles pour les exercices suivants. Le fichier `.gitattributes`
   préserve les octets du JSON, y compris si Git convertit les fins de ligne
   des autres fichiers sur Windows.

   ```sh
   uv run python -c "from shutil import copytree; copytree('A', 'publication')"
   git -C publication init -b main
   git -C publication add Dockerfile .dockerignore .gitattributes .gitignore api.py service.py modele-credit.json release.txt pyproject.toml uv.lock
   git -C publication diff --cached --stat
   git -C publication commit -m "A - Livrer le modele valide"
   ```

3. Remplacez `VOTRE-COMPTE/VOTRE-DEPOT` ci-dessous par votre dépôt.
   Si Git demande un nom ou un email, renseignez-les dans ce dépôt avant le
   commit. Authentifiez-vous auprès de GitHub si Git le demande.

   ```sh
   git -C publication remote add origin https://github.com/VOTRE-COMPTE/VOTRE-DEPOT.git
   git -C publication push -u origin main
   git -C publication rev-parse --short HEAD
   ```

4. Notez le SHA court du **commit A**. Sur GitHub, ouvrez la branche
   `main` et vérifiez que `release.txt` contient A et que le Dockerfile
   est à la racine.

## 3. Créer le Web Service Docker Free

1. Ouvrez le [tableau de bord Render](https://dashboard.render.com/).
   Cliquez **New → Web Service**.

   ![Menu de création Render avec Web Service.](figures/render/01-nouveau-service.jpg)

2. Choisissez **Git Provider**, puis **Connect** à côté de votre dépôt privé.
   Si le dépôt manque, ouvrez la configuration GitHub de l’intégration Render
   et donnez-lui accès au dépôt du TP. Revenez ensuite à la liste.

   ![Sélection du dépôt Git depuis le tableau de bord.](figures/render/02-source-git.png)

3. Donnez au service un nom disponible. Choisissez **Docker** dans
   **Language** ou **Runtime**, la branche `main` et une région proposée.
   Laissez **Root Directory** vide. Le Dockerfile est à la racine.

   ![Menu Language avec Docker sélectionné.](figures/tp05/runtime-docker.png)

4. Dans le champ **Dockerfile Path**, conservez `./Dockerfile`. Laissez
   **Docker Command** vide pour que le conteneur utilise son propre `CMD`.

   ![Champ de configuration du chemin vers le Dockerfile.](figures/tp05/chemin-dockerfile.png)

5. Dans **Instance Type**, sélectionnez **Free**. Pour piloter séparément
   les deux versions, choisissez **Auto-Deploy → Off** dans les options
   avancées. Si le réglage apparaît seulement après création, ouvrez
   **Settings → Build & Deploy** et désactivez-le avant de pousser B.

   ![Sélection de l’instance Free dans Render.](figures/render/04-offre-free.png)

6. Dans **Environment Variables**, ajoutez `TP01_API_TOKEN`. Générez un
   nouveau jeton pour Render avec la commande ci-dessous et copiez sa valeur
   dans le champ **Value**. Gardez cette valeur pour l’invite masquée du
   notebook. Le jeton du service public reste en dehors de Git et de l’image.

   ```sh
   uv run python -c "from secrets import token_urlsafe; print(token_urlsafe(32))"
   ```

   ![Nom et valeur d’une variable dans Render.](figures/render/05-environnement.png)

7. Dans **Advanced → Health Check Path**, saisissez `/health`. Cliquez
   **Deploy Web Service**. Dans **Events** ou **Deploys**, ouvrez le
   déploiement pour voir les étapes de construction et de démarrage.

   ![Chemin du contrôle de santé dans le service Render.](figures/render/06-health-check.png)

[Construire depuis un Dockerfile](https://render.com/docs/docker).
[Contrôles de santé HTTP](https://render.com/docs/health-checks).

## 4. Enregistrer la preuve A

1. Attendez l’état **Live** pour le commit A. Copiez l’URL HTTPS du service.
   Après une période d’inactivité, le premier appel peut devoir réveiller
   l’instance. Attendez le JSON de `/health` avant de conclure à un incident.

   ![Emplacement de l’URL publique du service dans le tableau de bord.](figures/render/08-url.png)

2. Ajoutez `/release` à l’URL dans le navigateur. Comparez l’empreinte
   à la référence locale.

3. Revenez à **TP05a, étape 8**. Collez l’URL seule dans `adresse`,
   choisissez `phase = "A"` et exécutez la cellule. Saisissez votre jeton
   quand il est demandé. Vérifiez **aucun écart** et la création de
   `preuves-render/A.json`. Gardez le déploiement A dans l’historique.

## 5. Déployer B et identifier la régression

1. Dans le terminal, toujours à côté de A et B, préparez l’image B
   si Docker est disponible. Copiez uniquement les deux fichiers modifiés
   dans `publication`. La comparaison Git doit montrer le changement de
   version et l’inversion du signe d’un coefficient.

   ```sh
   docker build -t mlw-credit-tp05:b B
   uv run python -c "from shutil import copyfile; copyfile('B/modele-credit.json','publication/modele-credit.json'); copyfile('B/release.txt','publication/release.txt')"
   git -C publication diff
   git -C publication add modele-credit.json release.txt
   git -C publication commit -m "B - Tester une erreur de conditionnement"
   git -C publication push
   git -C publication rev-parse --short HEAD
   ```

2. Notez le **commit B**. Sur Render, ouvrez votre service, cliquez
   **Manual Deploy → Deploy latest commit**. Dans **Events** ou **Deploys**,
   vérifiez que le SHA correspond à B. Attendez **Live**.

   ![Journal d’un déploiement dans le tableau de bord Render.](figures/render/07-journal.png)

3. Gardez la même URL. Ouvrez `/health` puis `/release`. La première route
   doit réussir, la seconde doit annoncer B.

4. Dans la cellule de l’étape 8, changez **uniquement** `phase = "B"`.
   Relancez. Les contrôles « poids de référence » et « scores de référence »
   échouent. Conservez `B.json`. Vous avez maintenant un motif mesuré
   pour revenir à A.

## 6. Revenir au déploiement A

1. Sur la page **Deploys**, repérez le premier déploiement **réussi** à
   partir du SHA de A noté à l’étape 2. Cliquez **Rollback** sur cette ligne.

2. Sur l’écran de confirmation, vérifiez le déploiement cible, puis cliquez
   **Rollback to this deploy**. Render démarre un nouveau déploiement à
   partir de l’artefact conservé. Notez son identifiant ou son heure.

   ![Commande Rollback sur un précédent déploiement réussi.](figures/tp05/rollback.png)

3. Attendez **Live**. Sur la **même URL**, ouvrez `/release` et comparez
   avec A. Revenez à la cellule de l’étape 8, mettez `phase = "Retour"`
   et exécutez-la. Les trois scores et l’empreinte doivent correspondre à A.

4. Ouvrez `preuves-render/Retour.json`. Si les scores restent ceux de B,
   vérifiez l’URL, le SHA choisi et l’état du nouveau déploiement.

L’offre Free permet de revenir aux **deux déploiements précédents les plus
récents**. Enchaînez A, B et le rollback sans déploiements intermédiaires.
Si A est sorti de la fenêtre, utilisez un revert Git et un déploiement manuel.
Consignez alors qu’une nouvelle image a été construite.
[Limites de l’offre Free](https://render.com/docs/free).
[Procédure et portée du rollback](https://render.com/docs/rollbacks).

## 7. Remettre la branche Git en cohérence et clôturer

1. Comparez la version servie (`/release`) à `release.txt` sur GitHub :
   Render sert A tandis que la branche pointe encore sur B.

2. Consultez le journal. Si le dernier commit est bien B, annulez **ce
   commit** par un nouveau commit de revert, puis poussez.

   ```sh
   git -C publication log -2 --oneline
   git -C publication revert --no-edit HEAD
   git -C publication push
   git -C publication show HEAD:release.txt
   ```

3. La dernière commande doit afficher A. Dans **Settings → Build & Deploy**,
   vérifiez **Auto-Deploy**. Le rollback via le tableau de bord désactive les
   déploiements automatiques. Pour cet exercice, gardez **Off**. L’équipe
   peut le réactiver une fois le correctif validé.

   ![Réglage Auto-Deploy dans le tableau de bord.](figures/tp05/auto-deploy.png)

4. Revenez au TP05a pour le compte rendu et le défi facultatif. Pour libérer
   les ressources après la séance, ouvrez **Settings** de votre service de
   TP et choisissez **Suspend Service** si vous souhaitez le conserver.
   Les preuves enregistrées dans le notebook restent sur votre poste.

### Lecture d’un essai réel

![Sur l’URL Render Free, deux dossiers changent de score en B puis retrouvent exactement leurs valeurs initiales.](figures/tp05/recette-render.svg)

Avec le modèle du cours, DEMO-003 a donné **52,3 → 2,0 → 52,3**.
Le service était joignable aux trois étapes. La restauration est établie
par l’empreinte, les trois prédictions et les contrôles HTTP réunis.

[Retour au TP05a](TP05a-deployer-le-modele-credit-et-tester-le-rollback.ipynb)
