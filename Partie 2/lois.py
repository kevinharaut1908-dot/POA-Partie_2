
def construire_serpent(n):
    # Renvoie la liste des cases du serpent dans l'ordre : un circuit fermé qui passe une fois par chaque case
    # Ligne 0 de gauche à droite, puis zigzag sur les colonnes 1 à n-1, puis retour par la colonne 0 en montant
    if n % 2 == 1:
        raise ValueError(f"pas de serpent fermé sur une grille {n} x {n} : il faut n pair")

    ordre = [(0, c) for c in range(n)]
    for l in range(1, n):
        colonnes = range(n - 1, 0, -1) if l % 2 == 1 else range(1, n)
        ordre += [(l, c) for c in colonnes]
    ordre += [(l, 0) for l in range(n - 1, 0, -1)]
    return ordre


def loi_serpent(n):
    # Chaque robot avance toujours sur la case suivante du circuit
    ordre = construire_serpent(n)
    suivant = {case: ordre[(i + 1) % len(ordre)] for i, case in enumerate(ordre)}

    def proposer_serpent(grille, robot):
        return suivant[robot.position]

    return proposer_serpent

