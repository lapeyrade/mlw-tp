# MLW. MLOps, déploiement de machine learning en production

Vous travaillez sur des dossiers de crédit fictifs. Vous entraînez un petit
modèle, exportez ses paramètres, puis écrivez votre propre API FastAPI pour
rendre ses prédictions accessibles. Au TP02, vous reprenez ce modèle pour
compter les erreurs et expliquer deux scores individuels. Au TP03, vous
comparez la taille, la latence et la qualité de localisation de trois
versions d’un détecteur préentraîné, sur CPU. Au TP04, vous choisissez une
variante selon les contraintes du matériel, puis vérifiez cette décision sur
un lot de test réservé. Au TP05, vous reprenez le modèle de crédit,
le déployez dans un conteneur Docker et vérifiez un rollback sur Render Free.
Au TP06, vous surveillez les requêtes et les verdicts différés, puis rétablissez
la même API après une panne sur Kubernetes local.

![La requête part du notebook vers FastAPI. Le service vérifie le jeton et le JSON puis renvoie un statut et une réponse.](figures/trajet-requete.svg)

| Support | Utilisation |
| --- | --- |
| [TP01a. Du modèle à votre API](TP01a-tester-et-deployer-une-api.ipynb) | Entraîner le modèle, écrire l’API et créer `verifier_api.py` pour la tester en local et sur Render. Défi facultatif sur la version du modèle. |
| [`api.py`](api.py) | Point de départ à compléter pendant le TP. |
| [TP01b. Guide Render Free](TP01b-guide-render.md) | Après les tests locaux de l’étape 8, déployez votre API, puis revenez au notebook pour tester votre URL HTTPS. |
| [Corrigé du TP01a](corrections/TP01a-tester-et-deployer-une-api.ipynb) | Code complet, résultats attendus et explications. |
| [TP02. Évaluer et expliquer le modèle de crédit](TP02-evaluer-et-expliquer-le-modele-credit.ipynb) | Comparer deux seuils de revue, expliquer un score avec LIME et SHAP, puis examiner un dossier mal classé. |
| [Corrigé du TP02](corrections/TP02-evaluer-et-expliquer-le-modele-credit.ipynb) | Calculs expliqués, lecture des figures et défi corrigé sur le choix de la population de référence. |
| [TP03. Optimiser un détecteur ONNX](TP03-optimiser-un-detecteur-onnx.ipynb) | Appliquer le pruning et la quantification INT8 à YuNet, puis mesurer leurs effets sur les mêmes images. |
| [Corrigé du TP03](corrections/TP03-optimiser-un-detecteur-onnx.ipynb) | Mesures expliquées, comparaison sous contrainte de taille et défi de pruning fort. |
| [TP04. Choisir une variante du détecteur](TP04-choisir-une-variante-du-detecteur.ipynb) | Comparer deux cibles, mesurer le temps du JPEG aux boîtes, geler un candidat et prononcer la recette. |
| [Corrigé du TP04](corrections/TP04-choisir-une-variante-du-detecteur.ipynb) | Décisions expliquées, diagnostic par scène et défi facultatif sur la marge de latence. |
| [TP05a. Déployer le modèle de crédit et tester le rollback](TP05a-deployer-le-modele-credit-et-tester-le-rollback.ipynb) | Préparer deux livraisons, détecter un écart de score et vérifier le retour à la référence. |
| [TP05b. Guide Docker et Render Free](TP05b-guide-docker-render-et-rollback.md) | Construire les images, déployer A puis B sur la même URL et restaurer A. |
| [Corrigé du TP05a](corrections/TP05a-deployer-le-modele-credit-et-tester-le-rollback.ipynb) | Verdicts expliqués, mesures d’une recette publique et défi sur les relations entre scores. |
| [TP06a. Superviser le modèle et rétablir son service](TP06a-superviser-le-modele-et-reprendre-le-service.ipynb) | Analyser les erreurs, le p95, la dérive des entrées et les verdicts connus, puis vérifier la reprise. |
| [TP06b. Guide Kubernetes local](TP06b-guide-kubernetes.md) | Après l’étape 5 du notebook, déployer A, diagnostiquer une sonde défaillante et restaurer le service. |
| [Corrigé du TP06a](corrections/TP06a-superviser-le-modele-et-reprendre-le-service.ipynb) | Interprétation des mesures, preuves de reprise et défi corrigé sur une baisse du rappel à entrées constantes. |

