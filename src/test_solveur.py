from solveur import charger_instance, poids_de, valeur_de


def test_poids_et_valeur():
    instance = charger_instance("instances/cours_3.json")
    objets = instance["objets"]

    assert poids_de(objets, [0, 1]) == 7     # {A, B}
    assert valeur_de(objets, [0, 1]) == 12
    assert poids_de(objets, [1, 2]) == 6     # {B, C}
    assert valeur_de(objets, [1, 2]) == 10
    assert poids_de(objets, [0]) == 4        # {A}
    assert valeur_de(objets, [0]) == 7
    assert poids_de(objets, []) == 0         # sac vide
    assert valeur_de(objets, []) == 0


if __name__ == "__main__":
    test_poids_et_valeur()
    print("Tous les tests passent.")