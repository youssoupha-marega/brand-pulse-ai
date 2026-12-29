"""Prépare le modèle du site, appris sur la partie apprentissage : python -m pulse.entrainer"""

import json

import joblib
import numpy as np

from pulse.donnees import RACINE, lire
from pulse.evaluer import logistique, mots_et_lettres, rangs, recette_2023
from pulse.langue import vecteurs_des_messages

MODELE = RACINE / "modeles" / "service.joblib"


def place(notes: np.ndarray) -> list[int]:
    """Place de chaque message dans la pile : 0 pour le premier à lire."""
    return np.argsort(np.argsort(-notes, kind="stable"), kind="stable").tolist()


if __name__ == "__main__":
    d = lire()
    alphas = json.loads((RACINE / "resultats" / "reglage.json").read_text(encoding="utf-8"))[
        "alphas"
    ]
    appr, pile = d[~d["test"]], d[d["test"]]
    v = vecteurs_des_messages(list(d["texte"]))
    v_appr, v_pile = v[~d["test"]], v[d["test"]]
    mots = mots_et_lettres(alphas["B"]).fit(appr["texte"], appr["negatif"])
    sens = logistique(alphas["C"]).fit(v_appr, appr["negatif"])
    b = mots.decision_function(pile["texte"])
    c = sens.decision_function(v_pile)
    ancien = recette_2023().fit(appr["texte"], appr["negatif"]).decision_function(pile["texte"])
    messages = [
        {"id": i, "texte": t, "sentiment": int(s), "place_2023": a, "place": n}
        for i, (t, s, a, n) in enumerate(
            zip(
                pile["texte"],
                pile["sentiment"],
                place(ancien),
                place(rangs(b) + rangs(c)),
                strict=True,
            )
        )
    ]
    modele = {
        "mots": mots,
        "sens": sens,
        "ref_mots": np.sort(b),
        "ref_sens": np.sort(c),
        "pile": messages,
    }
    joblib.dump(modele, MODELE, compress=3)
    print(len(messages), "messages,", round(MODELE.stat().st_size / 1e6, 1), "Mo")
