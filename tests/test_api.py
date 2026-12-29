import json

import pytest
from fastapi.testclient import TestClient

from pulse.api import app
from pulse.donnees import RACINE

PLAINTE = "The iPad battery died again and the app keeps crashing, awful design"
MERCI = "Thank you for the great party last night, see you tomorrow"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_la_pile_du_site_redonne_les_chiffres_publies(client):
    pile = client.get("/api/pile").json()
    test = json.loads((RACINE / "resultats" / "test.json").read_text(encoding="utf-8"))
    lus = round(len(pile) * 0.10)
    negatifs = sum(m["sentiment"] == 1 for m in pile)
    for champ, methode in (("place_2023", "A"), ("place", test["choix"])):
        trouves = sum(m["sentiment"] == 1 and m[champ] < lus for m in pile)
        assert trouves / negatifs == pytest.approx(test["trouves"][methode], abs=1e-4)


def test_une_plainte_passe_avant_un_merci(client):
    r = client.post("/api/trier", json={"messages": [MERCI, PLAINTE]}).json()
    assert [x["texte"] for x in r] == [PLAINTE, MERCI]
    assert 0 <= r[1]["note"] < r[0]["note"] <= 1


def test_l_explication_couvre_chaque_mot(client):
    r = client.post("/api/expliquer", json={"messages": [PLAINTE]}).json()
    assert [m["mot"] for m in r["mots"]] == PLAINTE.split()
    assert max(r["mots"], key=lambda m: m["effet"])["effet"] > 0


@pytest.mark.parametrize("messages", [[], [""], ["x" * 501], ["a"] * 51])
def test_les_demandes_hors_limites_sont_refusees(client, messages):
    assert client.post("/api/trier", json={"messages": messages}).status_code == 422


def test_les_mesures_ne_contiennent_aucun_message(client):
    client.post("/api/trier", json={"messages": [PLAINTE]})
    texte = client.get("/api/mesures").text
    assert "pulse_messages_total" in texte and "battery" not in texte
