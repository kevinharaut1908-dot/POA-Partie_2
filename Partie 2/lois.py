
def construire_serpent(n):
    # Renvoie la liste des cases du serpent dans l'ordre : un circuit fermé qui passe une fois par chaque case
    # Ligne 0 de gauche à droite, puis zigzag sur les colonnes 1 à n-1, puis retour par la colonne 0 en montant
    if n % 2 == 1:
        raise ValueError(f"pas de serpent fermé sur une grille {n} x {n} : il faut n pair")

    ordre = [(0, c) for c in range(n)]
    for l in range(1, n):
        colonnes = range(n - 1, 0, -1) if l % 2 == 1 else range(1, n)
        ordre += [(l, c) for c in colonnes]
    ordre += [(l, 0) for l in range(n - 1, 0, -1)]
    return ordre


def loi_serpent(n):
    # Chaque robot avance toujours sur la case suivante du circuit
    ordre = construire_serpent(n)
    suivant = {case: ordre[(i + 1) % len(ordre)] for i, case in enumerate(ordre)}

    def proposer_serpent(grille, robot):
        return suivant[robot.position]

    return proposer_serpent



def mouvements_serpent(n):
    # Pour la vérification d'utilité : depuis chaque case, la seule case autorisée est la suivante du serpent
    ordre = construire_serpent(n)
    suivant = {case: ordre[(i + 1) % len(ordre)] for i, case in enumerate(ordre)}
    return lambda case: [suivant[case]]


def mouvements_sens_uniques(n):
    # Lignes paires vers la droite, impaires vers la gauche
    # colonnes paires vers le haut, impaires vers le bas. Sur chaque case deux directions autorisees
    def legaux(case):
        l, c = case
        cases = [(l, c + 1) if l % 2 == 0 else (l, c - 1),
                 (l - 1, c) if c % 2 == 0 else (l + 1, c)]
        return [(a, b) for a, b in cases if 0 <= a < n and 0 <= b < n]
    return legaux


def mouvements_lignes(n):
    # Comme mouvements_sens_uniques mais on peut monter ou descendre les colonnes comme on veut 
    def legaux(case):
        l, c = case
        cases = [(l, c + 1) if l % 2 == 0 else (l, c - 1), (l - 1, c), (l + 1, c)]
        return [(a, b) for a, b in cases if 0 <= a < n and 0 <= b < n]
    return legaux


def atteignables(n, legaux, depart):
    # Toutes les cases qu'un robot legal peut atteindre depuis depart 
    vues = {depart}
    a_voir = [depart]
    while a_voir:
        case = a_voir.pop()
        for suivante in legaux(case):
            if suivante not in vues:
                vues.add(suivante)
                a_voir.append(suivante)
    return vues


def est_utile(n, legaux):
    # Depuis toute case, un robot légal peut atteindre toute autre case.
    # Renvoie (True, None) ou (False, (case de départ, une case qu'elle n'atteint pas))
    toutes = {(l, c) for l in range(n) for c in range(n)}
    for depart in sorted(toutes):
        manquantes = toutes - atteignables(n, legaux, depart)
        if manquantes:
            return False, (depart, min(manquantes))
    return True, None


def loi_par_mouvements(n, legaux):
    # Transforme une loi (les mouvements autorisés sur chaque case) en règle de déplacement :
    # un plus court chemin légal, et un pas de côté légal quand le robot est coincé
    toutes = [(l, c) for l in range(n) for c in range(n)]

    # Les cases d'où l'on peut entrer sur chaque case, pour calculer les distances en partant de la destination
    entrees = {case: [] for case in toutes}
    for case in toutes:
        for suivante in legaux(case):
            entrees[suivante].append(case)

    distances = {}

    def distances_vers(destination):
        # Nombre de pas légaux depuis chaque case jusqu'à destination (calculé une fois, puis gardé)
        if destination not in distances:
            d = {destination: 0}
            file = [destination]
            for case in file:
                for precedente in entrees[case]:
                    if precedente not in d:
                        d[precedente] = d[case] + 1
                        file.append(precedente)
            distances[destination] = d
        return distances[destination]

    def proposer(grille, robot):
        possibles = legaux(robot.position)
        if robot.coince:
            occupants = grille.occupants()
            libres = [v for v in possibles if v not in occupants]
            return grille.rng.choice(libres) if libres else robot.position
        d = distances_vers(robot.destination)
        meilleurs = [v for v in possibles if d[v] < d[robot.position]]
        return grille.rng.choice(meilleurs)

    proposer.distance_legale = lambda depart, arrivee: distances_vers(arrivee)[depart]
    return proposer
