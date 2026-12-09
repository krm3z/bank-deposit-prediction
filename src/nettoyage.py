import pandas as pd


def charger_donnees():
    donnees = pd.read_csv("data/raw/bank-additional-full.csv", sep=";")
    print("Lignes au départ :", len(donnees))
    return donnees


def supprimer_doublons(donnees):
    avant = len(donnees)
    donnees = donnees.drop_duplicates()
    print("Doublons supprimés :", avant - len(donnees))
    return donnees


def retirer_duration(donnees):
    donnees = donnees.drop(columns=["duration"])
    print("Colonne duration retirée (connue seulement après l'appel)")
    return donnees


def supprimer_unknown_rares(donnees):
    avant = len(donnees)
    donnees = donnees[donnees["job"] != "unknown"]
    donnees = donnees[donnees["marital"] != "unknown"]
    print("Lignes supprimées (job ou marital inconnu) :", avant - len(donnees))
    return donnees


def supprimer_default_yes(donnees):
    avant = len(donnees)
    donnees = donnees[donnees["default"] != "yes"]
    print("Lignes supprimées (default = yes) :", avant - len(donnees))
    return donnees


def verifier_coherence(donnees):
    assert donnees["age"].between(17, 100).all(), "Âge incohérent"
    assert (donnees["campaign"] >= 1).all(), "Nombre d'appels incohérent"
    assert set(donnees["y"].unique()) == {"no", "yes"}, "Valeurs de y inattendues"
    assert donnees.isna().sum().sum() == 0, "Il y a des cases vides"
    print("Contrôles de cohérence : OK")


def enregistrer(donnees):
    donnees = donnees.reset_index(drop=True)
    donnees.to_csv("data/processed/bank_clean.csv", index=False)
    print("Lignes à la fin :", len(donnees))
    print("Fichier enregistré : data/processed/bank_clean.csv")


donnees = charger_donnees()
donnees = supprimer_doublons(donnees)
donnees = retirer_duration(donnees)
donnees = supprimer_unknown_rares(donnees)
donnees = supprimer_default_yes(donnees)
verifier_coherence(donnees)
enregistrer(donnees)