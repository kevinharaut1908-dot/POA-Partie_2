# Journal de bord — Une loi pour circuler

Kevin HARAUT — HAI716I Projet 2 (partie 2), sujet C. Séance du vendredi 27 novembre 2026.

Ce journal est distinct de celui de la partie 1 (qui est dans `Partie 1/JOURNAL.md`).
Toutes les commandes se lancent depuis le dossier `Partie 2/`.

---

## Le protocole

Avant de coder quoi que ce soit, j'ai pris le temps de poser le décor. Je l'écris
ici pour que quelqu'un d'autre puisse refaire exactement les mêmes expériences
que moi, et aussi pour me forcer à justifier mes choix.

J'ai choisi une grille de **10 × 10**. Je voulais quelque chose d'assez grand
pour que les robots se gênent vraiment, mais d'assez petit pour pouvoir afficher
la grille dans le terminal et suivre les robots des yeux. Le fait que 10 soit
pair est voulu : j'ai vu en lisant le cours que la loi du serpent en
aurait besoin, j'y reviendrai quand je l'écrirai.

Je démarre avec **10 robots**, donc une case sur dix occupée. C'est ma situation
« calme », celle où je m'attends à peu de conflits. Plus tard, pour répondre à
la question de l'étape 1, je remplirai la grille petit à petit jusqu'à presque
la saturer.

Chaque simulation dure **1000 pas**. Avec le serpent, un seul trajet peut coûter
une centaine de pas, et je voulais que chaque robot ait le temps d'en faire
plusieurs, sinon les moyennes ne voudraient pas dire grand chose.

Pour la graine, je reprends **67**, comme dans la partie 1. Je fais attention à
ne pas utiliser une unique graine, qui peut tomber sur un cas un peu particulier :
pour les courbes, je ferai la moyenne sur cinq graines, de 67 à 71.

Les robots démarrent sur des cases tirées au hasard, jamais deux sur la même.
Chacun reçoit une destination au hasard, qui n'est jamais la case où il se
trouve déjà. Dès qu'il l'atteint, il en reçoit une nouvelle, et ainsi de suite.

Pour la question suivante : **que se passe-t-il quand deux robots se disputent
une case ?** J'ai choisi de reproduire ce qui se passerait dans la vraie vie entre deux 
personnes qui arrivent en même temps devant une porte : l'une passe et l'autre 
attend. J'ai donc décidé que si plusieurs robots visent la même case, on tire 
au sort celui qui passe, et les autres patientent un pas. Si deux robots veulent 
échanger leurs places, ils se retrouveraient nez à nez au milieu : aucun des deux 
ne bouge. Dans ces deux cas, je compte un conflit.

Il y a un troisième cas qui n'est pas vraiment un conflit d'après le sujet :
un robot qui veut avancer sur une case où un autre robot reste immobile. Il doit
attendre lui aussi, mais personne ne se dispute rien. J'appelle ça un blocage
et je le compte à part, pour ne pas tout mélanger. Par contre, un robot qui en
suit un autre qui avance passe sans souci, comme dans une file d'attente qui
avance.

J'ai préféré le tirage au sort à une priorité fixe (par exemple « le plus petit
numéro passe d'abord ») parce que je ne voulais avantager aucun robot. Et comme
le tirage dépend de la graine, tout reste reproductible. Surtout, avec cette
règle, chaque conflit coûte un pas perdu à quelqu'un : c'est exactement ce coût
que je veux pouvoir mettre en face du coût d'une loi.

Il a fallu ajouter une dernière règle, que je n'avais pas prévue au départ (je
raconte pourquoi au petit pas 2) : **un robot qui n'a pas pu bouger au pas
précédent fait un pas de côté**, vers une case voisine libre tirée au hasard,
même si elle l'éloigne de sa destination. Le reste du temps, il prend toujours
un plus court chemin, comme le demande le sujet.

---

## Le journal, pas à pas

### Vendredi 27 novembre 2026, pendant la séance

#### 1. Poser les robots sur la grille — commit `feat: grille, robots et affichage`

J'ai commencé par la base : une grille, des robots posés sur celle-ci, une
destination pour chacun, et un moyen de voir ce qui se passe. Pour
l'instant aucun robot ne bouge, mais il fallait pouvoir regarder la grille avant
de la mettre en mouvement.

```
python3 main.py --seed 67
```

```
Grille 10 x 10, 10 robots, graine 67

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

Chaque chiffre est un robot, et le même chiffre entre parenthèses montre où il
veut aller. Le robot 0, par exemple, est tout en haut à droite et doit traverser
toute la grille pour rejoindre le coin en bas à gauche.

En regardant cette première grille, deux choses m'ont surpris. La première,
c'est que les robots 1 et 7 ont tiré la même destination, la case (3, 6), et
qu'on ne voit que le 7 à l'écran. Je me suis demandé s'il fallait l'interdire,
puis je me suis dit que non : deux robots peuvent très bien devoir passer au même 
endroit, ils le feront l'un après l'autre. La seconde, c'est qu'une destination 
peut tomber sur une case où un autre robot est déjà garé. Là encore, je laisse 
faire : ce robot-là a lui aussi une destination, il finira par libérer la place.

J'ai lancé la commande deux fois de suite et j'ai obtenu exactement la même
grille : la graine fait bien son travail. J'ai aussi essayé de mettre 101 robots 
sur 100 cases, et le programme refuse avec un message clair plutôt que de planter 
avec une erreur incompréhensible.

![La grille de départ](captures/etape1_grille_depart.png)

#### 2. Mettre les robots en mouvement — commit `feat: déplacements sans loi et résolution des conflits`

Deuxième étape : faire bouger tout ce petit monde. À chaque pas, chaque robot
dit où il veut aller, puis un arbitre applique la règle de conflit décrite dans
le protocole. Sans loi, un robot cherche simplement à se rapprocher de sa
destination : il avance en ligne ou en colonne, et quand les deux le rapprochent
autant, il tire au sort.

Pour être sûr que l'arbitre fait bien son travail, j'ai ajouté une vérification
après chaque pas : si deux robots se retrouvent un jour sur la même case, le
programme s'arrête net. Je l'ai fait tourner 1000 pas avec 10, 30, 50, 70, 90
et même 99 robots, et il ne s'est jamais arrêté. Les conflits existent, mais
ils sont toujours arbitrés avant de devenir des collisions.

```
python3 main.py --seed 67 --afficher 3
```

```
Pas 1 : 1 conflit(s), 0 blocage(s), 0 arrivée(s)
  conflit : 1 et 6 visent (2, 4), 1 passe
 .  .  .  . (8)(4) .  .  0  .
 .  .  .  .  .  .  .  .  .  .
(9) . (6) .  1  . (2) .  .  .
 .  .  .  .  6  . (7) .  .  .
 .  .  .  .  8  .  .  .  .  .
 .  .  .  .  5  .  .  .  4  .
 .  9  3  .  .  .  7  .  .  .
 ...
