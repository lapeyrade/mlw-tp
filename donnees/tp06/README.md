# TP06. Origine des données et des relevés

## Journal de crédit fictif

Les 600 lignes de `requetes.csv` représentent 100 tentatives par jour du 2 au 7 mars 2026.
Les dates et les appels sont simulés. Le générateur utilise une graine de 606 et échantillonne des dossiers parmi les 180 lignes d’entraînement du TP01.
On retrouve cette référence à partir de [credit-v1.csv](../credit-v1.csv) avec un split stratifié sur `defaut_simule`, une proportion de test de 25 % et `random_state=42`.

| Champ | Sens et unité |
| --- | --- |
| `dossier_id`, `instant` | Identifiant fictif unique et horodatage UTC de l’appel. |
| `statut_http`, `latence_ms` | Statut reçu et durée de l’appel en millisecondes. Les 422 ont un revenu nul dans ce jeu. |
| `revenu_mensuel_eur`, `mensualite_eur` | Revenu mensuel et échéance de remboursement en euros. |
| `retards_recents` | Nombre de retards de paiement récents dans le dossier synthétique. |
| `score_sur_100`, `release` | Score de crédit sur 100, arrondi à une décimale, produit uniquement pour un HTTP 200. La release A sert de référence. |

`modele-credit.json` conserve les coefficients de la régression logistique A du TP05.
Pour les 568 appels réussis, le score est calculé avec ces coefficients. Le scénario introduit un incident serveur le 4 mars et augmente le ratio mensualité/revenu à partir du 5 mars.
Ces deux mécanismes ont été introduits séparément.

Les 568 lignes de `verdicts.csv` lient chaque dossier scoré à son issue binaire simulée (`defaut_simule`, 1 pour un défaut) et à `connu_le`, son instant de disponibilité.
Le défaut est tiré à partir de la probabilité du modèle. Chaque verdict arrive deux à quatre jours après le score. Les 32 requêtes non scorées n’ont pas de verdict dans ce fichier.
Pour rejouer le bilan du 8 mars à 00 h UTC, filtrez les deux journaux à cette date avant la jointure.

## Incident Kubernetes mesuré

`incident-kubernetes.json` contient les trois relevés de [l’observateur](../../deploiement/tp06/observer.py) sur un cluster local kind, avec la même release A.
Les horodatages de ces relevés correspondent au test en conditions réelles. Ils sont indépendants du calendrier fictif du journal de crédit.
Le jeu de requêtes ne prétend donc pas reconstruire le trafic du cluster.

Chaque relevé distingue les observations Kubernetes (révision, Pod, sonde, destinations prêtes) des observations côté client (santé, identité, scores et contrôles HTTP).
Les identifiants de Pods et le texte des erreurs de transport peuvent varier entre postes. Le [guide TP06b](../../TP06b-guide-kubernetes.md) explique comment produire vos propres preuves.
