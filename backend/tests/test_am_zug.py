"""Am Zug (HELF-339): eine Spalte "wartet auf Prüfung"; wer dort zuständig ist, ist am Zug. Die Vorlage Projekt markiert
ihre Prüfung, der Start trägt die Eigenschaft in bestehenden Boards nach, der Schalter an der Spalte stellt sie um."""

from __future__ import annotations

import json

from conftest import Pinnwand
from test_verwaltung import ok, spalte


async def test_vorlage_markiert_pruefung(pw: Pinnwand):
    b = await pw.board("anna", "Projekt", "PROJ", vorlage="v-projekt")
    assert {s["name"] for s in b["spalten"] if s.get("pruefung")} == {"Prüfung"}


async def test_schalter_an_der_spalte(pw: Pinnwand):
    b = await pw.board("anna", "Projekt", "PROJ", vorlage="v-projekt")
    r = await ok(pw, "anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Geplant')}/aendern", {"pruefung": True})
    assert r["meldung"] == "Spalte Geplant: wartet auf Prüfung"
    r = await pw.post("anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Erledigt')}/aendern", {"pruefung": True})
    assert r.status_code == 400 and "Erledigt" in r.json()["detail"]


async def test_nachtrag_beim_start(pw: Pinnwand):
    from app.anwendung import pruefspalte
    b = await pw.board("anna", "Helfer", "HELF")

    def ohne_feld(v):
        d = json.loads(v.execute("SELECT daten FROM boards WHERE id=?", (b["id"],)).fetchone()["daten"])
        for s in d["spalten"]:
            s.pop("pruefung", None)
        d["spalten"].insert(2, {**d["spalten"][1], "id": "s-pruef", "name": "Prüfung"})
        v.execute("UPDATE boards SET daten=? WHERE id=?", (json.dumps(d), b["id"]))
    db = pw.app.state.dienste.anwendung.v.db
    await db.transaktion(ohne_feld)
    assert await db.transaktion(pruefspalte.nachtragen) == 1
    assert await db.transaktion(pruefspalte.nachtragen) == 0, "ein zweiter Lauf ändert nichts"
    await ok(pw, "anna", f"/boards/{b['id']}/spalten/s-pruef/aendern", {"pruefung": False})
    assert await db.transaktion(pruefspalte.nachtragen) == 0, "aus bleibt aus"
