# Les données

6 364 messages en anglais publiés pendant le festival SXSW 2011, sur des produits Apple et Google. Des personnes ont étiqueté chaque message : négatif, positif, neutre ou « ne peut pas dire ».

**Source :** [Analyzing sentiments related to various products](https://www.kaggle.com/datasets/tanyadayanand/analyzing-sentiments-related-to-various-products), Kaggle.

!!! note "Licence"
    La page Kaggle indique « Other (specified in description) », sans rien préciser dans la description. La licence MIT de ce dépôt couvre seulement le code, pas les messages.

## Ce qui a été fait

- Les 111 messages « ne peut pas dire » sont retirés.
- Environ 900 messages sont presque identiques, souvent des retweets. Chaque groupe reste d'un seul côté : apprentissage ou test. Sinon, le modèle serait noté sur des messages déjà vus.
- 399 messages sont négatifs, soit 6 %.
- Certains messages presque identiques ont des étiquettes différentes. Elles n'ont pas été corrigées.
- Les noms des comptes étaient déjà remplacés par « @mention ».
