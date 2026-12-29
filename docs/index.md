# Brand Pulse

**Trouvez les clients mécontents sans tout lire.**

[Ouvrir le site](/){ .md-button .md-button--primary } [Essayer l'API](/api/docs){ .md-button }

## Le projet en une minute

1. Une équipe reçoit plus de messages qu'elle ne peut en lire.
2. L'outil met en haut de la pile ceux qui semblent mécontents, et surligne les mots qui comptent.
3. Une personne lit et décide. L'outil ne répond à personne.

| En lisant 10 % des messages | Mécontents trouvés |
|---|---|
| Au hasard | 10 % |
| Recette de 2023 | 25 % |
| **Nouveau modèle** | **46 %** |

Mesuré sur 1 228 messages jamais vus, dont 69 mécontents. [Voir les limites](resultats.md#les-limites)

## Comment ça s'assemble

```mermaid
flowchart LR
  A[Messages] --> B[Mots et lettres]
  A --> C[Petit modèle de langue<br>ONNX]
  B --> D[Moyenne des deux places]
  C --> D
  D --> E[API FastAPI]
  E --> F[Site React]
  E --> G[Prometheus et Grafana]
```