```

Dès le premier pas, il y a un conflit : les robots 1 et 6 visaient tous les deux
la case (2, 4), et c'est le 1 qui a gagné le tirage. Au début, le programme
affichait seulement le nombre de conflits, et je devais deviner qui était
concerné en comparant deux grilles. J'ai ajouté une ligne sous chaque pas qui
dit quels robots se disputent quoi, et qui passe : c'est beaucoup plus facile à
suivre.

![Les trois premiers pas sans loi](captures/etape1_sans_loi.png)

**Ma première impasse : tout le monde finit coincé.** Ma toute première version
s'arrêtait là : le plus court chemin, et rien d'autre. Sur le papier, c'était
exactement ce que demande le sujet. Puis j'ai lancé 1000 pas avec 10 robots et
j'ai obtenu 2921 conflits pour seulement 30 destinations atteintes. Quelque
chose clochait. J'ai affiché la grille au pas 50 :

```
python3 main.py --seed 67 --afficher 50 --strict
```

```
Pas 50 : 2 conflit(s), 3 blocage(s), 0 arrivée(s)
  conflit : 3 et 8 veulent échanger leurs cases, aucun ne bouge
  conflit : 7 et 9 veulent échanger leurs cases, aucun ne bouge
 .  .  .  . (1) . (6)(0) .  .
 .  . (7) .  9  7  . (9) .  .
 .  .  .  4  1  5  .  . (4) .
 .  .  .  .  .  .  .  .  .  .
 .  .  .  .  .  .  .  .  .  .
 .  .  .  2  .  .  .  .  .  .
 .  . (3) .  .  .  8  3 (8) .
 .  .  6  .  .  0  .  .  .  .
 .  . (2) .  .  .  .  .  .  .
 .  .  .  .  .  .  .  .  .  .
```

Regardez la deuxième ligne : le robot 9 veut aller à droite, le robot 7 veut
aller à gauche, et ils sont nez à nez. Comme ils sont déjà sur la bonne ligne,
chacun n'a qu'une seule façon de se rapprocher de son but : passer par la case
de l'autre. Ils veulent échanger leurs places, donc aucun ne bouge. Au pas
suivant, ils veulent exactement la même chose, et ça recommence, pour toujours.
Même scène plus bas entre le 8 et le 3. Et autour de ces duos figés, les autres
robots s'agglutinent et se bloquent à leur tour : au pas 50, sept robots sur dix
n'avaient pas bougé depuis plus de vingt pas.

![L'interblocage au pas 50](captures/etape1_interblocage.png)

Mon code n'avait pas de bug : c'est l'absence de loi elle-même qui mène à ce
genre d'embouteillage définitif. C'est d'ailleurs une belle illustration de
pourquoi on a besoin de lois sociales. Mais si je gardais ça tel quel, la
comparaison avec le serpent serait jouée d'avance et ne mesurerait plus rien.

Le cours ne dit pas comment des robots sans loi doivent se débrouiller, et le
sujet me laisse choisir ce qui se passe en cas de conflit. J'ai donc fait ce que
ferait n'importe qui coincé face à quelqu'un dans un couloir : **un pas de
côté**. Un robot qui n'a pas pu bouger au pas précédent va sur une case voisine
libre, tirée au hasard. Le reste du temps, il continue de prendre le plus court
chemin. J'ai gardé l'ancienne version derrière l'option `--strict`, pour pouvoir
rejouer l'impasse.

La différence est spectaculaire. Sur 1000 pas, avec la graine 67 :

| Robots | Sans pas de côté : destinations atteintes | Avec pas de côté : destinations atteintes |
|---|---|---|
| 10 | 30 | 1106 |
| 30 | 40 | 1485 |
| 50 | 4 | 828 |
| 70 | 10 | 411 |
| 90 | 7 | 110 |

Avec 10 robots, on passe de 30 à 1106 destinations atteintes : le pas de côté
suffit à débloquer presque tout. En revanche, plus la grille se remplit, plus
les résultats s'effondrent quand même, parce qu'il n'y a tout simplement plus de
place pour s'écarter. Je garde cette observation pour plus tard, quand je
mesurerai tout ça proprement.

**Deux questions que je me suis posées sur ce pas de côté.**

La première : et si deux robots coincés choisissent la même case pour s'écarter ?
Est-ce qu'on ne recrée pas une collision ? En fait non, parce qu'aucun robot ne
bouge directement : chacun propose une case, et c'est l'arbitre qui décide
ensuite. Un pas de côté est une proposition comme une autre. Si deux robots en
diagonale visent la même case libre, l'arbitre tire au sort celui qui passe,
l'autre reste où il est (on compte un conflit) et refera un pas de côté au tour
suivant. Et pour deux robots nez à nez, comme le 9 et le 7, le problème ne se
pose même pas : deux cases côte à côte n'ont aucune voisine en commun, donc ils
partent forcément chacun de leur côté.

La seconde m'a fait plus réfléchir : en tirant au hasard, un robot qui doit
monter peut très bien choisir de descendre, et s'éloigner de son but avant d'y
revenir. Pire, s'il est face à un autre robot et qu'il recule, l'autre avance
dans la case libérée et ils se retrouvent… de nouveau nez à nez. J'ai donc
essayé une version plus maligne : d'abord une autre direction qui rapproche si
elle est libre, sinon un pas sur le côté, et reculer seulement en dernier
recours. Pour ne pas me fier à une seule graine, j'ai fait la moyenne sur cinq
graines (67 à 71), toujours sur 1000 pas :

| Robots | Pas de côté au hasard | Pas de côté orienté |
|---|---|---|
| 10 | 1127 | 1249 |
| 30 | 1511 | 1678 |
| 50 | 893 | 755 |
| 70 | 413 | 380 |
| 90 | 100 | 103 |

(nombre de destinations atteintes)

Je m'attendais à ce que la version maligne gagne partout. Elle gagne bien
environ 10 % quand la grille est peu remplie, mais elle perd dès que la foule
s'installe. Mon explication : dans une foule, si tout le monde s'écarte de la
même manière, on recrée des bouchons un peu plus loin, alors que le hasard
disperse mieux les robots. J'ai finalement gardé le pas de côté au hasard : il
tient en une phrase, il ne fait pas de miracle mais il ne s'effondre pas plus
que l'autre, et surtout il ne cache pas le vrai coût de l'absence de loi. Le
fait qu'un robot s'éloigne parfois de son but, c'est justement une partie de ce
coût, et je le mesurerai avec le détour au petit pas suivant.

#### 3. Mesurer — commit `feat: mesures sur une simulation complète (--pas)`

Jusqu'ici, je regardais les robots bouger pas à pas. Pour comparer des lois, il
me faut des chiffres. J'ai donc ajouté une option qui fait tourner la simulation
d'une traite et qui affiche, à la fin, ce que demande le sujet : le nombre de
conflits, le nombre de destinations atteintes et le nombre moyen de pas par
trajet. J'y ai ajouté deux mesures à moi.

La première, c'est la longueur moyenne du plus court chemin des trajets
terminés : c'est ce qu'un robot seul au monde aurait mis. La seconde, c'est le
**détour** : le nombre total de pas faits, divisé par le total des plus courts
chemins. Un détour de 1, c'est un robot qui n'a jamais perdu un pas ; un détour
de 2, c'est un robot qui a mis deux fois plus longtemps que nécessaire. Je
pense que c'est cette mesure qui parlera le mieux quand il faudra dire combien
coûte le serpent.

```
python3 main.py --seed 67 --pas 1000
```

```
sans loi — grille 10 x 10, 10 robots, 1000 pas, graine 67

