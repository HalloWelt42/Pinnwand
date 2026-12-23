"""Commits an Karten (HELF-35): Einspielen nur durch den Besitzer der App, Verknüpfen über den Schlüssel in der Nachricht
(auch frühere Schlüssel), wiederholtes Einspielen ohne Doppel, ein neuer Verweis zieht nach, von Hand verknüpfen und
lösen mit Rückgängig, ein gelöster Bezug kommt nicht wieder, Suche, Sicht nur für Mitglieder, Umzug nimmt Bezüge mit."""

from __future__ import annotations

import json

from conftest import Pinnwand
from test_verwaltung import abgelehnt, mit_bert, ok

from app.anwendung.commits import schluessel_in

REPO = {"kennung": "HalloWelt42/Pinnwand", "name": "Pinnwand", "quelle": "GitHub",
        "verweis": "https://github.com/HalloWelt42/Pinnwand/commit/{hash}"}


def commit(h: str, nachricht: str, zeit: str = "2026-10-30T10:00:00") -> dict:
    return {"hash": h * 40 if len(h) == 1 else h, "autor": "HalloWelt42", "zeit": zeit, "nachricht": nachricht,
            "dateien": ["backend/app/main.py"]}


async def einspielen(pw: Pinnwand, *commits: dict, wer: str = "anna", repo: dict = REPO) -> dict:
    return await ok(pw, wer, "/commits/einspielen", {"repo": repo, "commits": list(commits)})


async def bezuege(pw: Pinnwand, wer: str = "anna") -> list[dict]:
    return (await pw.stand(wer))["commitbezuege"]


async def an_karte(pw: Pinnwand, wer: str, karte: str) -> list[dict]:
    r = await pw.get(wer, f"/karten/{karte}/commits")
    assert r.status_code == 200, r.text
    return r.json()


def test_schluessel_in_nachrichten():
    assert schluessel_in("HELF-12: Fehler, auch HAUS-3 und HELF-12 wieder") == ["HELF-12", "HAUS-3"]
    assert schluessel_in("UTF-8 und x-HAUS-3, HAUS-03, haus-4, HAUS-5x") == ["UTF-8", "HAUS-3"]      # nur Schlüsselform
    assert schluessel_in("(HAUS-7), [HAUS-8]") == ["HAUS-7", "HAUS-8"]


async def test_einspielen_verknuepft_ueber_den_schluessel(pw: Pinnwand):
    b = await mit_bert(pw)
    await pw.karte("anna", b, "Fenster")
    await pw.karte("anna", b, "Keller")
    journal = await pw.app.state.dienste.anwendung.v.db.zeile("SELECT count(*) AS n FROM journal")
    r = await einspielen(pw, commit("a", "HAUS-1: Fenster gedichtet"), commit("b", "HAUS-1, HAUS-2 und UTF-9"),
                         commit("c", "ohne Bezug"))
    assert r == {"neu": 3, "verknuepft": 3}
    # Eingespieltes kommt nicht ins Journal
    assert (await pw.app.state.dienste.anwendung.v.db.zeile("SELECT count(*) AS n FROM journal"))["n"] == journal["n"]
    bz = await bezuege(pw, "bert")                                  # Mitglieder sehen sie
    assert sorted((x["hash"][:1], x["karte"] == b["id"]) for x in bz) == [("a", False), ("b", False), ("b", False)]
    # im Stand nur der schlanke Bezug; Nachricht, Dateien und Fundorte bringt die geöffnete Karte (HELF-339)
    erster = next(x for x in bz if x["hash"].startswith("a"))
    assert set(erster) == {"id", "hash", "karte", "board", "art", "geloest", "von", "am", "fassung"}
    c = next(x for x in await an_karte(pw, "bert", erster["karte"]) if x["hash"] == erster["hash"])
    assert (c["id"], c["art"], c["nachricht"], c["dateien"]) == (erster["id"], "kennung", "HAUS-1: Fenster gedichtet", ["backend/app/main.py"])
    assert c["orte"] == [{"repo": "HalloWelt42/Pinnwand", "name": "Pinnwand", "quelle": "GitHub",
                          "verweis": "https://github.com/HalloWelt42/Pinnwand/commit/" + "a" * 40}]
    # noch einmal dasselbe: nichts Neues, kein Doppel
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster gedichtet")) == {"neu": 0, "verknuepft": 0}
    assert len(await bezuege(pw)) == 3
    # ein anderer Verweis (Ziel des Repos geändert) zieht nach; lokal: ohne Verweis
    await einspielen(pw, commit("a", "HAUS-1: Fenster gedichtet"), repo={**REPO, "quelle": "lokal", "verweis": None})
    c = next(x for x in await an_karte(pw, "anna", erster["karte"]) if x["hash"] == erster["hash"])
    assert (c["orte"][0]["quelle"], c["orte"][0]["verweis"]) == ("lokal", None)


