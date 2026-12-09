"""Relever un état du TP06 sans modifier le cluster ni inscrire le jeton dans le rapport."""

import argparse
import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import httpx

SORTIES = Path("sorties/tp06")
URL = "http://127.0.0.1:18060"
TEMOINS = {"DEMO-001": (1, 22.5), "DEMO-002": (0, 13.0), "DEMO-003": (3, 52.3)}


def lire_kubernetes(*arguments):
    commande = [
        "kubectl",
        "--kubeconfig",
        str(SORTIES / "kubeconfig"),
        "--context",
        "kind-mlw-tp06",
        "--namespace",
        "mlw-tp06",
        "--request-timeout=12s",
        "get",
        *arguments,
        "-o",
        "json",
    ]
    return json.loads(subprocess.check_output(commande, text=True, encoding="utf-8"))


def relever_cluster():
    deploiement = lire_kubernetes("deployment", "credit")
    pods = [
        p
        for p in lire_kubernetes("pods", "-l", "app=credit")["items"]
        if not p["metadata"].get("deletionTimestamp")
    ]
    if len(pods) != 1:
        raise ValueError(
            "Attendez un seul Pod actif du Deployment credit puis réessayez."
        )
    pod = pods[0]
    conteneurs = pod["status"].get("containerStatuses", [])
    if not conteneurs or not conteneurs[0].get("imageID"):
        raise ValueError(
            "Le conteneur démarre encore. Attendez son image puis relancez le relevé."
        )
    conteneur = conteneurs[0]
    uid = pod["metadata"]["uid"]
    evenements = lire_kubernetes(
        "events", "--field-selector", f"involvedObject.uid={uid}"
    )
    # Une adresse connue peut être présente dans l'EndpointSlice tout en étant non prête.
    tranches = lire_kubernetes(
        "endpointslices", "-l", "kubernetes.io/service-name=credit"
    )
    destinations = [e for t in tranches["items"] for e in t.get("endpoints", [])]
    return {
        "deployment_uid": deploiement["metadata"]["uid"],
        "revision": deploiement["metadata"]["annotations"][
            "deployment.kubernetes.io/revision"
        ],
        "pod": pod["metadata"]["name"],
        "pod_uid": uid,
        "phase_pod": pod["status"]["phase"],
        "pret": conteneur["ready"],
        "redemarrages": conteneur["restartCount"],
        "image_id": conteneur["imageID"],
        "chemin_sonde": pod["spec"]["containers"][0]["readinessProbe"]["httpGet"][
            "path"
        ],
        "destinations_pretes": sum(
            e["conditions"].get("ready") is True for e in destinations
        ),
        "avertissements": [
            e["message"] for e in evenements["items"] if e["reason"] == "Unhealthy"
        ],
    }


def sonder_api():
    with httpx.Client(base_url=URL, timeout=4, trust_env=False) as client:
        try:
            sante = client.get("/health")
        except httpx.RequestError as erreur:
            # Aucun statut HTTP n'existe lorsque la connexion elle-même échoue.
            return {"sante_http": None, "transport": type(erreur).__name__}
        if sante.status_code != 200:
            return {"sante_http": sante.status_code}
        identite = client.get("/release")
        identite.raise_for_status()
        jeton = (SORTIES / "jeton-local").read_text(encoding="utf-8").strip()
        entetes = {"Authorization": f"Bearer {jeton}"}
        scores = {}
        for identifiant, (retards, _) in TEMOINS.items():
            dossier = {
                "dossier_id": identifiant,
                "mensualite_eur": 600,
                "revenu_mensuel_eur": 2400,
                "retards_recents": retards,
            }
            prediction = client.post("/predict", json=dossier, headers=entetes)
            prediction.raise_for_status()
            corps = prediction.json()
            if (
                corps["dossier_id"] != identifiant
                or corps["version_modele"] != "credit-v1"
            ):
                raise ValueError("Le dossier ou le modèle reçu diffère du témoin.")
            scores[identifiant] = corps["score_demo"]
        temoin = {
            "dossier_id": "DEMO-001",
            "mensualite_eur": 600,
            "revenu_mensuel_eur": 2400,
            "retards_recents": 1,
        }
        return {
            "sante_http": sante.status_code,
            "sante": sante.json(),
            "identite": identite.json(),
            "scores": scores,
            "sans_jeton": client.post("/predict", json=temoin).status_code,
            "revenu_nul": client.post(
                "/predict", json={**temoin, "revenu_mensuel_eur": 0}, headers=entetes
            ).status_code,
        }


def enregistrer(etape):
    cluster = relever_cluster()
    api = sonder_api()
    dossier = SORTIES / "preuves" / cluster["deployment_uid"]
    dossier.mkdir(parents=True, exist_ok=True)
    rapport = {
        "etape": etape,
        "observe_le": datetime.now(UTC).isoformat(),
        "cluster": cluster,
        "api": api,
    }
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    controles = [cluster["phase_pod"] == "Running"]
    if etape == "incident":
        controles.extend(
            [
                not cluster["pret"],
                cluster["destinations_pretes"] == 0,
                cluster["chemin_sonde"] == "/pret-inconnu",
                any(
                    "readiness" in message.lower() and "404" in message
                    for message in cluster["avertissements"]
                ),
                api["sante_http"] in (None, 502, 503, 504),
            ]
        )
    else:
        sha = hashlib.sha256(
            (SORTIES / "image-A" / "modele-credit.json").read_bytes()
        ).hexdigest()
        controles.extend(
            [
                cluster["pret"],
                cluster["destinations_pretes"] == 1,
                cluster["chemin_sonde"] == "/health",
                api.get("sante") == {"status": "ok", "version_modele": "credit-v1"},
                api.get("identite") == {"release": "A", "modele_sha256": sha},
                api.get("scores")
                == {identifiant: score for identifiant, (_, score) in TEMOINS.items()},
                api.get("sans_jeton") == 401,
                api.get("revenu_nul") == 422,
            ]
        )
    if etape != "avant":
        chemin_avant = dossier / "avant.json"
        if not chemin_avant.is_file():
            raise SystemExit("Enregistrez d’abord l’état avant de ce Deployment.")
        avant = json.loads(chemin_avant.read_text(encoding="utf-8"))
        controles.extend(
            [
                cluster["image_id"] == avant["cluster"]["image_id"],
                cluster["pod_uid"] != avant["cluster"]["pod_uid"],
            ]
        )
        if etape == "reprise":
            chemin_incident = dossier / "incident.json"
            if not chemin_incident.is_file():
                raise SystemExit("Le relevé de l’incident manque pour ce Deployment.")
            incident = json.loads(chemin_incident.read_text(encoding="utf-8"))
            controles.extend(
                [
                    cluster["pod_uid"] != incident["cluster"]["pod_uid"],
                    api == avant["api"],
                ]
            )
    if not all(controles):
        raise SystemExit(
            "État inattendu. Relisez le diagnostic et attendez la propagation avant de relancer."
        )
    trace = dossier / (etape + ".json")
    # Conserver la première observation valide, y compris son horodatage.
    if trace.exists():
        precedent = json.loads(trace.read_text(encoding="utf-8"))
        if precedent["cluster"]["pod_uid"] != cluster["pod_uid"]:
            raise SystemExit(
                "Une autre exécution est déjà enregistrée pour ce Deployment. Conservez ses preuves."
            )
        print("Preuve déjà enregistrée :", trace)
    else:
        trace.write_text(
            json.dumps(rapport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print("Preuve enregistrée :", trace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("etape", choices=["avant", "incident", "reprise"])
    enregistrer(parser.parse_args().etape)
