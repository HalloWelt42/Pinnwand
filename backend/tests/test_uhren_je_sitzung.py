"""Uhren je Sitzung (HELF-339): der Helfer nennt bei jeder Anfrage seine Sitzung (Kennung und Titel im Kopf). Die Uhr,
die die messende Spalte für ihn startet, trägt diese Sitzung. ticket.py meldet, wie es den Sitzungen geht; ist eine
beendet (archiviert, nicht mehr da oder länger still als die Frist), steht ihre Uhr als verwaist da und lässt sich bis
zur letzten Aktivität buchen. Arbeitet eine andere Sitzung an der Karte weiter, übernimmt sie die Uhr."""

from __future__ import annotations

from conftest import Pinnwand
from test_dran_misst import _helferboard, _zustaendig
from test_verwaltung import abgelehnt, ok, spalte
from test_zeit import eintraege, vor

A = {"X-Pinnwand-Sitzung": "local_a", "X-Pinnwand-Sitzungsname": "Pinnwand%20%C3%BCberarbeiten"}
B = {"X-Pinnwand-Sitzung": "local_b", "X-Pinnwand-Sitzungsname": "Wetterwarte"}


def als(pw: Pinnwand, sitzung: dict) -> None:
    pw.kopf["helfer"] = {k: v for k, v in pw.kopf["helfer"].items() if not k.startswith("X-Pinnwand")} | sitzung


async def uhren(pw: Pinnwand) -> list[dict]:
    return [t for t in (await pw.stand("anna"))["timer"] if t.get("seit")]


async def _helfer_arbeitet(pw: Pinnwand) -> tuple[dict, str, dict]:
    b, helfer = await _helferboard(pw)
    k = await pw.karte("anna", b, "Ticket")
    await _zustaendig(pw, k, [helfer])
    als(pw, A)
    await ok(pw, "helfer", f"/karten/{k['id']}/verschieben", {"nach": spalte(b, "In Arbeit")})
    return b, helfer, k


async def test_uhr_traegt_die_sitzung(pw: Pinnwand):
    _, helfer, k = await _helfer_arbeitet(pw)
    [t] = await uhren(pw)
    assert (t["konto"], t["karte"], t["sitzung"]) == (helfer, k["id"], {"id": "local_a", "name": "Pinnwand überarbeiten"})
    assert "verwaist" not in t


async def test_beendete_sitzung_macht_die_uhr_verwaist(pw: Pinnwand):
    _, helfer, k = await _helfer_arbeitet(pw)                          # Uhr seit 09:00
    vor(pw, 40)
    r = await pw.post("helfer", "/sitzungen/melden", {"sitzungen": [{"id": "local_a", "aktiv": "2026-10-27T09:40:00"}]})
    assert r.json() == {"gesucht": ["local_a"]}
    assert "verwaist" not in (await uhren(pw))[0], "still seit 0 Minuten: arbeitet noch"
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": [{"id": "local_a", "name": "Neuer Titel", "archiviert": True,
                                                                "aktiv": "2026-10-27T09:25:00"}]})
    [t] = await uhren(pw)
    assert (t["verwaist"], t["sitzung"]["name"]) == ("2026-10-27T09:25:00", "Neuer Titel")
    # anna darf Zeiten anderer bearbeiten und bucht bis zur letzten Aktivität
    await abgelehnt(pw, "anna", "/timer/gibtsnicht/verwaist-buchen", {}, 404, "Diese Uhr läuft nicht mehr")
    a = await ok(pw, "anna", f"/timer/{t['id']}/verwaist-buchen")
    assert a["meldung"] == "Verwaiste Uhr von Helfer auf HELF-1 bis 09:25 gebucht (0:25)"
    assert await uhren(pw) == []
    assert [e["sekunden"] for e in await eintraege(pw, "anna", k) if e["konto"] == helfer] == [25 * 60]


async def test_lange_stille_gilt_als_beendet(pw: Pinnwand):
    await _helfer_arbeitet(pw)
    vor(pw, 4 * 60)                                                    # 13:00, still seit 09:30: über 3 Stunden
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": [{"id": "local_a", "aktiv": "2026-10-27T09:30:00"}]})
    assert (await uhren(pw))[0]["verwaist"] == "2026-10-27T09:30:00"
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": [{"id": "local_a", "aktiv": "2026-10-27T12:59:00"}]})
    assert "verwaist" not in (await uhren(pw))[0], "wieder tätig: nicht mehr verwaist"


async def test_andere_sitzung_uebernimmt(pw: Pinnwand):
    b, _, k = await _helfer_arbeitet(pw)
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": [{"id": "local_a", "fehlt": True}]})
    assert (await uhren(pw))[0]["verwaist"]
    als(pw, B)
    await ok(pw, "helfer", f"/karten/{k['id']}/verschieben", {"nach": spalte(b, "Offen")})
    await ok(pw, "helfer", f"/karten/{k['id']}/verschieben", {"nach": spalte(b, "In Arbeit")})
    [t] = await uhren(pw)
    assert t["sitzung"] == {"id": "local_b", "name": "Wetterwarte"} and "verwaist" not in t


async def test_nur_app_zugaenge_melden(pw: Pinnwand):
    await _helfer_arbeitet(pw)
    await abgelehnt(pw, "anna", "/sitzungen/melden", {"sitzungen": []}, 403, "Nur App-Zugänge melden Sitzungen")
    [t] = await uhren(pw)
    await abgelehnt(pw, "anna", f"/timer/{t['id']}/verwaist-buchen", {}, 409, "Diese Uhr ist nicht verwaist: ihre Sitzung arbeitet noch")


async def test_uhr_ohne_sitzung_endet_mit_der_letzten_spur(pw: Pinnwand):
    """Uhren aus der Zeit vor den Sitzungen: ist die Karte länger still als die Frist, sind sie verwaist und werden bis
    zur letzten Spur ihres Kontos gebucht, statt ewig weiterzulaufen (HELF-578)."""
    b, helfer = await _helferboard(pw)
    k = await pw.karte("anna", b, "Ticket")
    await _zustaendig(pw, k, [helfer])
    als(pw, {})
    await ok(pw, "helfer", f"/karten/{k['id']}/verschieben", {"nach": spalte(b, "In Arbeit")})
    [t] = await uhren(pw)
    assert "sitzung" not in t
    vor(pw, 30)
    await ok(pw, "helfer", f"/karten/{k['id']}/kommentieren", {"text": "Zwischenstand"})
    vor(pw, 60)
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": []})
    assert "verwaist" not in (await uhren(pw))[0], "erst eine Stunde still"
    vor(pw, 48 * 60)
    await ok(pw, "anna", f"/karten/{k['id']}/kommentieren", {"text": "Wie steht es?"})     # fremde Spuren zählen nicht
    await ok(pw, "helfer", "/sitzungen/melden", {"sitzungen": []})
    assert (await uhren(pw))[0]["verwaist"]
    await ok(pw, "anna", f"/timer/{t['id']}/verwaist-buchen")
    assert await uhren(pw) == []
    assert [e["sekunden"] for e in await eintraege(pw, "anna", k) if e["konto"] == helfer] == [30 * 60]
