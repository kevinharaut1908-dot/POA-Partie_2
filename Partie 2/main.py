"""Point d'entrée : crée une grille de robots et l'affiche.

    python3 main.py --seed 67
"""

import argparse
import random

from grille import Grille


def main():
    parser = argparse.ArgumentParser(description="Robots sur une grille et lois sociales")
    parser.add_argument("--n", type=int, default=10, help="taille de la grille (n x n)")
    parser.add_argument("--robots", type=int, default=10, help="nombre de robots")
    parser.add_argument("--seed", type=int, default=67, help="graine aléatoire")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    grille = Grille(args.n, args.robots, rng)

    print(f"Grille {args.n} x {args.n}, {args.robots} robots, graine {args.seed}\n")
    print(grille.afficher())
    print()
    for robot in grille.robots:
        print(f"Robot {robot.numero} : en {robot.position}, va vers {robot.destination}")


if __name__ == "__main__":
    main()
