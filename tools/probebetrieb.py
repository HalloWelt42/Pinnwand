"""Probebetrieb: das Backend mit der nachgestellten Kellerwolke und Leitstelle der Tests (backend/tests/nachgestellt.py),
eingerichtet und bereit zum Anmelden als anna, bert oder cora (Passwort "geheim"), anna mit einem Beispielboard PROBE samt
Zeiterfassung und Karten; die Leitstelle antwortet mit
Beispielen in der verlangten Form, die Transkription hat ein Telefonat, die Vertonung spricht stille Sätze (cora
darf beide nicht nutzen). Für die Prüfung der echten Oberfläche ohne echte
Zugangsdaten; die Daten liegen in einem eigenen Ordner.

    backend/.venv/bin/python tools/probebetrieb.py --daten <ordner> [--port 8420]
"""

from __future__ import annotations

import argparse
import sys
import threading
import time
from pathlib import Path

import httpx
import uvicorn

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests")]

from app.main import app_bauen  # noqa: E402
from nachgestellt import (  # noqa: E402
    EINRICHTUNG, LEITSTELLE_EINRICHTUNG, PASSWORT, TRANSKRIPTION_EINRICHTUNG, VORLESEN_EINRICHTUNG, kellerwolke,
)


#: Karten des Beispielboards: Titel, Spalte (Stelle in der Vorlage), fällig
BEISPIELKARTEN = [("Erste Aufgabe", 0, None), ("Zweite Aufgabe mit Termin", 0, "2026-12-20"), ("In Arbeit", 1, None)]


def beispielboard(basis: str, kopf: dict[str, str]) -> None:
    """Legt für anna ein Board mit Zeiterfassung und Karten an, solange sie keins hat: Ohne Board fehlen der
    Ansichtsprüfung Board, Karte, Liste, Kalender, Zeitachse, Archiv und Einstellungen des Boards, und die Wege der
    Module (etwa /zeiten am Telefon) gibt es nicht."""
    stand = httpx.get(f"{basis}/stand", headers=kopf).json()
    if stand["boards"]:
        return
    httpx.post(f"{basis}/boards", headers=kopf, json={"vorlage": stand["vorlagen"][0]["id"], "name": "Probe", "kuerzel": "PROBE"}).raise_for_status()
    board = httpx.get(f"{basis}/stand", headers=kopf).json()["boards"][0]
    httpx.post(f"{basis}/boards/{board['id']}/module/zeiterfassung", headers=kopf, json={"an": True}).raise_for_status()
    for titel, stelle, faellig in BEISPIELKARTEN:
        httpx.post(f"{basis}/boards/{board['id']}/karten", headers=kopf,
                   json={"titel": titel, "spalte": board["spalten"][stelle]["id"], "faellig": faellig}).raise_for_status()


def pruefspalte(basis: str, kopf: dict[str, str]) -> None:
    """Gibt dem Beispielboard eine Spalte Prüfung vor Erledigt, die auf Prüfung wartet, mit einer Karte für anna, solange
    keine Spalte auf Prüfung wartet: so zeigt Heute den Abschnitt Am Zug (HELF-339) und die Ansichtsprüfung sieht ihn."""
    stand = httpx.get(f"{basis}/stand", headers=kopf).json()
    board = stand["boards"][0]
    if any(s.get("pruefung") for s in board["spalten"]):
        return
    httpx.post(f"{basis}/boards/{board['id']}/spalten", headers=kopf, json={"name": "Prüfung", "farbe": "flieder"}).raise_for_status()
    spalten = httpx.get(f"{basis}/stand", headers=kopf).json()["boards"][0]["spalten"]
    neu, erledigt = spalten[-1], next(s for s in spalten if s["erledigt"])
    ordnung = [s["id"] for s in spalten if s["id"] not in (neu["id"], erledigt["id"])] + [neu["id"], erledigt["id"]]
    httpx.post(f"{basis}/boards/{board['id']}/spalten/ordnen", headers=kopf, json={"ids": ordnung}).raise_for_status()
    httpx.post(f"{basis}/boards/{board['id']}/spalten/{neu['id']}/aendern", headers=kopf, json={"pruefung": True}).raise_for_status()
    httpx.post(f"{basis}/boards/{board['id']}/karten", headers=kopf,
               json={"titel": "Fertige Aufgabe zur Abnahme", "spalte": neu["id"]}).raise_for_status()
    ich = httpx.get(f"{basis}/stand", headers=kopf).json()["ich"]
    kid = next(k["id"] for k in httpx.get(f"{basis}/stand", headers=kopf).json()["karten"] if k["titel"] == "Fertige Aufgabe zur Abnahme")
    httpx.post(f"{basis}/karten/{kid}/bearbeiten", headers=kopf, json={"felder": {"zustaendig": [ich]}}).raise_for_status()


