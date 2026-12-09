# Préparation des données

Ce document explique comment les données brutes deviennent les données utilisées par le modèle, et pourquoi chaque choix a été fait.

Les deux scripts, dans l'ordre :

```bash
python3 src/nettoyage.py      # data/raw/bank-additional-full.csv  ->  data/processed/bank_clean.csv
python3 src/preparation.py    # data/processed/bank_clean.csv       ->  data/processed/bank_prepared.csv
```

---

## 1. Nettoyage (`src/nettoyage.py`)

| Étape | Lignes retirées | Pourquoi |
|---|---|---|
| Données de départ | 41 188 lignes | Fichier `bank-additional-full.csv` (UCI, mai 2008 à novembre 2010) |
| Suppression des doublons | 12 | Faite **avant** de retirer `duration` : sans cette colonne, deux clients différents pourraient devenir identiques par hasard |
| Retrait de la colonne `duration` | 0 (colonne) | La durée de l'appel n'est connue **qu'après** l'appel. La garder serait une fuite de données : le modèle tricherait |
| `job` ou `marital` = « unknown » | 401 | Moins de 1 % des lignes : on perd très peu d'information |
| `default` = « yes » | 3 | Seulement 3 cas sur 41 188 : trop peu pour que le modèle apprenne quelque chose |
| **Données finales** | **40 772 lignes** | |

### Les « unknown » gardés

| Colonne | Part de « unknown » | Décision | Raison |
|---|---|---|---|
| education | 4,2 % | Gardé comme valeur à part | Trop de lignes à perdre |
| housing / loan | 2,4 % | Gardé comme valeur à part | Ce sont les **mêmes 990 clients** : la banque n'a aucune information sur leurs crédits |
| default | 20,9 % | Gardé comme valeur à part | Un client sur cinq. Ne pas savoir si un client a un défaut de paiement est une information en soi |

### Contrôles de cohérence

Le script s'arrête avec une erreur si :
- un âge est en dehors de 17 à 100 ans ;
- un nombre d'appels (`campaign`) est inférieur à 1 ;
- la colonne `y` contient autre chose que « yes » et « no » ;
- il reste une case vide.

---

## 2. Encodage (`src/preparation.py`)

Les modèles ne comprennent que des nombres. Chaque colonne de texte est transformée, avec une méthode adaptée à son type.

### La cible

| Colonne | Avant | Après |
|---|---|---|
| `y` → `target` | « no » / « yes » | 0 / 1 |

`target = 1` signifie que le client a accepté le dépôt à terme. Cela concerne environ **11 %** des clients.

### Colonnes à deux valeurs → 0 / 1

| Colonne | 0 | 1 |
|---|---|---|
| `contact` | telephone | cellular |
| `default` | no | unknown |

### Colonnes avec un ordre logique → encodage à la main

On n'utilise pas le label encoding ici, car il classe par **ordre alphabétique** : « aug » (août) passerait avant « may » (mai), et « illiterate » après « high.school ». L'ordre réel serait perdu.

| Colonne | Encodage |
|---|---|
| `month` | mar = 3, apr = 4, may = 5, … dec = 12 (numéro du mois) |
| `day_of_week` | mon = 1, tue = 2, wed = 3, thu = 4, fri = 5 |
| `education` | unknown = -1, illiterate = 0, basic.4y = 1, basic.6y = 2, basic.9y = 3, high.school = 4, professional.course = 5, university.degree = 6 |

### Colonnes sans ordre → label encoding

Chaque catégorie reçoit un numéro (ordre alphabétique, avec `LabelEncoder` de scikit-learn).

| Colonne | Correspondance |
|---|---|
| `job` | admin. = 0, blue-collar = 1, entrepreneur = 2, housemaid = 3, management = 4, retired = 5, self-employed = 6, services = 7, student = 8, technician = 9, unemployed = 10 |
| `marital` | divorced = 0, married = 1, single = 2 |
| `housing` | no = 0, unknown = 1, yes = 2 |
| `loan` | no = 0, unknown = 1, yes = 2 |
| `poutcome` | failure = 0, nonexistent = 1, success = 2 |

### Colonnes créées

| Nouvelle colonne | Construction | Pourquoi |
|---|---|---|
| `deja_contacte` | 1 si `pdays` ≠ 999, sinon 0. `pdays` est ensuite supprimée | Dans `pdays`, la valeur 999 veut dire « jamais contacté ». Le modèle l'aurait prise pour « contacté il y a très longtemps » |
| `ordre` | 0, 1, 2… dans l'ordre des lignes | Les lignes sont classées par date. Cette colonne permet le découpage chronologique entre entraînement et test |

---

## 3. Limites de ces choix

- **Label encoding et fausse hiérarchie.** Avec married = 1 et single = 2, un modèle peut croire que « single » est « plus grand » que « married ». Ce n'est pas un problème pour le **random forest**, qui découpe les valeurs en groupes sans faire de calculs avec. C'est une limite pour la **régression logistique**, pour laquelle le one-hot encoding serait plus adapté.
- **Education à -1 pour « unknown ».** On place les inconnus « en dessous » des illettrés, ce qui est arbitraire. Même remarque : sans gravité pour le random forest, plus discutable pour la régression logistique.
- **Lignes supprimées.** Les 416 lignes retirées (12 + 401 + 3) représentent environ 1 % des données. Leur suppression ne modifie presque pas la part de clients qui souscrivent.
- **Pas de fuite de données dans l'encodage.** Les correspondances sont écrites à la main ou se limitent à la liste des catégories : aucune statistique (moyenne, fréquence…) n'est calculée sur les données de test.