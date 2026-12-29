"""Applique docs/protocole.md : python -m pulse.evaluer reglage | test"""

import json
import sys

import numpy as np
from joblib import Parallel, delayed
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline, make_union
from sklearn.svm import SVC

from pulse.donnees import RACINE, lire
from pulse.langue import Langue

BUDGET = 0.10
ALPHAS = [3.0, 1.0, 0.3, 0.1, 0.03]
REPETITIONS = 3


def recette_2023():
    return make_pipeline(CountVectorizer(stop_words="english"), SVC(kernel="linear", C=10))


def logistique(alpha: float):
    return LogisticRegression(alpha=alpha, class_weight="balanced", max_iter=3000)


def mots_et_lettres(alpha: float):
    mots = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)
    lettres = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2)
    return make_pipeline(make_union(mots, lettres), logistique(alpha))


def trouves(negatif: np.ndarray, note: np.ndarray, budget: float = BUDGET) -> float:
    """Part des messages négatifs trouvés en lisant les mieux notés."""
    lus = np.argsort(-note, kind="stable")[: round(len(note) * budget)]
    return float(negatif[lus].sum() / negatif.sum())


def rangs(note: np.ndarray) -> np.ndarray:
    return np.argsort(np.argsort(note, kind="stable"), kind="stable") / len(note)


def noter(textes, vecteurs, y, appr, vus, variantes) -> dict[str, np.ndarray]:
    """Notes des messages `vus`, apprises sur `appr`, pour chaque variante demandée."""
    notes = {}
    for nom in variantes:
        methode, _, alpha = nom.partition(" ")
        if methode == "A":
            m = recette_2023().fit(textes[appr], y[appr])
            notes[nom] = m.decision_function(textes[vus])
        elif methode == "B":
            m = mots_et_lettres(float(alpha)).fit(textes[appr], y[appr])
            notes[nom] = m.decision_function(textes[vus])
        elif methode == "C":
            m = logistique(float(alpha)).fit(vecteurs[appr], y[appr])
            notes[nom] = m.decision_function(vecteurs[vus])
    return notes


def reglage(textes, vecteurs, y, groupes) -> dict:
    variantes = ["A", *(f"{m} {a}" for m in "BC" for a in ALPHAS)]
    parties = [
        p
        for graine in range(REPETITIONS)
        for p in StratifiedGroupKFold(5, shuffle=True, random_state=graine).split(
            textes, y, groupes
        )
    ]
    notes = Parallel(6)(delayed(noter)(textes, vecteurs, y, a, v, variantes) for a, v in parties)

    def score(f) -> float:
        return round(
            float(np.mean([trouves(y[v], f(n)) for n, (_, v) in zip(notes, parties, strict=True)])),
            4,
        )

    r = {nom: score(lambda n, nom=nom: n[nom]) for nom in variantes}
    alphas = {m: max(ALPHAS, key=lambda a: r[f"{m} {a}"]) for m in "BC"}
    b, c = (f"{m} {alphas[m]}" for m in "BC")
    r["D"] = score(lambda n: rangs(n[b]) + rangs(n[c]))
    meilleurs = {"B": r[b], "C": r[c], "D": r["D"]}
    choix = next(m for m, s in meilleurs.items() if s > max(meilleurs.values()) - 0.02)
    return {"validation_croisee": r, "alphas": alphas, "choix": choix}


def test(d, textes, vecteurs, y, appr, vus) -> dict:
    regle = json.loads((RACINE / "resultats" / "reglage.json").read_text(encoding="utf-8"))
    b, c = (f"{m} {regle['alphas'][m]}" for m in "BC")
    n = noter(textes, vecteurs, y, appr, vus, ["A", b, c])
    notes = {"A": n["A"], "B": n[b], "C": n[c], "D": rangs(n[b]) + rangs(n[c])}
    yt, choix = y[vus], regle["choix"]
    groupes = d["groupe"].to_numpy()[vus]
    membres = [np.flatnonzero(groupes == g) for g in np.unique(groupes)]
    rng = np.random.default_rng(0)
    gains = []
    for _ in range(3000):
        i = np.concatenate([membres[j] for j in rng.integers(len(membres), size=len(membres))])
        gains.append(trouves(yt[i], notes[choix][i]) - trouves(yt[i], notes["A"][i]))
    gain = trouves(yt, notes[choix]) - trouves(yt, notes["A"])
    bas, haut = np.percentile(gains, [2.5, 97.5])
    budgets = [i / 100 for i in range(0, 101)]
    return {
        "messages": len(yt),
        "negatifs": int(yt.sum()),
        "choix": choix,
        "trouves": {m: round(trouves(yt, x), 4) for m, x in notes.items()},
        "precision_moyenne": {
            m: round(float(average_precision_score(yt, x)), 4) for m, x in notes.items()
        },
        "gain": round(gain, 4),
        "bas": round(float(bas), 4),
        "haut": round(float(haut), 4),
        "accepte": bool(gain >= 0.05 and bas > 0),
        "courbes": {m: [round(trouves(yt, notes[m], b), 4) for b in budgets] for m in ("A", choix)},
    }


if __name__ == "__main__":
    d = lire()
    textes, y = d["texte"].to_numpy(object), d["negatif"].to_numpy()
    au_test = d["test"].to_numpy()
    if sys.argv[1] == "reglage":
        # Les messages du test ne passent jamais dans cette étape.
        textes, y, groupes = textes[~au_test], y[~au_test], d["groupe"].to_numpy()[~au_test]
        r = reglage(textes, Langue().vecteurs(list(textes)), y, groupes)
        r["messages"], r["negatifs"] = len(y), int(y.sum())
    else:
        vecteurs = Langue().vecteurs(list(textes))
        r = test(d, textes, vecteurs, y, np.flatnonzero(~au_test), np.flatnonzero(au_test))
    texte = json.dumps(r, ensure_ascii=False, indent=1) + "\n"
    chemin = RACINE / "resultats" / f"{sys.argv[1]}.json"
    chemin.write_text(texte, encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in r.items() if k != "courbes"}, ensure_ascii=False, indent=1))
