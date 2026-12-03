import json


def charger_instance(chemin):
    """Lit un fichier JSON et renvoie l'instance (un dictionnaire)."""
    with open(chemin) as f:
        return json.load(f)


def poids_de(objets, indices):
    """Poids total des objets dont les indices sont donnés."""
    total = 0
    for i in indices:
        total = total + objets[i][0]   # [0] = poids
    return total


def valeur_de(objets, indices):
    """Valeur totale des objets dont les indices sont donnés."""
    total = 0
    for i in indices:
        total = total + objets[i][1]   # [1] = valeur
    return total


def valider(objets, K, V, indices):
    """Renvoie True si les indices forment un témoin, False sinon."""
    n = len(objets)

    # 1. Chaque indice doit être un entier entre 0 et n-1
    for i in indices:
        if not isinstance(i, int) or i < 0 or i >= n:
            return False

    # 2. Pas de doublon
    if len(set(indices)) != len(indices):
        return False

    # 3. et 4. Capacité respectée et cible atteinte
    return poids_de(objets, indices) <= K and valeur_de(objets, indices) >= V