"""Point d'entrée : crée une grille de robots et la fait avancer pas à pas.

    python3 main.py --seed 67                 # la grille de départ
    python3 main.py --seed 67 --afficher 5    # la grille après chacun des 5 premiers pas
    python3 main.py --seed 67 --afficher 50 --strict   # plus court chemin seul : l'interblocage
    python3 main.py --seed 67 --pas 1000      # les mesures sur 1000 pas
"""

import argparse
import random

from grille import Grille
from simulation import un_pas, simuler, proposer_sans_loi, proposer_plus_court


def decrire_conflit(conflit):
    # Une ligne qui dit quels robots sont en conflit et qui est passé
    robots, case, gagnant = conflit
    numeros = " et ".join(str(robot.numero) for robot in robots)
    if case is None:
        return f"  conflit : {numeros} veulent échanger leurs cases, aucun ne bouge"
    return f"  conflit : {numeros} visent {case}, {gagnant.numero} passe"


def afficher_mesures(args, m):
    # Affiche les mesures d'une simulation complète
    regle = "plus court chemin seul (--strict)" if args.strict else "sans loi"
    print(f"{regle} — grille {args.n} x {args.n}, {args.robots} robots, {args.pas} pas, graine {args.seed}\n")
    print(f"Conflits                : {m['conflits']}")
    print(f"Blocages                : {m['blocages']}")
    print(f"Destinations atteintes  : {m['destinations']}")
    print(f"Pas moyen par trajet    : {m['pas_moyen']:.1f}")
    print(f"Plus court chemin moyen : {m['distance_moyenne']:.1f}")
    print(f"Détour                  : {m['detour']:.2f}  (pas faits / plus court chemin)")


def main():
    parser = argparse.ArgumentParser(description="Robots sur une grille et lois sociales")
    parser.add_argument("--n", type=int, default=10, help="taille de la grille (n x n)")
    parser.add_argument("--robots", type=int, default=10, help="nombre de robots")
    parser.add_argument("--seed", type=int, default=67, help="graine aléatoire")
    parser.add_argument("--afficher", type=int, default=0, metavar="K",
                        help="affiche la grille après chacun des K premiers pas")
    parser.add_argument("--strict", action="store_true",
                        help="plus court chemin seul, sans pas de côté (mène à l'interblocage)")
    parser.add_argument("--pas", type=int, default=0, metavar="N",
                        help="fait tourner N pas et affiche les mesures")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    grille = Grille(args.n, args.robots, rng)
    proposer = proposer_plus_court if args.strict else proposer_sans_loi

    if args.pas > 0:
        afficher_mesures(args, simuler(grille, proposer, args.pas))
        return

    print(f"Grille {args.n} x {args.n}, {args.robots} robots, graine {args.seed}\n")
    print("Départ")
    print(grille.afficher())
    print()

    if args.afficher == 0:
        for robot in grille.robots:
            print(f"Robot {robot.numero} : en {robot.position}, va vers {robot.destination}")
        return

    for pas in range(1, args.afficher + 1):
        conflits, blocages, trajets = un_pas(grille, proposer)
        print(f"Pas {pas} : {len(conflits)} conflit(s), {blocages} blocage(s), {len(trajets)} arrivée(s)")
        for conflit in conflits:
            print(decrire_conflit(conflit))
        print(grille.afficher())
        print()


if __name__ == "__main__":
    main()
