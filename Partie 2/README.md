# Une loi pour circuler — HAI716I Projet 2 (partie 2), sujet C

Kevin HARAUT — Master 1 Informatique, Université de Montpellier.

Des robots circulent sur une grille n × n sous différentes lois sociales (cours 5).

- **Langage :** Python 3.10 ou plus
- **Dépendances :** aucune (bibliothèque standard uniquement)

## Lancer

Depuis ce dossier (`Partie 2/`) :

```
python3 main.py --seed 67                          # la grille de départ et la destination de chaque robot
python3 main.py --seed 67 --afficher 3             # sans loi : la grille après chacun des 3 premiers pas
python3 main.py --seed 67 --afficher 50 --strict   # plus court chemin seul : l'interblocage (impasse du petit pas 2)
python3 main.py --seed 67 --pas 1000               # sans loi : les mesures sur 1000 pas
python3 main.py --seed 67 --pas 1000 --robots 50   # idem avec 50 robots
python3 main.py --seed 67 --pas 1000 --loi serpent # loi du serpent : les mesures sur 1000 pas
python3 main.py --balayage                         # sans loi et serpent, de 2 à 100 robots, graines 67 à 71, graphiques dans captures/
```

| Option | Défaut | Rôle |
|---|---|---|
| `--n` | 10 | taille de la grille (n × n) |
| `--robots` | 10 | nombre de robots |
| `--seed` | 67 | graine aléatoire |
| `--afficher` | 0 | affiche la grille après chacun des K premiers pas |
| `--strict` | non | plus court chemin seul, sans pas de côté |
| `--balayage` | non | compare sans loi et serpent de 2 à 100 robots (moyenne sur 5 graines à partir de `--seed`), écrit les graphiques SVG |
| `--loi` | aucune | loi sociale imposée : `aucune` ou `serpent` (le serpent exige n pair) |
| `--pas` | 0 | fait tourner N pas et affiche les mesures (conflits, blocages, destinations atteintes, pas moyen par trajet, détour) |

Le journal de bord est dans [`JOURNAL.md`](JOURNAL.md).
