# Protocole de test

Écrit avant d'essayer les nouveaux modèles de langue. Seuls deux essais ont été faits avant, sur la partie apprentissage : la recette de 2023 et une régression logistique sur les mots et les lettres.

## La question

Une équipe reçoit trop de messages pour tout lire. Si elle en lit seulement 10 %, dans l'ordre proposé, quelle part des messages négatifs trouve-t-elle ?

## Les données

- `Train.csv`, 6 364 messages en anglais du festival SXSW 2011, étiquetés par des personnes.
- Les 111 messages « ne peut pas dire » sont retirés, comme en 2023.
- `Test.csv` n'a pas d'étiquettes. Il ne sert pas à mesurer.
- Les messages presque identiques (retweets, liens, majuscules) forment un groupe. Un groupe est tout entier dans l'apprentissage ou tout entier dans le test.
- **Test : 20 % des groupes**, choisis par une empreinte du texte. Ouvert une seule fois.

Le modèle enregistré en 2023 a vu une partie de ces messages. On réentraîne donc sa recette sur la nouvelle partie apprentissage.

## Les méthodes

- **Hasard :** lire 10 % des messages en trouve 10 %.
- **A, la recette de 2023 :** comptage de mots et SVM linéaire, C = 10.
- **B :** mots et suites de lettres (TF-IDF), régression logistique.
- **C :** petit modèle de langue ouvert (all-MiniLM-L6-v2, ONNX), puis régression logistique.
- **D :** moyenne des rangs de B et C.

Réglages choisis par validation croisée à 5 parties, sur l'apprentissage seulement.

## La décision

- Mesure principale : part des messages négatifs trouvés en lisant 10 % des messages.
- La méthode avec la meilleure validation croisée affronte A au test. Elle le remplace si elle trouve au moins 5 points de plus, avec un intervalle à 95 % qui exclut zéro (tirages par groupe de messages).
- Entre B, C et D, on garde la plus simple si l'écart en validation croisée est de moins de 2 points. Ordre de simplicité : B, C, D.
- On publie aussi les messages négatifs manqués et les fausses alertes.

## Ce qu'on n'a pas le droit de dire

Que le résultat vaut pour des messages d'aujourd'hui, en français, ou d'une autre entreprise. Que l'outil comprend l'ironie. Un temps gagné qui n'a pas été mesuré.

## Modifications

- **29 décembre 2026, après l'ouverture du test :** un contrôle a montré que le site et le test ne donnaient pas le même chiffre. Le modèle de langue compressé changeait un peu ses résultats selon les messages traités en même temps. Il est remplacé par la version non compressée du même modèle, qui n'a pas ce défaut. Le réglage refait donne les mêmes choix. Le premier résultat reste publié dans `resultats/test_premiere_ouverture.json`.
