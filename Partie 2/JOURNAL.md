# Journal de bord — Une loi pour circuler

Kevin HARAUT — HAI716I Projet 2 (partie 2), sujet C. Commencé pendant la séance du
vendredi 27 novembre 2026, terminé le dimanche 29.

Ce journal est distinct de celui de la partie 1 (`Partie 1/JOURNAL.md`). Toutes
les commandes se lancent depuis le dossier `Partie 2/`, et chacune redonne
exactement les chiffres écrits ici.

---

## Le protocole

**La grille.** 10 × 10, soit 100 cases. Assez grand pour que les robots se
gênent, assez petit pour afficher la grille dans le terminal et suivre les
robots des yeux. J'ai pris une taille paire exprès : le serpent en a besoin.

**Les robots.** 10 par défaut, une case sur dix. Pour répondre aux questions, je
remplis ensuite la grille de 2 à 100 robots.

**La durée.** 1000 pas. Avec le serpent, un trajet coûte une cinquantaine de
pas, et je voulais que chaque robot en fasse plusieurs.

**La graine.** 67, comme dans la partie 1. Pour les courbes, je fais la moyenne
sur cinq graines (67 à 71), parce qu'une seule graine peut tomber sur un cas
particulier.

**Départs et destinations.** Tirés au hasard. Jamais deux robots sur la même
case, et jamais une destination sur la case où l'on est déjà. Un robot arrivé
reçoit aussitôt une nouvelle destination.

**Les conflits.** C'est le choix que le sujet me laissait. Je me suis inspiré de
deux personnes qui arrivent en même temps devant une porte : l'une passe,
l'autre attend. Donc :

- si plusieurs robots visent la même case, un tirage au sort désigne celui qui
  passe, les autres attendent un pas (un conflit) ;
- si deux robots veulent échanger leurs places, aucun ne bouge (un conflit) ;
- si un robot veut entrer sur une case dont l'occupant reste sur place, il
  attend aussi, mais personne ne se dispute rien : je compte ça à part, comme un
  blocage ;
- un robot qui suit un autre robot qui avance passe sans problème.

J'ai préféré le tirage au sort à une priorité fixe pour n'avantager aucun robot.
Comme il dépend de la graine, tout reste reproductible. Et chaque conflit coûte
un pas à quelqu'un, ce qui me permet de le mettre en face du coût d'une loi.

**Le pas de côté.** Une règle que je n'avais pas prévue (je raconte pourquoi plus
bas) : un robot qui n'a pas pu bouger au pas précédent va sur une case voisine
libre tirée au hasard. Le reste du temps, il prend un plus court chemin.

**Les mesures.** Ce que demande le sujet (conflits, destinations atteintes, pas
moyen par trajet), plus le **détour** : les pas faits divisés par le plus court
chemin. Un détour de 1, c'est un robot qui n'a jamais perdu de temps ; un détour
de 7, c'est un robot qui a mis sept fois plus longtemps que nécessaire.

---

## Étape 1 : sans loi, puis le serpent

### Poser les robots sur la grille

J'ai commencé par une grille, des robots et un moyen de les voir.

```
python3 main.py --seed 67
```

```
 .  .  .  . (8)(4) .  .  .  0
 .  .  .  .  1  .  .  .  .  .
(9) . (6) .  .  . (2) .  .  .
 .  .  .  .  6  . (7) .  .  .
 .  .  .  .  .  .  .  .  .  .
 .  .  3  5  8  .  .  .  .  4
 .  .  9  .  .  .  .  .  .  .
 .  .  .  .  .  .  7  .  .  .
(0) .  . (3) .  . (5) .  .  .
 .  .  .  .  .  .  .  .  2  .
```

Un chiffre est un robot, le même chiffre entre parenthèses est sa destination.
Première surprise : les robots 1 et 7 ont tiré la même destination, et on ne
voit que le 7. J'ai failli l'interdire, puis je me suis dit que deux robots
peuvent très bien devoir passer au même endroit, l'un après l'autre. Même
chose pour une destination où un autre robot est garé : il finira par partir.

![La grille de départ](captures/etape1_grille_depart.png)

### Les faire bouger, et ma première impasse

