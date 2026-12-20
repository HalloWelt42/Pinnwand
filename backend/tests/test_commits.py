"""Commits an Karten (HELF-35): Einspielen nur durch den Besitzer der App, Verknüpfen über den Schlüssel in der Nachricht
(auch frühere Schlüssel), wiederholtes Einspielen ohne Doppel, ein neuer Verweis zieht nach, von Hand verknüpfen und
lösen mit Rückgängig, ein gelöster Bezug kommt nicht wieder, Suche, Sicht nur für Mitglieder, Umzug nimmt Bezüge mit."""

from __future__ import annotations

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
    """Alle Bezüge in den Boards, die die Person sieht, auch gelöste (wie sie abgelegt sind; der Stand trägt nur Zahlen)."""
    boards = {b["id"] for b in (await pw.stand(wer))["boards"]}
    return [z for z in await pw.app.state.dienste.anwendung.v.alle("commitbezuege") if z["board"] in boards]


async def test_stand_traegt_zahlen_die_karte_ihre_commits(pw: Pinnwand):
    """Der Stand trägt je Karte nur die Zahl ihrer Commits und Vorschläge; die Commits holt die Karte selbst, neueste
    zuerst, ohne gelöste, und nur für Mitglieder (sonst wuchs `/stand` mit jedem Commit, 86 MB im Betrieb)."""
    b = await mit_bert(pw)
    k = await pw.karte("anna", b, "Fenster")
    await einspielen(pw, commit("a", "HAUS-1: zuerst", "2026-10-30T09:00:00"), commit("b", "HAUS-1: danach", "2026-10-30T11:00:00"))
    s = await pw.stand("bert")
    assert "commitbezuege" not in s
    assert s["commitzahlen"] == [{"karte": k["id"], "board": b["id"], "commits": 2, "vorschlaege": 0}]
    liste = (await pw.get("bert", f"/karten/{k['id']}/commits")).json()
    assert [x["nachricht"] for x in liste] == ["HAUS-1: danach", "HAUS-1: zuerst"]
    # gelöst: fällt aus Zahl und Liste heraus
    assert (await pw.delete("anna", f"/karten/{k['id']}/commits/{liste[0]['id']}")).status_code == 200
    assert (await pw.stand("anna"))["commitzahlen"][0]["commits"] == 1
    assert len((await pw.get("anna", f"/karten/{k['id']}/commits")).json()) == 1
    # wer nicht Mitglied ist, bekommt nichts
    fremd = await pw.karte("anna", await pw.board("anna", name="Eigenes", kuerzel="EIG"), "Eigenes")
    assert (await pw.get("bert", f"/karten/{fremd['id']}/commits")).status_code == 404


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
    erster = next(x for x in bz if x["hash"].startswith("a"))
    assert erster["verweis"] == "https://github.com/HalloWelt42/Pinnwand/commit/" + "a" * 40
    assert (erster["art"], erster["reponame"], erster["nachricht"], erster["dateien"]) == (
        "kennung", "Pinnwand", "HAUS-1: Fenster gedichtet", ["backend/app/main.py"])
    # noch einmal dasselbe: nichts Neues, kein Doppel
    assert await einspielen(pw, commit("a", "HAUS-1: Fenster gedichtet")) == {"neu": 0, "verknuepft": 0}
    assert len(await bezuege(pw)) == 3
    # ein anderer Verweis (Ziel des Repos geändert) zieht in die Bezüge nach; lokal: ohne Verweis
    await einspielen(pw, commit("a", "HAUS-1: Fenster gedichtet"), repo={**REPO, "quelle": "lokal", "verweis": None})
    erster = next(x for x in await bezuege(pw) if x["hash"].startswith("a"))
    assert erster["quelle"] == "lokal" and "verweis" not in erster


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


async def test_commitzahl_liest_nur_den_index(pw: Pinnwand):
    """Die Zahl im Stand kommt allein aus dem Index commitbezuege_zahl: jeder Stand fragt sie, und die Zeilen mit ihren
    Dateilisten zu lesen hielt im Betrieb die einzige Verbindung zur Datenbank dauerhaft besetzt (HELF-523)."""
    plan = await pw.app.state.dienste.anwendung.v.db.zeilen(
        "EXPLAIN QUERY PLAN SELECT karte, board, sum(art != 'vorschlag'), sum(art = 'vorschlag') FROM commitbezuege"
        " INDEXED BY commitbezuege_zahl WHERE board IN (?) AND NOT coalesce(geloest, 0) GROUP BY karte, board", ("x",))
    assert any("COVERING INDEX commitbezuege_zahl" in z["detail"] for z in plan)
