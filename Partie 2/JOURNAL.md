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
