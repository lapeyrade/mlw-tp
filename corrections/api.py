"""Corrigé du service. Lancer Uvicorn depuis la racine du dossier mlw-tp."""

import hmac
import os
from math import exp
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field


class Coefficients(BaseModel):
    """Poids associés aux deux caractéristiques du modèle."""

    model_config = ConfigDict(allow_inf_nan=False)

    part_du_revenu: float
    retards_recents: float


class Artefact(BaseModel):
    """Paramètres exportés par le notebook d’entraînement."""

    model_config = ConfigDict(allow_inf_nan=False)

    version_modele: str
    intercept: float
    coefficients: Coefficients


# Le fichier est chargé une fois au démarrage depuis la racine du TP.
modele = Artefact.model_validate_json(
    Path("modele-credit.json").read_text(encoding="utf-8")
)

app = FastAPI(
    title="MLW TP 01 - API de prédiction",
    version="1.0.0",
    description="Service de démonstration pour dossiers fictifs.",
)
# Avec auto_error=False, require_token choisit la réponse 401 si le jeton manque.
bearer = HTTPBearer(auto_error=False)


class Dossier(BaseModel):
    """Champs et unités imposés par le contrat d’entrée."""

    # Un champ inconnu ou un montant transmis comme texte sera signalé au client (HTTP 422).
    model_config = ConfigDict(extra="forbid", strict=True)

    dossier_id: Annotated[str, Field(pattern=r"^DEMO-[0-9]{3}$")]
    revenu_mensuel_eur: Annotated[int, Field(gt=0, le=1_000_000)]
    mensualite_eur: Annotated[int, Field(ge=0, le=1_000_000)]
    retards_recents: Annotated[int, Field(ge=0, le=12)]


class Prediction(BaseModel):
    """Contrat de réponse partagé entre le service et le notebook."""

    dossier_id: str
    score_demo: Annotated[float, Field(ge=0, le=100)]
    version_modele: str


def configured_token() -> str:
    """Signaler une configuration incomplète au contrôle de santé."""
    token = os.environ.get("TP01_API_TOKEN", "").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Jeton du service non configuré.",
        )
    return token


def require_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> None:
    """Autoriser l’appel uniquement si le jeton du client est valide."""
    expected = configured_token()
    # compare_digest évite une comparaison qui s’arrêterait au premier caractère différent.
    if credentials is None or not hmac.compare_digest(
        credentials.credentials.encode(), expected.encode()
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton manquant ou invalide.",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get("/health")
def health() -> dict[str, str]:
    # Render appelle cette route sans jeton. Elle vérifie que TP01_API_TOKEN est configuré.
    configured_token()
    return {"status": "ok", "version_modele": modele.version_modele}


@app.post(
    "/predict",
    response_model=Prediction,
    dependencies=[Depends(require_token)],
    responses={401: {"description": "Jeton manquant ou invalide"}},
)
def predict(dossier: Dossier) -> Prediction:
    # Reconstituer les mêmes caractéristiques que pendant l’entraînement.
    part_du_revenu = dossier.mensualite_eur / dossier.revenu_mensuel_eur
    logit = (
        modele.intercept
        + modele.coefficients.part_du_revenu * part_du_revenu
        + modele.coefficients.retards_recents * dossier.retards_recents
    )

    # Évaluer la sigmoïde sans calculer d’exponentielle d’un nombre positif.
    if logit >= 0:
        probabilite = 1 / (1 + exp(-logit))
    else:
        exp_logit = exp(logit)
        probabilite = exp_logit / (1 + exp_logit)

    return Prediction(
        dossier_id=dossier.dossier_id,
        score_demo=round(100 * probabilite, 1),
        version_modele=modele.version_modele,
    )
