# Modèle du sujet — groupe 2

## 1. Système étudié

Le système comporte `N` files en série, numérotées de 1 à `N`, avec un serveur par file :

```text
extérieur → file 1 → file 2 → … → file N → sortie
```

La file 1 a une capacité infinie. Chacune des files 2 à `N` a une capacité `K`. La capacité d'une file compte les clients qui y attendent ainsi que celui qui y est en service. Les clients arrivent de l'extérieur dans la file 1 et quittent le système après leur passage dans la file `N`.

Il n'y a pas de file 0 séparée dans le sujet : les clients entrent directement dans la file 1 à leur arrivée.

## 2. Lois aléatoires et discipline

- Les inter-arrivées extérieures sont indépendantes et suivent une loi exponentielle de paramètre `lambda`.
- Les durées de service sont indépendantes et suivent une loi exponentielle de paramètre `mu` dans toutes les files.
- Chaque file sert ses clients dans l'ordre FIFO.
- Un client qui a terminé son service dans la file `i < N` doit rejoindre la file `i + 1`.
- Si la file `i + 1` est pleine, le client reste bloqué dans la file `i`. Il compte toujours dans cette file et empêche le client suivant d'y commencer son service.
- Dès qu'une place se libère dans la file suivante, le client bloqué en tête avance immédiatement. Il commence son service dans la file suivante si celle-ci était vide après la libération.
- Après son service dans la file `N`, le client quitte le système.

## 3. Exemple à deux files

Prenons `N = 2` et `K = 1`. Si le client A a terminé son service dans la file 1 alors que le client C occupe la file 2, A reste bloqué dans la file 1. Le client B peut attendre derrière A, mais ne peut pas commencer le service dans la file 1 tant que A la bloque. Lorsque C termine et quitte le système, A avance dans la file 2 ; le serveur 1 est alors libéré et peut commencer le service de B. A et B peuvent ensuite être servis en même temps, chacun dans une file différente.

## 4. Paramètres du simulateur

| Paramètre | Signification | Domaine |
|---|---|---|
| `N` | Nombre de files et de serveurs | entier positif |
| `K` | Capacité des files 2 à `N` | entier strictement positif |
| `lambda` | Taux d'arrivée extérieur | réel strictement positif |
| `mu` | Taux de service de chaque serveur | réel strictement positif |

## 5. Événements à simuler

Le simulateur à événements discrets devra traiter au minimum :

1. **Arrivée extérieure** : le client rejoint la file 1 ; si le serveur 1 est libre et non bloqué, son service commence.
2. **Fin de service dans une file `i < N`** : le client passe dans la file `i + 1` si une place existe, sinon il devient bloqué dans la file `i`.
3. **Fin de service dans la file `N`** : le client quitte le système. La place libérée peut permettre le déplacement immédiat d'un client bloqué dans la file `N - 1`.

Tout déplacement débloqué par une place qui vient de se libérer est traité immédiatement au même instant simulé ; il ne constitue pas un nouveau délai aléatoire.

## 6. Mesures demandées

- Le nombre moyen de clients présents dans le système, étudié en fonction de `lambda` avec `N`, `K` et `mu` fixés.
- Le temps moyen de séjour, de l'arrivée dans la file 1 jusqu'à la sortie après la file `N`, étudié en fonction de `lambda` pour plusieurs choix de `N`, `K` et `mu`.
- Une estimation expérimentale de la limite de stabilité observée sur les courbes.

Les définitions opérationnelles exactes des mesures, la durée de simulation, les répétitions et le traitement de la phase transitoire seront fixés avant les expériences.

## 7. Informations à mémoriser

Pour représenter l'état du système, le simulateur devra connaître :

- l'heure simulée actuelle ;
- le contenu de chaque file, dans l'ordre FIFO ;
- pour chaque client présent, son identifiant et son heure d'arrivée dans le système ;
- l'état de chaque serveur : libre, en service ou bloqué ;
- les prochaines dates d'arrivée extérieure et de fin de service.

La présence d'un client est indiquée par son appartenance à une file. Lorsqu'il quitte la file N, son temps de séjour est calculé par différence entre son heure de sortie et son heure d'arrivée.

## 8. Début et fin d'un service

Un client qui attend n'a pas encore de durée de service tirée. Lorsque le serveur peut le prendre en charge, le simulateur tire une durée selon la loi exponentielle de paramètre `mu` et programme sa fin de service.

Si le service d'un client est terminé mais que la file suivante est pleine, le client reste en tête de sa file et le serveur est bloqué. Aucune nouvelle fin de service n'est programmée pour lui. Quand il peut avancer, il quitte cette file ; le client suivant peut alors commencer son propre service immédiatement si le serveur est disponible.

