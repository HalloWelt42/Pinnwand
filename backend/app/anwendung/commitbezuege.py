"""Commit-Bezüge zusammenlegen (HELF-339, Datenmenge): einmal beim Start, in einer Transaktion.

Bis dahin hing ein Commit je Repo an der Karte, mit Nachricht und Dateien in jeder Zeile. Arbeitskopien gelten als eigene
Repos, also stand derselbe Commit oft Dutzende Male an einer Karte, und der Stand jeder Person trug alle Texte mit (im
Betrieb 49 MB von 62). Jetzt gibt es je Hash und Karte einen schlanken Bezug; Nachricht, Dateien und Fundorte holt die
geöffnete Karte aus der Tabelle `commits`.

Aus mehreren alten Zeilen eines Paares gilt die stärkste: von Hand vor dem Schlüssel in der Nachricht vor einem
Vorschlag, und gelöst, wenn keine davon noch gilt. Rückgängig für Änderungen an den alten Zeilen gibt es danach nicht
mehr (die Zeilen sind fort). Läuft nur, solange alte Zeilen da sind; ein zweiter Lauf ändert nichts."""

from __future__ import annotations

import json
import sqlite3

from .commits import bezug_kennung

#: Vorrang beim Zusammenlegen: was gilt, vor dem Gelösten; unter Gleichen die Art
_ART = {"hand": 0, "kennung": 1, "vorschlag": 2}
#: Felder eines schlanken Bezugs
_FELDER = ("hash", "karte", "board", "art", "grund", "geloest", "von", "am")


def _staerkste(zeilen: list[dict]) -> dict:
    return min(zeilen, key=lambda d: (bool(d.get("geloest")), _ART.get(d.get("art", ""), 3), d.get("am") or ""))


def zusammenlegen(v: sqlite3.Connection) -> int:
    """Legt alte Bezüge (mit Nachricht, je Repo) je Hash und Karte zusammen. Ergebnis: wie viele alte Zeilen es waren."""
    alt = [{**json.loads(z["daten"]), "id": z["id"]}
           for z in v.execute("SELECT id, daten FROM commitbezuege WHERE json_extract(daten, '$.commit') IS NOT NULL")]
    if not alt:
        return 0
    paare: dict[tuple[str, str], list[dict]] = {}
    for d in alt:
        paare.setdefault((d["hash"], d["karte"]), []).append(d)
    v.executemany("DELETE FROM commitbezuege WHERE id=?", [(d["id"],) for d in alt])
    for (hash, karte), zeilen in paare.items():
        d = _staerkste(zeilen)
        neu = {"id": bezug_kennung(hash, karte), **{f: d[f] for f in _FELDER if d.get(f) is not None}}
        v.execute("INSERT OR REPLACE INTO commitbezuege (id, fassung, daten, commitkennung, karte, board) VALUES (?, 1, ?, ?, ?, ?)",
                  (neu["id"], json.dumps(neu, ensure_ascii=False), hash, karte, neu["board"]))
    v.execute("UPDATE journal SET rueckgaengig=0 WHERE rueckgaengig=1 AND EXISTS "
              "(SELECT 1 FROM json_each(journal.bilder) WHERE json_extract(value, '$.tabelle') = 'commitbezuege')")
    return len(alt)
