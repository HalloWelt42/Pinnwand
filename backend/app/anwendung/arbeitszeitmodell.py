"""Zeitkonten aus der Zeit vor dem Arbeitszeitmodell (HELF-339) bekommen beim Start ihre Felder `modell` und `plan`.

Der Stand liefert gespeicherte Zeilen, wie sie liegen; die Vorgaben des Modells greifen dort nicht. Ältere Fassungen
eines Zeitkontos hatten weder Modell noch Wochenplan, und die Seite Arbeitszeit las dann `plan` einer Zeile ohne Plan
(Fehler im Neubau mit den übernommenen Daten, 05.12.2026). Nachgetragen wird, was das Modell als Vorgabe kennt:
Wochenstunden gleich verteilt, wie diese Fassungen gerechnet wurden, und ein leerer Plan. Vorhandene Werte bleiben."""

from __future__ import annotations

import json
import sqlite3

from ..modell import Zeitkonto


def nachtragen(v: sqlite3.Connection) -> int:
    """Ergebnis: wie viele Fassungen ergänzt wurden; ein zweiter Lauf ändert nichts."""
    zahl = 0
    for z in v.execute("SELECT id, daten FROM zeitkonten").fetchall():
        alt = json.loads(z["daten"])
        neu = {**Zeitkonto.model_validate(alt).json_daten(), **alt}
        if neu != alt:
            v.execute("UPDATE zeitkonten SET daten=?, fassung=fassung+1 WHERE id=?", (json.dumps(neu, ensure_ascii=False), z["id"]))
            zahl += 1
    return zahl