## Passer d’un cas à l’autre

- **Crédit, TP01 et TP02.** Conservez votre fichier `api.py` et les poids dans `modele-credit.json`. Le TP02 retrouve le même modèle et explique ses scores.
- **Détection d’images, TP03 et TP04.** Le TP03 écrit trois variantes dans `sorties/tp03/participant`. Le corrigé écrit dans `sorties/tp03/corrige`. Le TP04 affiche la provenance du trio évalué et garde le jeu de recette fermé jusqu’au choix du modèle.
- **Retour au crédit, TP05 et TP06.** La version A sert de référence pour le déploiement, le rollback, puis la supervision. Chaque TP propose une référence fournie si vous commencez directement par cette étape.

Ce parcours reprend le [programme MLW d’ORSYS](https://www.orsys.fr/formation/mlw). Les benchmarks se font sur le CPU de votre poste. Le guide TP06b permet de reproduire la panne sur Kubernetes local ou d’interpréter les trois relevés fournis.

## Installer les outils depuis le terminal

Pour le TP 01, utilisez **Git** pour partager le code, **uv** pour installer
Python et les dépendances, et **VS Code** pour exécuter le notebook. Docker
servira lors des exercices sur les conteneurs. Vous pouvez terminer le TP 01,
y compris le déploiement sur Render, avant de l’installer.

### Windows

Dans **PowerShell**, installez les outils qui manquent sur votre poste.

```powershell
winget install --id Git.Git --exact --source winget
winget install --id astral-sh.uv --exact --source winget
winget install --id Microsoft.VisualStudioCode --exact --source winget
```

Fermez puis rouvrez PowerShell pour qu’il reconnaisse les commandes.
Passez ensuite à [Démarrer en local](#démarrer-en-local) pour préparer le notebook.

**Pour les exercices Docker**, Docker Desktop utilise le sous-système Linux
de Windows (WSL 2). Si WSL est absent, ouvrez PowerShell **en tant
qu’administrateur**, exécutez la commande suivante et redémarrez Windows si
demandé.

```powershell
wsl --install --no-distribution
```

Mettez WSL à jour et installez Docker Desktop.

```powershell
wsl --update
winget install --id Docker.DockerDesktop --exact --source winget
```

Ouvrez **Docker Desktop** depuis le menu Démarrer. Quand le moteur est prêt,
ouvrez un nouveau PowerShell et lancez un premier conteneur.

```powershell
docker run --rm hello-world
```

Le message attendu est `Hello from Docker!`. Sur une VM Windows, si WSL 2
signale que la virtualisation est indisponible, signalez-le au formateur.
[Installation de Docker Desktop sous Windows](https://docs.docker.com/desktop/setup/install/windows-install/)

### macOS

Dans **menu Apple () > À propos de ce Mac**, vérifiez la puce et la version
de macOS. Pour exécuter les notebooks en local, le paquet ONNX Runtime du
projet exige une puce **Apple Silicon** et **macOS 14 ou ultérieur**.
Sur un Mac Intel ou un macOS plus ancien, utilisez la VM Linux de formation.
Cette dépendance est installée par `uv sync --locked` dès le premier TP.

**Pour commencer le TP01**, ouvrez Terminal et tapez `brew --version`.
Si la commande est introuvable, installez [Homebrew](https://brew.sh/)
avec la commande suivante. À la fin, exécutez les commandes affichées sous
**Next steps** pour rendre `brew` disponible dans votre terminal.

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Installez Git et uv. Si VS Code est déjà installé, vous pouvez sauter la
deuxième commande.

```sh
brew install git uv
brew install --cask visual-studio-code
code --version
```

Si `code` est introuvable, ouvrez VS Code depuis Applications, appuyez sur
**Cmd + Maj + P**, cherchez `Shell Command` et choisissez **Install 'code'
command in PATH**. Rouvrez Terminal. Passez ensuite à
[Démarrer en local](#démarrer-en-local) pour cloner le dépôt, installer
Python 3.13 et sélectionner le noyau du notebook.

**Pour le TP05**, installez Docker Desktop, puis lancez-le.

```sh
brew install --cask docker-desktop
open -a Docker
```

Terminez la configuration dans Docker Desktop. Quand le moteur est démarré,
exécutez `docker run --rm hello-world` dans Terminal. Le message
`Hello from Docker!` confirme que vous pouvez lancer un conteneur.

**Pour le TP06**, gardez Docker Desktop ouvert. Installez `kind` pour créer
le cluster local et `kubectl` pour lui envoyer des commandes.

```sh
brew install kind
command -v kubectl >/dev/null || brew install kubectl
kind version
kubectl version --client
```

Le [guide TP06b](TP06b-guide-kubernetes.md) indique quand créer le cluster.

### Linux (Ubuntu ou Debian)

Dans un terminal Bash, installez Git et uv.

```bash
sudo apt update
sudo apt install -y git curl ca-certificates
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

Si VS Code manque sur la VM, téléchargez le paquet Microsoft adapté au
processeur et installez-le avec `apt`.

```bash
arch=$(dpkg --print-architecture)
if [ "$arch" = amd64 ]; then arch=x64; fi
paquet_code=$(mktemp --suffix=.deb)
curl -fL "https://update.code.visualstudio.com/latest/linux-deb-${arch}/stable" -o "$paquet_code" && sudo apt install -y "$paquet_code"
```

Passez à [Démarrer en local](#démarrer-en-local) pour préparer le notebook.
[Installation de VS Code sous Linux](https://code.visualstudio.com/docs/setup/linux)

**Pour les exercices Docker**, sur une VM de formation où Docker Engine
manque, utilisez le script d’installation officiel. Si Docker est déjà
installé, passez directement au test `hello-world`.

```bash
script_docker=$(mktemp)
curl -fsSL https://get.docker.com -o "$script_docker" && sudo sh "$script_docker"
sudo systemctl start docker
sudo docker run --rm hello-world
```

Le message `Hello from Docker!` confirme que le moteur fonctionne. Ouvrez ensuite
un terminal avec le compte qui exécutera les TP et lancez `docker info` sans
`sudo`. Les TP05 et TP06 utilisent Docker avec ce compte. Si l’accès est refusé,
demandez à l’administrateur de la VM de configurer l’accès au moteur ou un
[moteur Docker en mode rootless](https://docs.docker.com/engine/security/rootless/).
[Docker sur Ubuntu](https://docs.docker.com/engine/install/ubuntu/) et
[Docker sur Debian](https://docs.docker.com/engine/install/debian/).

## Démarrer en local

Une fois Git et uv installés, récupérez les six TP et leurs données depuis le terminal.

```sh
git clone https://github.com/lapeyrade/mlw-tp.git
cd mlw-tp
```

1. Sur Windows, macOS ou Linux, ouvrez un terminal dans le dossier contenant
   `pyproject.toml`. Vérifiez Git et uv, puis installez les extensions Microsoft.

   ```sh
   git --version
   uv --version
   code --install-extension ms-python.python
   code --install-extension ms-toolsai.jupyter
   ```

2. Installez Python 3.13 et les bibliothèques du TP dans l’environnement
   `.venv`. La commande de vérification doit afficher `Python 3.13.x`.

   ```sh
   uv python install 3.13
   uv sync --locked
   uv run python --version
   code .
   ```

3. Ouvrez le notebook et choisissez le Python de `.venv` comme noyau Jupyter.
   Exécutez la partie entraînement pour générer `modele-credit.json`.

4. Écrivez les routes dans `api.py` en suivant le notebook. Lancez votre
   service quand le TP vous l’indique et laissez le terminal ouvert.

   ```sh
   uv run --env-file .env.example uvicorn api:app --reload --host 127.0.0.1 --port 8000
   ```

Le mode `local` utilise le jeton d’exercice défini dans `.env.example`.
Après votre déploiement, sélectionnez `mode = "render"` et testez votre URL
avec le jeton que vous avez configuré dans Render. Les deux environnements
servent le même modèle. Tous les dossiers du TP sont synthétiques.
