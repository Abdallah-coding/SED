# Guide de révision — construction du simulateur

Ce document reprend notre démarche dans l’ordre. Il sert à réviser le raisonnement et à comprendre chaque variable et chaque fonction avant de coder. C’est un support d’apprentissage distinct du rapport final.

## Où en est le projet ?

Le projet GitHub est Abdallah-coding/SED. Le sujet est le sujet initial du groupe 2, mais le travail est individuel. Le simulateur sera écrit en Python ; le rapport demandé sera rédigé en LaTeX.

À ce stade, le modèle et une première version du pseudo-code sont documentés. Les exemples de Python de ce guide sont des morceaux proposés pour apprendre : la logique complète du simulateur n’est pas encore implémentée dans src/simulateur.py.

## 1. Comprendre le modèle avant le code

Le système comporte N files en série, chacune avec un serveur :

    extérieur → Q1 → Q2 → … → QN → sortie

- Q1 est de capacité infinie ; Q2 à QN ont chacune une capacité K.
- La capacité compte les clients en attente et celui qui est en service.
- Chaque file sert ses clients en FIFO : premier entré, premier servi.
- Les arrivées extérieures rejoignent directement Q1. Il n’y a pas de Q0 distincte dans l’énoncé.
- Les inter-arrivées suivent une loi exponentielle de taux lambda.
- Les durées de service suivent une loi exponentielle de taux mu.
- Après le service de QN, le client quitte le système.

lambda correspond aux arrivées ; mu correspond aux services. Ce sont des taux : le temps moyen entre arrivées vaut 1/lambda et le temps moyen de service vaut 1/mu.

## 2. Comprendre le blocage

Quand un client finit son service dans Qi, il veut entrer dans Qi+1.

- Si Qi+1 a une place, il avance immédiatement.
- Si Qi+1 est pleine, il reste en tête de Qi. Son service est terminé, mais il bloque le serveur de Qi : le client derrière lui ne peut pas commencer.
- Aucune nouvelle fin de service n’est programmée pour le client bloqué.
- Quand une place s’ouvre dans Qi+1, le client bloqué y avance. Le client suivant de Qi peut alors commencer son service.

Pour N = 3 et K = 1, imaginons C en service dans Q3, B bloqué dans Q2 parce que Q3 est pleine, et A bloqué dans Q1 parce que Q2 est pleine. Si C quitte Q3, B avance dans Q3, A avance dans Q2 et le client suivant de Q1 peut commencer. Tous ces déplacements ont lieu au même instant simulé ; ils ne consomment pas de temps supplémentaire.

## 3. Comprendre la simulation à événements discrets

La simulation ne vérifie pas le système à chaque seconde. Elle mémorise les événements qui auront lieu, puis avance l’horloge jusqu’au plus proche :

- prochaine arrivée extérieure ;
- fin de service d’un serveur actuellement en service.

Les instants intermédiaires existent et le temps y passe. Simplement, si aucun événement ne survient, l’état des files ne change pas et le programme n’a pas besoin de le recalculer à chaque instant.

Exemple : si les événements prévus sont à t = 11, t = 12 et t = 14, on traite celui de t = 11, on met à jour le calendrier, puis on traite le prochain événement. S’il n’y en a pas à t = 13, l’horloge avance de 12 à 14. L’arrivée prévue à 14 reste à 14 ; elle n’est pas retardée parce qu’un serveur est occupé.

À chaque arrivée, on tire le délai jusqu’à l’arrivée suivante avec lambda. À chaque début de service, on tire la durée de service avec mu. Un client qui attend n’a pas encore reçu de durée de service.

## 4. Quelles informations mémoriser ?

### Un client

Chaque client doit au minimum conserver :

- un identifiant, utile pour le distinguer et déboguer ;
- son heure d’arrivée dans le système, nécessaire au calcul de son temps de séjour.

Quand il quitte QN à l’instant t_sortie :

    temps_de_sejour = t_sortie - heure_arrivee

