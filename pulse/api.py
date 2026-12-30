"""API et page web de Brand Pulse."""

import json
import time
from contextlib import asynccontextmanager
from functools import cache
from typing import Annotated

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field, StringConstraints

from pulse.donnees import RACINE
from pulse.protection import proteger
from pulse.trieur import Trieur

Texte = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]

DUREE = Histogram("pulse_duree_secondes", "Durée des réponses", ["route"])
MESSAGES = Counter("pulse_messages_total", "Messages triés")
NOTES = Histogram("pulse_notes", "Notes données, de 0 à 1", buckets=[i / 10 for i in range(1, 11)])
INCONNUS = Histogram(
    "pulse_mots_inconnus",
    "Part des mots jamais vus pendant l'apprentissage",
    buckets=[i / 10 for i in range(0, 11)],
)


class Message(BaseModel):
    id: int
    texte: str
    sentiment: int = Field(description="Étiquette humaine. 1 : négatif, 2 : positif, 3 : neutre")
    place_2023: int = Field(description="Place dans la pile selon la recette de 2023")
    place: int = Field(description="Place dans la pile selon le nouveau modèle, 0 en premier")


class Demande(BaseModel):
    messages: list[Texte] = Field(min_length=1, max_length=50, description="En anglais")


class Trie(BaseModel):
    texte: str
    note: float = Field(description="Part de la pile de référence moins mécontente, de 0 à 1")


class Mot(BaseModel):
    mot: str
    effet: float = Field(description="Positif si ce mot fait monter la note")


class Explication(BaseModel):
    note: float
    mots: list[Mot]


@asynccontextmanager
async def demarrer(app: FastAPI):
    app.state.trieur = Trieur()
    yield


@cache
def resultats(nom: str) -> dict:
    return json.loads((RACINE / "resultats" / f"{nom}.json").read_text(encoding="utf-8"))


app = FastAPI(
    title="Brand Pulse",
    version="2.0.0",
    description=(
        "Trouvez les clients mécontents sans tout lire. Les messages doivent être en anglais. "
        "Ils ne sont ni gardés ni publiés."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
    lifespan=demarrer,
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
proteger(app)


@app.middleware("http")
async def mesurer(request: Request, call_next):
    debut = time.perf_counter()
    reponse = await call_next(request)
    route = request.scope.get("route")
    if route is not None and route.path.startswith("/api/"):
        DUREE.labels(route.path).observe(time.perf_counter() - debut)
    return reponse


@app.get("/api/pile", tags=["Tri"], summary="Les messages du test, avec leur place")
def pile(request: Request) -> list[Message]:
    return request.app.state.trieur.pile


@app.post("/api/trier", tags=["Tri"], summary="Trier vos messages, les plus mécontents d'abord")
def trier(request: Request, demande: Demande) -> list[Trie]:
    t = request.app.state.trieur
    notes = t.notes(demande.messages)
    connus = t.mots[0].transformer_list[0][1].vocabulary_
    analyse = t.mots[0].transformer_list[0][1].build_tokenizer()
    for texte, note in zip(demande.messages, notes, strict=True):
        NOTES.observe(note)
        mots = analyse(texte.lower())
        if mots:
            INCONNUS.observe(sum(m not in connus for m in mots) / len(mots))
    MESSAGES.inc(len(notes))
    r = [
        Trie(texte=x, note=round(float(n), 4)) for x, n in zip(demande.messages, notes, strict=True)
    ]
    return sorted(r, key=lambda x: -x.note)


@app.post("/api/expliquer", tags=["Tri"], summary="Les mots qui comptent dans un message")
def expliquer(request: Request, demande: Demande) -> Explication:
    if len(demande.messages) != 1:
        raise HTTPException(422, "Un seul message à la fois.")
    note, effets = request.app.state.trieur.expliquer(demande.messages[0])
    return Explication(note=round(note, 4), mots=[Mot(mot=m, effet=e) for m, e in effets])


@app.get("/api/evaluation", tags=["Preuves"], summary="Le réglage et le test")
def evaluation() -> dict:
    return {"reglage": resultats("reglage"), "test": resultats("test")}


@app.get("/api/sante", tags=["Service"], summary="État du service")
def sante() -> dict[str, str]:
    return {"statut": "ok"}


@app.get("/api/mesures", tags=["Service"], summary="Mesures au format Prometheus")
def mesures() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


for chemin, dossier in (("/guide", RACINE / "site"), ("/", RACINE / "interface" / "dist")):
    if dossier.exists():
        app.mount(chemin, StaticFiles(directory=dossier, html=True), name=dossier.name)
