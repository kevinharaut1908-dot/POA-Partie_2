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