On n’a pas besoin d’enregistrer sa file actuelle dans sa fiche : c’est la file qui le contient qui indique où il se trouve.

### Les files

En Python, on utilisera une liste appelée files qui contient N objets deque :

    files = [deque() for _ in range(N)]

Chaque deque est une file FIFO ; la liste files rassemble les N files. Python commence ses indices à 0 :

| Indice Python | File de l’énoncé |
|---|---|
| files[0] | Q1 |
| files[1] | Q2 |
| files[2] | Q3 |

Avec N = 3, la liste contient donc trois deque distinctes.

### À quoi sert deque ?

deque est une structure de collections conçue pour ajouter et retirer des éléments aux deux extrémités. Ici, on s’en sert comme d’une file :

- append(client) ajoute à la fin ;
- popleft() retire le client en tête.

Cela correspond directement à FIFO. On retire un client quand il avance vers la file suivante ou quitte le système, pas quand il commence son service : le client en service reste dans sa file et compte dans sa capacité.

On crée N deque distinctes avec une compréhension de liste. Il ne faut pas écrire [deque()] * N : cette expression répéterait la référence au même objet, et toutes les files seraient en fait la même.

## 5. Les tableaux associés aux serveurs

Les structures files, etats et fins_service utilisent le même indice Python.

    etats = ["libre" for _ in range(N)]
    fins_service = [None for _ in range(N)]

- etats[i] décrit le serveur associé à files[i]. Ses états possibles sont libre, en_service ou bloque.
- fins_service[i] donne la date absolue de fin du service en cours. Par exemple, si un service commence à t = 5 et que sa durée tirée est 2, la date inscrite est 7.
- None signifie qu’aucune fin de service n’est programmée. L’état distingue un serveur libre d’un serveur bloqué, même si les deux ont None dans fins_service.

Lorsqu’on traite l’événement prévu à t = 7, on retire cette date du calendrier et on met fins_service[i] à None. Si le client est bloqué, il reste dans files[i] et etats[i] vaut bloque.

En Python, on compare un état avec ==, et on affecte une valeur avec = :

    if etats[0] == "libre":
        ...

lambda étant un mot réservé de Python, on utilisera un nom comme lambda_ dans les paramètres de fonction.

## 6. Première étape de code : créer les clients et les files

La classe Client et la fonction creer_files ci-dessous sont les premières structures prévues. Elles ont été discutées comme exemples pédagogiques ; elles ne sont pas encore enregistrées dans le simulateur.

    from collections import deque
    from dataclasses import dataclass

    @dataclass
    class Client:
        identifiant: int
        heure_arrivee: float

    def creer_files(n: int):
        return [deque() for _ in range(n)]

Client rassemble les informations propres à une personne. creer_files(n) fabrique une file indépendante par serveur. La fonction complète de simulation initialisera aussi t, files, etats et fins_service au début de chaque exécution.

## 7. Fonctions que nous construirons ensuite

Voici le rôle prévu de chaque fonction ; les noms pourront évoluer pendant l’implémentation.

1. creer_files(N) : créer N files FIFO distinctes.
2. demarrer_service(i, t, ...) : si le serveur i est libre et que sa file contient un client, tirer S selon Exp(mu), passer le serveur en_service et enregistrer t + S dans fins_service[i].
3. traiter_arrivee(t, ...) : créer le client avec heure_arrivee = t, l’ajouter à la fin de Q1 et programmer l’arrivée suivante avec Exp(lambda). Si le serveur 1 est libre, un service peut démarrer.
4. traiter_fin_service(i, t, ...) :
   - si i = N, calculer le temps de séjour et retirer le client ;
   - sinon, le déplacer vers Qi+1 s’il y a une place ;
   - si Qi+1 est pleine, laisser le client en tête de Qi et marquer le serveur bloque.