Conflits                : 657
Blocages                : 114
Destinations atteintes  : 1106
Pas moyen par trajet    : 9.0
Plus court chemin moyen : 6.7
Détour                  : 1.34  (pas faits / plus court chemin)
```

Avec 10 robots, sans loi, un trajet prend en moyenne 9 pas au lieu des 6,7
qu'il faudrait si le robot était seul : un tiers de temps perdu en conflits,
en attentes et en pas de côté. Ce n'est pas énorme, mais ce n'est pas rien non
plus.

![Les mesures sans loi](captures/etape1_mesures_sans_loi.png)

Par curiosité, j'ai lancé la même chose en remplissant la grille petit à petit
(`--robots 30`, `50`, `70`, `90`) :

| Robots | Conflits | Destinations atteintes | Pas moyen par trajet | Détour |
|---|---|---|---|---|
| 10 | 657 | 1106 | 9,0 | 1,34 |
| 30 | 4697 | 1485 | 19,7 | 3,01 |
| 50 | 8893 | 828 | 57,2 | 8,78 |
| 70 | 11611 | 411 | 138,0 | 21,07 |
| 90 | 8292 | 110 | 291,5 | 55,28 |

Le détour explose : avec 90 robots, un trajet prend 55 fois plus de temps que
nécessaire. Le nombre de destinations atteintes, lui, monte d'abord (plus de
robots, donc plus de livraisons) puis s'effondre à partir de 50 robots, quand
les embouteillages prennent le dessus. Et les conflits baissent même entre 70
et 90 robots, ce qui m'a surpris au début : en fait, sur une grille presque
pleine, les robots n'ont plus de case libre où aller, donc ils ne se disputent
même plus rien, ils attendent.

**Un piège dans mes mesures.** En lançant la version `--strict`, je suis tombé
sur un chiffre bizarre :

```
python3 main.py --seed 67 --pas 1000 --strict
```

```
Destinations atteintes  : 30
Pas moyen par trajet    : 8.8
Détour                  : 1.10  (pas faits / plus court chemin)
```

Un détour de 1,10, c'est mieux que la version avec pas de côté, alors que tout
le monde est coincé ! En réalité, je ne compte que les trajets **terminés**.
Les 30 trajets qui ont abouti sont ceux des robots qui ont eu la chance de
passer avant l'embouteillage, et les robots coincés pour toujours ne finissent
jamais leur trajet, donc ils n'apparaissent nulle part dans la moyenne. C'est
un peu comme mesurer la durée des bouchons en n'interrogeant que les gens qui
sont déjà rentrés chez eux. Le même biais explique pourquoi, avec 90 robots, le
plus court chemin moyen tombe à 5,3 : ce sont surtout les petits trajets qui
arrivent à se terminer. La leçon que j'en tire : le pas moyen par trajet ne se
lit jamais seul, il faut toujours le regarder à côté du nombre de destinations
atteintes.

#### 4. La loi du serpent — commit `feat: loi du serpent`

**Ce qu'elle interdit.** Tout, sauf une chose : avancer sur la case suivante
d'un serpent qui passe une fois par chaque case de la grille et se referme sur
lui-même. Un robot n'a jamais le droit d'attendre, de couper ou de faire
demi-tour.

**D'où elle vient.** Du cours 5 (diapositive 51), qui la reprend de Shoham et
Tennenholtz.

**Ce qu'elle devrait faire gagner et coûter.** Comme tous les robots avancent
ensemble d'une case le long du même circuit, c'est tout le convoi qui tourne
d'un cran à chaque pas : personne ne peut jamais viser la case d'un autre qui
reste sur place, ni lui faire face. Donc zéro conflit, quel que soit le nombre de
robots, et chacun finit forcément par passer sur sa destination. Le prix, c'est
qu'un robot ne peut plus couper : s'il veut aller sur la case juste derrière
lui, il doit faire tout le tour. Comme les destinations sont tirées au hasard,
je m'attends en moyenne à la moitié du circuit, soit environ 50 pas par trajet
sur ma grille de 100 cases, contre 6 ou 7 pour un plus court chemin.

**Construire le serpent.** J'ai tracé le circuit comme on écrirait une page en
zigzag : la première ligne de gauche à droite, puis toutes les lignes suivantes
en allant et venant sur les colonnes 1 à 9, et je garde la colonne 0 comme voie
de retour, qu'on remonte jusqu'au départ. Chaque flèche indique la seule
direction autorisée sur cette case :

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

Pour que la boucle se referme, la dernière ligne doit finir du côté de la
colonne 0, donc il faut un nombre pair de lignes. C'est la raison pour laquelle
j'ai choisi une grille de 10 et pas de 9. En cherchant si c'était juste une
limite de ma construction, j'ai compris que c'est plus profond : si on colorie
la grille comme un damier, chaque pas change de couleur, donc un circuit fermé
alterne noir, blanc, noir, blanc… et doit contenir autant de cases noires que de
blanches. Sur une grille 9 × 9, il y a 81 cases, un nombre impair : impossible.
Le programme refuse donc proprement une grille impaire. J'ai aussi vérifié, pour
plusieurs tailles, que le serpent passe exactement une fois par chaque case et
qu'il n'avance jamais de plus d'une case à la fois.

**Le résultat.**

```
python3 main.py --seed 67 --pas 1000 --loi serpent
```

```
loi du serpent — grille 10 x 10, 10 robots, 1000 pas, graine 67

Conflits                : 0
Blocages                : 0
Destinations atteintes  : 188
Pas moyen par trajet    : 51.6
Plus court chemin moyen : 7.0
Détour                  : 7.38  (pas faits / plus court chemin)
```

![Les mesures avec le serpent](captures/etape1_mesures_serpent.png)

Zéro conflit, zéro blocage, comme promis. Mais avec 10 robots, c'est une
catastrophe : 188 destinations atteintes contre 1106 sans loi, et des trajets
sept fois plus longs que nécessaire. 51,6 pas par trajet, c'est quasiment les
50 que j'avais prévus.

Puis j'ai rempli la grille :

| Robots | Sans loi : destinations | Serpent : destinations | Sans loi : pas par trajet | Serpent : pas par trajet |
|---|---|---|---|---|
| 10 | 1106 | 188 | 9,0 | 51,6 |
| 30 | 1485 | 598 | 19,7 | 48,2 |
| 50 | 828 | 971 | 57,2 | 49,7 |
| 70 | 411 | 1378 | 138,0 | 49,1 |
| 90 | 110 | 1750 | 291,5 | 49,6 |
| 100 | — | 1970 | — | 49,0 |

C'est le tableau le plus intéressant depuis le début. Avec le serpent, le
nombre de pas par trajet ne bouge pas : autour de 50, qu'il y ait 10 robots ou
une grille complètement pleine. Les destinations atteintes augmentent donc
simplement avec le nombre de robots, sans jamais saturer : même avec 100 robots
sur 100 cases, où plus personne ne pourrait bouger sans loi, le convoi continue
de tourner. Sans loi, c'est l'inverse : rapide quand la grille est vide,
paralysé quand elle est pleine. Les deux courbes se croisent quelque part
entre 30 et 50 robots. Je vais mesurer ça plus finement au prochain pas pour
répondre à la question du sujet.

#### 5. Remplir la grille petit à petit — commit `feat: balayage du nombre de robots et graphiques`

Pour répondre à la question de l'étape 1, je ne pouvais pas me contenter de cinq
lignes de tableau avec une seule graine. J'ai écrit une option qui fait tourner
les deux règles (sans loi et serpent) pour 2, 5, 10, 20… jusqu'à 100 robots,
chaque fois avec cinq graines différentes (67 à 71), et qui fait la moyenne.
Elle dessine aussi deux graphiques.

```
python3 main.py --balayage
```

```
Balayage — grille 10 x 10, 1000 pas, moyenne sur les graines 67 à 71

