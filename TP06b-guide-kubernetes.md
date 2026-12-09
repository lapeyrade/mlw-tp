# TP06b. Diagnostiquer une panne et rétablir l’API de crédit sur Kubernetes

Ouvrez ce guide **après l’étape 5 du [TP06a](TP06a-superviser-le-modele-et-reprendre-le-service.ipynb)**.
Le notebook prépare le modèle A du TP05 et un jeton de test dans `sorties/tp06/`.
Vous allez rendre l’API indisponible sur votre poste, identifier la cause puis vérifier les trois scores après reprise.

## 1. Repérer le chemin d’une prédiction

![Trajet du client au Pod par le Service, avant et pendant l’incident.](figures/tp06/routage.svg)

Votre appel arrive sur le port **18060 du poste**. Docker le transmet au port 30080 du nœud Kubernetes.
Le Service `credit` envoie le trafic à un Pod prêt, dont l’API écoute sur le port 10000.
Une sonde interroge chaque Pod directement. Pendant l’exercice, vous allez modifier son chemin.

**Choisissez votre parcours.** Avec Docker disponible, effectuez les étapes 2 à 9 dans un terminal ouvert à la racine de `mlw-tp`.
Sur un poste sans virtualisation, ouvrez le [journal de l’expérience](donnees/tp06/incident-kubernetes.json)
et répondez aux questions **Lire le relevé** des étapes 4, 5 et 6 ci-dessous.
L’étape 7 de ce guide vous ramène à l’étape 6 du notebook. Choisissez `source_preuves = "exemple"` pour analyser les trois états fournis.

## 2. Vérifier les outils et préparer le terminal

`kind` crée le cluster Kubernetes dans Docker. `kubectl` envoie des commandes à ce cluster.
Le fichier `kubeconfig` contient son adresse et les informations d’authentification.
Toutes les commandes ci-dessous ciblent le cluster dédié à ce TP.

### Windows, dans PowerShell

