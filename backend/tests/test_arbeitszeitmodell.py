"""Arbeitszeitmodell (HELF-339): ohne Soll, Wochenstunden oder Wochenplan je Fassung des Zeitkontos; Freizeit je Board
geht nicht ins Ist; ein App-Zugang führt sein Zeitkonto ohne Soll."""

from __future__ import annotations

import json

from app.modell import Zeitkonto, Zeitkontoangabe
from app.regeln.arbeitszeit import soll_am, zeitkonto_aus, zeitkonto_fehler
from conftest import Pinnwand
from test_app_person import HELFER
from test_berichte import KONTO, mit_zeiten, vorschau
from test_verwaltung import abgelehnt, ok

PLAN = [0, 8 * 60, 8 * 60, 4 * 60, 0, 0, 0]          # So frei, Mo 8, Di 8, Mi 4, Do bis Sa frei


def _fassung(**angabe) -> Zeitkonto:
    return zeitkonto_aus("zk", "1", Zeitkontoangabe(ab="2026-01-01", bundesland="Sachsen-Anhalt", **angabe))


def test_wochenplan_leitet_tage_und_stunden_ab():
    k = _fassung(modell="wochenplan", plan=PLAN, urlaubsanspruch=15)
    assert (k.tage, k.wochenstunden) == ([1, 2, 3], 20)
    assert soll_am(k, [], "2026-11-30").soll_sek == 8 * 3600          # Montag
    assert soll_am(k, [], "2026-12-02").soll_sek == 4 * 3600          # Mittwoch
    assert soll_am(k, [], "2026-12-03").grund == "arbeitsfrei"        # Donnerstag


def test_ohne_soll_hat_kein_soll_und_keinen_urlaub():
    k = _fassung(modell="ohne-soll", wochenstunden=40, tage=[1, 2, 3, 4, 5], urlaubsanspruch=30)
    assert (k.tage, k.wochenstunden, k.urlaubsanspruch) == ([], 0, 0)
    s = soll_am(k, [], "2026-11-30")
    assert (s.soll_sek, s.grund) == (0, "ohne-soll")


def test_fehler_des_wochenplans():
    assert zeitkonto_fehler(Zeitkontoangabe(ab="2026-01-01", bundesland="Bayern", modell="wochenplan", plan=[60] * 6))
    assert zeitkonto_fehler(Zeitkontoangabe(ab="2026-01-01", bundesland="Bayern", modell="wochenplan", plan=[25 * 60] + [0] * 6))
    assert zeitkonto_fehler(Zeitkontoangabe(ab="2026-01-01", bundesland="Bayern", modell="ohne-soll")) is None


async def test_freizeit_board_zaehlt_nicht_ins_ist(pw: Pinnwand):
    b, k = await mit_zeiten(pw)
    a = await ok(pw, "anna", f"/boards/{b['id']}/einstellungen", {"freizeit": True})
    assert a["meldung"] == "Zeiten in Haushalt zählen ab jetzt als Freizeit"
    v = await vorschau(pw, "anna", art="stundennachweis", von="2026-10-26", bis="2026-10-26", personen=["1"])
    assert v["abschnitte"][0]["zeilen"][0][:5] == ["Mo 26.10.", "8:00", "0:00", "-8:00", "6:00"]


async def test_ohne_soll_im_nachweis_ohne_differenz(pw: Pinnwand):
    await mit_zeiten(pw)
    await ok(pw, "anna", "/zeitkonten", {"ab": "2026-01-01", "modell": "ohne-soll", "bundesland": "Nordrhein-Westfalen"})
    v = await vorschau(pw, "anna", art="stundennachweis", von="2026-10-26", bis="2026-10-26", personen=["1"])
    assert v["abschnitte"][0]["zeilen"][0][:4] == ["Mo 26.10.", "", "6:00", ""]


async def test_app_zugang_nur_ohne_soll(pw: Pinnwand):
    b, _ = await mit_zeiten(pw)
    pw.kopf["helfer"] = HELFER
    await abgelehnt(pw, "helfer", "/zeitkonten", KONTO, 400, "Ein App-Zugang führt sein Zeitkonto ohne Soll")


async def test_alte_fassung_bekommt_modell_und_plan(pw: Pinnwand):
    """Zeitkonten aus der Zeit vor dem Arbeitszeitmodell (übernommene Daten) tragen beim Start Modell und Plan nach."""
    from app.anwendung import arbeitszeitmodell
    await mit_zeiten(pw)                              # anna und bert mit je einem Zeitkonto
    db = pw.app.state.dienste.anwendung.v.db

    def wie_frueher(v):
        for z in v.execute("SELECT id, daten FROM zeitkonten").fetchall():
            d = json.loads(z["daten"])
            d.pop("modell"), d.pop("plan")
            v.execute("UPDATE zeitkonten SET daten=? WHERE id=?", (json.dumps(d), z["id"]))

    await db.transaktion(wie_frueher)
    assert all("plan" not in k for k in (await pw.stand("anna"))["zeitkonten"])
    assert await db.transaktion(arbeitszeitmodell.nachtragen) == 2
    assert await db.transaktion(arbeitszeitmodell.nachtragen) == 0, "ein zweiter Lauf ändert nichts"
    konten = (await pw.stand("anna"))["zeitkonten"]
    assert len(konten) == 2
    assert {(k["modell"], tuple(k["plan"]), k["wochenstunden"]) for k in konten} == {("wochenstunden", (), KONTO["wochenstunden"])}
