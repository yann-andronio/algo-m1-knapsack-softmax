import csv
import os
import random

from solveur import charger_instance, tentative, solveur_budget, qualites, probabilites

GRAINES = [101, 202, 303]
NB_TENTATIVES = 300


def charger(nom):
    """Renvoie (objets, K, V) d'une instance."""
    instance = charger_instance(f"instances/{nom}.json")
    return instance["objets"], instance["capacite"], instance["cible"]


def compter_succes(objets, K, V, graine, nb_tentatives):
    """Fait nb_tentatives tentatives uniformes (graine fixée) et renvoie le nombre de succès."""
    rng = random.Random(graine)
    succes = 0
    for _ in range(nb_tentatives):
        if tentative(objets, K, V, rng) is not None:
            succes = succes + 1
    return succes


def ecrire_csv(chemin, colonnes, lignes):
    """Écrit une liste de dictionnaires dans un fichier CSV (une ligne par dictionnaire)."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=colonnes)
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def controle_cours_3():
    """Premier contrôle : taux de succès de la tentative uniforme sur cours_3."""
    objets, K, V = charger("cours_3")

    print("=== Taux de succès de la tentative uniforme sur cours_3 ===")
    lignes = []
    total_succes = 0
    for graine in GRAINES:
        succes = compter_succes(objets, K, V, graine, NB_TENTATIVES)
        print(f"graine {graine} : {succes}/{NB_TENTATIVES} = {succes / NB_TENTATIVES:.3f}")
        total_succes = total_succes + succes
        lignes.append({
            "instance": "cours_3",
            "reglage": "uniforme",
            "graine": graine,
            "tentatives": NB_TENTATIVES,
            "succes": succes,
        })

    total = NB_TENTATIVES * len(GRAINES)
    print(f"TOTAL : {total_succes}/{total} = {total_succes / total:.3f}")
    print("Prédiction : 2/3 = 0.667")

    ecrire_csv("resultats/controle_cours_3.csv",
               ["instance", "reglage", "graine", "tentatives", "succes"], lignes)
    print("Écrit dans resultats/controle_cours_3.csv")


def controle_solveur_budget():
    """Solveur à budget sur cours_3 (cible atteignable) et impossible_3 (cible inatteignable)."""
    print()
    print("=== Solveur à budget (budget = 10 tentatives, graine 101) ===")
    for nom in ["cours_3", "impossible_3"]:
        objets, K, V = charger(nom)
        rng = random.Random(101)
        reponse, temoin, utilise = solveur_budget(objets, K, V, 10, rng)
        print(f"{nom} (V={V}) : {reponse}, témoin={temoin}, tentatives utilisées={utilise}")


def question_5():
    """Probabilités softmax pour le premier tirage de cours_3 (densités brutes, T = 0,10)."""
    objets, K, V = charger("cours_3")
    scores = qualites(objets, "densite")          # densités BRUTES (pas normalisées)
    candidats = [0, 1, 2]                         # A, B, C
    T = 0.10
    probas = probabilites(candidats, scores, T)

    print()
    print("=== Question 5 : cours_3, densités brutes, T = 0,10 ===")
    cumul = 0.0
    cumuls = []
    for nom, j, p in zip("ABC", candidats, probas):
        cumul = cumul + p
        cumuls.append(cumul)
        print(f"{nom} : q = {scores[j]:.4f}, P = {p:.4f}, cumul = {cumul:.4f}")
    print(f"Somme des probabilités : {sum(probas):.4f}")

    u = 0.60
    for nom, c in zip("ABC", cumuls):
        if c > u:
            print(f"Pour u = {u}, l'objet tiré est {nom}")
            break


if __name__ == "__main__":
    controle_cours_3()
    controle_solveur_budget()
    question_5()