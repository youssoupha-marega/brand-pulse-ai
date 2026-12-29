"""Lit les messages et les sépare en apprentissage et test, comme dans docs/protocole.md."""

import hashlib
import re
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).parent.parent
BRUIT = re.compile(r"@mention|\brt\b|\{link\}|https?\S+|sxsw|&\w+;")


def cle(texte: str) -> str:
    """Même clé pour un message et ses retweets."""
    return re.sub(r"\W+", " ", BRUIT.sub(" ", texte.lower())).strip()


def au_test(c: str) -> bool:
    return int(hashlib.sha256(c.encode()).hexdigest(), 16) % 5 == 0


def lire() -> pd.DataFrame:
    d = pd.read_csv(RACINE / "donnees" / "Train.csv").rename(
        columns={"Text_ID": "id", "Product_Description": "texte", "Sentiment": "sentiment"}
    )
    d = d[d["sentiment"] != 0].reset_index(drop=True)
    d["groupe"] = d["texte"].map(cle)
    d["test"] = d["groupe"].map(au_test)
    d["negatif"] = (d["sentiment"] == 1).astype(int)
    return d
