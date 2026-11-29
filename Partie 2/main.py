"""Point d'entrée : crée une grille de robots et la fait avancer pas à pas.

    python3 main.py --seed 67                 # la grille de départ
    python3 main.py --seed 67 --afficher 5    # la grille après chacun des 5 premiers pas
    python3 main.py --seed 67 --afficher 50 --strict   # plus court chemin seul : l'interblocage
    python3 main.py --seed 67 --pas 1000      # les mesures sur 1000 pas
    python3 main.py --seed 67 --pas 1000 --loi serpent   # les mesures avec la loi du serpent
    python3 main.py --balayage                # sans loi et serpent, de 2 à 100 robots, 5 graines
    python3 main.py --verifier                # vérifie que chaque loi est utile, pour plusieurs tailles de grille
    python3 main.py --balayage --etape 2      # les 4 règles, de 2 à 100 robots
"""

import argparse
import random

from grille import Grille
from simulation import un_pas, simuler, proposer_sans_loi, proposer_plus_court
from lois import (loi_serpent, loi_par_mouvements, est_utile,
                  mouvements_serpent, mouvements_sens_uniques, mouvements_lignes)
from graphique import ecrire_courbes

NB_ROBOTS_BALAYAGE = [2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]


# Les lois de l'étape 2 : nom affiché -> fonction qui donne les mouvements autorisés sur une grille n x n
MES_LOIS = {"sens uniques": mouvements_sens_uniques, "lignes à sens unique": mouvements_lignes}


def choisir_regle(args):
    # Renvoie la règle de déplacement demandée et son nom pour l'affichage
    if args.loi == "serpent":
        return loi_serpent(args.n), "loi du serpent"
    if args.loi == "sens-uniques":
        return loi_par_mouvements(args.n, mouvements_sens_uniques(args.n)), "sens uniques"
    if args.loi == "lignes":
        return loi_par_mouvements(args.n, mouvements_lignes(args.n)), "lignes à sens unique"
    if args.strict:
        return proposer_plus_court, "plus court chemin seul (--strict)"
    return proposer_sans_loi, "sans loi"


def verifier(args):
    # Vérifie que chaque loi est utile (toute case atteignable depuis toute case) pour plusieurs tailles de grille
    tailles = [2, 3, 4, 5, 9, 10, 11, 20]
    lois = {"serpent": mouvements_serpent, **MES_LOIS}
    print("Loi utile ? (depuis toute case, un robot légal peut atteindre toute autre case)\n")
    for nom, mouvements in lois.items():
        for n in tailles:
            try:
                utile, contre_exemple = est_utile(n, mouvements(n))
            except ValueError:
                print(f"{nom:22} n = {n:2} : pas de serpent possible (n impair)")
                continue
            if utile:
                print(f"{nom:22} n = {n:2} : utile")
            else:
                depart, arrivee = contre_exemple
                print(f"{nom:22} n = {n:2} : PAS utile, par exemple {arrivee} est inatteignable depuis {depart}")
        print()