1. Lancez Docker Desktop. Si Docker manque, suivez la [procédure Windows du README](README.md#windows).

2. Installez les deux outils manquants, puis ouvrez un nouveau PowerShell dans le dossier du TP.

   ```powershell
   winget install --id Kubernetes.kubectl --exact --source winget
   winget install --id Kubernetes.kind --exact --source winget
   ```

3. Définissez ce raccourci dans le terminal. Il transmet chaque argument à `kubectl` et garde le contexte et le namespace de l’atelier.

   ```powershell
   function kt { kubectl --kubeconfig ./sorties/tp06/kubeconfig --context kind-mlw-tp06 --namespace mlw-tp06 @args }
   ```

### Linux, dans Bash

1. Vérifiez que vous pouvez lancer `docker info` avec le compte qui lancera kind. Si Docker manque, utilisez la [procédure Linux du README](README.md#linux-ubuntu-ou-debian).

2. Si kind ou kubectl manquent, installez les versions ci-dessous dans votre dossier utilisateur. Le script vérifie les empreintes des téléchargements pour les processeurs x86-64 et ARM64.

   ```bash
   (
     set -eu
     case "$(uname -m)" in
       x86_64) arch_tp=amd64 ;;
       aarch64|arm64) arch_tp=arm64 ;;
       *) echo "Architecture non prévue dans ce guide"; exit 1 ;;
     esac
     outils_tp=$(mktemp -d)
     cd "$outils_tp"
     url_kind="https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0"
     curl -fsSLO "$url_kind/kind-linux-$arch_tp"
     curl -fsSLO "$url_kind/kind-linux-$arch_tp.sha256sum"
     sha256sum --check "kind-linux-$arch_tp.sha256sum"
     url_kubectl="https://dl.k8s.io/release/v1.36.4/bin/linux/$arch_tp"
     curl -fsSLO "$url_kubectl/kubectl"
     curl -fsSLO "$url_kubectl/kubectl.sha256"
     printf '%s  kubectl\n' "$(cat kubectl.sha256)" | sha256sum --check -
     mkdir -p "$HOME/.local/bin"
     install -m 755 "kind-linux-$arch_tp" "$HOME/.local/bin/kind"
     install -m 755 kubectl "$HOME/.local/bin/kubectl"
   )
   export PATH="$HOME/.local/bin:$PATH"
   ```

3. Définissez le raccourci pour votre terminal Bash.

   ```bash
   kt() { kubectl --kubeconfig ./sorties/tp06/kubeconfig --context kind-mlw-tp06 --namespace mlw-tp06 "$@"; }
   ```

Sur macOS, `brew install kind kubectl` installe les outils. Le raccourci Bash fonctionne aussi dans Zsh.
Pour tous les postes, vérifiez l’environnement avant de continuer.

```sh
docker info --format '{{.ServerVersion}}'
kind version
kubectl version --client
kind get clusters
```

L’essai de référence utilise kind 0.33.0 et un nœud Kubernetes 1.36.4.
Si un cluster `mlw-tp06` figure déjà dans la liste, réutilisez-le uniquement s’il s’agit de votre exercice et que vous possédez son fichier `sorties/tp06/kubeconfig`.
Sur un poste partagé, choisissez un autre poste ou demandez au formateur à qui appartient ce cluster.

## 3. Créer le cluster et y charger le modèle A

Vérifiez que la cellule de préparation du TP06a a affiché « Image prête ». Elle a constitué un dossier Docker avec la livraison A et créé le fichier du jeton local.

```sh
docker build -t mlw-credit-tp06:a sorties/tp06/image-A
kind create cluster --name mlw-tp06 --config deploiement/tp06/cluster.yaml --kubeconfig sorties/tp06/kubeconfig --wait 150s
kind load docker-image mlw-credit-tp06:a --name mlw-tp06
kt get nodes
```

Le premier lancement télécharge l’image du nœud. Attendez la ligne `mlw-tp06-control-plane` avec l’état `Ready`.
La commande `kind load` importe l’image de crédit dans le nœud. Elle est nécessaire même si cette image figure déjà dans `docker image ls`.

Si le chargement direct de l’image échoue avec votre moteur Docker, exportez-la, puis importez l’archive dans le même cluster.

```sh
docker save -o sorties/tp06/credit-image.tar mlw-credit-tp06:a
kind load image-archive sorties/tp06/credit-image.tar --name mlw-tp06
```

## 4. Déployer l’API et conserver la référence

Le **namespace** isole les ressources de l’exercice. Le **Secret** Kubernetes fournit le jeton au conteneur depuis le fichier local.
Un premier lancement crée les deux ressources. Si vous reprenez votre exercice, vérifiez leur présence avec `kt get namespace mlw-tp06` et `kt get secret credit-api` avant de reprendre.

```sh
kt create namespace mlw-tp06
kt create secret generic credit-api --from-file=TP01_API_TOKEN=sorties/tp06/jeton-local
kt apply -f deploiement/tp06/credit.yaml
kt rollout status deployment/credit --timeout=120s
kt rollout history deployment/credit
kt get deployment credit -o 'jsonpath={.metadata.annotations.deployment\.kubernetes\.io/revision}'
kt get pods -l app=credit
uv run python deploiement/tp06/observer.py avant
```

Notez le **numéro de la révision saine** affiché par la commande `jsonpath`. Dans un cluster neuf, c’est 1.
Le script enregistre votre relevé dans `sorties/tp06/preuves/<identifiant du déploiement>/avant.json` après validation des contrôles.
Vous pouvez aussi ouvrir [la route de santé locale](http://127.0.0.1:18060/health) dans le navigateur.

![Révision 1 mesurée : Pod prêt, une destination, trois scores et contrôles HTTP.](figures/tp06/avant.svg)

**Lire le relevé.** Où voyez-vous que l’application accepte les requêtes ? À quoi serviront les trois scores si le nom du Pod change ?

## 5. Introduire l’incident et poser le diagnostic

Ouvrez [le patch](deploiement/tp06/incident-sonde.yaml). Il remplace le chemin de la sonde de readiness par `/pret-inconnu`.
Les poids du modèle et la sonde de liveness restent identiques. Prévoyez le comportement du Pod et celui du Service, puis appliquez le patch.

```sh
kt patch deployment credit --type=strategic --patch-file deploiement/tp06/incident-sonde.yaml
kt rollout status deployment/credit --timeout=16s
```

La commande de suivi doit s’arrêter sur `timed out waiting for the condition` : la nouvelle révision ne devient pas prête.
Continuez le diagnostic dans le même terminal.

```sh
kt get pods -l app=credit
kt get endpointslices -l kubernetes.io/service-name=credit -o 'custom-columns=PRET:.endpoints[*].conditions.ready'
kt describe pods -l app=credit
kt logs deployment/credit --tail=10
uv run python deploiement/tp06/observer.py incident
```

Dans la sortie de `describe`, descendez à **Events**. Repérez la répétition de `Readiness probe failed` et le statut 404.
Un refus de connexion peut aussi apparaître brièvement au démarrage du conteneur. Le 404 persistant sur le nouveau chemin explique l’incident.
L’EndpointSlice peut encore lister une adresse avec `ready=false` : le Service ne l’utilise plus comme destination prête.

![Révision 2 mesurée : le Pod est Running avec zéro destination prête. La sonde reçoit 404 et l’appel client échoue.](figures/tp06/incident.svg)

**Lire le relevé.** Qui a reçu le 404 ? Le client a-t-il reçu un statut HTTP ? Regardez séparément `cluster.avertissements` et `api` dans le relevé.
Selon le poste, l’erreur de transport peut être une fermeture de connexion, un refus ou un timeout.
Le relevé `incident.json` doit être enregistré avant le rollback.

## 6. Restaurer la configuration et démontrer la reprise

Remplacez 1 par le numéro sain **noté à l’étape 4** si votre historique diffère.

```sh
kt rollout undo deployment/credit --to-revision=1
kt rollout status deployment/credit --timeout=120s
kt rollout history deployment/credit
kt get pods -l app=credit
uv run python deploiement/tp06/observer.py reprise
```

Le rollback restaure la configuration de la révision saine. Le Deployment enregistre une nouvelle révision et démarre un nouveau Pod.
Dans ce test, kubectl peut signaler que l’annotation de la dernière commande `apply` n’a pas été modifiée par `rollout undo`.
Le manifeste `credit.yaml` contient déjà la configuration saine. Pour une livraison suivie dans Git, vérifiez aussi le manifeste qui sera appliqué à la prochaine livraison.

![Révision 3 mesurée : une destination prête, trois scores retrouvés et contrat HTTP vérifié.](figures/tp06/reprise.svg)

**Lire le relevé.** Comparez l’empreinte des poids, les scores témoins et les statuts 401 et 422 à la référence.
Pourquoi `Running` ou un simple HTTP 200 ne suffiraient-ils pas à prononcer la reprise ?

## 7. Revenir au notebook pour rédiger le compte rendu

Rouvrez [l’étape 6 du TP06a](TP06a-superviser-le-modele-et-reprendre-le-service.ipynb).
Choisissez `ma_manipulation` pour vos relevés ou `exemple` pour les relevés de référence.
Le tableau compare les trois étapes et contrôle l’identité du modèle, ses scores et son contrat.
Le [corrigé](corrections/TP06a-superviser-le-modele-et-reprendre-le-service.ipynb) explique chaque observation et le défi sur la qualité prédictive.

## 8. Si un résultat diffère

| Symptôme | Vérification | Action |
| --- | --- | --- |
| Docker inaccessible | `docker info` doit afficher une version serveur. | Lancez Docker Desktop ou vérifiez l’accès au moteur Linux. Sur une VM sans virtualisation, utilisez les relevés fournis. |
| Le port 18060 est occupé | Vérifiez si un autre cluster ou service utilise déjà le port. | Reprenez votre cluster si c’est le vôtre, ou libérez le port auprès de son propriétaire. |
| `ErrImageNeverPull` | L’image doit être présente dans le nœud kind. | Relancez l’import de l’étape 3 puis observez les événements. |
| `CreateContainerConfigError` | Vérifiez `kt get secret credit-api` dans le namespace du TP. | Créez le Secret depuis le fichier de jeton du même poste. |
| La sonde de l’incident reçoit encore 200 | Vérifiez le contexte et le chemin avec `kt describe pods -l app=credit`. | Attendez le nouveau Pod qui pointe sur `/pret-inconnu`, puis reprenez le relevé. |
| L’observateur signale un état inattendu | Relevez les événements, les destinations prêtes et `GET /health` via le port 18060. | Attendez la propagation puis relancez le relevé. Un port-forward vers le Pod contournerait le routage que l’on veut tester. |
| Les trois scores ou l’authentification diffèrent | Comparez le fichier de jeton utilisé, la release et l’origine de l’image A. | Reprenez la préparation du TP06a avant de conclure à une reprise. |

## 9. Nettoyer votre cluster d’exercice

Après avoir sauvegardé la reprise, vérifiez le nom du cluster puis retirez **uniquement celui créé pour ce TP**.
Vos trois relevés JSON restent dans le dossier de sorties. Vous pouvez les relire après le nettoyage.

```sh
kind get clusters
kind delete cluster --name mlw-tp06 --kubeconfig sorties/tp06/kubeconfig
kind get clusters
docker image rm mlw-credit-tp06:a
```

Vous pouvez ensuite retirer le jeton de test local, le fichier kubeconfig s’il subsiste et l’archive `credit-image.tar` éventuelle, après avoir supprimé le cluster.
Pour refaire l’exercice, repartez de la cellule de préparation du TP06a.

Documentation de [kind](https://kind.sigs.k8s.io/docs/user/quick-start/), [sondes Kubernetes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/), [révisions et rollback](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) et [diagnostic d’un Pod](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/).
