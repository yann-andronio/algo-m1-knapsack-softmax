<!--
  MODÈLE DE COMPTE RENDU — Hackathon « Sac à dos 0–1 » (ISPM, Algorithmique avancée)
  1. Copiez ce fichier à la racine du dépôt de votre GROUPE sous le nom README.md.
  2. Remplacez chaque « … » et complétez chaque tableau.
  3. Ne supprimez aucune section : écrivez « Non traité » si besoin.
  4. Les chiffres doivent provenir de vos fichiers CSV, pas d'une estimation.
  Vous pouvez supprimer ce commentaire.
-->

# Sac à dos 0–1 — compte rendu

**Groupe :** AZCOM (1 étudiant, travail en solo) · **Mention et niveau :** IGGLIA, M1

| Membre (NOM, prénom) | Compte GitHub |
|---|---|
| TODIVELO, Yann Andronio | [@yann-andronio](https://github.com/yann-andronio) |

| | |
|---|---|
| **Dépôt** | https://github.com/yann-andronio/algo-m1-knapsack-softmax |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e/1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui / Non |
| **Date du dernier commit** | … |

Sujet : [github.com/AndryRAB/hackathon-sac-a-dos](https://github.com/AndryRAB/hackathon-sac-a-dos) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python 3.… (sortie de `python3 --version`) |
| **Bibliothèques utilisées** (et pourquoi) | Bibliothèque standard : `json` (lire les instances), `random` (générateur à graine), `math` (exponentielle du softmax), `csv` (écrire les mesures). Externe : `matplotlib` (tracer la courbe). |
| **Générateur pseudo-aléatoire** | `random.Random(graine)` de la bibliothèque standard (Mersenne Twister). Un générateur neuf est créé pour chaque couple (réglage, graine), initialisé avec la graine. |
| **Graines** | 101, 202, 303 |
| **Tentatives par graine et par réglage** | 300 |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

```
python3 src/test_solveur.py
python3 src/experiences.py
python3 src/courbe.py
python3 src/approfondissement.py
…
```

Organisation du dépôt (un mot par fichier ou dossier) :

```
instances/                    instances JSON fournies par le sujet
src/solveur.py                fonctions du solveur (valider, choisir, tentative, softmax...)
src/test_solveur.py           tests automatiques
src/experiences.py            mesures des parties 1, 2 et 3, écriture du CSV
src/courbe.py                 courbe du taux de succès en fonction de T
src/approfondissement.py      mesures de l'approfondissement (facultatif)
resultats/                    fichiers CSV et image de la courbe
README.md                     ce compte rendu
…
```


Format de nos fichiers CSV (une ligne par réglage et par graine) :

- `resultats/compromis_10.csv` : `instance` (nom de l'instance), `reglage` (uniforme, glouton_densite, T=…), `temperature` (valeur de T, vide pour l'uniforme), `graine`, `tentatives` (300), `succes` (nombre de tentatives réussies). Le taux se recalcule par `succes / tentatives`.
- `resultats/approfondissement.csv` : `famille`, `n` (taille), `fraction_optimum` (70, 90 ou 100), `cible`, `reglage`, `graine`, `tentatives`, `succes`.
- - `resultats/controle_cours_3.csv` : `instance`, `reglage` (uniforme), `graine`, `tentatives` (300), `succes`. Le taux se recalcule par `succes / tentatives`.

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 7 | 12 | Refusé : le poids 7 dépasse K = 6 |
| (1, 0, 0) | {A} | 4 | 7 | Refusé : le poids tient (4 ≤ 6) mais la valeur 7 est inférieure à V = 10 |
| (0, 1, 1) | {B, C} | 6 | 10 | Accepté : 6 ≤ K et 10 ≥ V, c'est un témoin |

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :

Au premier tirage, A, B et C rentrent tous dans le sac vide : chacun est tiré avec la probabilité 1/3.

- Si on tire A (poids 4), il reste 2 de capacité ; B et C pèsent 3, aucun ne rentre. La valeur finale est 7 < 10 : échec.
- Si on tire B (poids 3), il reste 3 de capacité ; A pèse 4 et ne rentre pas, mais C rentre. Le sac {B, C} pèse 6 et vaut 10 : succès.
- Si on tire C, le raisonnement est symétrique : on ajoute B, succès.

Probabilité de succès = 1/3 × 0 + 1/3 × 1 + 1/3 × 1 = 2/3 ≈ 0,667.
…

### Questions 2 et 3 — nos choix d'implémentation

- Représentation des objets, d'une décision x et d'un témoin : un objet est une liste `[poids, valeur]` et l'instance est la liste `objets` de ces couples (l'objet i est `objets[i]`, indices à partir de 0). Une décision x est représentée par la liste des indices des objets emportés (par exemple `[1, 2]` pour le vecteur (0, 1, 1)) ; un témoin est une telle liste qui respecte la capacité K et atteint la cible V.
- Ce que vérifie notre fonction de validation, dans quel ordre : `valider(objets, K, V, indices)` vérifie d'abord chaque indice (entier, compris entre 0 et n−1), puis l'absence de doublon (`len(set(indices)) != len(indices)`), puis seulement le poids total ≤ K et la valeur totale ≥ V. Dès qu'une vérification échoue, elle renvoie `False`. Les indices sont contrôlés en premier pour ne jamais lire une case inexistante (`IndexError`) ni un indice négatif, que Python accepterait en silence (`objets[-1]` est le dernier objet).
- Comment notre tentative liste les candidats (xⱼ = 0 et wⱼ + Σ wᵢxᵢ ≤ K) et s'arrête : `tentative` part du sac vide (`sac = []`, poids 0, valeur 0). À chaque tour, elle teste d'abord si la valeur emportée atteint V (si oui, elle confirme avec `valider` et renvoie le témoin). Sinon elle construit la liste des candidats : les indices j absents du sac (`j not in sac`, donc xⱼ = 0) tels que `poids + objets[j][0] <= K`. Si cette liste est vide, elle renvoie `None` (échec). Sinon `choisir` tire un seul candidat uniformément avec `rng.choice`, on l'ajoute au sac et on met à jour le poids et la valeur. La boucle se termine toujours, car chaque tour ajoute un objet nouveau et il n'y en a qu'un nombre fini. Chaque nouvelle tentative repart d'un sac vide.

### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 196 | 0,653 |
| `cours_3` | 202 | 300 | 198 | 0,660 |
| `cours_3` | 303 | 300 | 201 | 0,670 |
| **Total** | | 900 | 595 | 0,661 |

Écart entre notre prédiction et notre mesure, et explication :
Nous avions prédit 2/3 ≈ 0,667 ; nous mesurons 595/900 ≈ 0,661, soit un écart de 0,006. Cet écart est dû à la fluctuation aléatoire de l'échantillon : pour 900 tentatives et p = 2/3, l'écart typique attendu est √(p(1−p)/900) ≈ 0,016, et chaque graine seule (300 tentatives, écart typique ≈ 0,027) est elle aussi compatible avec 2/3. La mesure confirme donc la prédiction.

…

Notre solveur à budget sur `cours_3` et sur `impossible_3` (budget utilisé, réponse obtenue, témoin éventuel) :
Avec un budget de 10 tentatives et la graine 101 : sur `cours_3` (V = 10), le solveur répond OUI dès la 1re tentative avec le témoin [2, 1] (les objets C puis B : poids 6, valeur 10). Sur `impossible_3` (V = 11), il répond INCONNU après avoir utilisé les 10 tentatives, sans témoin.

…

**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**
Un OUI est une preuve : le témoin renvoyé a été vérifié par `valider`. Quand les 10 tentatives échouent, nous n'avons exploré que quelques sacs tirés au hasard, pas tous les sous-ensembles possibles.

- **On peut conclure** : aucune solution n'a été trouvée avec ce budget et cette graine.
- **On ne peut pas conclure** : qu'il n'existe aucune solution. Sur `impossible_3` c'est vrai (le meilleur sac vaut 10 < 11), mais le solveur ne peut pas le savoir : une instance avec une solution très rare donnerait aussi INCONNU. Prouver l'absence de solution demanderait d'examiner les 2ⁿ sous-ensembles ou d'utiliser un algorithme exact.
…

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

- Premier choix du glouton par valeur : l'objet 0 (9, 19), car sa valeur 19 est la plus grande (les petits objets valent 5) ; conséquence sur le remplissage : il occupe 9 des 10 unités de capacité, il reste 1, aucun petit objet (poids 2) ne rentre, le sac vaut 19 < 25 : échec à chaque tentative.
- Premier choix du glouton par densité : un des cinq petits objets, car 5/2 = 2,5 est supérieur à 19/9 ≈ 2,11 (égalité entre les cinq petits, tirage uniforme parmi eux) ; conséquence sur le remplissage : le gros objet ne rentre plus (2 + 9 > 10), on prend les cinq petits, poids 10 et valeur 25 : succès à chaque tentative.
- Pour l'uniforme, nous prévoyons 5/6 ≈ 0,833 : seul le tirage du gros objet en premier (probabilité 1/6) fait échouer la tentative.

### Question 4 — notre tirage pondéré

Comment nous calculons les probabilités, le cumul et le cas où les arrondis empêchent tout dépassement :
`probabilites(candidats, scores, T)` applique la formule du sujet aux seuls candidats admissibles : on calcule m, le plus grand score parmi eux, puis aᵢ = exp((qᵢ − m)/T) et Pᵢ = aᵢ / Σ aⱼ. Soustraire m évite tout débordement de l'exponentielle (tous les exposants sont ≤ 0) sans changer les probabilités. `choisir` tire un seul nombre u avec `rng.random()` (dans [0, 1[), parcourt les candidats en cumulant les probabilités et renvoie le premier dont le cumul dépasse strictement u (`cumul > u`). Comme les probabilités sont des nombres à virgule approchés, leur somme peut valoir un peu moins que 1 ; si u dépasse alors le dernier cumul, la fonction renvoie le dernier candidat (`candidats[-1]`). Pour T = 0, `choisir` tire uniformément (`rng.choice`) parmi les candidats dont le score est maximal.
…

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

Avec q_A = 7/4 = 1,75 et q_B = q_C = 5/3 ≈ 1,6667, m = 1,75 et T = 0,10 : a_A = exp(0) = 1 et a_B = a_C = exp((1,6667 − 1,75)/0,10) = exp(−0,8333) ≈ 0,4346. La somme des aᵢ vaut 1,8692.

| Objet | Densité qᵢ | aᵢ | Pᵢ | Cumul |
|---|---|---|---|---|
| A | 1,7500 | 1 | 0,5350 | 0,5350 |
| B | 1,6667 | 0,4346 | 0,2325 | 0,7675 |
| C | 1,6667 | 0,4346 | 0,2325 | 1,0000 |

Somme des probabilités : 1 · Objet tiré pour u = 0,60 : **B** (le premier cumul qui dépasse 0,60 est 0,7675).

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur une liste fixe (nombre de tirages, fréquences observées et probabilités attendues) :

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
| A | … | … |
| B | … | … |
| C | … | … |

Mesures sur `qualite_6` (scores normalisés) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | … | … |
| Glouton par valeur | … | … |
| Glouton par densité | … | … |

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :

…

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?

…

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux |
|---|---|---|
| Uniforme | … | … |
| Glouton par densité (T = 0) | … | … |
| T = 0,05 | … | … |
| T = 0,15 | … | … |
| T = 0,30 | … | … |
| T = 0,70 | … | … |
| T = 2 | … | … |

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](chemin/vers/notre_courbe.png)

