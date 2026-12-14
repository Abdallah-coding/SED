# Première version du pseudo-code

Ce document traduit les règles du modèle en étapes de simulation. Il sert de plan pour l'implémentation Python ; la condition d'arrêt et les mesures expérimentales seront précisées séparément.

## État du simulateur

- `t` : heure simulée actuelle.
- `Q[i]` : clients présents dans la file `i`, dans l'ordre FIFO. Chaque client conserve son heure d'arrivée dans le système.
- `etat[i]` : état du serveur `i` (`LIBRE`, `EN_SERVICE` ou `BLOQUE`).
- `fin_service[i]` : heure de fin du service en cours, seulement si le serveur `i` est `EN_SERVICE`.
- `prochaine_arrivee` : heure de la prochaine arrivée extérieure.

La capacité vaut l'infini pour `Q[1]` et `K` pour les autres files. Un client bloqué reste dans sa file et compte dans sa capacité. Un serveur bloqué n'a pas de fin de service programmée : le service du client en tête est déjà terminé.

## Boucle principale

```text
Initialiser t = 0
Initialiser aire_population = 0
Créer les N files vides
Mettre tous les serveurs à LIBRE
Programmer la première arrivée selon Exp(lambda)

Tant que la condition d'arrêt n'est pas atteinte :
    Choisir la plus petite date parmi :
        - prochaine_arrivee
        - les fins de service des serveurs EN_SERVICE

    aire_population += nombre_total_clients() * (date_evenement - t)
    Avancer l'horloge t jusqu'à cette date

    Si l'événement est une arrivée extérieure :
        Créer un client avec heure_arrivee = t
        Ajouter le client à la fin de Q[1]
        Programmer la prochaine arrivée avec Exp(lambda)
    Sinon :
        i = file dont le service vient de se terminer
        client = tête de Q[i]

        Si i = N :
            Enregistrer t - client.heure_arrivee
            Retirer le client de Q[N]
            Mettre le serveur N à LIBRE
        Sinon si Q[i+1] a une place :
            Déplacer le client de la tête de Q[i] à la fin de Q[i+1]
            Mettre le serveur i à LIBRE
        Sinon :
            Laisser le client en tête de Q[i]
            Mettre le serveur i à BLOQUE

    Pour i allant de N-1 jusqu'à 1 :
        Si le serveur i est BLOQUE et que Q[i+1] a une place :
            Déplacer le client bloqué de Q[i] vers Q[i+1]
            Mettre le serveur i à LIBRE

    Pour chaque file i :
        Si le serveur i est LIBRE et Q[i] n'est pas vide :
            Démarrer le service du premier client de Q[i]
            Tirer une durée de service selon Exp(mu)
            Programmer sa fin de service à t + durée
            Mettre le serveur i à EN_SERVICE
```

## Pourquoi parcourir les files de droite à gauche ?

Une fin de service dans la dernière file peut libérer une place dans `Q[N]`. Le client bloqué en `Q[N-1]` peut alors avancer et libérer une place dans `Q[N-1]`. Cela peut permettre au client bloqué en `Q[N-2]` d'avancer, et ainsi de suite jusqu'à `Q[1]`.

Tous ces déplacements ont lieu au même instant simulé. Le temps ne progresse que lorsqu'on choisit le prochain événement daté.


## Calcul du nombre moyen de clients

Avant de traiter chaque événement, on accumule le nombre de clients présents pendant l'intervalle écoulé :

`aire_population += nombre_total_clients() * (date_evenement - t)`

Cette mise à jour est faite avant de modifier les files, car le nombre de clients utilisé correspond à l'état qui a persisté jusqu'à l'événement. À la fin de la période d'observation, il faut aussi accumuler l'intervalle final jusqu'à l'heure de fin choisie, même si aucun événement ne s'y produit. Le nombre moyen est ensuite l'aire accumulée divisée par la durée observée. Le choix de la période d'observation et d'une éventuelle phase de chauffe sera fixé avec le protocole expérimental.

## Protocole expérimental à fixer

Pour chaque choix de `N`, `K`, `lambda` et `mu`, on distinguera :

- `T0` : fin de la phase de chauffe, pendant laquelle on laisse le système quitter son état initial vide sans utiliser ces données dans les moyennes ;
- `T` : fin de la période mesurée ;
- `R` : nombre de répétitions indépendantes, avec des tirages aléatoires différents.

Les valeurs de `T0`, `T` et `R` sont des réglages de l'expérience, pas des paramètres du modèle : les quatre paramètres du système restent `N`, `K`, `lambda` et `mu`. On utilisera les mêmes durées et le même nombre de répétitions pour comparer les différentes valeurs de `lambda`. Les paramètres numériques seront choisis après les premiers essais du simulateur.

Pour le nombre moyen, on accumulera l'aire seulement sur la fenêtre `[T0, T]`. Si le prochain événement est après `T`, on avance l'horloge jusqu'à `T`, on ajoute la population présente pendant ce dernier intervalle, puis on arrête sans traiter l'événement ultérieur.

Pour le temps de séjour, on calculera `heure_sortie - heure_arrivee` pour les clients qui quittent le système pendant `[T0, T]`. Si le nombre de sorties observées est trop faible, il faudra allonger la période de mesure ou augmenter les répétitions. La moyenne de chaque courbe sera estimée sur plusieurs répétitions.

La limite de stabilité trouvée restera expérimentale : on examinera si la population moyenne se stabilise ou continue d'augmenter, et on pourra comparer des durées de mesure plus longues autour de la zone limite. Une durée finie ne prouve pas à elle seule la stabilité mathématique.