À chaque pas, chaque robot dit où il veut aller, puis un arbitre applique la
règle de conflit. Après chaque pas, le programme vérifie qu'il n'y a jamais
deux robots sur la même case ; ça n'est jamais arrivé, même avec 99 robots.

```
python3 main.py --seed 67 --afficher 3
```

```
Pas 1 : 1 conflit(s), 0 blocage(s), 0 arrivée(s)
  conflit : 1 et 6 visent (2, 4), 1 passe
```

J'ai ajouté cette ligne qui dit qui se dispute quoi, parce que sinon je devais
le deviner en comparant deux grilles.

![Les trois premiers pas sans loi](captures/etape1_sans_loi.png)

Ma première version s'arrêtait au plus court chemin, sans rien d'autre. Sur
1000 pas avec 10 robots, j'ai obtenu 2921 conflits pour seulement 30
destinations atteintes. J'ai regardé la grille au pas 50 :

```
python3 main.py --seed 67 --afficher 50 --strict
```

```
Pas 50 : 2 conflit(s), 3 blocage(s), 0 arrivée(s)
  conflit : 3 et 8 veulent échanger leurs cases, aucun ne bouge
  conflit : 7 et 9 veulent échanger leurs cases, aucun ne bouge
 .  .  .  . (1) . (6)(0) .  .
 .  . (7) .  9  7  . (9) .  .
 ...
```

Le 9 veut aller à droite, le 7 à gauche, et ils sont nez à nez sur la même
ligne. Chacun n'a qu'une façon de se rapprocher de son but : passer par la case
de l'autre. Donc aucun ne bouge, et au pas suivant ça recommence, pour toujours.
Les autres robots s'agglutinent autour : au pas 50, sept robots sur dix n'avaient
pas bougé depuis vingt pas.

