from random import seed
import matplotlib.pyplot as plt
from simulateur_td import simuler

seed(42)
cas = [(2, 1, 1), (3, 1, 1), (3, 4, 1), (3, 4, 1.5)]
taux = [i / 20 for i in range(2, 27)]
fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")

for N, K, mu in cas:
    nombres = []
    sejours = []
    for lam in taux:
        nombre, sejour = simuler(N, K, lam, mu, 10000)
        nombres.append(nombre)
        sejours.append(sejour)

    nom = f"N={N}, K={K}, μ={mu}"
    axes[0].plot(taux, nombres, ".-", label=nom)
    axes[1].plot(taux, sejours, ".-", label=nom)

axes[0].set_ylabel("Nombre moyen de clients")
axes[1].set_ylabel("Temps moyen de séjour")
for axe in axes:
    axe.set_xlabel("Taux d’arrivée λ")
    axe.set_yscale("log")
    axe.grid(alpha=0.3)
    axe.legend()

plt.savefig("courbes_td.png", dpi=150)
plt.show()
