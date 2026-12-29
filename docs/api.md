# Utiliser l'API

Gratuite, sans clé. [Page d'essai](/api/docs)

| Adresse | Réponse |
|---|---|
| `POST /api/trier` | Vos messages triés, 50 au plus, en anglais |
| `POST /api/expliquer` | Les mots qui comptent dans un message |
| `GET /api/pile` | Les messages du test et leur place |
| `GET /api/evaluation` | Le réglage et le test |
| `GET /api/mesures` | Mesures pour Prometheus |
| `GET /api/sante` | État du service |

## Exemple

```python
import httpx

messages = ["Thank you, great service!", "The app crashed again."]
r = httpx.post(
    "https://brand-pulse-ai-3e53353602cd.herokuapp.com/api/trier",
    json={"messages": messages},
    timeout=60,
)
for m in r.json():
    print(f"{m['note']:.0%}  {m['texte']}")
```

La note dit quelle part des messages du festival est moins mécontente. Ce n'est pas une probabilité.

Les messages envoyés ne sont pas gardés. Les mesures contiennent seulement des nombres.
