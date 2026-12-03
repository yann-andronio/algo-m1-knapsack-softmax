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