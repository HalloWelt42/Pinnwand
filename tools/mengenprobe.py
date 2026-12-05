"""Mengenprobe: füllt einen laufenden Probebetrieb mit erfundenen Daten in der Menge des Betriebs (HELF-339).

Damit lässt sich messen, wie Board, Kopfsuche und Liste mit vielen Karten umgehen, ohne echte Daten anzufassen. Die
Verteilung folgt dem Betrieb vom 04.12.2026: 37 Boards, davon sechs große mit 120 bis 280 Karten, gut zwei Drittel
der Karten erledigt, Beschreibungen um 400 Zeichen, im Mittel drei Kommentare je Karte. Alle Texte sind erfunden.
Läuft nur gegen einen Probebetrieb, der als anna angemeldet werden kann (tools/probebetrieb.py), und nur einmal: hat
anna schon mehr als ein Board, endet es ohne Änderung.

    backend/.venv/bin/python tools/probebetrieb.py --daten <ordner> --port 8432     (in einem eigenen Fenster)
    backend/.venv/bin/python tools/mengenprobe.py --adresse http://127.0.0.1:8432
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

import httpx

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests")]
from app.anwendung.karten import MEHRERE_HOECHSTENS  # noqa: E402
from nachgestellt import PASSWORT  # noqa: E402

#: Karten je Board: sechs große wie im Betrieb, der Rest gleichmäßig auf 31 kleine verteilt
GROSSE_BOARDS = [280, 214, 168, 127, 122, 119]
KLEINE_BOARDS = 31
KLEINE_KARTEN = 27
#: Anteil erledigter Karten und Kommentare je Karte im Mittel
ANTEIL_ERLEDIGT = 0.7
KOMMENTARE_IM_MITTEL = 3
WOERTER = ("Sicherung Oberfläche Prüfung Fenster Anschluss Termin Rechnung Ablage Druck Liste Ordner Freigabe Bericht "
           "Telefon Kalender Vorlage Einstellung Anmeldung Speicher Suche Filter Spalte Zeitachse Hinweis Entwurf").split()


def satz(zufall: random.Random, woerter: int) -> str:
    return " ".join(zufall.choice(WOERTER) for _ in range(woerter)).capitalize()


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--adresse", required=True, help="Probebetrieb, etwa http://127.0.0.1:8432")
    args = a.parse_args()
    basis = f"{args.adresse.rstrip('/')}/api/v1"
    with httpx.Client(timeout=60) as c:
        token = c.post(f"{basis}/anmeldung", json={"kennung": "anna", "passwort": PASSWORT}).json()["token"]
        c.headers["X-Kellerwolke-Sitzung"] = token
        stand = c.get(f"{basis}/stand").json()
        if len(stand["boards"]) > 1:
            print("Schon befüllt, nichts geändert")
            return
        zufall = random.Random(339)
        vorlage = stand["vorlagen"][0]["id"]
        groessen = GROSSE_BOARDS + [KLEINE_KARTEN] * KLEINE_BOARDS
        for nr, zahl in enumerate(groessen, start=1):
            c.post(f"{basis}/boards", json={"vorlage": vorlage, "name": f"Menge {nr}", "kuerzel": f"M{nr}"}).raise_for_status()
            board = next(b for b in c.get(f"{basis}/stand").json()["boards"] if b["kuerzel"] == f"M{nr}")
            offen = next(s for s in board["spalten"] if not s["erledigt"])
            erledigt = next(s for s in board["spalten"] if s["erledigt"])
            zahl_erledigt = round(zahl * ANTEIL_ERLEDIGT)
            for spalte, menge in ((erledigt, zahl_erledigt), (offen, zahl - zahl_erledigt)):
                entwuerfe = [{"titel": satz(zufall, 5), "beschreibung": satz(zufall, 55)} for _ in range(menge)]
                for ab in range(0, menge, MEHRERE_HOECHSTENS):
                    c.post(f"{basis}/boards/{board['id']}/karten/mehrere",
                           json={"karten": entwuerfe[ab:ab + MEHRERE_HOECHSTENS], "spalte": spalte["id"]}).raise_for_status()
            karten = [k["id"] for k in c.get(f"{basis}/stand").json()["karten"] if k["board"] == board["id"]]
            for kid in karten:
                for _ in range(zufall.randint(0, 2 * KOMMENTARE_IM_MITTEL)):
                    c.post(f"{basis}/karten/{kid}/kommentieren", json={"text": satz(zufall, 25)}).raise_for_status()
            print(f"Board M{nr}: {len(karten)} Karten", flush=True)


if __name__ == "__main__":
    main()
