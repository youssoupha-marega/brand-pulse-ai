"""Donne à un message sa place dans la pile, et montre les mots qui comptent."""

import re

import joblib
import numpy as np

from pulse.entrainer import MODELE
from pulse.langue import Langue

MOT = re.compile(r"\S+")
MOTS_MAX = 60


class Trieur:
    def __init__(self):
        m = joblib.load(MODELE)
        self.mots, self.sens = m["mots"], m["sens"]
        self.ref_mots, self.ref_sens = m["ref_mots"], m["ref_sens"]
        self.pile = m["pile"]
        self.langue = Langue(fils=1)

    def notes(self, textes: list[str]) -> np.ndarray:
        """Part de la pile de référence moins mécontente que chaque message, de 0 à 1."""
        b = self.mots.decision_function(textes)
        c = self.sens.decision_function(self.langue.vecteurs(textes))
        n = len(self.ref_mots)
        return (np.searchsorted(self.ref_mots, b) + np.searchsorted(self.ref_sens, c)) / (2 * n)

    def expliquer(self, texte: str) -> tuple[float, list[tuple[str, float]]]:
        """Enlève chaque mot à son tour. Un effet positif : sans ce mot, la note baisse."""
        places = list(MOT.finditer(texte))[:MOTS_MAX]
        essais = [texte[: m.start()] + texte[m.end() :] for m in places]
        essais = [e if e.strip() else " " for e in essais]
        note, *sans = self.notes([texte, *essais])
        effets = [(m.group(), round(float(note - s), 4)) for m, s in zip(places, sans, strict=True)]
        return float(note), effets