def balayage(args):
    # Pour chaque loi et chaque nombre de robots, moyenne des mesures sur 5 graines (seed à seed+4)
    graines = range(args.seed, args.seed + 5)
    lois = {"sans loi": lambda: proposer_sans_loi, "serpent": lambda: loi_serpent(args.n)}
    if args.etape == 2:
        for nom, mouvements in MES_LOIS.items():
            lois[nom] = lambda m=mouvements: loi_par_mouvements(args.n, m(args.n))
    resultats = {nom: [] for nom in lois}

    print(f"Balayage — grille {args.n} x {args.n}, {args.pas} pas, moyenne sur les graines {graines[0]} à {graines[-1]}\n")
    print(f"{'loi':20} {'robots':>6} {'conflits':>9} {'destinations':>13} {'pas/trajet':>11} {'détour':>7}")
    for nom, faire_regle in lois.items():
        for k in NB_ROBOTS_BALAYAGE:
            mesures = [simuler(Grille(args.n, k, random.Random(g)), faire_regle(), args.pas) for g in graines]
            # Moyenne sur les graines ; pas moyen et détour calculés sur tous les trajets terminés réunis
            m = {cle: sum(x[cle] for x in mesures) / len(mesures) for cle in ("conflits", "blocages", "destinations")}
            pas, distance = sum(x["pas"] for x in mesures), sum(x["distance"] for x in mesures)
            trajets = sum(x["destinations"] for x in mesures)
            # Moins de 5 trajets terminés en tout : trop peu pour une moyenne, on ne l'affiche pas
            m["pas_moyen"] = pas / trajets if trajets >= 5 else None
            m["detour"] = pas / distance if trajets >= 5 else None
            resultats[nom].append(m)
            pas_moyen = f"{texte(m['pas_moyen'], '.1f')}" if m["pas_moyen"] is not None else "—"
            detour = f"{m['detour']:.2f}" if m["detour"] is not None else "—"
            print(f"{nom:20} {k:>6} {m['conflits']:>9.0f} {m['destinations']:>13.1f} {pas_moyen:>11} {detour:>7}")
        print()

    ecrire_courbes(NB_ROBOTS_BALAYAGE, {nom: [m["destinations"] for m in r] for nom, r in resultats.items()},
                   f"captures/etape{args.etape}_destinations.svg",
                   f"Destinations atteintes en {args.pas} pas (grille {args.n} x {args.n})",
                   "nombre de robots", "destinations atteintes")
    ecrire_courbes(NB_ROBOTS_BALAYAGE, {nom: [m["pas_moyen"] for m in r] for nom, r in resultats.items()},
                   f"captures/etape{args.etape}_pas_par_trajet.svg",
                   f"Pas moyen par trajet (grille {args.n} x {args.n})",
                   "nombre de robots", "pas par trajet")
    print(f"Graphiques : captures/etape{args.etape}_destinations.svg, captures/etape{args.etape}_pas_par_trajet.svg")


def decrire_conflit(conflit):
    # Une ligne qui dit quels robots sont en conflit et qui est passé
    robots, case, gagnant = conflit
    numeros = " et ".join(str(robot.numero) for robot in robots)
    if case is None:
        return f"  conflit : {numeros} veulent échanger leurs cases, aucun ne bouge"
    return f"  conflit : {numeros} visent {case}, {gagnant.numero} passe"


def texte(valeur, format):
    # Une moyenne à None (aucun trajet terminé) s'affiche « — »
    return "—" if valeur is None else f"{valeur:{format}}"


def afficher_mesures(args, nom, m):
    # Affiche les mesures d'une simulation complète
    print(f"{nom} — grille {args.n} x {args.n}, {args.robots} robots, {args.pas} pas, graine {args.seed}\n")
    print(f"Conflits                : {m['conflits']}")
    print(f"Blocages                : {m['blocages']}")
    print(f"Destinations atteintes  : {m['destinations']}")
    print(f"Pas moyen par trajet    : {texte(m['pas_moyen'], '.1f')}")
    print(f"Plus court chemin moyen : {texte(m['distance_moyenne'], '.1f')}")
    print(f"Détour                  : {texte(m['detour'], '.2f')}  (pas faits / plus court chemin)")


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
    parser.add_argument("--balayage", action="store_true",
                        help="compare sans loi et serpent de 2 à 100 robots (5 graines) et trace les courbes")
    parser.add_argument("--etape", type=int, choices=[1, 2], default=1,
                        help="pour --balayage : 1 = sans loi et serpent, 2 = avec mes deux lois en plus")
    parser.add_argument("--verifier", action="store_true",
                        help="vérifie que chaque loi est utile pour plusieurs tailles de grille")
    parser.add_argument("--loi", choices=["aucune", "serpent", "sens-uniques", "lignes"], default="aucune",
                        help="loi sociale imposée aux robots")
    args = parser.parse_args()

    if args.verifier:
        verifier(args)
        return

    if args.balayage:
        args.pas = args.pas or 1000
        balayage(args)
        return

    rng = random.Random(args.seed)
    grille = Grille(args.n, args.robots, rng)
    proposer, nom = choisir_regle(args)

    if args.pas > 0:
        afficher_mesures(args, nom, simuler(grille, proposer, args.pas))
        return

    print(f"Grille {args.n} x {args.n}, {args.robots} robots, graine {args.seed}, {nom}\n")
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
