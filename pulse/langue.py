"""Petit modèle de langue all-MiniLM-L6-v2, exécuté avec ONNX sur un processeur ordinaire."""

from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

DOSSIER = Path(__file__).parent.parent / "modeles" / "minilm"
DEPOT = "Xenova/all-MiniLM-L6-v2"
FICHIERS = ["tokenizer.json", "onnx/model_quantized.onnx"]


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
        sortie = []
        for i in range(0, len(textes), lot):
            e = self.jetons.encode_batch(textes[i : i + lot])
            ids = np.array([x.ids for x in e], dtype=np.int64)
            masque = np.array([x.attention_mask for x in e], dtype=np.int64)
            entree = {
                "input_ids": ids,
                "attention_mask": masque,
                "token_type_ids": np.zeros_like(ids),
            }
            mots = self.session.run(None, entree)[0]
            v = (mots * masque[..., None]).sum(1) / masque.sum(1, keepdims=True)
            sortie.append(v / np.linalg.norm(v, axis=1, keepdims=True))
        return np.concatenate(sortie)


if __name__ == "__main__":
    telecharger()
