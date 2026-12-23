"""Vorschläge und Stand der Karte (HELF-582): ein Vorschlag steht nicht im Board und misst keine Zeit, bis ihn jemand
annimmt; Später und Verworfen löschen nichts. Der Stand sagt in zwei Sätzen, was fertig ist und was fehlt."""

from __future__ import annotations

from conftest import Pinnwand
from test_app_person import HELFER
from test_verwaltung import abgelehnt, ok, spalte


async def _vorschlag(pw: Pinnwand, wer: str, b: dict, titel: str, **mehr) -> dict:
    a = await ok(pw, wer, f"/boards/{b['id']}/vorschlaege", {"titel": titel, **mehr})
    return next(g["daten"] for g in a["geaendert"] if g["tabelle"] == "karten")


async def _entscheiden(pw: Pinnwand, k: dict, wie: str) -> dict:
    return await ok(pw, "anna", f"/karten/{k['id']}/vorschlag/entscheiden", {"entscheidung": wie})


async def test_vorschlagen_und_annehmen(pw: Pinnwand):
    b = await pw.board("anna", "Helfer", "HELF")
    alt = await pw.karte("anna", b, "Schon da")
    pw.kopf["helfer"] = HELFER
    k = await _vorschlag(pw, "helfer", b, "Alles gepackt senden", nutzen=" Seiten laden schneller ", aufwand="klein",
                         heute="ungepackt", danach="gepackt", aus="HELF-1")
    assert (k["schluessel"], k["art"]) == ("HELF-2", "vorschlag")
    assert k["vorschlag"] == {"nutzen": "Seiten laden schneller", "aufwand": "klein", "heute": "ungepackt",
                              "danach": "gepackt", "aus": "HELF-1", "entscheidung": "offen"}
    await abgelehnt(pw, "anna", "/timer/starten", {"karte": k["id"]}, 400, "Ein Vorschlag hat keine Zeiterfassung")

    # später, verworfen, wieder offen: die Karte bleibt ein Vorschlag
    for wie, meldung in (("spaeter", "HELF-2 auf Später gelegt"), ("verworfen", "HELF-2 verworfen"), ("offen", "HELF-2 wieder offen")):
        assert (await _entscheiden(pw, k, wie))["meldung"] == meldung
        c = await pw.ganz("anna", k)
        assert (c["art"], c["vorschlag"]["entscheidung"]) == ("vorschlag", wie)
    assert (await _entscheiden(pw, k, "offen"))["geaendert"] == []

    # annehmen: Arbeit, oben in der ersten offenen Spalte; das Alter zählt ab jetzt
    pw.zeiger.zeit = pw.zeiger.zeit.replace(hour=15)
    a = await _entscheiden(pw, k, "angenommen")
    assert a["meldung"] == "HELF-2 angenommen, jetzt in Offen"
    c = await pw.ganz("anna", k)
    assert (c["art"], c["spalte"], c["vorschlag"]["entscheidung"]) == ("arbeit", spalte(b, "Offen"), "angenommen")
    assert c["bewegtAm"][11:13] == "15" and c["reihe"] < (await pw.ganz("anna", alt))["reihe"]
    assert c["vorschlag"]["nutzen"] == "Seiten laden schneller" and c["verlauf"][-1]["text"] == "hat den Vorschlag angenommen"
    await abgelehnt(pw, "anna", f"/karten/{k['id']}/vorschlag/entscheiden", {"entscheidung": "verworfen"}, 409, "HELF-2 ist kein Vorschlag (mehr)")
    r = await pw.post("anna", f"/rueckgaengig/{a['rueckgaengig']}")
    assert r.status_code == 200 and (await pw.ganz("anna", k))["art"] == "vorschlag"


async def test_verschieben_nimmt_an_und_startet_die_zeit(pw: Pinnwand):
    """Nimmt der Helfer einen Vorschlag gleich in Arbeit, ist er angenommen, und seine Uhr läuft."""
    b = await pw.board("anna", "Helfer", "HELF")
    pw.kopf["helfer"] = HELFER
    helfer = (await pw.stand("helfer"))["ich"]
    b = next(x for x in (await pw.stand("anna"))["boards"] if x["id"] == b["id"])
    k = await _vorschlag(pw, "helfer", b, "Gleich machen")
    await ok(pw, "helfer", f"/karten/{k['id']}/verschieben", {"nach": spalte(b, "In Arbeit")})
    assert (await pw.ganz("anna", k))["art"] == "arbeit"
    assert [t["konto"] for t in (await pw.stand("anna"))["timer"] if t.get("seit")] == [helfer]


async def test_karte_wird_vorschlag(pw: Pinnwand):
    """Eine offene Karte wird zum Vorschlag (Bestand "Vorschlag: ..."); erledigte und verknüpfte nicht."""
    b = await pw.board("anna", "Helfer", "HELF")
    k = await pw.karte("anna", b, "Vorschlag: Licht im Flur")
    await ok(pw, "anna", "/timer/starten", {"karte": k["id"]})
    pw.zeiger.zeit = pw.zeiger.zeit.replace(minute=30)
    await ok(pw, "anna", f"/karten/{k['id']}/vorschlag", {"titel": "Licht im Flur", "nutzen": "Man sieht die Stufe", "aufwand": "mittel"})
    c = await pw.ganz("anna", k)
    assert (c["titel"], c["art"], c["vorschlag"]["aufwand"]) == ("Licht im Flur", "vorschlag", "mittel")
    assert not [t for t in (await pw.stand("anna"))["timer"] if t.get("seit")], "die Uhr endet und bucht"
    # nur Gesendetes ändert sich, null entfernt
    await ok(pw, "anna", f"/karten/{k['id']}/vorschlag", {"aufwand": None})
    v = (await pw.ganz("anna", k))["vorschlag"]
    assert v["nutzen"] == "Man sieht die Stufe" and "aufwand" not in v
    await abgelehnt(pw, "anna", f"/karten/{k['id']}/vorschlag", {"nutzen": "x" * 501}, 400,
                    "Nutzen hat höchstens 500 Zeichen; Ausführliches gehört in die Beschreibung")
    f = await pw.karte("anna", b, "Fertig")
    await ok(pw, "anna", f"/karten/{f['id']}/erledigen", {})
    await abgelehnt(pw, "anna", f"/karten/{f['id']}/vorschlag", {}, 400, "HELF-2 ist erledigt und kann kein Vorschlag mehr werden")


