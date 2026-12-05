"""Prüfspalten (HELF-339, "Am Zug"): beim Start, in einer Transaktion. Spalten, über die noch nie entschieden wurde (das
Feld fehlt) und wie eine Prüfspalte heißen (dieselben Namen wie bei der Checklistensperre), warten ab jetzt auf Prüfung; so arbeitet der Helfer seit jeher (fertige Karten gehen
zur Abnahme nach "Prüfung" und dem Nutzer zu). Wer eine Spalte ausschaltet, speichert das ausdrücklich
(`pruefung: false`); sie bleibt dann aus, auch bei jedem weiteren Start. Neue Boards bekommen die Eigenschaft aus ihrer
Vorlage. Gibt es nichts nachzutragen, ändert der Lauf nichts."""

from __future__ import annotations

import json
import sqlite3

from .checklistensperre import PRUEFSPALTEN


def nachtragen(v: sqlite3.Connection) -> int:
    """Ergebnis: wie viele Spalten ab jetzt auf Prüfung warten."""
    zahl = 0
    for z in v.execute("SELECT id, daten FROM boards").fetchall():
        d = json.loads(z["daten"])
        neu = [s for s in d.get("spalten") or []
               if s.get("pruefung") is None and not s.get("erledigt") and (s.get("name") or "").strip().lower() in PRUEFSPALTEN]
        for s in neu:
            s["pruefung"] = True
        if neu:
            v.execute("UPDATE boards SET daten=?, fassung=fassung+1 WHERE id=?", (json.dumps(d, ensure_ascii=False), z["id"]))
            zahl += len(neu)
    return zahl
