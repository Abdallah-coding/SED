# Projet CC2 — Modèles stochastiques et simulation

Projet individuel sur la simulation à événements discrets d'un système de files d'attente en tandem (sujet initial du groupe 2, année 2026–2027).

## Objectifs

- Programmer un simulateur paramétré par le nombre de files `N`, la capacité `K`, le taux d'arrivée `lambda` et le taux de service `mu`.
- Étudier le nombre moyen de clients dans le système et le temps moyen de séjour.
- Tracer ces mesures selon les paramètres demandés et commenter la limite de stabilité observée.
- Présenter le modèle, la méthode de simulation et les résultats dans un rapport LaTeX.

## Organisation

```text
docs/       Modèle et décisions de conception
src/        Simulateur Python
report/     Rapport LaTeX et figures
results/    Résultats produits par les expériences
```

Les règles du système sont décrites dans [`docs/modele.md`](docs/modele.md). Le guide de révision détaillé se trouve dans [`docs/guide_revision_pas_a_pas.md`](docs/guide_revision_pas_a_pas.md). Le simulateur est écrit dans [`src/simulateur.py`](src/simulateur.py). Les expériences, les graphiques et le rapport seront complétés progressivement.

## Environnement

Le simulateur utilise Python 3.10 ou plus récent et sa bibliothèque standard. Le rapport est rédigé en LaTeX.

Exemple d’utilisation depuis la racine du dépôt

```python
from src.simulateur import Protocole, simuler

resultat = simuler(3, 2, 0.4, 1.0, protocole=Protocole(100, 1000, 42))
print(resultat)
```

Les valeurs de cet exemple sont illustratives. Les paramètres du protocole sont la fin de chauffe, la fin de simulation et la graine aléatoire.

