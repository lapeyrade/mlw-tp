"""Tester le contrat de l'API du TP01a depuis un terminal."""

import re
from getpass import getpass

import httpx

URL_LOCALE = "http://127.0.0.1:8000"
VERSION_ATTENDUE = "credit-v1"
DOSSIER = {
    "dossier_id": "DEMO-001",
    "revenu_mensuel_eur": 2400,
    "mensualite_eur": 600,
    "retards_recents": 1,
}


def controler(
    nom: str,
    reponse: httpx.Response,
    statut: int,
    champs: dict[str, str | float] | None = None,
) -> bool:
    """Comparer une réponse aux valeurs attendues pour ce cas."""
    ecarts = []
    if reponse.status_code != statut:
        ecarts.append(f"statut attendu {statut}")
    elif champs:
        try:
            corps = reponse.json()
        except ValueError:
            corps = None
        if isinstance(corps, dict):
            for cle, valeur in champs.items():
                if corps.get(cle) != valeur:
                    ecarts.append(f"{cle} attendu : {valeur}")
        else:
            ecarts.append("objet JSON attendu")

    bilan = "ÉCHEC" if ecarts else "OK"
    print(f"{bilan} | {nom} | HTTP {reponse.status_code}", *ecarts, sep=" | ")
    return not ecarts


def verifier(client: httpx.Client, jeton: str, version: str) -> bool:
    """Faire les quatre appels sur le service choisi."""
    entetes = {"Authorization": f"Bearer {jeton}"}
    sante = client.get("/health")
    prediction = client.post("/predict", json=DOSSIER, headers=entetes)
    # Omettre uniquement le jeton pour tester le contrôle d'accès.
    sans_jeton = client.post("/predict", json=DOSSIER)
    # Modifier uniquement le revenu pour tester la validation des données.
    invalide = {**DOSSIER, "revenu_mensuel_eur": 0}
    revenu_nul = client.post("/predict", json=invalide, headers=entetes)

    # La liste est évaluée en entier : un échec ne masque pas les autres résultats.
    resultats = [
        controler("Santé", sante, 200, {"status": "ok", "version_modele": version}),
        controler(
            "Prédiction DEMO-001",
            prediction,
            200,
            {"dossier_id": "DEMO-001", "score_demo": 22.5, "version_modele": version},
        ),
        controler("Sans jeton", sans_jeton, 401),
        controler("Revenu nul", revenu_nul, 422),
    ]
    return all(resultats)


def main() -> int:
    adresse = input(f"URL du service [Entrée = {URL_LOCALE}] : ").strip().rstrip("/")
    adresse = adresse or URL_LOCALE
    local = adresse == URL_LOCALE
    # L’adresse attendue est celle du tableau de bord, sans chemin ni identifiants.
    if not local and not re.fullmatch(r"https://[a-z0-9-]+\.onrender\.com", adresse):
        print(
            "Copiez l'URL HTTPS de votre service onrender.com, sans /docs ni /health."
        )
        return 1
    # Le jeton de démonstration local figure dans .env.example.
    jeton = (
        "mlw-tp01-local"
        if local
        else getpass("Jeton de votre service Render : ").strip()
    )
    if not jeton:
        print("Saisissez le jeton configuré dans Render.")
        return 1
    try:
        # Le premier appel peut attendre le réveil d'une instance Render Free.
        with httpx.Client(base_url=adresse, timeout=90, trust_env=not local) as client:
            succes = verifier(client, jeton, VERSION_ATTENDUE)
    except httpx.RequestError as erreur:
        print(
            f"ÉCHEC | Connexion ({type(erreur).__name__}). Vérifiez l'URL et le service."
        )
        return 1
    return 0 if succes else 1


if __name__ == "__main__":
    raise SystemExit(main())