loi        robots  conflits  destinations  pas/trajet  détour
sans loi        2         9         288.6         6.9    1.02
sans loi        5       140         654.0         7.6    1.12
sans loi       10       631        1127.4         8.8    1.32
sans loi       20      2378        1564.4        12.6    1.90
sans loi       30      4674        1511.4        19.5    2.94
sans loi       40      7057        1172.4        32.8    4.95
sans loi       50      9061         893.4        52.4    7.90
sans loi       60     10614         626.2        84.9   12.96
sans loi       70     11563         413.0       135.6   21.00
sans loi       80     11724         259.2       212.3   32.70
sans loi       90      8141          99.6       340.8   60.98
sans loi      100        29           0.2           —       —

serpent         2         0          39.0        50.1    7.55
serpent         5         0         100.8        48.4    7.49
serpent        10         0         196.6        49.2    7.30
serpent        20         0         391.8        49.3    7.27
serpent        30         0         595.2        48.7    7.25
serpent        40         0         786.6        49.0    7.36
serpent        50         0         978.8        49.3    7.37
serpent        60         0        1196.8        48.5    7.31
serpent        70         0        1384.4        48.9    7.41
serpent        80         0        1588.4        48.7    7.38
serpent        90         0        1772.8        49.1    7.42
serpent       100         0        1968.4        49.1    7.37
```

![Destinations atteintes selon le nombre de robots](captures/etape1_destinations.svg)

![Pas moyen par trajet selon le nombre de robots](captures/etape1_pas_par_trajet.svg)

**Une petite impasse en route.** Dans le premier tableau, la ligne « sans loi,
100 robots » affichait un pas moyen de 0,2. Ça n'a aucun sens : un trajet ne
peut pas durer moins d'un pas. En fait, sur la grille pleine, presque aucun
robot ne termine de trajet (de temps en temps, quatre robots en carré arrivent
à tourner ensemble d'un cran), et je faisais la moyenne de graines où il n'y
avait aucun trajet, comptées comme zéro. J'ai corrigé de deux façons : le pas
moyen est maintenant calculé sur tous les trajets terminés des cinq graines
réunis, et en dessous de cinq trajets terminés, je n'affiche pas de moyenne du
tout (un tiret), parce qu'une moyenne sur un ou deux trajets chanceux ne veut
rien dire.

Les deux graphiques racontent la même histoire que le tableau, mais d'un coup
d'œil. Le serpent est une ligne droite : chaque robot ajouté apporte à peu près
vingt livraisons de plus, parce qu'un trajet prend toujours une cinquantaine de
pas. Sans loi, la courbe monte très vite, plafonne vers 20 ou 30 robots, puis
s'écroule. Les deux se croisent juste avant 50 robots, c'est-à-dire quand la
grille est à moitié pleine.

---

## La question de l'étape 1 : combien coûte la garantie du serpent ?

**Ce que coûte la garantie.** Le serpent ne coûte rien en conflits, il les
supprime tous. Il coûte en temps : un trajet prend en moyenne 49 pas, quelle
que soit la foule, alors qu'un robot seul en mettrait 6 ou 7. Autrement dit,
chaque robot fait environ **7 fois plus de chemin** que nécessaire. Ce chiffre
n'est pas un hasard : un robot qui suit le serpent doit parcourir en moyenne la
moitié du circuit pour tomber sur une destination tirée au hasard, soit à peu
près 50 cases sur ma grille de 100. C'est ce que le cours annonçait quand il
disait qu'un trajet peut coûter jusqu'à un tour complet de la grille.

**Comment ce coût évolue avec le nombre de robots.** C'est là que c'est
intéressant : pour le serpent, il n'évolue pas du tout. Le coût par trajet est
le même avec 2 robots qu'avec 100. Ce qui change, c'est ce à quoi on le
compare. Sans loi, le temps de trajet grimpe avec la foule : 7 pas à 2 robots,
20 à 30 robots, plus de 50 à 50 robots, et des centaines au-delà. Donc le prix
*relatif* de la garantie fond quand la grille se remplit :

- avec peu de robots, la garantie est hors de prix : à 10 robots, on livre
  presque six fois moins (197 contre 1127) ;
- vers 45 à 50 robots (la moitié de la grille), les deux se valent ;
- au-delà, la garantie n'a plus de prix du tout, elle est même rentable : à 90
  robots, le serpent livre 18 fois plus que l'absence de loi, qui est en train
  de s'étouffer dans ses propres embouteillages.

**Il manque quelque chose à cette comparaison.** Jusqu'ici, dans ma
simulation, un conflit ne coûte qu'un pas d'attente. C'est le choix que j'ai
fait dans le protocole, mais dans la réalité, un conflit raté peut être une
vraie collision : un robot abîmé, un colis par terre, une chaîne arrêtée. Et
surtout, sans loi, il n'y a **aucune garantie**. Pour m'en convaincre, j'avais
mis de côté une petite expérience faite plus tôt : j'ai rejoué 10 000 fois le
face-à-face entre les robots 9 et 7, seuls sur la grille. À chaque tentative,
ils ont une chance sur deux de se croiser :

| Ils se sont croisés en… | Part des essais (cumulée) |
|---|---|
| 4 pas ou moins | 50 % |
| 7 pas ou moins | 75 % |
| 10 pas ou moins | 87 % |
| le pire cas observé | 41 pas |

En moyenne, ça leur coûte deux conflits. Ils finissent presque toujours par
passer, mais personne ne peut dire en combien de temps. Le serpent, lui, peut le
dire à l'avance : jamais plus d'un tour de circuit.

**Mon critère.** Je propose de décider avec une seule question : *combien vaut
un conflit, mesuré en livraisons ?* Appelons ce prix C. Sans loi, on livre plus,
mais on paie chaque conflit. La loi vaut son coût dès que ce qu'elle fait
perdre en livraisons est plus petit que ce que coûtent tous les conflits
qu'elle évite.

Pour chaque nombre de robots, je peux calculer le prix de bascule, celui à
partir duquel le serpent devient le meilleur choix :

| Robots | Livraisons perdues avec le serpent | Conflits sans loi | Prix de bascule d'un conflit |
|---|---|---|---|
| 2 | 250 | 9 | 28 livraisons |
| 5 | 553 | 140 | 4 livraisons |
| 10 | 931 | 631 | 1,5 livraison |
| 20 | 1173 | 2378 | 0,5 livraison |
| 30 | 916 | 4674 | 0,2 livraison |
| 40 | 386 | 7057 | 0,05 livraison |
| 50 et plus | aucune | — | toujours rentable |

Je trouve ce critère honnête parce qu'il oblige à dire tout haut ce qu'on pense
d'un conflit. Si un conflit n'est qu'une seconde d'attente (C proche de zéro),
on ne prend le serpent que quand la grille est à moitié pleine. Si un conflit
peut être une collision, même rare, et qu'on l'estime à plus d'une livraison et
demie, le serpent est déjà rentable à 10 robots. Et pour des robots qui ne
doivent jamais se toucher, comme dans un entrepôt avec des humains autour, C est
pratiquement infini : la garantie vaut son prix quel que soit le nombre de
robots.

Ce qui me frappe, c'est que le serpent est une loi très prudente mais très
bête : il fait faire le grand tour à tout le monde, même au robot qui veut aller
sur la case juste à côté. Le cours le dit lui-même : « Mieux : superposer un
réseau de routes ». C'est exactement ce que je vais chercher à l'étape 2 : des
lois qui gardent une bonne partie de la garantie, sans faire payer un
demi-tour de grille à chaque trajet.

---

## Étape 2 : mes propres lois

### Ce que je cherchais

L'étape 1 m'a laissé avec deux extrêmes : aucune règle, qui marche bien tant
qu'il y a de la place et s'étouffe ensuite, et le serpent, qui ne se bloque
jamais mais fait faire le grand tour à tout le monde. Le cours suggère lui-même
la piste : « superposer un réseau de routes ». Je me suis donc demandé ce qu'on
fait dans une vraie ville pour que les voitures ne se rentrent pas dedans sans
pour autant les faire toutes tourner en rond : on crée des **sens uniques**.

J'ai remarqué en relisant l'impasse du petit pas 2 que le pire ennemi des robots
sans loi, c'était le face-à-face : deux robots sur la même rue qui veulent
passer chacun par la case de l'autre. Une rue à sens unique rend ça
impossible, puisque deux robots sur la même rue vont forcément dans le même
sens. Mes deux lois sont deux dosages de cette idée.

### Loi 1 : les sens uniques

**Ce qu'elle interdit.** Chaque ligne et chaque colonne devient une rue à sens
unique, en alternant : les lignes paires vont vers la droite, les impaires vers
la gauche, les colonnes paires montent, les impaires descendent. Sur une case,
un robot ne peut donc aller que dans deux directions au plus (le sens de sa
ligne ou le sens de sa colonne), ou attendre.

Chaque point est une case, et chaque flèche entre deux cases dit dans quel sens
on a le droit de passer :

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

En suivant le bord, on fait le tour de la grille dans le sens des aiguilles
d'une montre : c'est cet anneau qui rend la loi utile (je raconte plus bas
comment je l'ai appris à mes dépens). Et comme il n'y a jamais de flèche dans
les deux sens entre deux cases, aucun face-à-face n'est possible.

**D'où elle vient.** Des plans de ville en damier, comme Manhattan, où les rues
alternent les sens. Elle n'est pas dans le cours.

**Ce qu'elle devrait faire gagner et coûter.** Plus aucun échange de cases n'est
possible, donc plus aucun face-à-face : les conflits qui restent sont seulement
ceux où deux robots arrivent sur le même carrefour, l'un par la ligne et l'autre
par la colonne. Je m'attends donc à beaucoup moins de conflits. Le prix, c'est
le détour : pour aller sur la case juste à gauche quand sa ligne va vers la
droite, un robot doit faire le tour d'un pâté de maisons, soit 3 pas au lieu de
1. Mais en moyenne, sur une grille de 10, je pense que ça ne rallonge pas
beaucoup un trajet, puisque la plupart des rues dans le bon sens sont à une case
de distance. Je m'attends à un léger surcoût quand la grille est vide et à un
gros gain dès qu'il y a de la foule.

### Loi 2 : les lignes à sens unique

**Ce qu'elle interdit.** Seulement la moitié de la loi 1 : les lignes sont à sens
unique, alternées comme avant, mais on peut monter et descendre librement dans
les colonnes. Un robot a donc jusqu'à trois directions possibles.

**D'où elle vient.** De l'idée d'une version plus souple de la loi 1 : c'est un
peu comme les allées d'un entrepôt, à sens unique, avec des passages
transversaux libres.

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

Les lignes gardent leur sens unique, mais les colonnes sont à double sens
(`↕`) : on peut y monter ou descendre partout, et donc s'y retrouver nez à nez.

**Ce qu'elle devrait faire gagner et coûter.** C'est un compromis : moins de
détour que la loi 1, mais les face-à-face restent possibles dans les colonnes.
Je la vois comme un point de mesure entre « pas de loi » et « sens uniques »,
pour voir si c'est la contrainte elle-même qui fait gagner, ou s'il faut aller
jusqu'au bout.

### Comment un robot respecte une loi

Pour le serpent, c'était simple : il n'y a qu'un mouvement permis. Ici, un robot
légal a parfois deux ou trois choix, et il faut qu'il trouve un plus court
chemin *qui respecte la loi*, ce qui n'est plus la distance « à vol d'oiseau ».
J'ai écrit une seule mécanique pour toutes les lois de ce genre : une loi, c'est
la liste des cases où l'on a le droit d'aller depuis chaque case. À partir de
ça, le programme calcule pour chaque destination le nombre de pas légaux depuis
toutes les cases (une fois, puis il le garde en mémoire), et le robot choisit un
mouvement autorisé qui le rapproche. Quand il est coincé, il fait le même pas de
côté qu'à l'étape 1, mais seulement vers une case autorisée : un robot qui
respecte la loi ne remonte jamais une rue à contresens, même pour se décoincer.

### Vérifier que les lois sont utiles — commit `feat: deux lois sociales (sens uniques) et vérification d'utilité`

