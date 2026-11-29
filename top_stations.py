"""Affiche les 10 stations BIXI d'où partent le plus de trajets en juillet 2025."""

import csv
from datetime import datetime, timedelta, timezone

FICHIER = "data/trajets_2025.csv"
MOIS = 7
NB_STATIONS = 10

# Montréal est à UTC-4 pendant tout le mois de juillet (heure avancée).
HEURE_MONTREAL_ETE = timezone(timedelta(hours=-4))


def mois_du_trajet(horodatage_ms: str) -> int | None:
    """Renvoie le mois (1 à 12) d'un horodatage Unix en millisecondes, ou None s'il est invalide."""
    try:
        moment = datetime.fromtimestamp(int(horodatage_ms) / 1000, tz=HEURE_MONTREAL_ETE)
    except (ValueError, OverflowError, OSError):
        return None
    return moment.month


def compter_departs(chemin: str, mois: int) -> tuple[dict[str, int], int]:
    """Compte les départs par station pour un mois donné.

    Renvoie le compteur et le nombre de lignes ignorées (station vide ou date invalide).
    """
    compteur: dict[str, int] = {}
    lignes_ignorees = 0

    with open(chemin, encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            station = ligne["STARTSTATIONNAME"].strip()
            mois_trajet = mois_du_trajet(ligne["STARTTIMEMS"])

            if not station or mois_trajet is None:
                lignes_ignorees += 1
                continue
            if mois_trajet != mois:
                continue

            compteur[station] = compteur.get(station, 0) + 1

    return compteur, lignes_ignorees


def main() -> None:
    compteur, lignes_ignorees = compter_departs(FICHIER, MOIS)
    total = sum(compteur.values())

    print(f"Trajets en juillet 2025 : {total:,}".replace(",", " "))
    print(f"Stations de départ différentes : {len(compteur)}")
    print(f"Lignes ignorées (station vide ou date invalide) : {lignes_ignorees}")
    print()
    print(f"Top {NB_STATIONS} des stations de départ :")

    tries = sorted(compteur.items(), key=lambda paire: paire[1], reverse=True)
    for rang, (station, nombre) in enumerate(tries[:NB_STATIONS], start=1):
        print(f"{rang:>2}. {station} : {nombre:,} départs".replace(",", " "))


if __name__ == "__main__":
    main()
