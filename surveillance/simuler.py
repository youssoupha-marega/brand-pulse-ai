"""Envoie des messages en anglais, puis en français, pour allumer l'alerte. Sans dépendance."""

import json
import sys
import time
from urllib.request import Request, urlopen

ANGLAIS = [
    "The app crashed again at the store",
    "Great party tonight, free pizza for everyone",
    "My iPad battery is dead already",
    "Waiting in line for the new phone",
]
FRANCAIS = [
    "Ma commande est arrivée abîmée, je veux un remboursement",
    "Personne ne répond au téléphone depuis lundi",
    "Votre livreur était très aimable, merci beaucoup",
    "La facture contient encore une erreur, corrigez rapidement",
]


def envoyer(adresse: str, messages: list[str], secondes: int) -> None:
    fin = time.time() + secondes
    while time.time() < fin:
        corps = json.dumps({"messages": messages}).encode()
        entete = {"Content-Type": "application/json"}
        urlopen(Request(f"{adresse}/api/trier", corps, entete), timeout=30).read()
        time.sleep(1)


if __name__ == "__main__":
    adresse = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    duree = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    print("Messages en anglais…")
    envoyer(adresse, ANGLAIS, duree)
    print("Messages en français…")
    envoyer(adresse, FRANCAIS, duree)
