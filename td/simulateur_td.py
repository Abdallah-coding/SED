from collections import deque
from random import expovariate


def simuler(N, K, lam, mu, T):
    files = [0] * N  # service compris, première file à l'indice 0
    bloque = [False] * N
    fins = [float("inf")] * N  # aucune fin prévue
    dates = deque()  # les clients sortent dans l'ordre des arrivées

    t = aire = somme_sejours = sorties = 0
    arrivee = expovariate(lam)

    while t < T:
        # 1. Avancer jusqu'au prochain événement
        prochain = min(arrivee, min(fins), T)
        aire += sum(files) * (prochain - t)
        t = prochain
        if t == T:
            break

        # 2. Traiter une arrivée ou une fin de service
        if t == arrivee:
            files[0] += 1
            dates.append(t)
            arrivee = t + expovariate(lam)
        else:
            i = fins.index(t)
            fins[i] = float("inf")
            if i == N - 1:
                files[i] -= 1
                somme_sejours += t - dates.popleft()
                sorties += 1
            else:
                bloque[i] = True  # prêt à passer dans la file suivante

        # 3. Faire avancer les clients prêts, de la fin vers le début
        for i in range(N - 2, -1, -1):
            if bloque[i] and files[i + 1] < K:
                files[i] -= 1
                files[i + 1] += 1
                bloque[i] = False

        # 4. Démarrer les services possibles
        for i in range(N):
            if files[i] > 0 and not bloque[i] and fins[i] == float("inf"):
                fins[i] = t + expovariate(mu)

    sejour = somme_sejours / sorties if sorties else None
    return aire / T, sejour


if __name__ == "__main__":
    nombre, sejour = simuler(3, 1, 0.35, 1, 10000)
    print("Nombre moyen de clients =", nombre)
    print("Temps moyen de séjour =", sejour)
