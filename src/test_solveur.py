import random

from solveur import (
    charger_instance, poids_de, valeur_de, valider, choisir, tentative, solveur_budget,
)
from experiences import compter_succes


def charger(nom):
    """Renvoie (objets, K, V) d'une instance."""
    instance = charger_instance(f"instances/{nom}.json")
    return instance["objets"], instance["capacite"], instance["cible"]


class ToujoursLePremier:
    """Faux générateur : choisit toujours le premier candidat (pas de hasard)."""
    def choice(self, liste):
        return liste[0]


class ToujoursLeDernier:
    """Faux générateur : choisit toujours le dernier candidat (pas de hasard)."""
    def choice(self, liste):
        return liste[-1]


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


def test_choisir():
    rng = random.Random(101)
    for _ in range(100):
        assert choisir([4, 7, 9], rng) in [4, 7, 9]   # toujours un candidat
    assert choisir([5], rng) == 5                      # un seul candidat : certain


def test_tentative_deterministe():
    objets, K, V = charger("cours_3")

    # On prend toujours A en premier : B et C ne rentrent plus -> échec
    assert tentative(objets, K, V, ToujoursLePremier()) is None

    # On prend toujours le dernier candidat : C, puis B -> {C, B}
    assert tentative(objets, K, V, ToujoursLeDernier()) == [2, 1]


def test_tentative_resultats_possibles():
    objets, K, V = charger("cours_3")
    rng = random.Random(101)
    for _ in range(100):
        resultat = tentative(objets, K, V, rng)
        # Soit échec, soit un des deux ordres possibles du témoin {B, C}
        assert resultat is None or resultat in ([1, 2], [2, 1])


def test_tentative_impossible_3():
    objets, K, V = charger("impossible_3")
    rng = random.Random(101)
    for _ in range(100):
        assert tentative(objets, K, V, rng) is None   # cible 11 inatteignable


def test_tentative_cible_deja_atteinte():
    objets, K, V = charger("cours_3")
    # Avec V = 0, le sac vide suffit : on renvoie un sac vide valide
    assert tentative(objets, K, 0, random.Random(1)) == []


def test_solveur_budget_deterministe():
    objets, K, V = charger("cours_3")

    # Le faux générateur prend toujours C puis B : succès dès la 1re tentative
    reponse, temoin, utilise = solveur_budget(objets, K, V, 10, ToujoursLeDernier())
    assert (reponse, temoin, utilise) == ("OUI", [2, 1], 1)

    # Le faux générateur prend toujours A : échec à chaque tentative
    reponse, temoin, utilise = solveur_budget(objets, K, V, 10, ToujoursLePremier())
    assert (reponse, temoin, utilise) == ("INCONNU", None, 10)


def test_solveur_budget_impossible_3():
    objets, K, V = charger("impossible_3")
    reponse, temoin, utilise = solveur_budget(objets, K, V, 10, random.Random(101))
    assert (reponse, temoin, utilise) == ("INCONNU", None, 10)


def test_compter_succes_reproductible():
    objets, K, V = charger("cours_3")
    # Même graine : exactement le même résultat
    assert compter_succes(objets, K, V, 101, 300) == compter_succes(objets, K, V, 101, 300)
    # Valeur mesurée pour la graine 101 (300 tentatives)
    assert compter_succes(objets, K, V, 101, 300) == 196


if __name__ == "__main__":
    test_poids_et_valeur()
    test_valider_question_1()
    test_valider_autres_cas()
    test_valider_indices_invalides()
    test_valider_impossible_3()
    test_choisir()
    test_tentative_deterministe()
    test_tentative_resultats_possibles()
    test_tentative_impossible_3()
    test_tentative_cible_deja_atteinte()
    test_solveur_budget_deterministe()
    test_solveur_budget_impossible_3()
    test_compter_succes_reproductible()
    print("Tous les tests passent.")