"""Am Zug (HELF-339, HELF-578): eine Karte wartet auf jemanden, wenn der letzte Kommentar ausdrücklich fragt, oder wenn ihr
Board eine Spalte so einstellt, dass sie auf Prüfung wartet. Von selbst tut das keine Spalte."""

from __future__ import annotations

from conftest import Pinnwand
from test_verwaltung import ok, spalte


async def _letzter(pw: Pinnwand, karte: str) -> dict:
    return next(k for k in (await pw.stand("anna"))["karten"] if k["id"] == karte)["letzterKommentar"]


async def test_keine_spalte_wartet_von_selbst(pw: Pinnwand):
    b = await pw.board("anna", "Projekt", "PROJ", vorlage="v-projekt")
    assert not [s["name"] for s in b["spalten"] if s.get("pruefung")]


async def test_frage_gilt_bis_zum_naechsten_kommentar(pw: Pinnwand):
    """Der Stand sagt je Karte, ob der letzte Kommentar fragt; ein Bericht fragt nicht, eine Antwort beendet die Frage."""
    k = await pw.karte("anna", await pw.board("anna", "Haus", "HAUS"), "Fenster")
    await ok(pw, "anna", f"/karten/{k['id']}/kommentieren", {"text": "Fertig, geprüft."})
    assert (await _letzter(pw, k["id"]))["frage"] is False
    r = await ok(pw, "anna", f"/karten/{k['id']}/kommentieren", {"text": "Holz oder Kunststoff?", "frage": True})
    assert r["meldung"] == "Frage an HAUS-1 gespeichert"
    assert (await _letzter(pw, k["id"]))["frage"] is True
    ganz = (await pw.get("anna", "/karten/HAUS-1")).json()
    assert [c["frage"] for c in ganz["kommentare"]] == [False, True]
    await ok(pw, "anna", f"/karten/{k['id']}/kommentieren", {"text": "Holz"})
    assert (await _letzter(pw, k["id"]))["frage"] is False


async def test_schalter_an_der_spalte(pw: Pinnwand):
    b = await pw.board("anna", "Projekt", "PROJ", vorlage="v-projekt")
    r = await ok(pw, "anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Geplant')}/aendern", {"pruefung": True})
    assert r["meldung"] == "Spalte Geplant: wartet auf Prüfung"
    r = await pw.post("anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Erledigt')}/aendern", {"pruefung": True})
    assert r.status_code == 400 and "Erledigt" in r.json()["detail"]
