"""Wer welche Konten sieht (HELF-339, Konten begrenzen): nur das eigene, die Mitglieder der eigenen Boards, wer in den
eigenen Boards vorkommt, und die Verwandten von App-Zugängen. Der Besitzer der App (anna) sieht alle. Neue Mitglieder
stehen im neu geladenen Stand der anderen, Änderungen am Aussehen gehen nur an die, die das Konto kennen."""

from __future__ import annotations

import asyncio

from conftest import Pinnwand


async def konten(pw: Pinnwand, wer: str) -> set[str]:
    return {k["kellerwolke"] for k in (await pw.stand(wer))["konten"]}


async def _zwei_boards(pw: Pinnwand) -> tuple[dict, dict]:
    """anna mit bert in Haushalt, mit cora in Werkstatt; bert und cora kennen sich nicht."""
    haus = await pw.board("anna", einladungen=[{"kellerwolke": "bert"}])
    werk = await pw.board("anna", "Werkstatt", "WERK", einladungen=[{"kellerwolke": "cora"}])
    for name in ("bert", "cora"):
        assert (await pw.anmelden(name)).status_code == 200
        await pw.stand(name)
    return haus, werk


async def test_nur_bekannte_konten(pw: Pinnwand):
    await _zwei_boards(pw)
    assert await konten(pw, "bert") == {"anna", "bert"}
    assert await konten(pw, "cora") == {"anna", "cora"}
    assert await konten(pw, "anna") == {"anna", "bert", "cora"}, "der Besitzer der App sieht alle"


async def test_frueheres_mitglied_bleibt_mit_namen(pw: Pinnwand):
    haus, werk = await _zwei_boards(pw)
    await pw.post("anna", f"/boards/{werk['id']}/mitglieder", {"kellerwolke": "bert"})
    k = await pw.karte("anna", werk, "Hobel schärfen")
    assert (await pw.post("cora", f"/karten/{k['id']}/kommentieren", {"text": "Mache ich"})).status_code == 200
    assert "cora" in await konten(pw, "bert")
    await pw.post("anna", f"/boards/{werk['id']}/mitglieder/entfernen", {"kellerwolke": "cora"})
    assert "cora" in await konten(pw, "bert"), "ihr Kommentar steht noch an der Karte"


async def test_neues_mitglied_kennen_alle(pw: Pinnwand):
    """Die Oberfläche lädt bei geänderten Mitgliedern den ganzen Stand neu; darin steht das neue Mitglied."""
    haus, _ = await _zwei_boards(pw)
    await pw.post("anna", f"/boards/{haus['id']}/mitglieder", {"kellerwolke": "cora"})
    assert await konten(pw, "bert") == {"anna", "bert", "cora"}
    assert await konten(pw, "cora") == {"anna", "bert", "cora"}


async def test_aussehen_nur_an_bekannte(pw: Pinnwand):
    await _zwei_boards(pw)
    hub = pw.app.state.dienste.ereignisse
    with hub.abo("2") as bert, hub.abo("3") as cora:
        assert (await pw.post("cora", "/konten/3/aussehen", {"farbe": "rose"})).status_code == 200
        nichts = asyncio.ensure_future(anext(bert))
        await asyncio.sleep(0.05)
        assert not nichts.done(), "bert kennt cora nicht"
        nichts.cancel()
        await asyncio.gather(nichts, return_exceptions=True)
        selbst = await asyncio.wait_for(anext(cora), 1)
    assert [g.daten["farbe"] for g in selbst.geaendert if g.tabelle == "konten"] == ["rose"]
