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

Les règles du système sont décrites dans [`docs/modele.md`](docs/modele.md). Le simulateur et le rapport seront complétés progressivement, avec un commit Git distinct pour chaque étape importante.

## Environnement

Python 3 est utilisé pour le simulateur. Les dépendances seront précisées dans `requirements.txt` au fur et à mesure. Le rapport est rédigé en LaTeX.


