# Guide de révision — construction du simulateur

Ce document reprend notre démarche dans l’ordre. Il sert à réviser le raisonnement et à comprendre chaque variable et chaque fonction avant de coder. C’est un support d’apprentissage distinct du rapport final.

## Où en est le projet ?

Le projet GitHub est Abdallah-coding/SED. Le sujet est le sujet initial du groupe 2, mais le travail est individuel. Le simulateur sera écrit en Python ; le rapport demandé sera rédigé en LaTeX.

Le simulateur Python est maintenant écrit dans src/simulateur.py. Ce guide explique ses structures et ses fonctions dans l’ordre de construction. Les graphiques et le rapport restent à réaliser.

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

## 6. Première étape de code : les structures

Dans src/simulateur.py, on commence par importer deque, dataclass, isfinite et Random.

- deque fournit append et popleft pour les files FIFO.
- dataclass crée des classes simples pour regrouper les données. Client conserve identifiant et heure_arrivee. frozen=True empêche de modifier ces attributs après création.
- isfinite vérifie que les paramètres numériques ne sont pas infinis ou NaN.
- Random crée un générateur aléatoire local. Une graine permet de reproduire une simulation.

Les constantes LIBRE, EN_SERVICE et BLOQUE évitent de répéter les chaînes de caractères.

La fonction creer_files(n) renvoie

    [deque() for _ in range(n)]

Chaque appel à deque() crée une nouvelle file. L’indice 0 correspond à Q1, l’indice 1 à Q2.

La classe Protocole regroupe fin_chauffe, fin_simulation et graine. Son __post_init__ vérifie la fenêtre de mesure. Les valeurs par défaut sont des réglages de départ à ajuster pour les expériences. Resultat regroupe nombre_moyen, temps_sejour_moyen, sorties_observees et clients_restants.

## 7. Construire les fonctions dans l’ordre

### 7.1 demarrer_service

demarrer_service(i, t, files, etats, fins_service, mu, rng) vérifie que le serveur i est libre et que sa file contient au moins un client. rng.expovariate(mu) tire une durée de service. On passe etats[i] à EN_SERVICE et on inscrit t + duree dans fins_service[i]. Le client reste dans sa file.

### 7.2 traiter_arrivee

On crée Client(identifiant, t), puis files[0].append(client) l’ajoute à Q1. La fonction renvoie la date de la prochaine arrivée avec t + rng.expovariate(lambda_). Le service sera démarré par la fonction dédiée si le serveur est libre.

### 7.3 traiter_fin_service

La date de fin est effacée avec fins_service[i] = None. Trois cas existent.

1. Si i == N - 1, le client quitte le système avec popleft(). La fonction renvoie t - client.heure_arrivee.
2. Si la file suivante contient moins de K clients, le client quitte sa file et est ajouté à la suivante. Le serveur source devient libre.
3. Si la file suivante est pleine, le client reste en tête et le serveur devient BLOQUE. La fonction renvoie None en l’absence de sortie du système.

### 7.4 debloquer_en_chaine

Après un déplacement ou une sortie, une place peut se libérer. On parcourt les indices avec range(N - 2, -1, -1), du dernier serveur pouvant être bloqué jusqu’au premier. La borne -1 est exclue. Si le serveur est bloqué et que la file suivante a une place, on déplace son client et on libère le serveur. Cette place libérée peut débloquer le serveur précédent au cours du même parcours.

### 7.5 demarrer_services_possibles

Cette fonction appelle demarrer_service pour chaque indice. Un serveur bloqué ne démarre rien. Un serveur libre démarre seulement si sa file est non vide.

### 7.6 choisir_prochain_evenement

On prend d’abord prochaine_arrivee comme date candidate. enumerate(fins_service) fournit chaque indice i et chaque date_fin. Une date plus proche remplace la candidate si elle n’est pas None. La fonction renvoie la date, le type d’événement et l’indice du serveur. Pour une arrivée, cet indice vaut None.

Par exemple, avec prochaine_arrivee = 14 et fins_service = [11, None, 12], le résultat est (11, "fin_service", 0). On traite 11, puis on recherche à nouveau avec le calendrier mis à jour.

### 7.7 simuler

simuler(N, K, lambda_, mu, protocole=...) vérifie les paramètres, initialise les structures et fait avancer l’horloge. Avant chaque événement, on ajoute à aire_population le nombre de clients multiplié par la durée de l’intervalle situé dans la fenêtre de mesure. On traite ensuite l’événement, les déblocages et les nouveaux services. À la fin, on renvoie un Resultat. Si aucune sortie n’a été observée, le temps moyen de séjour vaut None.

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

Les valeurs numériques utilisées sont décrites dans experiences.py. Plusieurs répétitions réduisent l’effet d’un seul tirage aléatoire. La stabilité trouvée sur une durée finie est expérimentale : on examinera si la population moyenne se stabilise ou continue d’augmenter, éventuellement en comparant des durées de mesure plus longues.

## 11. Organisation GitHub et livrables

Le dépôt est organisé ainsi :

- docs/modele.md : règles et hypothèses du système ;
- docs/pseudo-code.md : boucle d’événements et protocole de mesure ;
- docs/guide_revision_pas_a_pas.md : ce guide d’apprentissage ;
- src/simulateur.py : simulateur Python ;
- experiences.py : répétitions, mesures et graphiques ;
- results/mesures.csv : résultats numériques ;
- report/figures/ : courbes SVG et dessins LaTeX ;
- report/main.tex : rapport LaTeX ;
- requirements.txt : bibliothèques nécessaires aux graphiques ;
- README.md : présentation et navigation.

On avance avec des commits séparés, afin de retrouver l’historique du travail. Le rapport LaTeX est le livrable écrit ; le code Python reste dans src.

## 12. Les expériences et les graphiques

Le script `experiences.py` lance les simulations et enregistre les résultats.

1. `SCENARIOS` rassemble les choix de N, K et mu. Chaque scénario a une couleur.
2. `estimer_capacite` lance le système sous forte charge, puis divise le nombre de sorties observées par la durée de mesure. Ce débit donne une estimation du seuil de stabilité.
3. Pour chaque valeur de lambda, la boucle appelle `simuler` trois fois avec des graines distinctes. `mean` calcule la moyenne des résultats des répétitions.
4. `enregistrer_csv` écrit les valeurs dans `results/mesures.csv`.
5. `produire_figure` trace les courbes et les seuils. Les fichiers SVG sont visibles dans GitHub. Les fichiers TeX correspondants sont insérés dans le rapport.

Les traits verticaux indiquent les seuils estimés. L'axe vertical est logarithmique pour rendre visibles les faibles valeurs et les fortes accumulations. Au-dessus du seuil, les moyennes dépendent de l'horizon de simulation.

## 13. Relancer le projet

Depuis la racine du dépôt

    python -m pip install -r requirements.txt
    python experiences.py

Pour compiler le rapport avec une installation LaTeX

    cd report
    pdflatex main.tex

## 14. Préparation du contrôle

Reprendre les fonctions dans l'ordre des sections 6 et 7. Pour chaque variante, identifier la règle modifiée, les variables concernées, les événements à changer et les mesures à recalculer. Par exemple, si toutes les files ont une capacité finie, l'arrivée extérieure doit vérifier la place dans la première file. Il faut alors préciser dans l'énoncé ce que devient un client refusé.

Pour une modification du taux de service, repérer le tirage dans `demarrer_service`. Pour une modification de la règle de blocage, repérer `traiter_fin_service` et `debloquer_en_chaine`. S'entraîner ensuite sur papier à écrire les changements en 30 minutes.