async def test_arbeitskopien_zaehlen_einmal(pw: Pinnwand):
    """Derselbe Commit aus Repo und Arbeitskopien hängt einmal an der Karte, mit allen Fundorten (der mit Verweis vorn)."""
    b = await mit_bert(pw)
    k = await pw.karte("anna", b, "Fenster")
    lokal = {"kennung": "lokal/Pinnwand", "name": "Pinnwand", "quelle": "lokal"}
    kopie = {"kennung": "lokal/Pinnwand-HAUS-1", "name": "Pinnwand-HAUS-1", "quelle": "lokal"}
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster"), repo=kopie) == {"neu": 1, "verknuepft": 1}
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster"), repo=lokal) == {"neu": 1, "verknuepft": 0}
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster")) == {"neu": 1, "verknuepft": 0}
    assert len(await bezuege(pw)) == 1
    [c] = await an_karte(pw, "bert", k["id"])
    assert [o["repo"] for o in c["orte"]] == ["HalloWelt42/Pinnwand", "lokal/Pinnwand", "lokal/Pinnwand-HAUS-1"]
    # die Suche nennt ihn einmal, mit dem ersten Fundort
    r = await pw.get("anna", f"/karten/{k['id']}/commits/suche?text=fenster")
    assert [x["id"] for x in r.json()] == ["HalloWelt42/Pinnwand@" + "a" * 40]
    # gelöst ist er für alle Fundorte gelöst
    bezug = (await bezuege(pw))[0]
    await pw.c.delete(f"/api/v1/karten/{k['id']}/commits/{bezug['id']}", headers=pw.kopf["anna"])
    await einspielen(pw, commit("a", "HAUS-1: Fenster"), repo={**kopie, "kennung": "lokal/Pinnwand-HAUS-2"})
    assert await an_karte(pw, "anna", k["id"]) == []
    # wer nicht im Board ist, bekommt die Commits der Karte nicht
    await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "cora", "rolle": "mitglied"}])
    await pw.anmelden("cora")
    r = await pw.get("cora", f"/karten/{k['id']}/commits")
    assert (r.status_code, r.json()["detail"]) == (404, "Diese Karte gibt es nicht oder du siehst sie nicht")


async def test_nur_der_besitzer_der_app_spielt_ein(pw: Pinnwand):
    await mit_bert(pw)
    await abgelehnt(pw, "bert", "/commits/einspielen", {"repo": REPO, "commits": [commit("a", "HAUS-1")]}, 403,
                    "Commits spielt nur der Besitzer der App ein")
    r = await pw.post("anna", "/commits/einspielen", {"repo": REPO, "commits": [{**commit("a", "x"), "hash": "kein hash"}]})
    assert r.status_code == 422


async def test_sicht_nur_fuer_mitglieder(pw: Pinnwand):
    b = await pw.board("anna")
    await pw.karte("anna", b, "Fenster")
    await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "bert", "rolle": "mitglied"}])
    await pw.anmelden("bert")
    await einspielen(pw, commit("a", "HAUS-1"))
    assert len(await bezuege(pw)) == 1 and await bezuege(pw, "bert") == []