Le sujet demande de vérifier qu'une loi est utile au sens du cours : depuis
toute case, un robot légal doit pouvoir atteindre toute autre case. Plutôt que
de le dessiner à la main, j'ai écrit une vérification : depuis chaque case, le
programme explore tout ce qu'un robot légal peut atteindre, et s'il manque une
case, il me la donne comme contre-exemple.

**Et ça a servi tout de suite.** Ma première version de la loi 1 faisait
descendre les colonnes paires et monter les impaires. Le vérificateur m'a
répondu :

```
sens uniques  n = 10 : PAS utile, par exemple (9, 9) est inatteignable depuis (0, 0)
```

Je suis allé voir le coin en bas à droite : la dernière ligne va vers la gauche
et la dernière colonne monte. Les deux rues qui touchent ce coin en *partent*,
aucune n'y *arrive*. Un robot pouvait en sortir mais jamais y entrer. Sur le
papier, mon damier avait l'air parfait ; je n'aurais jamais vu ce problème sans
la vérification automatique. La correction : il faut que le tour de la grille
forme un anneau qui tourne dans un seul sens. La première ligne va à droite,
donc la dernière colonne doit descendre, la dernière ligne aller à gauche et la
première colonne monter. J'ai inversé le sens des colonnes et relancé :

```
python3 main.py --verifier
```

