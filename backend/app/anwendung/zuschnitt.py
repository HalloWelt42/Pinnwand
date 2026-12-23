"""Zuschnitt der Zeilen für die Geräte (HELF-339, Datenmenge): was eine Liste braucht, nicht mehr.

Eine Karte trägt Kommentare und Verlauf in ihrer Zeile; im Betrieb machten die Texte gut 9 der 12 MB aller Karten im
Stand aus, und fast keine davon wird je geöffnet. Stand, Ereignisse und Archiv schicken die Karte darum ohne beide, mit
dem, was Listen davon zeigen: Zahl der Kommentare und wer zuletzt kommentierte (Am Zug), Zahl der Verlaufszeilen, die
letzte Zeile (angefasste Serienkarten) und wer die Karte anlegte. Die ganze Karte liefert `GET /karten/{schluessel}`,
die Suche in Kommentaren `Abfragen.kommentarsuche`. Gespeichert bleibt die Zeile, wie sie ist: eine Wahrheit, hier nur
anders geschnitten."""

from __future__ import annotations

#: Text der Verlaufszeile, mit der eine Karte entsteht (kartenbasis.vermerken beim Anlegen)
ANGELEGT = "hat die Karte angelegt"


def karte_fuer_listen(d: dict) -> dict:
    """Die Karte ohne Kommentare und Verlauf, mit ihrer Zusammenfassung."""
    kommentare = d.get("kommentare") or []
    verlauf = d.get("verlauf") or []
    schmal = {k: v for k, v in d.items() if k not in ("kommentare", "verlauf")}
    schmal["kommentarzahl"] = len(kommentare)
    schmal["verlaufzahl"] = len(verlauf)
    if kommentare:
        letzter = kommentare[-1]
        schmal["letzterKommentar"] = {"von": letzter.get("von"), "zeit": letzter.get("zeit"), "frage": bool(letzter.get("frage"))}
    if verlauf:
        schmal["zuletzt"] = verlauf[-1]
    angelegt = next((e.get("von") for e in verlauf if e.get("text") == ANGELEGT), None)
    if angelegt:
        schmal["angelegtVon"] = angelegt
    return schmal


def fuer_geraete(tabelle: str, d: dict | None) -> dict | None:
    """Eine Zeile so, wie sie an die Geräte geht (Stand, Ereignis, Antwort einer Änderung): Karten zugeschnitten, auch
    die im Papierkorb, damit eine Karte überall dieselbe Form hat."""
    if d is None:
        return None
    if tabelle == "karten":
        return karte_fuer_listen(d)
    if tabelle == "papierkorb" and d.get("karten"):
        return {**d, "karten": [karte_fuer_listen(c) for c in d["karten"]]}
    return d
