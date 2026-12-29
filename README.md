# Brand Pulse

**Trouvez les clients mécontents sans tout lire.** Une équipe reçoit 1 228 messages et a le temps d'en lire 123. L'outil met les plus mécontents en haut de la pile et surligne les mots qui comptent.

**[Ouvrir le site](https://brand-pulse-ai-3e53353602cd.herokuapp.com/)** · [Documentation](https://brand-pulse-ai-3e53353602cd.herokuapp.com/guide/) · [Essayer l'API](https://brand-pulse-ai-3e53353602cd.herokuapp.com/api/docs)

[![La pile triée : les messages mécontents remontent en haut](docs/images/pile.png)](https://brand-pulse-ai-3e53353602cd.herokuapp.com/)

La première ouverture peut prendre quelques secondes : le petit serveur se réveille.

## Le problème et la solution

- **Le problème :** Une équipe reçoit plus de messages qu'elle ne peut en lire. Les clients mécontents se perdent dans la pile.
- **La solution :** L'outil place les messages les plus mécontents en haut et surligne les mots qui comptent.
- **Le résultat :** En lisant 10 % des messages, on trouve 46 % des mécontents, contre 25 % avec ma version de 2023.

## La démo en 45 secondes

<a href="https://brand-pulse-ai-3e53353602cd.herokuapp.com/guide/videos/demo.mp4"><img src="docs/images/video.png" width="270" alt="Voir la vidéo : 32 mécontents trouvés sur 69 avec le nouveau modèle"></a>

Vidéo sans son, avec les vrais écrans du site.

## Le résultat

| En lisant 10 % des messages | Mécontents trouvés |
|---|---|
| Au hasard | 10 % |
| Ma version de 2023 | 25 % |
| **Cette version** | **46 %** |

- Mesuré sur 1 228 messages jamais vus, avec des [règles écrites avant](docs/protocole.md), modification comprise.
- Seulement 69 messages du test sont négatifs. Le vrai gain sur 2023 se situe probablement entre 8 et 34 points.
- Plus de la moitié des mécontents restent manqués. [Toutes les limites](docs/resultats.md#les-limites)

## Côté produit

- **Pour qui :** une équipe de service à la clientèle ou de marketing, qui a plus de messages que de temps.
- **Le choix principal :** trier au lieu d'étiqueter. Une personne lit et décide toujours.
- **Écarté :** la réponse automatique et le modèle de langue payant.

## Côté technique

- **Modèles :** TF-IDF et all-MiniLM-L6-v2 (Hugging Face), exécuté avec ONNX sur un processeur ordinaire.
- **Reproduire :** DVC refait seulement les étapes qui ont changé.
- **Servir :** FastAPI, React, Docker.
- **Surveiller :** Prometheus et Grafana, en local, avec une [alerte quand les messages changent](docs/surveillance.md).
- **Automatiser :** GitHub Actions teste le code, l'image Docker et l'alerte de surveillance, puis met le site en ligne.

![Le tableau Grafana : la part de mots jamais vus dépasse le seuil et l'alerte s'allume](docs/images/grafana.png)

Pour l'installer, suivez [Relancer chez soi](docs/relancer.md). Le code de 2023 est gardé dans [`version-2023/`](version-2023).

## Données et licences

Messages du festival SXSW 2011, [jeu de données Kaggle](https://www.kaggle.com/datasets/tanyadayanand/analyzing-sentiments-related-to-various-products), sans licence précisée. La licence [MIT](LICENSE) couvre seulement le code. Projet indépendant, sans lien avec les marques citées.

Réalisé par [Youssoupha Marega](https://www.youssouphamarega.com).
