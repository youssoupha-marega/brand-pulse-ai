# La méthode

## Une question plus utile

En 2023, le modèle devinait le sentiment de chaque message. Il retrouvait 42,5 % des négatifs sur le test de l'époque, mais sans dire combien de messages il fallait lire.

La question est maintenant : **si je lis seulement 10 % des messages, quelle part des mécontents je trouve ?** C'est la vraie contrainte d'une équipe.

## Deux modèles, une moyenne

1. **Mots et lettres.** TF-IDF sur les mots, les paires de mots et les suites de 2 à 5 lettres, puis une régression logistique.
2. **Sens.** [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), un petit modèle de langue ouvert (Apache 2.0), change chaque message en 384 nombres. Une régression logistique apprend dessus. Il tourne avec ONNX, sur un processeur ordinaire.

Chaque modèle classe les messages. La place finale est la moyenne des deux.

## Les mots surlignés

L'outil enlève chaque mot à son tour et regarde si la note baisse. Si elle baisse beaucoup, le mot est surligné. C'est une indication, pas une raison certaine : un mot banal peut ressortir.

## Le chemin complet

DVC enchaîne les étapes et refait seulement ce qui a changé.

```bash
dvc repro
dvc metrics show
```
