"""Simulation à événements discrets des files du sujet CC2, groupe 2."""

from collections import deque
from dataclasses import dataclass
from math import isfinite
from random import Random


LIBRE = "libre"
EN_SERVICE = "en_service"
BLOQUE = "bloque"


@dataclass(frozen=True)
class Client:
    """Informations conservées pendant tout le séjour du client."""

    identifiant: int
    heure_arrivee: float


@dataclass(frozen=True)
class Protocole:
    """Réglages d'une exécution, indépendants des paramètres du modèle."""

    fin_chauffe: float = 1000.0
    fin_simulation: float = 10000.0
    graine: int | None = None

    def __post_init__(self):
        if not (
            isfinite(self.fin_chauffe)
            and isfinite(self.fin_simulation)
            and 0 <= self.fin_chauffe < self.fin_simulation
        ):
            raise ValueError("Il faut 0 <= fin_chauffe < fin_simulation.")


@dataclass(frozen=True)
class Resultat:
    """Mesures calculées sur la période qui suit la phase de chauffe."""

    nombre_moyen: float
    temps_sejour_moyen: float | None
    sorties_observees: int
    clients_restants: int


def creer_files(n: int):
    """Créer n files FIFO indépendantes."""
    return [deque() for _ in range(n)]


def demarrer_service(i, t, files, etats, fins_service, mu, rng):
    """Démarrer le service de la tête si le serveur est libre."""
    if etats[i] == LIBRE and files[i]:
        duree = rng.expovariate(mu)
        etats[i] = EN_SERVICE
        fins_service[i] = t + duree


def traiter_arrivee(t, identifiant, files, lambda_, rng):
    """Ajouter une arrivée extérieure et dater la suivante."""
    client = Client(identifiant, t)
    files[0].append(client)
    return t + rng.expovariate(lambda_)


def traiter_fin_service(i, t, N, K, files, etats, fins_service):
    """Traiter la fin du service en i et renvoyer le séjour si le client sort."""
    client = files[i][0]
    fins_service[i] = None

    if i == N - 1:
        files[i].popleft()
        etats[i] = LIBRE
        return t - client.heure_arrivee

    if len(files[i + 1]) < K:
        client = files[i].popleft()
        files[i + 1].append(client)
        etats[i] = LIBRE
    else:
        # Le client reste en tête. Son service est déjà terminé.
        etats[i] = BLOQUE

    return None


def debloquer_en_chaine(N, K, files, etats):
    """Faire avancer les clients bloqués dès qu'une place se libère."""
    for i in range(N - 2, -1, -1):
        if etats[i] == BLOQUE and len(files[i + 1]) < K:
            client = files[i].popleft()
            files[i + 1].append(client)
            etats[i] = LIBRE


def demarrer_services_possibles(t, files, etats, fins_service, mu, rng):
    """Démarrer les services rendus possibles au même instant."""
    for i in range(len(files)):
        demarrer_service(i, t, files, etats, fins_service, mu, rng)


def choisir_prochain_evenement(prochaine_arrivee, fins_service):
    """Choisir la première date parmi l'arrivée et les fins programmées."""
    date_evenement = prochaine_arrivee
    type_evenement = "arrivee"
    serveur_evenement = None

    for i, date_fin in enumerate(fins_service):
        if date_fin is not None and date_fin < date_evenement:
            date_evenement = date_fin
            type_evenement = "fin_service"
            serveur_evenement = i

    return date_evenement, type_evenement, serveur_evenement


def simuler(N: int, K: int, lambda_: float, mu: float, *, protocole=Protocole()):
    """Simuler le système et mesurer sur [fin_chauffe, fin_simulation[."""
    if not isinstance(N, int) or not isinstance(K, int) or N < 1 or K < 1:
        raise ValueError("N et K doivent être des entiers strictement positifs.")
    if not (isfinite(lambda_) and isfinite(mu) and lambda_ > 0 and mu > 0):
        raise ValueError("lambda_ et mu doivent être finis et strictement positifs.")

    rng = Random(protocole.graine)
    t = 0.0
    files = creer_files(N)
    etats = [LIBRE for _ in range(N)]
    fins_service = [None for _ in range(N)]
    prochaine_arrivee = rng.expovariate(lambda_)
    prochain_identifiant = 0
    aire_population = 0.0
    somme_sejours = 0.0
    sorties_observees = 0

    while t < protocole.fin_simulation:
        date, type_evenement, i = choisir_prochain_evenement(
            prochaine_arrivee, fins_service
        )

        # Compter uniquement la partie de l'intervalle située après la chauffe.
        fin_intervalle = min(date, protocole.fin_simulation)
        duree_mesuree = max(0.0, fin_intervalle - max(t, protocole.fin_chauffe))
        aire_population += sum(len(file) for file in files) * duree_mesuree
        t = fin_intervalle
        if t >= protocole.fin_simulation:
            break

        if type_evenement == "arrivee":
            prochaine_arrivee = traiter_arrivee(
                t, prochain_identifiant, files, lambda_, rng
            )
            prochain_identifiant += 1
        else:
            sejour = traiter_fin_service(i, t, N, K, files, etats, fins_service)
            if sejour is not None and t >= protocole.fin_chauffe:
                somme_sejours += sejour
                sorties_observees += 1

        debloquer_en_chaine(N, K, files, etats)
        demarrer_services_possibles(t, files, etats, fins_service, mu, rng)

    duree_observation = protocole.fin_simulation - protocole.fin_chauffe
    return Resultat(
        nombre_moyen=aire_population / duree_observation,
        temps_sejour_moyen=(
            somme_sejours / sorties_observees if sorties_observees else None
        ),
        sorties_observees=sorties_observees,
        clients_restants=sum(len(file) for file in files),
    )
