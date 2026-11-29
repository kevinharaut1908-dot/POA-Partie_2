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
python3 main.py --balayage                         # Étape 1 : sans loi et serpent, de 2 à 100 robots, graines 67 à 71, graphiques dans captures/
python3 main.py --verifier                         # Étape 2 : vérifie que chaque loi est utile (plusieurs tailles de grille)
python3 main.py --seed 67 --pas 1000 --loi sens-uniques   # Étape 2 : loi 1, les mesures sur 1000 pas
python3 main.py --seed 67 --pas 1000 --loi lignes         # Étape 2 : loi 2, les mesures sur 1000 pas
python3 main.py --balayage --etape 2               # Étape 2 : les 4 règles, de 2 à 100 robots, graphiques dans captures/
python3 main.py --experience tricheurs             # Étape 3 : 0 à 100 % de tricheurs, serpent et sens uniques, 30 et 70 robots
python3 main.py --seed 67 --pas 1000 --loi serpent --robots 70 --tricheurs 0.1   # Étape 3 : une simulation avec 10 % de tricheurs
python3 main.py --experience taille                # Étape 3 : grilles de 4 à 20, 30 % des cases occupées
python3 main.py --experience taille --densite 0.5  # Étape 3 : idem, la moitié des cases occupées
```

| Option | Défaut | Rôle |
|---|---|---|
| `--n` | 10 | taille de la grille (n × n) |
| `--robots` | 10 | nombre de robots |
| `--seed` | 67 | graine aléatoire |
| `--afficher` | 0 | affiche la grille après chacun des K premiers pas |
| `--strict` | non | plus court chemin seul, sans pas de côté |
| `--balayage` | non | compare sans loi et serpent de 2 à 100 robots (moyenne sur 5 graines à partir de `--seed`), écrit les graphiques SVG |
| `--etape` | 1 | pour `--balayage` : 1 = sans loi et serpent, 2 = avec les deux lois de l'étape 2 |
| `--verifier` | non | vérifie que chaque loi est utile pour n = 2, 3, 4, 5, 9, 10, 11, 20 |
| `--tricheurs` | 0 | part des robots qui ignorent la loi (entre 0 et 1) ; les tricheurs sont tirés avec la graine + 1000 |
| `--experience` | — | `tricheurs` ou `taille` : lance une expérience de l'étape 3 |
| `--densite` | 0.3 | pour `--experience taille` : part des cases occupées |
| `--loi` | aucune | loi sociale imposée : `aucune`, `serpent`, `sens-uniques` (n pair) ou `lignes` |
| `--pas` | 0 | fait tourner N pas et affiche les mesures (conflits, blocages, destinations atteintes, pas moyen par trajet, détour) |

Le journal de bord est dans [`JOURNAL.md`](JOURNAL.md).
