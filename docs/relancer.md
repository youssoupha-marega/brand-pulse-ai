# Relancer chez soi

## Le site

```bash
git clone https://github.com/youssoupha-marega/brand-pulse-ai.git
cd brand-pulse-ai
docker build -t brand-pulse-ai .
docker run -p 8000:8000 brand-pulse-ai
```

Ouvrez <http://localhost:8000>. La construction télécharge un modèle de 90 Mo et refait l'apprentissage.

## Tout recalculer

Avec Python 3.12 :

```bash
pip install -r requirements-dev.txt
dvc repro
```

## Les tests

```bash
pytest
cd interface && npm ci && npm test
```

## La version de 2023

Elle est gardée dans `version-2023/`, comme souvenir. Elle lisait `Train.csv` à la racine du dépôt ; le fichier est maintenant dans `donnees/`.