```
serpent                n =  2 : utile
serpent                n =  3 : pas de serpent possible (n impair)
...
serpent                n = 10 : utile

sens uniques           n =  2 : utile
sens uniques           n =  3 : PAS utile, par exemple (2, 0) est inatteignable depuis (0, 0)
sens uniques           n =  4 : utile
sens uniques           n =  5 : PAS utile, par exemple (4, 0) est inatteignable depuis (0, 0)
sens uniques           n =  9 : PAS utile, par exemple (8, 0) est inatteignable depuis (0, 0)
sens uniques           n = 10 : utile
sens uniques           n = 11 : PAS utile, par exemple (10, 0) est inatteignable depuis (0, 0)
sens uniques           n = 20 : utile

lignes à sens unique   n =  2 : utile
lignes à sens unique   n =  3 : utile
...
lignes à sens unique   n = 20 : utile
```

![La vérification d'utilité](captures/etape2_verifier.png)

Les sens uniques sont utiles pour toutes les tailles paires, et jamais pour les
impaires. C'est le même problème de coin : avec un nombre impair de lignes, la
première et la dernière ligne vont dans le même sens, et l'anneau ne peut plus
se refermer. Comme le serpent, ma loi 1 a donc besoin d'une grille paire. Les
lignes à sens unique, elles, sont utiles partout, puisqu'on peut toujours
remonter ou redescendre une colonne pour changer de ligne.

### Ce que ça donne

```
python3 main.py --balayage --etape 2
```

```
loi                  robots  conflits  destinations  pas/trajet  détour
sens uniques              2         0         252.2         7.9    1.15
sens uniques              5        21         634.8         7.8    1.18
sens uniques             10       208        1165.6         8.5    1.28
sens uniques             20      1059        1945.2        10.2    1.54
sens uniques             30      2464        2210.6        13.4    2.01
sens uniques             40      4192        1979.0        19.9    2.99
sens uniques             50      5929        1555.8        31.3    4.72
sens uniques             60      7367        1170.2        48.7    7.32
sens uniques             70      8341         776.6        82.3   12.68
sens uniques             80      8292         393.0       165.0   25.28
sens uniques             90      5975         124.2       325.2   51.22
sens uniques            100        25           0.2           —       —

lignes à sens unique      2         3         288.0         6.9    1.02
lignes à sens unique      5        96         700.6         7.1    1.09
lignes à sens unique     10       486        1217.8         8.2    1.23
lignes à sens unique     20      1947        1799.4        11.0    1.65
lignes à sens unique     30      4160        1771.0        16.8    2.53
lignes à sens unique     40      6327        1239.2        31.1    4.69
lignes à sens unique     50      7949         905.0        51.2    7.74
lignes à sens unique     60      9140         640.0        79.3   12.16
lignes à sens unique     70     10112         434.8       122.7   18.87
lignes à sens unique     80      9480         255.6       209.1   33.35
lignes à sens unique     90      6600         103.2       331.8   53.48
lignes à sens unique    100        29           0.0           —       —
```

(la commande affiche aussi les lignes « sans loi » et « serpent », identiques à
l'étape 1)

![Destinations atteintes, les quatre règles](captures/etape2_destinations.svg)

![Pas moyen par trajet, les quatre règles](captures/etape2_pas_par_trajet.svg)

### Comparaison avec l'étape 1

**Les sens uniques sont la meilleure règle sur presque toute la plage.** À 30
robots, ils livrent 2211 destinations, contre 1511 sans loi : 46 % de plus. Ils
divisent les conflits par trois à 10 robots (208 contre 631) et par deux à 30.
Et ils ne coûtent presque rien quand la grille est vide : avec 2 robots, un
trajet prend 7,9 pas au lieu de 6,9, c'est le petit tour de pâté de maisons que
j'avais prévu. Ce qui m'a le plus surpris, c'est qu'à partir de 10 robots, les
trajets sont *plus courts* qu'en l'absence de loi, alors que la loi interdit la
moitié des mouvements. Interdire des choses fait aller plus vite : les robots
perdent moins de temps à se gêner qu'ils n'en perdent à contourner.

**Les lignes à sens unique font un peu mieux que rien, sans plus.** Environ
15 % de livraisons en plus à 20 robots, et des conflits en baisse d'un sixième
environ. Ma demi-mesure ne fonctionne qu'à moitié : les face-à-face qui restent
dans les colonnes suffisent à recréer des embouteillages, et dès 50 robots,
elle se comporte exactement comme l'absence de loi. C'est une réponse claire à
ma question : c'est bien en supprimant *tous* les face-à-face qu'on gagne
vraiment.

**Aucune de mes lois ne sauve la grille pleine.** Au-delà de 60 robots, le
serpent reste le seul à tenir. Avec les sens uniques, un robot doit encore
attendre quand la case devant lui est prise, et quand la grille est presque
pleine, ces attentes se propagent de proche en proche jusqu'à figer des
quartiers entiers ; avec le serpent, personne n'attend jamais, tout le monde
avance ensemble. Le point de
bascule où le serpent devient la meilleure règle passe de 50 robots (contre
l'absence de loi) à 60 robots (contre les sens uniques).

**Ce que je retiens.** Il n'y a pas de loi qui gagne partout. Si je devais
choisir, je prendrais les sens uniques tant que la grille est remplie à moins
de 60 %, et le serpent au-delà. Et en reprenant le critère de l'étape 1 : les
sens uniques ne coûtent presque rien en livraisons, et ils divisent les
conflits par deux ou trois. Avec eux, la question « combien vaut un conflit ? »
se pose beaucoup moins : on gagne sur les deux tableaux à la fois, sauf quand
la grille est presque pleine.

---

## Étape 3 : modifier l'environnement

### Ce que j'ai choisi de tester, et pourquoi

Je travaille seul, donc je dois appliquer au moins deux des quatre
modifications. J'ai choisi **les tricheurs** et **la taille**.

Les tricheurs, parce que c'est la question que je me pose depuis que j'ai écrit
le serpent : sa garantie repose entièrement sur le fait que *tout le monde* la
respecte. Le convoi n'avance d'un seul bloc que si personne ne s'arrête. Que se
passe-t-il si un seul robot décide de couper ? Et mes sens uniques, qui ont
l'air plus souples, résistent-ils mieux ? Une loi sociale ne vaut que si les
agents la suivent : c'est le cœur du cours, et je voulais le mesurer.

La taille, parce qu'à l'étape 1 j'ai expliqué le coût du serpent par le fait
qu'un robot doit parcourir en moyenne la moitié de la grille, mais je ne l'ai
vérifié que sur une seule grille. Faire varier la taille
est le seul moyen de voir si cette explication tient. Et c'est aussi une bonne
façon de savoir si mes conclusions sur une grille de 10 resteraient vraies dans
un entrepôt plus grand.

J'ai écarté la densité, parce que je l'ai déjà fait varier de 2 à 100 robots
aux étapes 1 et 2 : ce serait refaire le même travail. J'ai écarté les
obstacles, non pas parce que c'est inintéressant, mais parce que mes deux
modifications me semblaient poser des questions plus directes sur ce que j'ai
déjà mesuré.

Tout ce qui ne change pas reste comme dans le protocole : 1000 pas par
simulation, la même règle de conflit, et la moyenne sur les graines 67 à 71.

### Modification 1 : les tricheurs

#### Comment je vais m'y prendre

Une part des robots, tirée au hasard au départ, ignore la loi. Un tricheur se
comporte exactement comme un robot sans loi : il prend un plus court chemin,
et fait un pas de côté quand il est coincé (sans ce pas de côté, je sais depuis
l'étape 1 qu'il finirait bloqué pour toujours, et ce ne serait plus un
tricheur, juste un obstacle). Les robots honnêtes, eux, continuent de respecter
la loi. L'arbitre ne change pas : même un tricheur ne peut pas entrer dans une
case occupée, il y a toujours des conflits, jamais de collision.

Je ferai varier la part de tricheurs : 0 %, 10 %, 20 %, 30 %, 50 % et 100 %,
pour le serpent et pour les sens uniques. Je prends deux densités : 30 robots,
là où les sens uniques étaient les meilleurs, et 70 robots, là où le serpent
était le meilleur. Je mesurerai les conflits, les destinations atteintes, et
surtout le pas moyen par trajet **séparément pour les honnêtes et pour les
tricheurs**, pour savoir à qui la triche profite.

Une précision pour le serpent : un robot honnête doit toujours avancer, mais si
un tricheur est arrêté sur sa case suivante, il ne peut pas. Il attend alors
sur place, et c'est là que la garantie se brise.

#### Ce que je pense qu'il va se passer (écrit avant de coder)

**Pour le serpent, je pense que même un petit nombre de tricheurs va faire très
mal.** Le serpent n'avait aucune marge : avec 0 conflit et tout le monde qui
avance ensemble, le moindre robot arrêté au milieu du circuit bloque celui qui
le suit, qui bloque le suivant, et ainsi de suite. À 70 robots, la file derrière
un tricheur arrêté peut être très longue. Je m'attends à voir apparaître des
conflits dès 10 % de tricheurs, et à ce que les destinations atteintes chutent
nettement, peut-être d'un tiers dès 10 %.

**Je pense que la triche va payer pour le tricheur, du moins au début.** Un
tricheur prend un plus court chemin d'environ 7 pas pendant que les honnêtes
font leurs 50 pas de serpent. Tant qu'ils sont peu nombreux, les tricheurs
devraient donc faire beaucoup plus de livraisons chacun que les honnêtes. C'est
exactement la situation du dilemme du prisonnier de la partie 1 : chacun a
intérêt à trahir, mais si tout le monde trahit, on retombe sur l'absence de
loi, qui à 70 robots est bien pire pour tout le monde.

**Pour les sens uniques, je pense que la dégradation sera plus douce.** Un
honnête qui tombe sur un tricheur à contresens peut se retrouver nez à nez avec
lui, mais il a souvent une deuxième direction possible et un pas de côté légal.
Il n'y a pas de convoi qui se bloque d'un coup. Je m'attends à ce que l'avantage
des sens uniques fonde à peu près proportionnellement à la part de tricheurs :
à 50 % de tricheurs, à 30 robots, il devrait en rester la moitié environ.

**À 100 % de tricheurs, les deux lois doivent donner exactement les mêmes
chiffres que l'absence de loi**, puisque plus personne ne la respecte. C'est ce
qui me servira de vérification que mon code fait bien ce que je crois.

#### Ce qui s'est vraiment passé — commit `feat: étape 3, les tricheurs`

```
python3 main.py --experience tricheurs
```

```
Tricheurs — grille 10 x 10, 1000 pas, moyenne sur les graines 67 à 71

loi           robots tricheurs  conflits  destinations  pas/trajet  honnêtes  tricheurs
serpent           30       0%         0         595.2        48.7      48.7          —
serpent           30      10%       792         721.0        40.2      52.6       13.1
serpent           30      20%      1527         827.6        35.2      54.9       14.6
serpent           30      30%      2139         952.2        30.4      57.2       14.7
serpent           30      50%      3192        1134.8        25.7      61.2       16.4
serpent           30     100%      4674        1511.4        19.5         —       19.5

serpent           70       0%         0        1384.4        48.9      48.9          —
serpent           70      10%      2588         894.2        73.9      78.5       48.5
serpent           70      20%      4251         641.2        97.0     105.8       72.3
serpent           70      30%      5475         490.6       122.8     138.5       95.7
serpent           70      50%      7515         372.6       151.5     185.0      126.3
serpent           70     100%     11563         413.0       135.6         —      135.6

sens uniques      30       0%      2464        2210.6        13.4      13.4          —
sens uniques      30      10%      2822        1974.8        15.0      14.9       16.0
sens uniques      30      20%      3168        1762.6        16.8      16.6       17.4
sens uniques      30      30%      3458        1584.4        18.6      18.7       18.5
sens uniques      30      50%      3858        1432.4        20.4      21.7       19.3
sens uniques      30     100%      4674        1511.4        19.5         —       19.5

sens uniques      70       0%      8341         776.6        82.3      82.3          —
sens uniques      70      10%      8463         629.8        97.1      97.5       94.0
sens uniques      70      20%      8559         540.4       110.0     110.2      109.4
sens uniques      70      30%      8676         446.8       132.6     137.3      122.7
sens uniques      70      50%      9179         393.0       143.5     159.8      131.3
sens uniques      70     100%     11563         413.0       135.6         —      135.6
```

(« honnêtes » et « tricheurs » : le pas moyen par trajet de chaque groupe)

![Destinations atteintes selon la part de tricheurs](captures/etape3_tricheurs.svg)

Avant de regarder quoi que ce soit d'autre, j'ai vérifié mes deux repères. Avec
0 % de tricheurs, je retrouve au dixième près les chiffres de l'étape 2 (595,2,
1384,4, 2210,6 et 776,6). Avec 100 % de tricheurs, je retrouve exactement
l'absence de loi de l'étape 1 (1511,4 et 413,0). Pour que ce soit exact et pas
seulement « à peu près », j'ai fait tirer les tricheurs avec un hasard à part :
sinon, le simple fait de choisir les tricheurs aurait décalé tous les tirages
suivants, et j'aurais comparé deux simulations différentes.

Pour avoir aussi une vue d'une seule simulation, on peut lancer par exemple :

```
python3 main.py --seed 67 --pas 1000 --loi serpent --robots 70 --tricheurs 0.1
```

```
Honnêtes                : 796 destinations, 75.1 pas par trajet
Tricheurs               : 126 destinations, 51.5 pas par trajet
```

#### Ce que j'avais prédit, et où je me suis trompé

**« Même 10 % de tricheurs vont faire très mal au serpent » : vrai à 70 robots,
faux à 30.** À 70 robots, c'est exactement ce que j'avais imaginé : avec 10 %
de tricheurs, les livraisons passent de 1384 à 894, soit 35 % de moins. J'avais
parié sur un tiers, c'est presque ça. Il y a 21 000 blocages dans une seule
simulation : chaque tricheur arrêté immobilise toute la file du serpent derrière
lui. Mais à 30 robots, c'est l'inverse : plus il y a de tricheurs, plus on
livre ! Avec 10 % de tricheurs, on passe de 595 à 721 livraisons. Je n'avais
pensé qu'au convoi qui se bloque, et j'avais oublié l'autre moitié de
l'histoire : à 30 robots, l'absence de loi était déjà bien meilleure que le
serpent (étape 1). Chaque tricheur, c'est donc un robot qui fait des trajets
de 13 pas au lieu de 50. Les honnêtes y perdent un peu (52,6 pas au lieu de
48,7), mais les tricheurs gagnent beaucoup plus. Le serpent était tellement
lent à cette densité que le saboter améliore le système.

**« La triche paie pour le tricheur » : vrai pour le serpent, et c'est bien un
dilemme du prisonnier.** Avec le serpent, un tricheur met toujours moins de
temps qu'un honnête : 13 pas contre 53 à 30 robots, 48 contre 78 à 70 robots.
Et chaque tricheur de plus fait payer les honnêtes : à 70 robots, leur trajet
passe de 49 pas à 78, puis 106, puis 185 pas avec la moitié de tricheurs. Mais
si tout le monde triche, on tombe à 413 livraisons, contre 1384 si tout le
monde respecte la loi. C'est exactement le dilemme de la partie 1 : trahir est
toujours plus intéressant pour soi, et tout le monde y perd quand tout le monde
trahit.

**« Les sens uniques se dégradent plus doucement » : vrai au début, faux à la
fin.** Jusqu'à 30 % de tricheurs, c'est à peu près ce que j'attendais : chaque
tranche de 10 % de tricheurs coûte environ 10 % de livraisons (2211, 1975, 1763,
1584). Mais j'avais prédit qu'à 50 % de tricheurs, il resterait la moitié de
l'avantage des sens uniques. Il n'en reste rien : avec 1432 livraisons, on fait
*moins bien* que si personne ne respectait la loi (1511).

**Ce que je n'avais pas vu du tout : avec les sens uniques, tricher ne paie pas
vraiment.** Avec 10 % de tricheurs à 30 robots, les tricheurs mettent 16 pas
par trajet, et les honnêtes 14,9. Un tricheur qui coupe à contresens tombe nez
à nez avec les honnêtes qui arrivent en face, et il perd plus de temps qu'il
n'en gagne. Ce n'est qu'à partir de la moitié de tricheurs que la triche
devient un peu rentable. Les sens uniques se défendent donc tout seuls contre
une petite part de tricheurs : la loi n'a pas besoin de gendarme, parce que
désobéir n'est pas intéressant. Le serpent, lui, récompense le tricheur.

**Mon pari sur les 100 % de tricheurs : vrai, exactement.** C'était la
vérification que mon code faisait bien ce que je croyais, et elle passe.

#### Ce que j'en retiens

Le résultat qui me marque le plus, c'est que **le mélange est pire que les deux
extrêmes**. À 70 robots avec le serpent, la moitié de tricheurs donne 373
livraisons, moins que les 413 où personne ne respecte rien. À 30 robots avec les
sens uniques, la moitié de tricheurs donne 1432, moins que 1511. Quand la moitié
des robots suit une règle et l'autre moitié une autre, les honnêtes s'interdisent
des mouvements qui les sauveraient, et les tricheurs foncent à contresens dans
des rues organisées pour aller dans l'autre sens. Personne n'est dans un monde
cohérent.

Ça change ma réponse à l'étape 1. Le serpent garantit l'absence de collision,
mais seulement si *tous* les robots le respectent, et il donne à chacun une
bonne raison de ne pas le faire. Si je ne peux pas être sûr que tous les robots
obéissent (des robots de plusieurs fabricants, un robot en panne qui s'arrête au
milieu du circuit), une loi plus souple comme les sens uniques est plus sûre :
elle perd moins quand quelques-uns désobéissent, et elle ne récompense pas ceux
qui le font.

### Modification 2 : la taille de la grille

#### Comment je vais m'y prendre

Je fais varier la taille de la grille en gardant la même densité : 30 % des
cases occupées, là encore la zone où les sens uniques étaient les meilleurs.
Je prends seulement des tailles paires, puisque le serpent et les sens uniques
en ont besoin : 4, 6, 8, 10, 14 et 20, soit de 5 à 120 robots. Je compare les
quatre règles.

Comme les trajets sont plus longs sur une grande grille, comparer le nombre de
destinations atteintes d'une taille à l'autre n'aurait pas beaucoup de sens.
Je regarderai donc surtout le **détour** (pas faits divisés par le plus court
chemin), qui ne dépend pas de la longueur des trajets, et le nombre de
destinations atteintes par robot.

#### Ce que je pense qu'il va se passer (écrit avant de coder)

**Le détour du serpent devrait grandir avec la taille.** Un trajet de serpent
coûte environ la moitié du circuit, donc la moitié du nombre de cases : quand
je double le côté de la grille, il y a quatre fois plus de cases, et le trajet
de serpent devient quatre fois plus long. Un plus court chemin, lui, ne devient
que deux fois plus long. Le détour devrait donc doubler quand le côté double :
environ 3 pour une grille de 4, 7 ou 8 pour une grille de 10 (ce que j'ai déjà
mesuré), et environ 15 pour une grille de 20. Plus la grille est grande, plus
le serpent devient absurde.

**Le détour sans loi devrait rester à peu près le même, quelle que soit la
taille.** À densité égale, un robot croise à peu près autant d'autres robots par
pas, que la grille soit petite ou grande. Je m'attends quand même à ce que les
toutes petites grilles soient pires : sur une grille de 4, avec 5 robots, il n'y
a presque pas de place pour faire un pas de côté, et les bords gênent beaucoup.

**Le surcoût des sens uniques devrait diminuer avec la taille.** Le détour imposé
par un sens unique, c'est au pire un tour de pâté de maisons, quelques pas en
plus, quelle que soit la taille de la grille. Sur une grande grille, où les
trajets sont longs, ces quelques pas pèsent de moins en moins. Sur une petite
grille de 4, au contraire, ils pourraient coûter cher, au point que les sens
uniques fassent moins bien que l'absence de loi.

**En résumé, je parie que plus la grille est grande, plus l'écart se creuse en
faveur des sens uniques, et plus le serpent est disqualifié.** Si c'est vrai, la
conclusion de l'étape 1 (« le serpent vaut son coût quand la grille est à moitié
pleine ») ne serait vraie que pour les petites grilles.
