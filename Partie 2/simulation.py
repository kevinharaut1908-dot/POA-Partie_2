import random

from grille import distance


def proposer_plus_court(grille, robot):
    # Si on a deux directions qui rapprochent autant l'une que l'autre (soit monté soit descendre par exemple) on en tire une au sort

    d = distance(robot.position, robot.destination)
    meilleurs = [v for v in grille.voisins(robot.position) if distance(v, robot.destination) < d]
    return grille.rng.choice(meilleurs)


def proposer_sans_loi(grille, robot):
    # Un robot qui n'a pas pu bougerau pas precedent tire une case voisin libre au hasard. Si il peut pas il reste sur place.

    if robot.coince:
        occupants = grille.occupants()
        libres = [v for v in grille.voisins(robot.position) if v not in occupants]
        if not libres:
            return robot.position
        return grille.rng.choice(libres)
    return proposer_plus_court(grille, robot)


def resoudre(grille, voulu):
    # Recoit la liste des mouvements voulus par les robots et renvoie ce que les robots vont reellement faire

    # conflits : liste de (robots concernés, case disputée, gagnant), case et gagnant à None pour un échange
    cible = dict(voulu)
    occupants = grille.occupants()
    conflits = []
    blocages = 0

    def bouge(robot):
        return cible[robot] != robot.position

    # 1. 2 robots veulent faire un echange, aucun ne bouge
    for robot in grille.robots:
        autre = occupants.get(cible[robot])
        if autre is not None and autre is not robot and autre.numero > robot.numero \
                and cible[autre] == robot.position:
            cible[robot] = robot.position
            cible[autre] = autre.position
            conflits.append(([robot, autre], None, None))

    # 2. Plusieurs robots veulent aller sur la meme case, on tire au sort un seul d'entre eux. Les autres ne bougent pas
    candidats = {}
    for robot in grille.robots:
        if bouge(robot):
            candidats.setdefault(cible[robot], []).append(robot)
    for case, robots in candidats.items():
        if len(robots) > 1:
            gagnant = grille.rng.choice(robots)
            for robot in robots:
                if robot is not gagnant:
                    cible[robot] = robot.position
            conflits.append((robots, case, gagnant))

    # 3. Si un robot veut aller sur une case où un robot est bloqué, bloque aussi. On boucle si plusieurs robot se suivent
    bloques = set()
    change = True
    while change:
        change = False
        for robot in grille.robots:
            if bouge(robot):
                occupant = occupants.get(cible[robot])
                if occupant is not None and not bouge(occupant):
                    cible[robot] = robot.position
                    bloques.add(robot)
                    change = True
    blocages = len(bloques)

    return cible, conflits, blocages


def un_pas(grille, proposer):
    # Fait avancer tous les robots d'un pas. Renvoie les conflits (la liste), les blocages et les trajets terminés pendant ce pas

    voulu = {robot: proposer(grille, robot) for robot in grille.robots}
    cible, conflits, blocages = resoudre(grille, voulu)

    for robot in grille.robots:
        robot.coince = cible[robot] == robot.position
        robot.position = cible[robot]
        robot.pas_trajet += 1

    # On verifie jamais deux robots sur la meme case
    positions = [robot.position for robot in grille.robots]
    assert len(set(positions)) == len(positions), "collision : deux robots sur la même case"

    # Les robots arrives recoivent une nouvelle destination. On garde (pas faits, plus court chemin) de chaque trajet terminé
    trajets = []
    for robot in grille.robots:
        if robot.position == robot.destination:
            trajets.append((robot.pas_trajet, robot.distance_trajet, robot.tricheur))
            grille.nouvelle_destination(robot)

    return conflits, blocages, trajets


def avec_tricheurs(proposer_loi):
    # Les tricheurs ignorent la loi et se déplacent comme sans loi, les autres respectent la loi
    def proposer(grille, robot):
        if robot.tricheur:
            return proposer_sans_loi(grille, robot)
        return proposer_loi(grille, robot)
    return proposer


def choisir_tricheurs(grille, part, graine):
    # Désigne au hasard une part des robots comme tricheurs. Le tirage utilise son propre hasard,
    # pour que le reste de la simulation tire exactement les mêmes nombres qu'à l'étape 2
    nb = round(part * len(grille.robots))
    for robot in random.Random(graine).sample(grille.robots, nb):
        robot.tricheur = True


def simuler(grille, proposer, nb_pas):
    # Fait tourner nb_pas pas et renvoie les mesures (les trajets pas encore finis à la fin ne sont pas comptés)
    conflits = 0
    blocages = 0
    trajets = []
    for _ in range(nb_pas):
        c, b, t = un_pas(grille, proposer)
        conflits += len(c)
        blocages += b
        trajets += t

    # Les moyennes valent None quand aucun trajet n'est terminé (elles n'ont alors pas de sens)
    total_pas = sum(pas for pas, _, _ in trajets)
    total_distance = sum(d for _, d, _ in trajets)
    n = len(trajets)
    # Étape 3 : les trajets des honnêtes et des tricheurs, séparément
    honnetes = [pas for pas, _, tricheur in trajets if not tricheur]
    tricheurs = [pas for pas, _, tricheur in trajets if tricheur]
    return {
        "destinations_honnetes": len(honnetes),
        "pas_honnetes": sum(honnetes),
        "destinations_tricheurs": len(tricheurs),
        "pas_tricheurs": sum(tricheurs),
        "conflits": conflits,
        "blocages": blocages,
        "destinations": n,
        "pas": total_pas,
        "distance": total_distance,
        "pas_moyen": total_pas / n if n else None,
        "distance_moyenne": total_distance / n if n else None,
        "detour": total_pas / total_distance if total_distance else None,
    }
