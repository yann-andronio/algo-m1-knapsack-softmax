from solveur import charger_instance, poids_de, valeur_de, valider


def charger(nom):
    """Renvoie (objets, K, V) d'une instance."""
    instance = charger_instance(f"instances/{nom}.json")
    return instance["objets"], instance["capacite"], instance["cible"]


def test_poids_et_valeur():
    objets, K, V = charger("cours_3")

    assert poids_de(objets, [0, 1]) == 7     # {A, B}
    assert valeur_de(objets, [0, 1]) == 12
    assert poids_de(objets, [1, 2]) == 6     # {B, C}
    assert valeur_de(objets, [1, 2]) == 10
    assert poids_de(objets, [0]) == 4        # {A}
    assert valeur_de(objets, [0]) == 7
    assert poids_de(objets, []) == 0         # sac vide
    assert valeur_de(objets, []) == 0


def test_valider_question_1():
    objets, K, V = charger("cours_3")

    assert valider(objets, K, V, [0, 1]) is False   # {A, B} : poids 7 > 6
    assert valider(objets, K, V, [0]) is False      # {A}    : valeur 7 < 10
    assert valider(objets, K, V, [1, 2]) is True    # {B, C} : témoin


def test_valider_autres_cas():
    objets, K, V = charger("cours_3")

    assert valider(objets, K, V, [2, 1]) is True    # l'ordre ne compte pas
    assert valider(objets, K, V, [0, 2]) is False   # poids 7 > 6
    assert valider(objets, K, V, [1, 2, 0]) is False  # poids 10 > 6
    assert valider(objets, K, 5, [0]) is True       # cible V = 5 : {A} suffit
    assert valider(objets, K, V, []) is False       # sac vide : valeur 0 < 10


def test_valider_indices_invalides():
    objets, K, V = charger("cours_3")

    assert valider(objets, K, V, [1, 1]) is False   # doublon
    assert valider(objets, K, V, [3]) is False      # indice trop grand
    assert valider(objets, K, V, [5]) is False      # idem, sans planter
    assert valider(objets, K, V, [-1]) is False     # indice négatif
    assert valider(objets, K, V, ["a"]) is False    # pas un entier
    assert valider(objets, K, V, [1.0]) is False    # pas un entier


def test_valider_impossible_3():
    objets, K, V = charger("impossible_3")           # même sac, cible 11

    assert valider(objets, K, V, [1, 2]) is False   # valeur 10 < 11


if __name__ == "__main__":
    test_poids_et_valeur()
    test_valider_question_1()
    test_valider_autres_cas()
    test_valider_indices_invalides()
    test_valider_impossible_3()
    print("Tous les tests passent.")