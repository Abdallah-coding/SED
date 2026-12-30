"""Expériences du sujet 2. À lancer depuis la racine avec python experiences.py."""

import csv
import math
from pathlib import Path
from statistics import mean

from src.simulateur import Protocole, simuler


RACINE = Path(__file__).resolve().parent
SCENARIOS = [
    ("A", 2, 1, 1.0, "#2166ac"),
    ("B", 3, 1, 1.0, "#b2182b"),
    ("C", 3, 4, 1.0, "#238443"),
    ("D", 3, 4, 1.5, "#762a83"),
]
FRACTIONS = (0.20, 0.40, 0.60, 0.75, 0.85, 0.92, 0.97, 1.05, 1.15)
REPETITIONS = 3
CHAUFFE = 2000
HORIZON = 12000


def estimer_capacite(n, k, mu, numero):
    """Débit de sortie sous forte charge, utilisé comme seuil expérimental."""
    protocole = (5000, 30000)
    debits = []
    for r in range(REPETITIONS):
        resultat = simuler(
            n, k, 2 * mu, mu,
            protocole=Protocole(*protocole, graine=10000 + 100 * numero + r),
        )
        debits.append(resultat.sorties_observees / (protocole[1] - protocole[0]))
    return mean(debits)


def enregistrer_csv(chemin, lignes):
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=list(lignes[0]))
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def produire_figure(lignes, seuils, mesure, nom, titre):
    """Créer une figure SVG et son équivalent LaTeX à partir des mêmes données."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter

    fig, ax = plt.subplots(figsize=(8, 4.7))
    for nom_s, n, k, mu, couleur in SCENARIOS:
        points = [l for l in lignes if l["scenario"] == nom_s]
        ax.plot(
            [l["lambda"] for l in points], [l[mesure] for l in points],
            marker="o", markersize=4, color=couleur, label=f"{nom_s} : N={n}, K={k}, μ={mu:g}",
        )
        ax.axvline(seuils[nom_s], color=couleur, linestyle="--", alpha=0.55)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.set_xlabel("Taux d’arrivée λ")
    ax.set_ylabel(titre + " (échelle logarithmique)")
    ax.grid(True, which="both", alpha=0.22)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    dossier = RACINE / "report" / "figures"
    dossier.mkdir(parents=True, exist_ok=True)
    fig.savefig(dossier / (nom + ".svg"), metadata={"Date": None})
    plt.close(fig)

    # Dessin LaTeX autonome, sans conversion d'image ni programme externe.
    xmax = max(l["lambda"] for l in lignes) * 1.04
    valeurs = [l[mesure] for l in lignes if l[mesure] > 0]
    ymin = 10 ** math.floor(math.log10(min(valeurs)))
    ymax = 10 ** math.ceil(math.log10(max(valeurs)))
    if ymin == ymax:
        ymax *= 10
    def x(v):
        return 16 + 108 * v / xmax
    def y(v):
        return 12 + 44 * math.log10(max(v, ymin) / ymin) / math.log10(ymax / ymin)
    lignes_tex = [
        r"\begingroup\setlength{\unitlength}{1mm}",
        r"\begin{picture}(142,70)",
        r"\put(16,12){\line(1,0){108}}",
        r"\put(16,12){\line(0,1){44}}",
        r"\put(70,1){\makebox(0,0){Taux $\lambda$}}",
        r"\put(2,34){\makebox(0,0){$\log$}}",
    ]
    for j in range(6):
        val = xmax * j / 5
        lignes_tex.append(f"\\put({x(val):.2f},12){{\\line(0,-1){{1}}}}")
        lignes_tex.append(f"\\put({x(val):.2f},9){{\\makebox(0,0){{\\scriptsize {val:.2f}}}}}")
    for puissance in range(round(math.log10(ymin)), round(math.log10(ymax)) + 1):
        val = 10 ** puissance
        yy = y(val)
        lignes_tex.append(f"\\put(16,{yy:.2f}){{\\line(-1,0){{1}}}}")
        lignes_tex.append(f"\\put(12,{yy:.2f}){{\\makebox(0,0)[r]{{\\scriptsize {val:g}}}}}")
    for index, (nom_s, n, k, mu, couleur) in enumerate(SCENARIOS):
        lignes_tex.append(r"\begingroup\color[HTML]{" + couleur[1:] + "}")
        xx = x(seuils[nom_s])
        for yy in range(12, 55, 3):
            lignes_tex.append(f"\\put({xx:.2f},{yy}){{\\line(0,1){{1.5}}}}")
        points = [(x(l["lambda"]), y(l[mesure])) for l in lignes
                  if l["scenario"] == nom_s and l[mesure] > 0]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            lignes_tex.append(
                f"\\qbezier({x1:.2f},{y1:.2f})"
                f"({(x1+x2)/2:.2f},{(y1+y2)/2:.2f})({x2:.2f},{y2:.2f})"
            )
        for xx, yy in points:
            lignes_tex.append(f"\\put({xx:.2f},{yy:.2f}){{\\circle*{{1.1}}}}")
        lx = 16 + (index % 2) * 58
        ly = 66 - (index // 2) * 4
        lignes_tex.append(f"\\put({lx},{ly}){{\\makebox(0,0)[l]{{\\scriptsize {nom_s} : $N={n}, K={k}, \\mu={mu:g}$}}}}")
        lignes_tex.append(r"\endgroup")
    lignes_tex.extend([r"\end{picture}", r"\endgroup"])
    (dossier / (nom + ".tex")).write_text("\n".join(lignes_tex) + "\n", encoding="utf-8")


def main():
    dossier = RACINE / "results"
    dossier.mkdir(exist_ok=True)
    seuils = {}
    lignes = []
    for numero, (nom_s, n, k, mu, _) in enumerate(SCENARIOS):
        seuil = estimer_capacite(n, k, mu, numero)
        seuils[nom_s] = seuil
        print(f"{nom_s} : seuil estimé {seuil:.4f}", flush=True)
        for j, fraction in enumerate(FRACTIONS):
            taux = fraction * seuil
            resultats = []
            for r in range(REPETITIONS):
                resultats.append(simuler(
                    n, k, taux, mu,
                    protocole=Protocole(CHAUFFE, HORIZON, 20000 + 1000 * numero + 10 * j + r),
                ))
            sejours = [r.temps_sejour_moyen for r in resultats if r.temps_sejour_moyen is not None]
            lignes.append({
                "scenario": nom_s, "N": n, "K": k, "mu": mu, "lambda": taux,
                "seuil_estime": seuil,
                "nombre_moyen": mean(r.nombre_moyen for r in resultats),
                "sejour_moyen": mean(sejours) if sejours else None,
                "clients_restants": mean(r.clients_restants for r in resultats),
            })
    enregistrer_csv(dossier / "mesures.csv", lignes)
    produire_figure(lignes, seuils, "nombre_moyen", "nombre_moyen", "Nombre moyen de clients")
    produire_figure(lignes, seuils, "sejour_moyen", "sejour_moyen", "Temps moyen de séjour")


if __name__ == "__main__":
    main()