#: Kopf des Helfers von anna (App-Zugang der nachgestellten Kellerwolke)
HELFER = {"Authorization": "Bearer kw_app_helfer_anna"}


def frage(basis: str, kopf: dict[str, str]) -> None:
    """Der Helfer von anna fragt an der ersten Karte ausdrücklich etwas (HELF-578), solange dort noch niemand schrieb: so
    zeigt Heute unter Am Zug auch eine Frage."""
    stand = httpx.get(f"{basis}/stand", headers=kopf).json()
    board = stand["boards"][0]
    karte = next(k for k in stand["karten"] if k["titel"] == BEISPIELKARTEN[0][0])
    if karte["kommentarzahl"]:
        return
    if not any(m["kellerwolke"] == "anna/Helfer" for m in board["mitglieder"]):
        httpx.post(f"{basis}/boards/{board['id']}/mitglieder", headers=kopf, json={"kellerwolke": "anna/Helfer"}).raise_for_status()
    httpx.post(f"{basis}/karten/{karte['id']}/kommentieren", headers=HELFER,
               json={"text": "Soll die Aufgabe noch dieses Jahr fertig werden?", "frage": True}).raise_for_status()


def vorschlaege(basis: str, kopf: dict[str, str]) -> None:
    """Drei Vorschläge des Helfers (offen, später, verworfen) und ein Stand auf der Karte in Arbeit (HELF-582), solange
    das Beispielboard keine Vorschläge hat: so sehen die Ansichtsprüfungen Vorschläge, Übersicht und den Stand."""
    stand = httpx.get(f"{basis}/stand", headers=kopf).json()
    if any(k["art"] == "vorschlag" for k in stand["karten"]):
        return
    board = stand["boards"][0]
    for titel, nutzen, aufwand, wie in [
        ("Rechnungen nach Monat ablegen", "Eine Rechnung findet sich mit zwei Klicks statt mit Suchen.", "klein", "offen"),
        ("Alle Fotos des Jahres in ein gemeinsames Album übernehmen, sortiert nach Anlass", "Die Familie sieht alles an einem Ort.", "gross", "spaeter"),
        ("Erinnerung an die Mülltonnen", "Keiner vergisst sie mehr.", "mittel", "verworfen"),
    ]:
        httpx.post(f"{basis}/boards/{board['id']}/vorschlaege", headers=HELFER,
                   json={"titel": titel, "nutzen": nutzen, "aufwand": aufwand, "heute": "Es liegt verstreut in drei Ordnern.",
                         "danach": "Ein Ordner, der sich von selbst füllt.", "aus": f"{board['kuerzel']}-1"}).raise_for_status()
        karte = next(k for k in httpx.get(f"{basis}/stand", headers=kopf).json()["karten"] if k["titel"] == titel)
        httpx.post(f"{basis}/karten/{karte['id']}/vorschlag/entscheiden", headers=kopf, json={"entscheidung": wie}).raise_for_status()
    laeuft = next(k for k in stand["karten"] if k["titel"] == BEISPIELKARTEN[2][0])
    httpx.post(f"{basis}/karten/{laeuft['id']}/stand", headers=HELFER,
               json={"fertig": "Alle Teile liegen bereit.", "fehlt": "Zusammenbauen und ausprobieren."}).raise_for_status()


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--daten", type=Path, required=True)
    a.add_argument("--port", type=int, default=8420)
    args = a.parse_args()
    app = app_bauen(args.daten, transport=httpx.MockTransport(kellerwolke))
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=args.port, log_level="warning"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    basis = f"http://127.0.0.1:{args.port}/api/v1"
    for _ in range(100):
        try:
            if httpx.get(f"{basis}/app").json().get("einrichtung_noetig"):
                httpx.post(f"{basis}/einrichtung", json=EINRICHTUNG).raise_for_status()
            token = httpx.post(f"{basis}/anmeldung", json={"kennung": "anna", "passwort": PASSWORT}).json()["token"]
            httpx.patch(f"{basis}/einstellungen", headers={"X-Kellerwolke-Sitzung": token},
                        json={"werte": LEITSTELLE_EINRICHTUNG | TRANSKRIPTION_EINRICHTUNG | VORLESEN_EINRICHTUNG}).raise_for_status()
            beispielboard(basis, {"X-Kellerwolke-Sitzung": token})
            pruefspalte(basis, {"X-Kellerwolke-Sitzung": token})
            frage(basis, {"X-Kellerwolke-Sitzung": token})
            vorschlaege(basis, {"X-Kellerwolke-Sitzung": token})
            break
        except httpx.HTTPError:
            time.sleep(0.1)
    print(f"Probebetrieb bereit auf {basis} (Daten: {args.daten})", flush=True)
    t.join()


if __name__ == "__main__":
    main()
