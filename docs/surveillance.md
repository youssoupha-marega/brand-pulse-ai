# Surveiller le modèle

Un modèle appris sur des messages de 2011 peut mal vieillir. La surveillance tourne en local, avec Docker :

```bash
docker compose up --build
```

- Site : <http://localhost:8000>
- Tableau de bord Grafana : <http://localhost:3000>
- Prometheus : <http://localhost:9090>

## Ce qu'on regarde

- **Les mots jamais vus.** Si le modèle ne connaît pas un mot sur trois, une alerte part : autre langue, autre sujet ou autre époque.
- **La note moyenne.** Un changement brusque mérite qu'on regarde.
- **Le temps de réponse.**

## Provoquer l'alerte

```bash
python surveillance/simuler.py
```

Le programme envoie des messages en anglais, puis en français. Le modèle n'a appris que l'anglais : l'alerte s'allume.

![Le tableau Grafana pendant la simulation](images/grafana.png)

*Vraie capture, prise en local le 29 décembre 2026 : l'anglais d'abord, puis le français. La ligne rouge est le seuil de l'alerte.*

L'alerte dit que les messages sont inhabituels. Elle ne dit pas que le modèle se trompe. Pour le savoir, une personne doit étiqueter un échantillon.