5. debloquer_en_chaine(t, ...) : parcourir les files de droite à gauche, de N-1 vers 1. Dès qu’un serveur bloqué peut faire avancer son client, déplacer celui-ci et libérer le serveur source. La place libérée peut permettre le déplacement du client bloqué juste avant.
6. demarrer_services_possibles(t, ...) : pour chaque serveur libre ayant une file non vide, démarrer le service de son premier client et programmer la fin.
7. simuler(N, K, lambda_, mu, ...) : initialiser l’état, choisir les événements, appeler les fonctions de traitement et accumuler les mesures.

Le point à retenir pour le contrôle : le serveur qui termine un service n’est libre que si son client avance ou quitte la file. S’il reste bloqué, le client suivant attend.

## 8. Boucle principale à retenir

    Initialiser l’horloge, les files et les serveurs
    Programmer la première arrivée

    Tant que la période de simulation n’est pas terminée :
        choisir la date la plus proche :
            arrivée extérieure ou fin de service
        accumuler la mesure de population jusqu’à cette date
        avancer l’horloge
        traiter l’arrivée ou la fin de service
        propager immédiatement les déblocages
        démarrer les services désormais possibles

La boucle choisit une date absolue. Un service commencé à t avec durée S se termine à t + S. Un serveur bloqué n’a pas de date de fin de service ; le prochain événement qui peut le débloquer est une place libérée dans la file suivante.

## 9. Calculer les deux mesures du sujet

### Nombre moyen de clients

On compte tous les clients présents : en attente, en service ou bloqués. On ne fait pas une moyenne des nombres observés aux seuls instants d’événement. Entre deux événements, le nombre reste constant.

Si le nombre présent vaut L entre t1 et t2, l’aire ajoutée vaut :

    L * (t2 - t1)

On ajoute cette aire avant de modifier les files lors de l’événement. À l’heure de fin d’observation T, on compte également le dernier intervalle, même si aucun événement ne survient exactement à T.

Le nombre moyen sur [T0, T] est l’aire accumulée sur cette fenêtre divisée par T - T0.

### Temps moyen de séjour

À chaque sortie après QN, calculer :

    t_sortie - heure_arrivee

Puis faire la moyenne des temps de séjour observés pour les clients sortis pendant la fenêtre de mesure. La file actuelle du client et le nombre d’étapes parcourues ne remplacent pas son heure d’arrivée.

## 10. Durées, répétitions et limite de stabilité

T0 est la fin de la phase de chauffe ; T est la fin de mesure ; R est le nombre de répétitions indépendantes. Ce sont des réglages expérimentaux, distincts des quatre paramètres du modèle N, K, lambda et mu. On gardera les mêmes durées et répétitions pour comparer les valeurs de lambda.

Les valeurs numériques seront choisies après les premiers essais. Plusieurs répétitions réduisent l’effet d’un seul tirage aléatoire. La stabilité trouvée sur une durée finie est expérimentale : on examinera si la population moyenne se stabilise ou continue d’augmenter, éventuellement en comparant des durées de mesure plus longues.

## 11. Organisation GitHub et livrables

Le dépôt est organisé ainsi :

- docs/modele.md : règles et hypothèses du système ;
- docs/pseudo-code.md : boucle d’événements et protocole de mesure ;
- docs/guide_revision_pas_a_pas.md : ce guide d’apprentissage ;
- src/simulateur.py : futur simulateur Python ;
- report/main.tex : rapport LaTeX ;
- requirements.txt : bibliothèques nécessaires aux graphiques ;
- README.md : présentation et navigation.

On avance avec des commits séparés, afin de retrouver l’historique du travail. Le rapport LaTeX est le livrable écrit ; le code Python reste dans src.

## 12. État de progression et prochaine étape

Déjà clarifiés et documentés : le modèle, le blocage, les états des serveurs, la logique des événements, la cascade de déblocages, la moyenne temporelle et le protocole d’observation.

À faire : écrire réellement les premières structures dans src/simulateur.py, puis construire et expliquer chaque fonction dans l’ordre. Le prochain exercice de code sera l’initialisation de Client, files, etats et fins_service, puis la fonction qui démarre un service. Les exemples de code de ce guide sont des propositions de conception, pas des fonctions déjà implémentées.
