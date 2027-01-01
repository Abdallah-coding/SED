# Réécrire le simulateur au TD

Depuis la racine du dépôt, après installation de matplotlib avec `python -m pip install -r requirements.txt` :

```bash
cd td
python simulateur_td.py
python figures.py
```

Le premier programme utilise uniquement Python. Le second enregistre `courbes_td.png` dans le dossier courant puis affiche les deux courbes.

## 1. Dessiner l'état du système

Exemple avec N = 3 et K = 1. Si `files = [4, 1, 1]`, il y a six clients au total. Le premier poste a trois clients en attente et un en tête. Le poste 0 est de capacité infinie. Ailleurs, le client en service ou bloqué occupe une des K places.

- `fins[i]` donne la date de fin du service en cours. L'infini permet de prendre le minimum sans filtrer les postes inactifs.
- `bloque[i]` signifie que le service est terminé et que le transfert reste à faire. Si une place existe, le transfert a lieu au même instant.
- `dates` conserve les dates d'entrée dans le système. Chaque poste sert dans l'ordre FIFO et tous suivent le même chemin. Aucun dépassement n'est possible. On ajoute à droite avec `append` et on retire la plus ancienne date avec `popleft` uniquement à la sortie définitive.

## 2. Reconstruire la boucle

1. **Avancer.** Prendre le minimum entre prochaine arrivée, première fin de service et horizon T. Avant de modifier les files, ajouter le nombre présent multiplié par le temps écoulé. Six clients pendant deux unités ajoutent 12 à l'aire. À T on arrête.
2. **Traiter.** Une arrivée ajoute un client et programme la suivante. Une fin annule sa date. Au dernier poste, compter la sortie et son séjour. Ailleurs, marquer le client prêt à avancer.
3. **Transférer.** Parcourir de N−2 à 0. Si les deux premiers clients sont bloqués et que le dernier sort, les effectifs passent de [4,1,1] à [4,1,0], puis [4,0,1], puis [3,1,1]. Tout se passe à la même date.
4. **Démarrer.** Pour chaque poste occupé, sans transfert en attente et sans fin prévue, tirer une durée exponentielle de taux mu et l'ajouter à t. Le taux lam sert aux interarrivées.

À la fin, diviser l'aire par T. Pour le séjour, diviser la somme des séjours par le nombre de sorties. Sans sortie, le séjour moyen est indéfini (`None`). On suppose N et K entiers positifs, lam, mu et T strictement positifs.

## 3. Refaire les figures

Commencer avec un seul triplet (N, K, mu). Faire varier lam de 0,10 à 1,30 par pas de 0,05. À chaque appel, ranger les deux résultats dans deux listes. Tracer chaque liste en fonction des mêmes taux. Ensuite entourer ce travail d'une boucle sur les quatre cas en réinitialisant les listes pour chaque cas.

La graine fixe rend le tracé reproductible. L'échelle logarithmique permet de lire les petites et grandes valeurs ensemble. Repérer où les courbes montent brutalement. Pour vérifier une accumulation, augmenter T et comparer les moyennes au même taux. Une seule courbe à horizon fini ne donne pas un seuil exact. Le rapport estime ce seuil par le débit sous forte charge.

## 4. Exercice oral

Limiter la première file à cinq places. Tester `files[0] < 5` avant de modifier l'effectif et les dates. Compter les refus dans le cas contraire. Programmer la prochaine arrivée dans les deux cas. Vérifier après chaque tour que `sum(files) == len(dates)`.
