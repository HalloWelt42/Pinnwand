"""Personen über alle Boards (HELF-339): jede Person sieht die Personen ihrer Boards mit Rolle, der Besitzer der App
(anna) alle samt wartenden Einladungen, App-Zugängen und Zugang zur App. Ändern geht nur mit dem Recht "Mitglieder
verwalten" im jeweiligen Board, auch für den Besitzer der App. Einladen in mehrere Boards ist eine Änderung mit einem
Rückgängig."""

from __future__ import annotations

from conftest import Pinnwand
from test_app_person import HELFER
from test_verwaltung import abgelehnt, mit_bert, ok


async def personen(pw: Pinnwand, wer: str) -> dict:
    r = await pw.get(wer, "/personen")
    assert r.status_code == 200, r.text
    return r.json()


def kurz(p: dict) -> tuple:
    return (p["kellerwolke"], p["zustand"], [(b["kuerzel"], b["rolle"], b["verwalten"]) for b in p["boards"]])


async def test_mitglied_sieht_nur_seine_boards(pw: Pinnwand):
    await mit_bert(pw)                                                 # HAUS: anna Besitzer, bert Mitglied
    await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "cora", "rolle": "leser"}])
    s = await personen(pw, "bert")
    assert s["alle"] is False
    assert [kurz(p) for p in s["personen"]] == [
        ("bert", "angemeldet", [("HAUS", "mitglied", False)]),
        ("anna", "angemeldet", [("HAUS", "besitzer", False)]),
    ]
    assert all(p.get("zugang") is None for p in s["personen"])


async def test_besitzer_der_app_sieht_alle(pw: Pinnwand):
    await mit_bert(pw)
    await pw.board("bert", "Garage", "GAR")                            # anna ist dort nicht Mitglied
    await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "cora", "rolle": "leser"}])
    pw.kopf["helfer"] = HELFER
    await pw.stand("helfer")                                           # der Helfer hat ein Konto, aber kein Board
    s = await personen(pw, "anna")
    assert s["alle"] is True
    assert [(*kurz(p), p["zugang"]) for p in s["personen"]] == [
        ("anna", "angemeldet", [("HAUS", "besitzer", True), ("WERK", "besitzer", True)], "besitzer"),
        ("bert", "angemeldet", [("GAR", "besitzer", False), ("HAUS", "mitglied", True)], "freigeschaltet"),
        ("anna/Helfer", "angemeldet", [], "app"),
        ("cora", "wartet", [("WERK", "leser", True)], "freigeschaltet"),
    ]
    assert s["personen"][3]["konto"] is None and s["personen"][2]["app"] == "Helfer"


async def test_einladen_in_mehrere_boards(pw: Pinnwand):
    haus = await mit_bert(pw)
    werk = await pw.board("anna", "Werkstatt", "WERK")
    gar = await pw.board("bert", "Garage", "GAR")
    # anna darf in GAR keine Mitglieder verwalten: alles oder nichts
    await abgelehnt(pw, "anna", "/personen/einladen", {"kellerwolke": "cora", "boards": [haus["id"], gar["id"]]}, 403,
                    "Dir fehlt im Board Garage das Recht Mitglieder und Rollen verwalten")
    await abgelehnt(pw, "anna", "/personen/einladen", {"kellerwolke": "cora", "boards": []}, 400, "Wähle mindestens ein Board")
    a = await ok(pw, "anna", "/personen/einladen", {"kellerwolke": "cora", "boards": [haus["id"], werk["id"]], "rolle": "leser"})
    assert a["meldung"] == "cora ist in Haushalt und Werkstatt eingeladen und sieht sie ab sofort in der Seitenleiste"
    assert "cora" in pw.app.state.geruest.einstellungen.stand.weitere_konten
    cora = next(p for p in (await personen(pw, "anna"))["personen"] if p["kellerwolke"] == "cora")
    assert kurz(cora) == ("cora", "wartet", [("HAUS", "leser", True), ("WERK", "leser", True)])
    a = await ok(pw, "anna", "/personen/einladen", {"kellerwolke": "bert", "boards": [haus["id"], werk["id"]]})
    assert a["meldung"] == "bert ist in Werkstatt eingeladen und sieht es ab sofort in der Seitenleiste; in Haushalt war bert schon"
    await abgelehnt(pw, "anna", "/personen/einladen", {"kellerwolke": "bert", "boards": [haus["id"]]}, 409, "bert ist schon in Haushalt")
    # ein Rückgängig nimmt die ganze Einladung zurück
    a = await ok(pw, "anna", "/personen/einladen", {"kellerwolke": "dora", "boards": [haus["id"], werk["id"]]})
    await ok(pw, "anna", f"/rueckgaengig/{a['rueckgaengig']}")
    assert not any(p["kellerwolke"] == "dora" and p["boards"] for p in (await personen(pw, "anna"))["personen"])


async def test_einladen_braucht_das_recht_im_board(pw: Pinnwand):
    haus = await mit_bert(pw)                                          # bert ist Mitglied, ohne Mitglieder verwalten
    await abgelehnt(pw, "bert", "/personen/einladen", {"kellerwolke": "cora", "boards": [haus["id"]]}, 403,
                    "Dir fehlt im Board Haushalt das Recht Mitglieder und Rollen verwalten")
