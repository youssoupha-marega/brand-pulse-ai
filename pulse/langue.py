"""Petit modèle de langue all-MiniLM-L6-v2, exécuté avec ONNX sur un processeur ordinaire.

Version non compressée : la version compressée change ses résultats selon les messages voisins.
"""

import hashlib
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

DOSSIER = Path(__file__).parent.parent / "modeles" / "minilm"
DEPOT = "Xenova/all-MiniLM-L6-v2"
FICHIERS = ["tokenizer.json", "onnx/model.onnx"]


def telecharger() -> None:
    from huggingface_hub import hf_hub_download

    for f in FICHIERS:
        hf_hub_download(DEPOT, f, local_dir=DOSSIER)


class Langue:
    def __init__(self, fils: int = 0):
        self.jetons = Tokenizer.from_file(str(DOSSIER / FICHIERS[0]))
        self.jetons.enable_truncation(128)
        self.jetons.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = fils
        self.session = ort.InferenceSession(str(DOSSIER / FICHIERS[1]), options)

    def vecteurs(self, textes: list[str], lot: int = 64) -> np.ndarray:
        """Un vecteur de longueur 1 par texte : moyenne des mots, sans le remplissage."""
        # Les messages de même longueur vont ensemble : moins de remplissage, donc plus vite.
        ordre = sorted(range(len(textes)), key=lambda i: len(textes[i]))
        sortie = np.empty((len(textes), 384), dtype=np.float32)
        for i in range(0, len(textes), lot):
            lignes = ordre[i : i + lot]
            e = self.jetons.encode_batch([textes[j] for j in lignes])
            ids = np.array([x.ids for x in e], dtype=np.int64)
            masque = np.array([x.attention_mask for x in e], dtype=np.int64)
            entree = {
                "input_ids": ids,
                "attention_mask": masque,
                "token_type_ids": np.zeros_like(ids),
            }
            mots = self.session.run(None, entree)[0]
            v = (mots * masque[..., None]).sum(1) / masque.sum(1, keepdims=True)
            sortie[lignes] = v / np.linalg.norm(v, axis=1, keepdims=True)
        return sortie


def vecteurs_des_messages(textes: list[str]) -> np.ndarray:
    """Vecteurs de tous les messages, gardés sur disque : ils ne dépendent pas des voisins."""
    empreinte = hashlib.sha256("\0".join(textes).encode()).hexdigest()[:16]
    chemin = DOSSIER.parent / f"vecteurs_{empreinte}.npy"
    if not chemin.exists():
        np.save(chemin, Langue().vecteurs(textes))
    return np.load(chemin)


if __name__ == "__main__":
    telecharger()