async def test_von_hand_verknuepfen_und_loesen(pw: Pinnwand):
    b = await mit_bert(pw)
    k1 = await pw.karte("anna", b, "Fenster")
    k2 = await pw.karte("anna", b, "Keller")
    await einspielen(pw, commit("a", "HAUS-1: Fenster"), commit("b", "Aufräumen im Keller", "2026-10-30T11:00:00"))
    # suchen und von Hand verknüpfen: nur der Besitzer der App (anna); bert sieht nur, was schon an der Karte hängt
    r = await pw.get("bert", f"/karten/{k2['id']}/commits/suche?text=keller")
    assert (r.status_code, r.json()["detail"]) == (403, "Commits suchen und von Hand verknüpfen darf nur der Besitzer der App")
    await abgelehnt(pw, "bert", f"/karten/{k2['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "b" * 40}, 403,
                    "Commits suchen und von Hand verknüpfen darf nur der Besitzer der App")
    # suchen: Anfang des Hashs oder Wörter der Nachricht
    r = await pw.get("anna", f"/karten/{k2['id']}/commits/suche?text=keller")
    assert [c["hash"][:1] for c in r.json()] == ["b"]
    r = await pw.get("anna", f"/karten/{k2['id']}/commits/suche?text=" + "a" * 6)
    assert [c["id"] for c in r.json()] == ["HalloWelt42/Pinnwand@" + "a" * 40]
    a = await ok(pw, "anna", f"/karten/{k2['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "b" * 40})
    assert a["meldung"] == "HAUS-2: Commit bbbbbbb verknüpft" and a["rueckgaengig"]
    await abgelehnt(pw, "anna", f"/karten/{k2['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "b" * 40}, 409,
                    "Commit bbbbbbb hängt schon an HAUS-2")
    await abgelehnt(pw, "anna", f"/karten/{k2['id']}/commits", {"commit": "x@1234567"}, 404, "Diesen Commit kennt die Pinnwand nicht")
    hand = next(x for x in await bezuege(pw) if x["karte"] == k2["id"])
    assert hand["art"] == "hand" and hand["von"] == (await pw.stand("anna"))["ich"]
    # von Hand gelöst: weg; Rückgängig bringt ihn zurück
    r = await pw.c.delete(f"/api/v1/karten/{k2['id']}/commits/{hand['id']}", headers=pw.kopf["bert"])
    assert r.json()["meldung"] == "HAUS-2: Commit bbbbbbb gelöst"
    assert [x for x in await bezuege(pw) if x["karte"] == k2["id"]] == []
    await ok(pw, "bert", f"/rueckgaengig/{r.json()['rueckgaengig']}")
    assert [x["art"] for x in await bezuege(pw) if x["karte"] == k2["id"]] == ["hand"]
    # aus der Nachricht gelöst: bleibt als gelöst stehen und kommt beim nächsten Einspielen nicht wieder
    auto = next(x for x in await bezuege(pw) if x["karte"] == k1["id"])
    r = await pw.c.delete(f"/api/v1/karten/{k1['id']}/commits/{auto['id']}", headers=pw.kopf["anna"])
    assert r.status_code == 200
    await einspielen(pw, commit("a", "HAUS-1: Fenster"))
    assert [x.get("geloest") for x in await bezuege(pw) if x["karte"] == k1["id"]] == [True]
    # von Hand wieder verknüpft: gilt wieder
    await ok(pw, "anna", f"/karten/{k1['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "a" * 40})
    assert [(x["art"], x.get("geloest", False)) for x in await bezuege(pw) if x["karte"] == k1["id"]] == [("hand", False)]
    assert (await pw.get("anna", "/karten/HAUS-1")).json()["verlauf"][-1]["text"] == "hat Commit aaaaaaa aus Pinnwand verknüpft"


async def test_rechte_beim_verknuepfen(pw: Pinnwand):
    b = await mit_bert(pw, "leser")
    k = await pw.karte("anna", b, "Fenster")
    await einspielen(pw, commit("a", "irgendwas"))
    await abgelehnt(pw, "bert", f"/karten/{k['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "a" * 40}, 403,
                    "Commits suchen und von Hand verknüpfen darf nur der Besitzer der App")
    r = await pw.get("bert", f"/karten/{k['id']}/commits/suche?text=irgendwas")
    assert r.status_code == 403
    # lösen braucht das Recht Karten bearbeiten (ein Leser darf es nicht)
    await ok(pw, "anna", f"/karten/{k['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "a" * 40})
    bezug = next(x for x in await bezuege(pw) if x["karte"] == k["id"])
    r = await pw.c.delete(f"/api/v1/karten/{k['id']}/commits/{bezug['id']}", headers=pw.kopf["bert"])
    assert (r.status_code, r.json()["detail"]) == (403, "Dir fehlt im Board Haushalt das Recht Karten bearbeiten")


async def test_umzug_und_fruehere_schluessel(pw: Pinnwand):
    b = await pw.board("anna")
    ziel = await pw.board("anna", "Werkstatt", "WERK")
    k = await pw.karte("anna", b, "Fenster")
    await einspielen(pw, commit("a", "HAUS-1: vor dem Umzug"))
    await ok(pw, "anna", f"/karten/{k['id']}/umziehen", {"board": ziel["id"]})
    assert [x["board"] for x in await bezuege(pw)] == [ziel["id"]]
    # der alte Schlüssel führt weiter zur Karte
    assert await einspielen(pw, commit("b", "HAUS-1: nach dem Umzug")) == {"neu": 1, "verknuepft": 1}
    assert {x["karte"] for x in await bezuege(pw)} == {k["id"]}


# --- Stufe 2: Vorschläge ---------------------------------------------------------------------------------------

async def test_vorschlaege_aus_hash_und_arbeitszeit(pw: Pinnwand):
    b = await mit_bert(pw)
    k = await pw.karte("anna", b, "Pinnwand: Sortierung")
    andere = await pw.karte("anna", b, "Keller")
    await ok(pw, "anna", f"/karten/{andere['id']}/kommentieren", {"text": "Erledigt mit Commit bbbbbbbb, nicht 20261030."})
    pw.zeiger.zeit = pw.zeiger.zeit.replace(hour=11)
    await ok(pw, "anna", f"/karten/{k['id']}/verschieben", {"nach": next(s["id"] for s in b["spalten"] if s["name"] == "In Arbeit")})
    pw.zeiger.zeit = pw.zeiger.zeit.replace(hour=14)
    await ok(pw, "anna", f"/karten/{k['id']}/erledigen")
    await einspielen(pw, commit("a", "Sortierung je Spalte", "2026-10-27T12:00:00"),      # während der Arbeit
                     commit("b", "Aufräumen", "2026-10-27T09:00:00"),                        # Hash im Kommentar
                     commit("c", "zu früh", "2026-10-27T10:30:00"),
                     commit("d", "HAUS-9: mit Schlüssel", "2026-10-27T12:30:00"))
    await abgelehnt(pw, "bert", "/commits/vorschlaege", None, 403, "Vorschläge rechnet nur der Besitzer der App")
    assert await ok(pw, "anna", "/commits/vorschlaege") == {"vorschlaege": 2}
    vor = {x["karte"]: x for x in await bezuege(pw, "bert") if x["art"] == "vorschlag"}
    assert (vor[k["id"]]["hash"][:1], vor[k["id"]]["grund"]) == ("a", "Repo im Titel, Commit während der Arbeit an der Karte")
    assert (vor[andere["id"]]["hash"][:1], vor[andere["id"]]["grund"]) == ("b", "Hash im Text der Karte")
    # noch einmal: nichts Neues
    assert await ok(pw, "anna", "/commits/vorschlaege") == {"vorschlaege": 0}
    # übernehmen: wie von Hand; verwerfen: bleibt verworfen
    a = await ok(pw, "bert", f"/karten/{k['id']}/commits/{vor[k['id']]['id']}/bestaetigen")
    assert a["meldung"] == "HAUS-1: Commit aaaaaaa übernommen" and a["rueckgaengig"]
    r = await pw.c.delete(f"/api/v1/karten/{andere['id']}/commits/{vor[andere['id']]['id']}", headers=pw.kopf["bert"])
    assert r.json()["meldung"] == "HAUS-2: Commit bbbbbbb verworfen"
    assert await ok(pw, "anna", "/commits/vorschlaege") == {"vorschlaege": 0}
    arten = sorted((x["karte"] == k["id"], x["art"], x.get("geloest", False)) for x in await bezuege(pw))
    assert arten == [(False, "vorschlag", True), (True, "hand", False)]
    await abgelehnt(pw, "bert", f"/karten/{k['id']}/commits/{vor[k['id']]['id']}/bestaetigen", None, 404,
                    "Diesen Vorschlag gibt es nicht (mehr)")


async def test_alte_bezuege_legt_der_start_zusammen(pw: Pinnwand):
    """Vor HELF-339 stand ein Commit je Repo an der Karte, mit Nachricht und Dateien. Der Start legt die Zeilen je Hash und
    Karte zusammen (die stärkste gilt: von Hand vor Schlüssel vor Vorschlag, gelöst nur, wenn keine mehr gilt), schließt
    das Rückgängig auf die alten Zeilen, und ein zweiter Lauf ändert nichts."""
    from app.anwendung import commitbezuege
    b = await mit_bert(pw)
    k1 = await pw.karte("anna", b, "Fenster")
    k2 = await pw.karte("anna", b, "Keller")
    await einspielen(pw, commit("a", "HAUS-1: Fenster"), commit("b", "Keller"))
    a = await ok(pw, "anna", f"/karten/{k2['id']}/commits", {"commit": "HalloWelt42/Pinnwand@" + "b" * 40})
    ich = (await pw.stand("anna"))["ich"]

    def alt(repo: str, h: str, karte: str, art: str, geloest: bool = False) -> dict:
        kennung = f"{repo}@{h * 40}"
        return {"id": f"cb-alt-{repo[-6:]}-{h}-{karte[-4:]}", "repo": repo, "reponame": repo.split("/")[-1], "quelle": "lokal",
                "hash": h * 40, "autor": "HalloWelt42", "zeit": "2026-10-30T10:00:00", "nachricht": "lang", "dateien": ["x"],
                "commit": kennung, "karte": karte, "board": b["id"], "art": art, "geloest": geloest, "von": ich,
                "am": "2026-10-30T10:00:00"}
    zeilen = [alt("lokal/Pinnwand", "a", k1["id"], "kennung"), alt("lokal/Pinnwand-HAUS-1", "a", k1["id"], "kennung"),
              alt("lokal/Pinnwand-HAUS-2", "a", k1["id"], "kennung", geloest=True),
              alt("lokal/Pinnwand", "b", k2["id"], "kennung", geloest=True), alt("lokal/Pinnwand-HAUS-1", "b", k2["id"], "hand")]

    def zurueck_auf_alt(v):
        v.execute("DELETE FROM commitbezuege")
        for d in zeilen:
            v.execute("INSERT INTO commitbezuege (id, fassung, daten, commitkennung, karte, board) VALUES (?, 1, ?, ?, ?, ?)",
                      (d["id"], json.dumps(d), d["commit"], d["karte"], d["board"]))
    db = pw.app.state.dienste.anwendung.v.db
    await db.transaktion(zurueck_auf_alt)
    assert await db.transaktion(commitbezuege.zusammenlegen) == 5
    assert await db.transaktion(commitbezuege.zusammenlegen) == 0, "ein zweiter Lauf ändert nichts"
    neu = {x["karte"]: x for x in await bezuege(pw)}
    assert (neu[k1["id"]]["art"], neu[k1["id"]]["geloest"]) == ("kennung", False)
    assert (neu[k2["id"]]["art"], neu[k2["id"]]["geloest"]) == ("hand", False)
    assert all("nachricht" not in x and "commit" not in x for x in neu.values())
    # das Einspielen findet die zusammengelegten wieder: kein Doppel
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster"), repo={**REPO, "kennung": "lokal/Pinnwand-HAUS-3"}) == {"neu": 1, "verknuepft": 0}
    assert len(await bezuege(pw)) == 2
    # das Verknüpfen von vorhin lässt sich nicht mehr zurücknehmen
    await abgelehnt(pw, "anna", f"/rueckgaengig/{a['rueckgaengig']}", None, 404, "Das lässt sich nicht rückgängig machen")


async def test_datenbank_aus_dem_betrieb_wird_nachgezogen(tmp_path):
    """Der Betrieb stand bis HELF-578 auf der Stufe mit dem Zählindex (HELF-523). Von dort kommt jede spätere Stufe dazu:
    der Hash an den Commits, ohne die Spalten des Zählindex, und der Start legt die alten Zeilen zusammen."""
    import sqlite3

    from app.anwendung import commitbezuege
    from app.verzeichnis import STUFEN
    v = sqlite3.connect(tmp_path / "betrieb.sqlite")
    v.row_factory = sqlite3.Row
    betrieb = next(i for i, s in enumerate(STUFEN) if "commitbezuege_zahl ON" in s) + 1
    assert betrieb < len(STUFEN), "die Stufe des Betriebs behält ihren Platz, neue kommen dahinter"
    for s in STUFEN[:betrieb]:
        v.executescript(s)
    h = "a" * 40
    for repo in ("lokal/Pinnwand", "lokal/Pinnwand-HAUS-1"):
        v.execute("INSERT INTO commits (id, daten, repo, zeit) VALUES (?, ?, ?, ?)",
                  (f"{repo}@{h}", json.dumps({"id": f"{repo}@{h}", "hash": h, "repo": repo}), repo, "2026-10-30T10:00:00"))
        d = {"id": f"cb-{repo}", "hash": h, "commit": f"{repo}@{h}", "karte": "c-1", "board": "b-1", "art": "kennung", "von": "x", "am": "2026"}
        v.execute("INSERT INTO commitbezuege (id, daten, commitkennung, karte, board, art, geloest) VALUES (?, ?, ?, ?, ?, ?, 0)",
                  (d["id"], json.dumps(d), d["commit"], "c-1", "b-1", "kennung"))
    for s in STUFEN[betrieb:]:
        v.executescript(s)
    assert {z["hash"] for z in v.execute("SELECT hash FROM commits")} == {h}
    assert not {"art", "geloest"} & {z["name"] for z in v.execute("PRAGMA table_info(commitbezuege)")}
    assert commitbezuege.zusammenlegen(v) == 2
    assert [z["commitkennung"] for z in v.execute("SELECT commitkennung FROM commitbezuege")] == [h]


async def test_hash_anfang_nutzt_den_index(pw: Pinnwand):
    """Commits nach dem Anfang ihres Hash (Vorschläge, Suche) kommen über den Index; ein LIKE las je Hash die ganze
    Tabelle, der Lauf der Vorschläge brauchte im Betrieb Minuten (HELF-578)."""
    from app.anwendung.commits import hash_beginnt
    bedingung, werte = hash_beginnt("ABF")
    db = pw.app.state.dienste.anwendung.v.db
    plan = await db.transaktion(lambda v: " ".join(z["detail"] for z in v.execute(f"EXPLAIN QUERY PLAN SELECT * FROM commits WHERE {bedingung}", werte)))
    assert "USING INDEX commits_hash" in plan
    passt = await db.transaktion(lambda v: [h for h in ("abf", "abf0", "abff" * 10, "abe" + "f" * 37, "ac0", "ab")
                                            if v.execute(f"SELECT 1 FROM (SELECT ? AS hash) WHERE {bedingung}", (h, *werte)).fetchone()])
    assert passt == ["abf", "abf0", "abff" * 10]
