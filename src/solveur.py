import json
import math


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


def probabilites(candidats, scores, T):
    """Probabilités softmax des candidats (dans le même ordre que candidats).

    m = max des scores ; a_i = exp((q_i - m) / T) ; P_i = a_i / somme des a_j
    """
    m = max(scores[j] for j in candidats)
    a = [math.exp((scores[j] - m) / T) for j in candidats]
    total = sum(a)
    return [x / total for x in a]


def choisir(candidats, rng, scores=None, T=None):
    """Choisit un indice parmi les candidats.

    - scores absent : tirage uniforme
    - T == 0        : glouton (uniforme parmi les candidats de score maximal)
    - T > 0         : softmax (un seul tirage u, probabilités cumulées)
    """
    if scores is None:
        return rng.choice(candidats)

    if T == 0:
        m = max(scores[j] for j in candidats)
        meilleurs = [j for j in candidats if scores[j] == m]
        return rng.choice(meilleurs)

    probas = probabilites(candidats, scores, T)
    u = rng.random()                  # un seul tirage de u par choix
    cumul = 0.0
    for j, p in zip(candidats, probas):
        cumul = cumul + p
        if cumul > u:                 # premier cumul qui dépasse STRICTEMENT u
            return j
    return candidats[-1]              # arrondis : on renvoie le dernier candidat


def tentative(objets, K, V, rng, scores=None, T=None):
    """Une tentative. Renvoie un témoin (liste d'indices) ou None.

    Sans scores : tirage uniforme. Avec scores et T : glouton (T=0) ou softmax (T>0).
    """
    n = len(objets)
    sac = []        # indices des objets déjà mis dans le sac
    poids = 0       # poids actuellement emporté
    valeur = 0      # valeur actuellement emportée

    while True:
        # La cible est-elle atteinte ? Si oui, on vérifie et on rend le témoin.
        if valeur >= V:
            if valider(objets, K, V, sac):
                return sac

        # Quels objets peuvent encore entrer ?
        candidats = []
        for j in range(n):
            if j not in sac and poids + objets[j][0] <= K:
                candidats.append(j)

        # Plus rien ne rentre : échec
        if len(candidats) == 0:
            return None

        # On en tire un seul et on l'ajoute
        j = choisir(candidats, rng, scores, T)
        sac.append(j)
        poids = poids + objets[j][0]
        valeur = valeur + objets[j][1]


def qualites(objets, critere):
    """Score brut de chaque objet.

    critere = "valeur"  -> q_i = v_i
    critere = "densite" -> q_i = v_i / w_i
    """
    scores = []
    for poids, valeur in objets:
        if critere == "valeur":
            scores.append(valeur)
        elif critere == "densite":
            scores.append(valeur / poids)
        else:
            raise ValueError("critère inconnu : " + critere)
    return scores


def normaliser(scores):
    """Normalisation min-max : ramène les scores dans [0, 1].

    Si tous les scores sont égaux, on leur donne la même valeur (1.0).
    """
    mini = min(scores)
    maxi = max(scores)
    if maxi == mini:
        return [1.0 for _ in scores]
    return [(q - mini) / (maxi - mini) for q in scores]


def solveur_budget(objets, K, V, budget, rng, scores=None, T=None):
    """Enchaîne au plus `budget` tentatives, s'arrête au premier témoin.

    Renvoie (reponse, temoin, tentatives_utilisees) :
    - ("OUI", temoin, n)  si un témoin est trouvé à la tentative n
    - ("INCONNU", None, budget) si toutes les tentatives ont échoué
    """
    for numero in range(1, budget + 1):
        temoin = tentative(objets, K, V, rng, scores, T)
        if temoin is not None:
            return "OUI", temoin, numero
    return "INCONNU", None, budget