**Meilleur réglage essayé :** …

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :

…

---

## 4. Approfondissement (facultatif)

Tableau ou fichier CSV de référence : …

1. Deux cibles sur la même instance : …
2. Les trois tailles à fraction d'optimum fixée : …
3. Comparaison des deux familles : …
4. Effet de la taille, conclusion : …
5. Comment interpréter un taux mesuré de 0 % : …

---

## 5. Lien avec l'IA

En deux phrases : quelle partie du tirage serait réutilisable pour choisir le prochain token d'un modèle de langage, et d'où proviendraient alors les scores ?

…

---

## 6. Conclusion

Quelle stratégie trouve le plus souvent une solution avec un budget fixé, et dans quelles conditions ? Appuyez chaque affirmation sur un chiffre mesuré.

…

---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions, questions) |
|---|---|---|---|
| TODIVELO Yann Andronio | Claude (Anthropic), via claude.ai — modèle : … | Comprendre l'énoncé, coder pas à pas, déboguer, aide à la rédaction du README | … |

### Principales invites (prompts)

Copiez les invites les plus importantes, telles qu'elles ont été écrites, en indiquant le membre concerné. Ajoutez le lien de partage de la conversation si l'outil le permet.

1. « est ce que tu peut m' aider a faire ceci pas a pas et etape par etape  , j' aimerais que on le fait en python »
2. « bref je veux que on reparte de 0 et je vais m' entrainer par moi même d' abord puis après tu me corrige  »
3. …
### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| … | … | … | … |

### Comment nous avons vérifié

Tests, calculs à la main, comparaison avec la théorie… Indiquez au moins une erreur ou limite repérée dans une réponse d'IA, ou dites qu'il n'y en a pas eu.

…

---

## 8. Répartition du travail

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| TODIVELO, Yann Andronio (seul membre du groupe AZCOM) | … |
---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :

…

---

Je certifie que ce compte rendu décrit fidèlement mon travail, que la section 7 est complète et que je peux expliquer tout le code rendu.

| Membre | Date |
|---|---|
| TODIVELO, Yann Andronio |03/12/2026 |