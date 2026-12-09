import pandas as pd
from sklearn.preprocessing import LabelEncoder


def charger_donnees():
    return pd.read_csv("data/processed/bank_clean.csv")


def creer_target(donnees):
    donnees["target"] = donnees["y"].map({"no": 0, "yes": 1})
    donnees = donnees.drop(columns=["y"])
    return donnees


def encoder_oui_non(donnees):
    donnees["contact"] = donnees["contact"].map({"telephone": 0, "cellular": 1})
    donnees["default"] = donnees["default"].map({"no": 0, "unknown": 1})
    return donnees


def encoder_avec_un_ordre(donnees):
    ordre_mois = {"mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7,
                  "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    ordre_jours = {"mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5}
    ordre_education = {"unknown": -1, "illiterate": 0, "basic.4y": 1, "basic.6y": 2,
                       "basic.9y": 3, "high.school": 4, "professional.course": 5,
                       "university.degree": 6}

    donnees["month"] = donnees["month"].map(ordre_mois)
    donnees["day_of_week"] = donnees["day_of_week"].map(ordre_jours)
    donnees["education"] = donnees["education"].map(ordre_education)
    return donnees


def encoder_avec_label(donnees):
    for colonne in ["job", "marital", "housing", "loan", "poutcome"]:
        encodeur = LabelEncoder()
        donnees[colonne] = encodeur.fit_transform(donnees[colonne])
        correspondance = dict(zip(encodeur.classes_, range(len(encodeur.classes_))))
        print(colonne, ":", correspondance)
    return donnees


def creer_deja_contacte(donnees):
    donnees["deja_contacte"] = 0
    donnees.loc[donnees["pdays"] != 999, "deja_contacte"] = 1
    donnees = donnees.drop(columns=["pdays"])
    return donnees


def garder_l_ordre_des_dates(donnees):
    donnees["ordre"] = range(len(donnees))
    return donnees


def verifier(donnees):
    assert donnees.isna().sum().sum() == 0, "Il y a des cases vides"
    assert len(donnees.select_dtypes(exclude="number").columns) == 0, "Il reste du texte"
    print("Lignes :", donnees.shape[0], "| Colonnes :", donnees.shape[1])
    print("Part de target = 1 :", round(donnees["target"].mean() * 100, 1), "%")


def enregistrer(donnees):
    donnees.to_csv("data/processed/bank_prepared.csv", index=False)
    print("Fichier enregistré : data/processed/bank_prepared.csv")


donnees = charger_donnees()
donnees = creer_target(donnees)
donnees = encoder_oui_non(donnees)
donnees = encoder_avec_un_ordre(donnees)
donnees = encoder_avec_label(donnees)
donnees = creer_deja_contacte(donnees)
donnees = garder_l_ordre_des_dates(donnees)
verifier(donnees)
enregistrer(donnees)