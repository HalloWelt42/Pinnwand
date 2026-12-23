"""Datenmenge senken (HELF-339): Stand, Ereignisse und Archiv tragen Karten ohne Kommentare und Verlauf, mit ihrer
Zusammenfassung; die ganze Karte kommt einzeln. Die Volltextsuche findet Kommentare über den Server."""

from __future__ import annotations

from conftest import Pinnwand
from test_verwaltung import mit_bert, ok


async def test_karte_im_stand_ohne_texte(pw: Pinnwand):
    b = await mit_bert(pw)
    k = await pw.karte("anna", b, "Fenster")
    pw.zeiger.zeit = pw.zeiger.zeit.replace(hour=11)
    a = await ok(pw, "bert", f"/karten/{k['id']}/kommentieren", {"text": "Rahmen ist morsch"})
    # die Antwort der Änderung: zugeschnitten
    neu = next(g["daten"] for g in a["geaendert"] if g["tabelle"] == "karten")
    assert "kommentare" not in neu and "verlauf" not in neu
    assert (neu["kommentarzahl"], neu["letzterKommentar"], neu["verlaufzahl"]) == (1, {"von": "2", "zeit": "2026-10-27T11:00:00", "frage": False}, 2)
    # der Stand ebenso
    c = next(x for x in (await pw.stand("anna"))["karten"] if x["id"] == k["id"])
    assert {x: c.get(x) for x in ("kommentarzahl", "verlaufzahl", "angelegtVon")} == {"kommentarzahl": 1, "verlaufzahl": 2, "angelegtVon": "1"}
    assert c["zuletzt"]["text"] == "hat kommentiert"
    # die ganze Karte einzeln
    voll = await pw.ganz("bert", k)
    assert [x["text"] for x in voll["kommentare"]] == ["Rahmen ist morsch"] and len(voll["verlauf"]) == 2


async def test_kommentarsuche(pw: Pinnwand):
    b = await mit_bert(pw)
    k1 = await pw.karte("anna", b, "Fenster")
    k2 = await pw.karte("anna", b, "Keller")
    await ok(pw, "anna", f"/karten/{k1['id']}/kommentieren", {"text": "Der RAHMEN ist morsch"})
    await ok(pw, "anna", f"/karten/{k2['id']}/kommentieren", {"text": "Rahmen und Tür"})
    await ok(pw, "anna", f"/karten/{k2['id']}/kommentieren", {"text": "Größe passt"})
    r = await pw.get("bert", "/suche/kommentare?wort=rahmen&wort=größe&wort=dach")
    assert r.json() == {k1["id"]: ["rahmen"], k2["id"]: ["rahmen", "größe"]}
    assert (await pw.get("bert", "/suche/kommentare")).json() == {}
    # wer nicht im Board ist, findet nichts darin
    await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "cora", "rolle": "mitglied"}])
    await pw.anmelden("cora")
    assert (await pw.get("cora", "/suche/kommentare?wort=rahmen")).json() == {}
