import random

from solveur import (
    charger_instance, poids_de, valeur_de, valider, choisir, tentative, solveur_budget,
    qualites, normaliser, probabilites,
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


class UnSeulU:
    """Faux générateur : random() renvoie toujours le u imposé (pour tester le cumul)."""
    def __init__(self, u):
        self.u = u

    def random(self):
        return self.u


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


def test_qualites():
    objets, K, V = charger("cours_3")
    assert qualites(objets, "valeur") == [7, 5, 5]
    densites = qualites(objets, "densite")
    assert abs(densites[0] - 7 / 4) < 1e-12
    assert abs(densites[1] - 5 / 3) < 1e-12
    assert abs(densites[2] - 5 / 3) < 1e-12

    objets6, K6, V6 = charger("qualite_6")
    assert qualites(objets6, "valeur") == [19, 5, 5, 5, 5, 5]
    densites6 = qualites(objets6, "densite")
    assert densites6[0] < densites6[1]            # le gros est MOINS dense que les petits
    assert densites6[1] == 2.5

    # Un critère inconnu doit provoquer une erreur claire
    try:
        qualites(objets, "poids")
        assert False, "une ValueError était attendue"
    except ValueError:
        pass


def test_normaliser():
    assert normaliser([1, 3, 5]) == [0.0, 0.5, 1.0]
    assert normaliser([2, 2, 2]) == [1.0, 1.0, 1.0]   # scores tous égaux
    assert normaliser([7]) == [1.0]                    # un seul score

    # qualite_6 : valeur -> le gros objet à 1, les petits à 0
    objets6, K6, V6 = charger("qualite_6")
    assert normaliser(qualites(objets6, "valeur")) == [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    # qualite_6 : densité -> le gros objet à 0, les petits à 1
    assert normaliser(qualites(objets6, "densite")) == [0.0, 1.0, 1.0, 1.0, 1.0, 1.0]

    # compromis_10 : A = 1, B et C = 16/17, les sept D = 0
    objets10, K10, V10 = charger("compromis_10")
    q = normaliser(qualites(objets10, "densite"))
    assert q[0] == 1.0
    assert abs(q[1] - 16 / 17) < 1e-9 and abs(q[2] - 16 / 17) < 1e-9
    assert q[3:] == [0.0] * 7


def test_probabilites_question_5():
    objets, K, V = charger("cours_3")
    densites = qualites(objets, "densite")          # densités BRUTES
    P = probabilites([0, 1, 2], densites, 0.10)

    assert abs(sum(P) - 1.0) < 1e-12                # la distribution totalise 1
    assert abs(P[0] - 0.5350) < 1e-4                # A
    assert abs(P[1] - 0.2325) < 1e-4                # B
    assert abs(P[2] - 0.2325) < 1e-4                # C


def test_probabilites_proprietes():
    scores = [1.0, 0.5, 0.0]

    # Petite température : presque tout sur le meilleur
    assert probabilites([0, 1, 2], scores, 0.01)[0] > 0.999
    # Grande température : presque uniforme
    for p in probabilites([0, 1, 2], scores, 1000):
        assert abs(p - 1 / 3) < 0.01
    # Sous-ensemble de candidats : les probabilités suivent l'ordre des candidats
    P = probabilites([1, 2], [5.0, 3.0, 3.0], 0.5)
    assert len(P) == 2 and abs(P[0] - 0.5) < 1e-12 and abs(P[1] - 0.5) < 1e-12
    # Pas de dépassement de capacité des flottants avec de grands scores
    assert abs(sum(probabilites([0, 1], [1000.0, 999.0], 0.1)) - 1.0) < 1e-12


def test_choisir_softmax_cumul():
    objets, K, V = charger("cours_3")
    densites = qualites(objets, "densite")
    candidats = [0, 1, 2]                            # cumuls : 0.5350, 0.7675, 1.0

    assert choisir(candidats, UnSeulU(0.60), densites, 0.10) == 1    # question 5 : B
    assert choisir(candidats, UnSeulU(0.0), densites, 0.10) == 0     # A
    assert choisir(candidats, UnSeulU(0.53), densites, 0.10) == 0    # juste avant 0.5350
    assert choisir(candidats, UnSeulU(0.54), densites, 0.10) == 1    # juste après
    assert choisir(candidats, UnSeulU(0.99), densites, 0.10) == 2    # C
    # Si les arrondis empêchent tout dépassement, on renvoie le dernier candidat
    assert choisir(candidats, UnSeulU(1.0), densites, 0.10) == 2


def test_choisir_glouton():
    rng = random.Random(1)
    for _ in range(50):
        assert choisir([0, 1, 2], rng, [1.0, 5.0, 3.0], 0) == 1     # le meilleur score

    # Égalité de scores : uniforme parmi les meilleurs, jamais le plus faible
    vus = set()
    for _ in range(200):
        vus.add(choisir([0, 1, 2], rng, [2.0, 2.0, 1.0], 0))
    assert vus == {0, 1}


def test_tentative_gloutons_qualite_6():
    objets, K, V = charger("qualite_6")
    valeur = normaliser(qualites(objets, "valeur"))
    densite = normaliser(qualites(objets, "densite"))
    rng = random.Random(101)
    for _ in range(50):
        assert tentative(objets, K, V, rng, valeur, 0) is None          # gros objet : échec
        assert tentative(objets, K, V, rng, densite, 0) is not None     # cinq petits : succès


def test_tentative_glouton_compromis_10():
    objets, K, V = charger("compromis_10")
    densite = normaliser(qualites(objets, "densite"))
    rng = random.Random(101)
    for _ in range(50):
        assert tentative(objets, K, V, rng, densite, 0) is None         # A d'abord : piège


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
    test_qualites()
    test_normaliser()
    test_probabilites_question_5()
    test_probabilites_proprietes()
    test_choisir_softmax_cumul()
    test_choisir_glouton()
    test_tentative_gloutons_qualite_6()
    test_tentative_glouton_compromis_10()
    print("Tous les tests passent.")