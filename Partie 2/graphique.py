
# Une couleur par loi, toujours la même d'un graphique à l'autre
COULEURS = {"sans loi": "#2a78d6", "serpent": "#eb6834", "sens uniques": "#1baf7a", "lignes à sens unique": "#eda100"}
AUTRES_COULEURS = ["#1baf7a", "#eda100", "#e87ba4", "#008300"]


def couleur(nom, i):
    # La couleur suit la loi (le début du nom, avant la virgule), pas la position de la série
    return COULEURS.get(nom.split(",")[0], AUTRES_COULEURS[i % len(AUTRES_COULEURS)])


def tirets(nom):
    # Pour distinguer deux séries d'une même loi : celle à 70 robots est en pointillés
    return ' stroke-dasharray="7 5"' if nom.endswith("70 robots") else ""


def graduation(maximum):
    # Un pas de graduation « rond » pour avoir environ 5 traits sur l'axe vertical
    brut = maximum / 5
    puissance = 10 ** (len(str(int(brut))) - 1)
    for facteur in (1, 2, 5, 10):
        if brut <= facteur * puissance:
            return facteur * puissance
    return 10 * puissance


def ecrire_courbes(abscisses, series, chemin, titre, axe_x, axe_y):
    # series : nom -> liste de valeurs (une par abscisse). Écrit un graphique SVG avec une courbe par série
    largeur, hauteur = 760, 420
    # La marge de droite s'adapte au nom le plus long de la légende
    marge_g, marge_h, marge_b = 70, 50, 55
    marge_d = 70 + 8 * max(len(nom) for nom in series)
    zone_l = largeur - marge_g - marge_d
    zone_h = hauteur - marge_h - marge_b

    # Une valeur None n'est pas dessinée (par exemple un pas moyen quand aucun trajet n'est terminé)
    plus_grand = max(v for valeurs in series.values() for v in valeurs if v is not None) or 1
    pas_y = graduation(plus_grand)
    max_y = pas_y * (int(plus_grand / pas_y) + 1)
    min_x, max_x = min(abscisses), max(abscisses)

    def x(v):
        # L'axe horizontal commence à la première abscisse
        return marge_g + zone_l * (v - min_x) / (max_x - min_x)

    def y(v):
        return marge_h + zone_h * (1 - v / max_y)

    encre, encre_douce, grille = "#2b2b29", "#6b6a63", "#e6e5e0"
    lignes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" '
        f'viewBox="0 0 {largeur} {hauteur}" font-family="sans-serif" font-size="13">',
        f'<rect width="{largeur}" height="{hauteur}" fill="#fcfcfb"/>',
        f'<text x="{marge_g}" y="26" font-size="16" fill="{encre}">{titre}</text>',
    ]

    # Grille horizontale et graduations
    v = 0
    while v <= max_y:
        lignes.append(f'<line x1="{marge_g}" y1="{y(v):.1f}" x2="{marge_g + zone_l}" y2="{y(v):.1f}" stroke="{grille}"/>')
        lignes.append(f'<text x="{marge_g - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="{encre_douce}">{v:g}</text>')
        v += pas_y
    for a in abscisses:
        lignes.append(f'<text x="{x(a):.1f}" y="{marge_h + zone_h + 18}" text-anchor="middle" fill="{encre_douce}">{a}</text>')
    lignes.append(f'<line x1="{marge_g}" y1="{marge_h + zone_h}" x2="{marge_g + zone_l}" y2="{marge_h + zone_h}" stroke="{encre_douce}"/>')
    lignes.append(f'<text x="{marge_g + zone_l / 2}" y="{hauteur - 12}" text-anchor="middle" fill="{encre}">{axe_x}</text>')
    lignes.append(f'<text x="18" y="{marge_h + zone_h / 2}" text-anchor="middle" fill="{encre}" '
                  f'transform="rotate(-90 18 {marge_h + zone_h / 2})">{axe_y}</text>')

    # Une courbe par série, avec des points, et une légende à droite
    for i, (nom, valeurs) in enumerate(series.items()):
        c = couleur(nom, i)
        couples = [(a, v) for a, v in zip(abscisses, valeurs) if v is not None]
        points = " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v in couples)
        lignes.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="2"{tirets(nom)}/>')
        for a, v in couples:
            lignes.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="4" fill="{c}" stroke="#fcfcfb" stroke-width="2">'
                          f'<title>{nom}, {a} : {v:.1f}</title></circle>')
        x_leg, y_leg = marge_g + zone_l + 24, marge_h + 10 + i * 24
        lignes.append(f'<line x1="{x_leg}" y1="{y_leg}" x2="{x_leg + 22}" y2="{y_leg}" stroke="{c}" stroke-width="3"{tirets(nom)}/>')
        lignes.append(f'<text x="{x_leg + 30}" y="{y_leg + 4}" fill="{encre}">{nom}</text>')

    lignes.append("</svg>")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(lignes))
