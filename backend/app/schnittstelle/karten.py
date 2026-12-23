"""Wege an Karten: anlegen (auch mehrere in einer Änderung), verschieben (einzeln, gesammelt, erledigen), verknüpfen, duplizieren, Inhalte bearbeiten,
kommentieren, Sammelaktionen. Feste Pfade stehen vor denen mit Kennung (sonst nimmt /karten/{id}/... auch "sammel")."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends

from ..anwendung.inhalt import Kartenfelder
from ..anwendung.karten import Kartenentwurf
from ..anwendung.rahmen import Antwort
from ..anwendung.vorschlaege import Entscheiden, NeuerVorschlag, Vorschlagsaenderung
from ..modell import Kennung, Konto, Modell, Prioritaet
from .zugriff import Zugriff


class NeueKarte(Modell):
    titel: str
    spalte: Kennung | None = None
    art: Literal["arbeit", "idee"] | None = None
    faellig: str | None = None
    beschreibung: str | None = None


class MehrereKarten(Modell):
    karten: list[Kartenentwurf]
    spalte: Kennung | None = None
    art: Literal["arbeit", "idee"] | None = None


class Verschieben(Modell):
    nach: Kennung
    #: Platz in der Zielspalte (ab 0); ohne: oben (das Neueste steht oben)
    platz: int | None = None


class Umzug(Modell):
    board: Kennung
    #: Spalte im neuen Board; ohne: die erste offene
    spalte: Kennung | None = None


class Sammel(Modell):
    ids: list[Kennung]


class SammelVerschieben(Sammel):
    nach: Kennung


class SammelZuweisen(Sammel):
    konto: Kennung


class SammelLabel(Sammel):
    label: Kennung


class SammelPrioritaet(Sammel):
    prioritaet: Prioritaet


class Verknuepfen(Modell):
    mit: Kennung


class Bearbeiten(Modell):
    felder: Kartenfelder
    #: die geänderten Felder, wie die Oberfläche sie kannte (Konflikt, wenn eines inzwischen anders ist)
    vorher: Kartenfelder | None = None
    #: Text der Meldung ("fällig Di 27.10.")
    text: str | None = None


class ZeitTeilen(Modell):
    an: bool


class Art(Modell):
    art: Literal["arbeit", "idee"]


class KommentarText(Modell):
    """Neuer Text eines eigenen Kommentars (HELF-94); die Bilder bleiben."""
    text: str


class Kommentar(Modell):
    text: str
    #: Namen hochgeladener Bild-Anhänge der Karte, die der Kommentar zeigt (HELF-56)
    bilder: list[str] = []
    #: ausdrückliche Frage: die Karte steht unter Am Zug, bis ein neuerer Kommentar folgt (HELF-578)
    frage: bool = False


class Standtext(Modell):
    """Stand einer Karte (HELF-582): was fertig ist, was fehlt; beide leer nimmt ihn weg."""
    fertig: str | None = None
    fehlt: str | None = None


def router(z: Zugriff) -> APIRouter:
    r = APIRouter()
    d, ich, tun = z.d, z.ich, z.tun

    @r.post("/boards/{board_id}/karten", response_model=Antwort)
    async def anlegen(board_id: Kennung, e: NeueKarte, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.anlegen(konto, board_id, e.titel, e.spalte, e.art, e.faellig, e.beschreibung))

    @r.post("/boards/{board_id}/karten/mehrere", response_model=Antwort)
    async def mehrere_anlegen(board_id: Kennung, e: MehrereKarten, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.mehrere_anlegen(konto, board_id, e.karten, e.spalte, e.art))

    @r.post("/karten/sammel/verschieben", response_model=Antwort)
    async def sammel_verschieben(e: SammelVerschieben, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.sammel_verschieben(konto, e.ids, e.nach))

    @r.post("/karten/sammel/zuweisen", response_model=Antwort)
    async def sammel_zuweisen(e: SammelZuweisen, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.sammel_zuweisen(konto, e.ids, e.konto))

    @r.post("/karten/sammel/label", response_model=Antwort)
    async def sammel_label(e: SammelLabel, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.sammel_label(konto, e.ids, e.label))

    @r.post("/karten/sammel/prioritaet", response_model=Antwort)
    async def sammel_prioritaet(e: SammelPrioritaet, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.sammel_prioritaet(konto, e.ids, e.prioritaet))

    @r.post("/karten/{karte_id}/verschieben", response_model=Antwort)
    async def verschieben(karte_id: Kennung, e: Verschieben, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.verschieben(konto, karte_id, e.nach, e.platz))

    @r.post("/karten/{karte_id}/erledigen", response_model=Antwort)
    async def erledigen(karte_id: Kennung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.erledigen(konto, karte_id))

    @r.post("/karten/{karte_id}/umziehen", response_model=Antwort)
    async def umziehen(karte_id: Kennung, e: Umzug, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.umziehen(konto, karte_id, e.board, e.spalte))

    @r.post("/karten/{karte_id}/verknuepfen", response_model=Antwort)
    async def verknuepfen(karte_id: Kennung, e: Verknuepfen, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.verknuepfen(konto, karte_id, e.mit))

    @r.post("/karten/{karte_id}/loesen", response_model=Antwort)
    async def loesen(karte_id: Kennung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.loesen(konto, karte_id))

    @r.post("/gruppen/{gruppe_id}/zeit-teilen", response_model=Antwort)
    async def zeit_teilen(gruppe_id: Kennung, e: ZeitTeilen, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.zeit_teilen(konto, gruppe_id, e.an))

    @r.post("/karten/{karte_id}/duplizieren", response_model=Antwort)
    async def duplizieren(karte_id: Kennung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.karten.duplizieren(konto, karte_id))

    @r.post("/karten/{karte_id}/bearbeiten", response_model=Antwort)
    async def bearbeiten(karte_id: Kennung, e: Bearbeiten, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.bearbeiten(konto, karte_id, e.felder, e.vorher, e.text))

    @r.post("/karten/{karte_id}/stand", response_model=Antwort)
    async def stand_schreiben(karte_id: Kennung, e: Standtext, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.stand_schreiben(konto, karte_id, e.fertig, e.fehlt))

    @r.post("/boards/{board_id}/vorschlaege", response_model=Antwort)
    async def vorschlagen(board_id: Kennung, e: NeuerVorschlag, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.vorschlaege.anlegen(konto, board_id, e))

    @r.post("/karten/{karte_id}/vorschlag", response_model=Antwort)
    async def vorschlag_beschreiben(karte_id: Kennung, e: Vorschlagsaenderung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.vorschlaege.beschreiben(konto, karte_id, e))

    @r.post("/karten/{karte_id}/vorschlag/entscheiden", response_model=Antwort)
    async def vorschlag_entscheiden(karte_id: Kennung, e: Entscheiden, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.vorschlaege.entscheiden(konto, karte_id, e.entscheidung))

    @r.post("/karten/{karte_id}/art", response_model=Antwort)
    async def art(karte_id: Kennung, e: Art, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.art_setzen(konto, karte_id, e.art))

    @r.post("/karten/{karte_id}/kommentieren", response_model=Antwort)
    async def kommentieren(karte_id: Kennung, e: Kommentar, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.kommentieren(konto, karte_id, e.text, e.bilder, e.frage))

    @r.post("/karten/{karte_id}/kommentare/{kommentar_id}/bearbeiten", response_model=Antwort)
    async def kommentar_bearbeiten(karte_id: Kennung, kommentar_id: Kennung, e: KommentarText, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.kommentar_bearbeiten(konto, karte_id, kommentar_id, e.text))

    @r.post("/karten/{karte_id}/kommentare/{kommentar_id}/loeschen", response_model=Antwort)
    async def kommentar_loeschen(karte_id: Kennung, kommentar_id: Kennung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.inhalte.kommentar_loeschen(konto, karte_id, kommentar_id))

    return r