async def test_vorschlag_zaehlt_nicht_im_board(pw: Pinnwand):
    """Grenze, Platz, Papierkorb und das Löschen einer Spalte sehen Vorschläge nicht als Karten des Boards; geht ihre
    Spalte, bleiben sie Vorschläge."""
    b = await pw.board("anna")
    offen = spalte(b, "Offen")
    await ok(pw, "anna", f"/boards/{b['id']}/spalten/{offen}/aendern", {"grenze": 1})
    v = await _vorschlag(pw, "anna", b, "Später mal")
    r = await pw.post("anna", f"/boards/{b['id']}/karten", {"titel": "Eins"})
    assert "Grenze" not in r.json()["meldung"]
    # Papierkorb und zurück
    a = await ok(pw, "anna", "/karten/in-papierkorb", {"ids": [v["id"]]})
    assert (await pw.post("anna", f"/rueckgaengig/{a['rueckgaengig']}")).status_code == 200
    await ok(pw, "anna", f"/boards/{b['id']}/spalten/{offen}/loeschen", {"nach": spalte(b, "In Arbeit")})
    c = await pw.ganz("anna", v)
    assert (c["art"], c["spalte"]) == ("vorschlag", spalte(b, "In Arbeit"))


async def test_vorschlag_bleibt_vorschlag(pw: Pinnwand):
    """Wird seine Spalte zur Erledigt-Spalte oder zieht er in ein anderes Board, gilt er weder als erledigt noch als
    angenommen."""
    b = await pw.board("anna")
    anderes = await pw.board("anna", "Garten", "GART")
    v = await _vorschlag(pw, "anna", b, "Hecke schneiden", aufwand="mittel")
    k = await pw.karte("anna", b, "Eine Aufgabe")
    await ok(pw, "anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Offen')}/erledigt", {})
    c = await pw.ganz("anna", v)
    assert c["art"] == "vorschlag" and "abgeschlossen" not in c and c["spalte"] != spalte(b, "Offen")
    assert (await pw.ganz("anna", k))["abgeschlossen"], "die Aufgabe daneben ist erledigt"
    await ok(pw, "anna", f"/karten/{v['id']}/umziehen", {"board": anderes["id"], "spalte": spalte(anderes, "Erledigt")})
    c = await pw.ganz("anna", v)
    assert (c["art"], c["board"], c["spalte"], c["vorschlag"]["entscheidung"]) == ("vorschlag", anderes["id"], spalte(anderes, "Offen"), "offen")
    assert "abgeschlossen" not in c


async def test_spalte_loeschen_laesst_vorschlaege_stehen(pw: Pinnwand):
    """Eine Spalte, in der nur Vorschläge hängen, ist leer: sie geht ohne Ziel, die Vorschläge bleiben."""
    b = await pw.board("anna")
    v = await _vorschlag(pw, "anna", b, "Später mal")
    await ok(pw, "anna", f"/boards/{b['id']}/spalten/{spalte(b, 'Offen')}/loeschen", {})
    c = await pw.ganz("anna", v)
    assert (c["art"], c["spalte"]) == ("vorschlag", spalte(b, "In Arbeit"))


async def test_stand_der_karte(pw: Pinnwand):
    b = await pw.board("anna", einladungen=[{"kellerwolke": "bert", "rolle": "leser"}])
    await pw.anmelden("bert")
    await pw.stand("bert")
    k = await pw.karte("anna", b, "Regal bauen")
    pfad = f"/karten/{k['id']}/stand"
    assert (await ok(pw, "anna", pfad, {"fertig": " Bretter gesägt ", "fehlt": "Schrauben"}))["meldung"] == "HAUS-1: Stand gespeichert"
    c = next(x for x in (await pw.stand("anna"))["karten"] if x["id"] == k["id"])
    assert c["stand"] == {"fertig": "Bretter gesägt", "fehlt": "Schrauben", "von": "1", "zeit": "2026-10-27T10:00:00"}
    assert (await ok(pw, "anna", pfad, {"fertig": "Bretter gesägt", "fehlt": "Schrauben"}))["geaendert"] == []
    await ok(pw, "anna", pfad, {"fertig": "Alles"})
    e = (await pw.ganz("anna", k))["verlauf"][-1]
    assert (e["text"], e["vorher"]) == ("hat den Stand geschrieben", "Fertig: Bretter gesägt\nFehlt: Schrauben")
    assert (await ok(pw, "anna", pfad, {}))["meldung"] == "HAUS-1: Stand entfernt"
    assert "stand" not in await pw.ganz("anna", k)
    await abgelehnt(pw, "anna", pfad, {"fehlt": "x" * 301}, 400,
                    "Fertig und Fehlt haben je höchstens 300 Zeichen; mehr gehört in einen Kommentar")
    assert (await pw.post("bert", pfad, {"fertig": "Nein"})).status_code == 403
