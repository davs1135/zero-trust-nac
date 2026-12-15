"""API : consulter l'historique, isoler et réintégrer un appareil."""
import os
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader

from api import database
from api.services.firewall import isoler, liberer

JETON = os.environ.get("ZT_TOKEN")
if not JETON:
    raise SystemExit("Définis d'abord le mot de passe : export ZT_TOKEN=...")


def verifier(jeton: str = Depends(APIKeyHeader(name="X-Token"))):
    if not secrets.compare_digest(jeton.encode(), JETON.encode()):
        raise HTTPException(401, "Jeton incorrect")


@asynccontextmanager
async def demarrage(app):
    # nftables perd sa liste au redémarrage : on la restaure depuis la base
    for ligne in database.actives():
        isoler(ligne["ip"])
    yield


app = FastAPI(title="NAC Zero-Trust", lifespan=demarrage,
              dependencies=[Depends(verifier)])


@app.get("/api/alerts")
def alertes():
    return database.historique()


@app.post("/api/devices/{ip}/quarantine")
def mettre_en_quarantaine(ip: str):
    if not isoler(ip):
        raise HTTPException(400, "Isolation impossible")
    database.ouvrir(ip, "manuel")
    return {"ip": ip, "statut": "QUARANTAINE"}


@app.post("/api/devices/{ip}/release")
def reintegrer(ip: str):
    if not liberer(ip):
        raise HTTPException(400, "Réintégration impossible (IP non isolée ?)")
    database.fermer(ip)
    return {"ip": ip, "statut": "AUTORISÉ"}
