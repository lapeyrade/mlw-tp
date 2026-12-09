"""Point de départ. Construisez votre API en suivant le TP 01."""

from fastapi import FastAPI

app = FastAPI(title="Mon API de crédit fictive", version="1.0.0")

# Étape 5. Chargez le JSON au démarrage : GET /health doit annoncer la version du modèle.
# Étape 6. Décrivez les champs avec Pydantic, puis calculez le score dans POST /predict.
# Étape 7. Demandez un jeton sur /predict. Gardez /health accessible pour Render.
