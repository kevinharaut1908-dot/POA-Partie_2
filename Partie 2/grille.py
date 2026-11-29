
import random


def distance(a, b):
    # Distance de Manhattan : nombre minimal de pas entre deux cases d'une grille sans obstacle.
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Robot:
    def __init__(self, numero, position):
        self.numero = numero
        self.position = position
        self.destination = None
        self.pas_trajet = 0  # pas écoulés depuis que la destination actuelle a été donnée
        self.coince = False  # True s'il n'a pas pu bouger au pas précédent
        self.distance_trajet = 0  # longueur du plus court chemin au moment où la destination a été donnée
        self.tricheur = False  # True s'il ignore la loi (étape 3)


class Grille:
    def __init__(self, n, nb_robots, rng=None):
        if nb_robots > n * n:
            raise ValueError(f"{nb_robots} robots ne tiennent pas sur {n * n} cases")

        self.n = n
        self.rng = rng if rng is not None else random.Random()

        # Positions de départ : des cases toutes différentes, tirées au hasard.
        cases = self.rng.sample(self.toutes_les_cases(), nb_robots)
        self.robots = [Robot(i, case) for i, case in enumerate(cases)]

        for robot in self.robots:
            self.nouvelle_destination(robot)

    def toutes_les_cases(self):
        return [(l, c) for l in range(self.n) for c in range(self.n)]

    def dans_la_grille(self, case):
        l, c = case
        return 0 <= l < self.n and 0 <= c < self.n

    def voisins(self, case):
        # Les cases atteignables en un pas : haut, bas, gauche, droite.
        l, c = case
        candidats = [(l - 1, c), (l + 1, c), (l, c - 1), (l, c + 1)]
        return [v for v in candidats if self.dans_la_grille(v)]

    def nouvelle_destination(self, robot):
        # Une destination au hasard, toujours différente de la case actuelle.
        cases = [case for case in self.toutes_les_cases() if case != robot.position]
        robot.destination = self.rng.choice(cases)
        robot.pas_trajet = 0
        robot.distance_trajet = distance(robot.position, robot.destination)

    def occupants(self):
        # case -> robot qui l'occupe
        return {robot.position: robot for robot in self.robots}

    def afficher(self):

        # affiche la grille sous forme de texte
        # numéro -> robot, numéro entre parentheses -> destination, point -> case vide

        occupants = self.occupants()
        destinations = {robot.destination: robot for robot in self.robots}
        largeur = len(str(len(self.robots) - 1)) + 2

        lignes = []
        for l in range(self.n):
            cellules = []
            for c in range(self.n):
                case = (l, c)
                if case in occupants:
                    texte = str(occupants[case].numero)
                elif case in destinations:
                    texte = f"({destinations[case].numero})"
                else:
                    texte = "."
                cellules.append(texte.center(largeur))
            lignes.append("".join(cellules))
        return "\n".join(lignes)