![L'interblocage au pas 50](captures/etape1_interblocage.png)

Ce n'était pas un bug, c'était l'absence de loi elle-même. Mais avec ça, la
comparaison avec le serpent aurait été jouée d'avance. J'ai donc fait ce que
ferait n'importe qui coincé face à quelqu'un dans un couloir : un pas de côté.
Avec 10 robots, on passe de 30 à 1106 destinations atteintes. L'ancienne version
reste disponible avec `--strict`.

Je me suis demandé si deux robots qui s'écartent en même temps pouvaient se
rentrer dedans. Non : personne ne bouge directement, tout le monde propose et
l'arbitre décide, pas de côté compris. J'ai aussi essayé un pas de côté « plus
malin », qui évite de reculer. Il gagnait 10 % avec peu de robots mais perdait
dans la foule, où le hasard disperse mieux. J'ai gardé le hasard, plus simple.

### Mesurer

```
python3 main.py --seed 67 --pas 1000
```

```
Conflits                : 657
Destinations atteintes  : 1106
Pas moyen par trajet    : 9.0
Plus court chemin moyen : 6.7
Détour                  : 1.34
```

Avec 10 robots, un trajet prend 9 pas au lieu de 6,7 : un tiers de temps perdu
à se gêner.

![Les mesures sans loi](captures/etape1_mesures_sans_loi.png)

**Un piège.** Avec `--strict`, le détour tombe à 1,10, mieux qu'avec le pas de
côté, alors que tout le monde est bloqué ! C'est que je ne compte que les
trajets terminés : les robots coincés n'apparaissent jamais dans la moyenne.
C'est comme mesurer les bouchons en n'interrogeant que ceux qui sont déjà
rentrés chez eux. Depuis, je ne lis jamais le pas moyen sans le nombre de
destinations atteintes à côté.

### La loi du serpent

**Ce qu'elle interdit.** Tout, sauf avancer sur la case suivante d'un circuit qui
passe une fois par chaque case et se referme. On ne peut ni attendre, ni couper.

**D'où elle vient.** Du cours 5 (diapositive 51), d'après Shoham et Tennenholtz.

**Ce qu'elle devrait faire gagner et coûter.** Tout le convoi tourne d'un cran à
chaque pas, donc personne ne gêne personne : zéro conflit, et chacun finit par
passer sur sa destination. Le prix : un robot qui veut aller juste derrière lui
doit faire tout le tour. En moyenne, je m'attendais à la moitié du circuit, une
cinquantaine de pas.

J'ai tracé le circuit en zigzag, avec la colonne de gauche comme voie de retour.
Chaque flèche donne la seule direction permise :

```
→ → → → → → → → → ↓
↑ ↓ ← ← ← ← ← ← ← ←
↑ → → → → → → → → ↓
↑ ↓ ← ← ← ← ← ← ← ←
↑ → → → → → → → → ↓
↑ ↓ ← ← ← ← ← ← ← ←
↑ → → → → → → → → ↓
↑ ↓ ← ← ← ← ← ← ← ←
↑ → → → → → → → → ↓
↑ ← ← ← ← ← ← ← ← ←
```

Pour que la boucle se referme, il faut un nombre pair de lignes. En cherchant
si c'était une limite de ma construction, j'ai compris que non : si on colorie
la grille en damier, chaque pas change de couleur, donc un circuit fermé a
autant de cases noires que blanches. Avec 81 cases, c'est impossible.

```
python3 main.py --seed 67 --pas 1000 --loi serpent
```

![Les mesures avec le serpent](captures/etape1_mesures_serpent.png)

Zéro conflit, comme promis, mais 188 destinations contre 1106 sans loi, et 51,6
pas par trajet : presque exactement les 50 prévus.

### Remplir la grille

```
python3 main.py --balayage
```

Cette commande fait tourner les deux règles de 2 à 100 robots, avec la moyenne
sur les graines 67 à 71. Un extrait :

| Robots | Sans loi : destinations | Serpent : destinations | Sans loi : pas par trajet | Serpent : pas par trajet |
|---|---|---|---|---|
| 2 | 289 | 39 | 6,9 | 50,1 |
| 10 | 1127 | 197 | 8,8 | 49,2 |
| 30 | 1511 | 595 | 19,5 | 48,7 |
| 50 | 893 | 979 | 52,4 | 49,3 |
| 70 | 413 | 1384 | 135,6 | 48,9 |
| 90 | 100 | 1773 | 340,8 | 49,1 |

![Destinations atteintes selon le nombre de robots](captures/etape1_destinations.svg)

![Pas moyen par trajet selon le nombre de robots](captures/etape1_pas_par_trajet.svg)

Le serpent est une ligne droite : un trajet coûte toujours une cinquantaine de
pas, donc chaque robot ajouté apporte la même chose. Sans loi, ça monte vite,
plafonne vers 20 ou 30 robots, puis s'écroule dans les embouteillages. Les deux
courbes se croisent juste avant 50 robots, quand la grille est à moitié pleine.

Petite impasse en route : sans loi avec 100 robots, le tableau affichait un pas
moyen de 0,2, ce qui est absurde. Je faisais la moyenne de graines où aucun
trajet n'était terminé, comptées comme zéro. Désormais, en dessous de cinq
trajets terminés, j'affiche un tiret.

### La question : combien coûte la garantie du serpent ?

**Ce qu'elle coûte.** Rien en conflits, beaucoup en temps : 49 pas par trajet au
lieu de 6 ou 7, soit sept fois plus de chemin. Un robot doit parcourir en
moyenne la moitié du circuit pour tomber sur sa destination.

**Comment ce coût évolue.** Pour le serpent, il ne bouge pas, qu'il y ait 2
robots ou 100. Ce qui change, c'est l'absence de loi, qui ralentit quand la
grille se remplit. Le prix de la garantie fond donc avec la foule : six fois
moins de livraisons à 10 robots, égalité vers 50, et à 90 robots le serpent livre
18 fois plus.

**Ce qui manque.** Dans ma simulation, un conflit ne coûte qu'un pas d'attente.
Dans la réalité, ça peut être une collision. Et surtout, sans loi, il n'y a
aucune garantie. Pour le voir, j'ai rejoué 10 000 fois le face-à-face entre le 9
et le 7, seuls sur la grille : la moitié du temps ils se croisent en 4 pas, mais
il leur en a fallu jusqu'à 41. Le serpent, lui, peut promettre à l'avance :
jamais plus d'un tour.

**Mon critère.** Une seule question : combien vaut un conflit, compté en
livraisons ? La loi vaut son coût quand ce qu'elle fait perdre en livraisons est
plus petit que ce que coûtent les conflits qu'elle évite. J'ai calculé, pour
chaque densité, le prix à partir duquel le serpent devient le bon choix :

| Robots | 2 | 5 | 10 | 20 | 30 | 40 | 50 et plus |
|---|---|---|---|---|---|---|---|
| Le serpent vaut son coût si un conflit coûte plus de… | 28 livraisons | 4 | 1,5 | 0,5 | 0,2 | 0,05 | toujours |

Ce critère oblige à dire ce qu'on pense d'un conflit. Si ce n'est qu'une
seconde d'attente, on ne prend le serpent qu'à moitié plein. Si c'est une
collision possible, il vaut le coup dès 10 robots. Et avec des humains dans
l'entrepôt, un conflit n'a pas de prix acceptable : la garantie vaut toujours
son coût.

Reste que le serpent est prudent mais bête : il fait faire le grand tour à tout
le monde. Le cours le dit lui-même : « Mieux : superposer un réseau de routes ».
C'est ce que j'ai cherché à l'étape 2.

---

## Étape 2 : mes propres lois

### L'idée

En relisant mon impasse, j'ai vu que le pire ennemi des robots sans loi, c'est
le face-à-face. Dans une ville, on règle ça avec des **sens uniques** : deux
voitures sur la même rue vont forcément dans le même sens. Mes deux lois sont
deux dosages de cette idée.

Pour toutes les deux, une loi, c'est la liste des cases où l'on a le droit
d'aller depuis chaque case. Un robot légal prend un plus court chemin *qui
respecte la loi*, et son pas de côté ne va que vers une case permise : il ne
remonte jamais une rue à contresens, même pour se décoincer.

### Loi 1 : les sens uniques

**Ce qu'elle interdit.** Chaque ligne et chaque colonne est à sens unique, en
alternant. Sur une case, on ne peut aller que dans le sens de sa ligne ou de sa
colonne, ou attendre.

```
· → · → · → · → · → · → · → · → · → ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· → · → · → · → · → · → · → · → · → ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· → · → · → · → · → · → · → · → · → ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· → · → · → · → · → · → · → · → · → ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· → · → · → · → · → · → · → · → · → ·
↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓   ↑   ↓
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
```

**D'où elle vient.** Des villes en damier comme Manhattan. Elle n'est pas dans le
cours.

**Ce qu'elle devrait faire gagner et coûter.** Plus aucun face-à-face, donc
beaucoup moins de conflits : il ne reste que deux robots qui arrivent au même
carrefour. Le prix : pour aller juste à côté à contresens, il faut faire le tour
d'un pâté de maisons. Je m'attendais à un petit surcoût quand la grille est vide
et à un gros gain dans la foule.

### Loi 2 : les lignes à sens unique

**Ce qu'elle interdit.** La moitié de la loi 1 : les lignes sont à sens unique,
mais on monte et on descend librement dans les colonnes.

```
· → · → · → · → · → · → · → · → · → ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· → · → · → · → · → · → · → · → · → ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· → · → · → · → · → · → · → · → · → ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· → · → · → · → · → · → · → · → · → ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· → · → · → · → · → · → · → · → · → ·
↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕   ↕
· ← · ← · ← · ← · ← · ← · ← · ← · ← ·
```

**D'où elle vient.** Des allées d'entrepôt à sens unique, avec des passages
transversaux libres.

**Ce qu'elle devrait faire gagner et coûter.** Moins de détour que la loi 1, mais
les face-à-face restent possibles dans les colonnes. Je voulais savoir s'il
suffit de supprimer une partie des face-à-face, ou s'il faut aller jusqu'au bout.

### Vérifier qu'elles sont utiles

Une loi est utile si, depuis toute case, un robot légal peut atteindre toute
autre case. Plutôt que de le vérifier à l'œil, le programme explore tout ce
qu'un robot légal peut atteindre depuis chaque case, et me donne un
contre-exemple s'il en manque une.

Et ça a servi tout de suite. Dans ma première version, les colonnes paires
descendaient. Réponse :

```
sens uniques  n = 10 : PAS utile, par exemple (9, 9) est inatteignable depuis (0, 0)
```

Dans le coin en bas à droite, les deux rues partaient du coin, aucune n'y
arrivait. Sur le papier, mon damier avait l'air parfait. La correction : le tour
de la grille doit former un anneau qui tourne dans un seul sens, d'où le sens
des colonnes du schéma ci-dessus.

```
python3 main.py --verifier
```

![La vérification d'utilité](captures/etape2_verifier.png)

Les sens uniques sont utiles pour toutes les tailles paires et jamais pour les
impaires : avec un nombre impair de lignes, la première et la dernière vont dans
le même sens, et l'anneau ne se referme plus. Les lignes à sens unique sont
utiles partout, puisqu'on peut toujours changer de ligne par une colonne.

### Ce que ça donne

```
python3 main.py --balayage --etape 2
```

| Robots | Sans loi | Serpent | Sens uniques | Lignes à sens unique |
|---|---|---|---|---|
| 2 | 289 | 39 | 252 | 288 |
| 10 | 1127 | 197 | 1166 | 1218 |
| 30 | 1511 | 595 | **2211** | 1771 |
| 50 | 893 | 979 | **1556** | 905 |
| 60 | 626 | 1197 | 1170 | 640 |
| 90 | 100 | **1773** | 124 | 103 |

(destinations atteintes en 1000 pas, moyenne sur les graines 67 à 71)

![Destinations atteintes, les quatre règles](captures/etape2_destinations.svg)

![Pas moyen par trajet, les quatre règles](captures/etape2_pas_par_trajet.svg)

**Les sens uniques gagnent presque partout.** À 30 robots, 46 % de livraisons en
plus que sans loi, et deux à trois fois moins de conflits. Quand la grille est
vide, ils ne coûtent presque rien : un pas de plus par trajet. Ce qui m'a le plus
surpris, c'est qu'à partir de 10 robots, les trajets sont *plus courts* que sans
loi, alors que la moitié des mouvements est interdite. Les robots perdent moins
de temps à contourner qu'ils n'en perdaient à se gêner.

**Les lignes à sens unique font à peine mieux que rien.** Les face-à-face qui
restent dans les colonnes suffisent à recréer les bouchons. C'est la réponse à
ma question : il faut supprimer *tous* les face-à-face.

**Aucune ne sauve la grille pleine.** Au-delà de 60 robots, seul le serpent
tient, parce que personne n'y attend jamais. Si je devais choisir : les sens
uniques jusqu'à 60 % de cases occupées, le serpent au-delà.

---

## Étape 3 : modifier l'environnement

### Mes choix

Je travaille seul, donc deux modifications. J'ai pris **les tricheurs**, parce
que la garantie du serpent repose sur le fait que *tout le monde* le respecte,
et je voulais savoir ce qui se passe quand ce n'est pas le cas. Et **la taille**,
pour vérifier mon explication du coût du serpent (la moitié de la grille à
parcourir), que je n'avais testée que sur une seule grille.

J'ai écarté la densité, que j'avais déjà fait varier de 2 à 100 robots, et les
obstacles, qui me semblaient poser des questions moins directes sur ce que
j'avais mesuré. Le reste du protocole ne change pas.

### Les tricheurs

**Comment.** Une part des robots, tirée au hasard, ignore la loi et se comporte
comme un robot sans loi (plus court chemin et pas de côté). Les autres restent
honnêtes. L'arbitre ne change pas : il y a des conflits, jamais de collision. Je
fais varier la part de tricheurs de 0 à 100 %, pour le serpent et les sens
uniques, à 30 robots (là où les sens uniques étaient les meilleurs) et à 70
(là où le serpent l'était). Je mesure le temps de trajet des honnêtes et des
tricheurs séparément.

**Mes prédictions, écrites avant de coder** (le commit des prédictions précède
celui du code) :

- Pour le serpent, même 10 % de tricheurs vont faire très mal : un tricheur
  arrêté bloque toute la file derrière lui. Je m'attends à un tiers de
  livraisons en moins.
- La triche va payer pour le tricheur : 7 pas au lieu de 50. C'est le dilemme du
  prisonnier de la partie 1 : chacun a intérêt à trahir, mais si tout le monde
  trahit, on retombe sur l'absence de loi, bien pire à 70 robots.
- Pour les sens uniques, la dégradation sera plus douce, à peu près
  proportionnelle : à 50 % de tricheurs, il restera la moitié de l'avantage.
- À 100 % de tricheurs, on doit retrouver exactement l'absence de loi.

**Ce qui s'est passé.**

```
python3 main.py --experience tricheurs
```

| Part de tricheurs | 0 % | 10 % | 20 % | 30 % | 50 % | 100 % |
|---|---|---|---|---|---|---|
| Serpent, 30 robots | 595 | 721 | 828 | 952 | 1135 | 1511 |
| Serpent, 70 robots | 1384 | 894 | 641 | 491 | 373 | 413 |
| Sens uniques, 30 robots | 2211 | 1975 | 1763 | 1584 | 1432 | 1511 |
| Sens uniques, 70 robots | 777 | 630 | 540 | 447 | 393 | 413 |

(destinations atteintes ; la commande donne aussi les conflits et le temps de
trajet des honnêtes et des tricheurs)

![Destinations atteintes selon la part de tricheurs](captures/etape3_tricheurs.svg)

À 0 % je retrouve exactement l'étape 2, à 100 % exactement l'absence de loi.
Pour que ce soit exact, j'ai tiré les tricheurs avec un hasard à part, sinon ce
tirage décalait tous les suivants.

**Où j'avais raison, où je me suis trompé.**

À 70 robots, le serpent perd 35 % dès 10 % de tricheurs : j'avais dit un tiers.
Mais à 30 robots, c'est l'inverse, plus il y a de tricheurs, plus on livre ! Je
n'avais pensé qu'au convoi bloqué. J'avais oublié qu'à cette densité, l'absence
de loi était déjà meilleure : chaque tricheur fait des trajets de 13 pas au lieu
de 50, et ça compense largement le retard des honnêtes.

La triche paie bien avec le serpent : 13 pas pour un tricheur contre 53 pour un
honnête à 30 robots. Et à 70 robots, le trajet d'un honnête passe de 49 à 185
pas quand la moitié triche. Si tout le monde triche, on tombe à 413 livraisons
au lieu de 1384. C'est bien le dilemme du prisonnier.

Pour les sens uniques, j'avais raison jusqu'à 30 % de tricheurs (environ 10 %
de livraisons perdus par tranche de 10 %), mais à 50 % il ne reste rien de
l'avantage : on fait même moins bien que sans loi du tout (1432 contre 1511).

Ce que je n'avais pas vu : avec les sens uniques, tricher ne paie pas. À 10 % de
tricheurs, un tricheur met 16 pas par trajet, un honnête 14,9. En coupant à
contresens, il tombe nez à nez avec ceux qui arrivent en face. La loi se défend
toute seule, sans gendarme.

**Ce que j'en retiens.** Le mélange est pire que les deux extrêmes : moitié
honnêtes, moitié tricheurs, c'est moins bien que personne qui ne respecte rien.
Les honnêtes s'interdisent des mouvements qui les sauveraient, les tricheurs
foncent à contresens dans des rues organisées pour l'autre sens. Ça change ma
réponse à l'étape 1 : la garantie du serpent ne vaut que si tout le monde obéit,
et il donne à chacun une raison de ne pas le faire. Si je ne peux pas être sûr de
tous les robots, les sens uniques sont plus sûrs.

### La taille de la grille

**Comment.** Des grilles de 4 à 20 (tailles paires, pour le serpent et les sens
uniques), toujours 30 % des cases occupées, les quatre règles. Comme les trajets
s'allongent avec la grille, je compare surtout le détour.

**Mes prédictions, écrites avant de coder :**

- Le détour du serpent devrait doubler quand le côté double : quatre fois plus
  de cases, donc un trajet de serpent quatre fois plus long, alors qu'un plus
  court chemin n'est que deux fois plus long. Environ 3 pour une grille de 4,
  7 ou 8 pour 10, environ 15 pour 20.
- Sans loi, le détour devrait rester à peu près le même, sauf sur les toutes
  petites grilles, pires faute de place pour s'écarter.
- Le surcoût des sens uniques devrait peser de moins en moins sur les grandes
  grilles. Sur une grille de 4, ils pourraient même faire moins bien que rien.
- Mon pari : plus la grille est grande, plus le serpent est disqualifié, et la
  conclusion de l'étape 1 (le serpent vaut son coût à moitié plein) ne serait
  vraie que pour les petites grilles.

**Ce qui s'est passé.**

```
python3 main.py --experience taille
```

| Côté de la grille | 4 | 6 | 8 | 10 | 14 | 20 |
|---|---|---|---|---|---|---|
| Sans loi | 2,05 | 2,46 | 2,62 | 2,94 | 3,83 | 5,70 |
| Serpent | 2,97 | 4,46 | 6,01 | 7,25 | 10,26 | 14,17 |
| Sens uniques | 1,65 | 1,94 | 1,94 | 2,01 | 2,30 | 3,03 |
| Lignes à sens unique | 1,83 | 2,14 | 2,21 | 2,53 | 3,28 | 5,09 |

(détour, 30 % des cases occupées)

![Détour selon la taille, 30 % des cases occupées](captures/etape3_taille_30.svg)

Mon pari portait sur une grille à moitié pleine, alors j'ai ajouté une option
pour changer la densité et relancé :

```
python3 main.py --experience taille --densite 0.5
```

![Détour selon la taille, la moitié des cases occupées](captures/etape3_taille_50.svg)

**Où j'avais raison, où je me suis trompé.**

Le serpent : 2,97, 7,25 et 14,17, presque au chiffre près. C'est la prédiction
dont j'étais le plus sûr, parce qu'elle ne dépend que de la forme du circuit.

Sans loi, je me suis trompé : le détour passe de 2 à 5,7, et les petites grilles
sont les *meilleures*. J'avais oublié la taille des embouteillages. Sur une
grille de 4, il n'y a que 5 robots, un bouchon ne peut pas en coincer plus. Sur
une grille de 20, avec 120 robots, il peut en immobiliser des dizaines, comme un
accident sur l'autoroute comparé à une petite rue.

Les sens uniques sont les meilleurs même sur la grille de 4, et leur avantage
grandit avec la taille : 1,25 fois plus de livraisons que sans loi sur la grille
de 4, 2,1 fois plus sur celle de 20. Mais pas pour la raison que je croyais :
leur détour augmente aussi. C'est surtout l'absence de loi qui s'effondre, et les
sens uniques empêchent mieux les bouchons de se former.

Mon pari est perdu : à moitié plein, le serpent livre un peu plus que l'absence
de loi à *toutes* les tailles (4,7 contre 3,8 destinations par robot sur la
grille de 20). L'absence de loi ralentit au même rythme que le serpent, à cause
des embouteillages. Le point de bascule de l'étape 1 tient donc quelle que soit
la taille.

Et je suis retombé sur mon vieux piège : sur la grille de 20 à moitié pleine,
le détour donne l'avantage à l'absence de loi alors que le serpent livre plus.
Les robots pris dans un gros bouchon ne finissent pas leur trajet, donc ils
n'entrent pas dans la moyenne. Quand les deux mesures se contredisent, je fais
confiance aux livraisons.

**Ce que j'en retiens.** La taille ne change pas le classement, elle
l'accentue. Si je devais organiser un vrai entrepôt, plus grand que ma grille
de 10, je choisirais les sens uniques.

---

## Ce que je retiens de tout ça

Une loi sociale, ce n'est pas gratuit, et la bonne question n'est pas « est-ce
qu'elle évite les collisions » mais « ce qu'elle interdit coûte-t-il moins cher
que ce qu'elle évite ». Le serpent répond oui seulement quand la grille est
déjà à moitié pleine, ou quand une collision est inacceptable. Mes sens uniques
répondent oui presque tout le temps, parce qu'ils n'interdisent que ce qui
cause les bouchons, les face-à-face. Et une loi, même bonne, ne vaut que si on la
respecte : le serpent récompense ceux qui trichent, les sens uniques les
punissent tout seuls. Je trouve que c'est la vraie différence entre les deux.
