import random

from solveur import charger_instance, valider, tentative


def test_valider_cours_3():
    instance = charger_instance("instances/cours_3.json")
    objets = instance["objets"]
    K = instance["capacite"]
    V = instance["cible"]

    # Question 1 : les trois décisions de l'énoncé
    assert valider(objets, K, V, [0, 1]) is False   # {A, B} : poids 7 > 6
    assert valider(objets, K, V, [0]) is False      # {A}    : valeur 7 < 10
    assert valider(objets, K, V, [1, 2]) is True    # {B, C} : témoin

    # Cas invalides
    assert valider(objets, K, V, [1, 1]) is False   # doublon
    assert valider(objets, K, V, [5]) is False      # indice hors limites


def test_tentative_cours_3():
    instance = charger_instance("instances/cours_3.json")
    objets = instance["objets"]
    K = instance["capacite"]
    V = instance["cible"]

    rng = random.Random(101)
    for _ in range(50):
        resultat = tentative(objets, K, V, rng)
        # Une tentative renvoie soit None, soit un vrai témoin
        assert resultat is None or valider(objets, K, V, resultat)


if __name__ == "__main__":
    test_valider_cours_3()
    test_tentative_cours_3()
    print("Tous les tests passent.")