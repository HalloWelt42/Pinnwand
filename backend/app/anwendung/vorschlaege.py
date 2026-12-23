"""Vorschläge (HELF-582): Karten, die auf eine Entscheidung warten. Wer etwas vorschlägt, etwa der Helfer, sagt in einem
Satz, was es bringt, und wie groß der Aufwand ist. Solange niemand ihn annimmt, steht ein Vorschlag nicht im Board und
zählt nicht als offene Karte. Annehmen macht aus ihm Arbeit in der ersten offenen Spalte; Später und Verworfen legen ihn
zur Seite, ohne etwas zu löschen."""

from __future__ import annotations

from ..modell import Entscheidung, Karte, Kennung, Konto, Modell, Vorschlag, Vorschlagsangaben
from . import zeiterfassung
from .karten import Kartenentwurf, entwurf_pruefen, hinein, in_spalte_legen, neue_karte, zielspalte
from .kartenbasis import KURZ_LAENGE, TITEL_LAENGE, karte_lesen, speichern, vermerken
from .rahmen import Abgelehnt, Antwort, Anwendung, Kontext

ENTSCHIEDEN: dict[Entscheidung, str] = {"offen": "wieder offen", "spaeter": "auf Später gelegt", "verworfen": "verworfen"}


class NeuerVorschlag(Vorschlagsangaben):
    titel: str
    beschreibung: str | None = None


class Vorschlagsaenderung(Vorschlagsangaben):
    """Angaben eines Vorschlags; nur die gesendeten gelten (null entfernt einen Wert)."""

    titel: str | None = None


class Entscheiden(Modell):
    entscheidung: Entscheidung


def angaben(e: Vorschlagsangaben) -> dict:
    """Die gesendeten Angaben, geprüft und ohne Leerraum am Rand."""
    neu = {n: getattr(e, n) for n in Vorschlagsangaben.model_fields if n in e.model_fields_set}
    for name in ("nutzen", "heute", "danach", "aus"):
        if name in neu:
            neu[name] = (neu[name] or "").strip() or None
            if neu[name] and len(neu[name]) > KURZ_LAENGE:
                raise Abgelehnt(f"{name.capitalize()} hat höchstens {KURZ_LAENGE} Zeichen; Ausführliches gehört in die Beschreibung")
    return neu


def vorschlag_lesen(k: Kontext, karte_id: Kennung) -> Karte:
    c = karte_lesen(k, karte_id)
    if c.art != "vorschlag":
        raise Abgelehnt(f"{c.schluessel} ist kein Vorschlag (mehr)", 409)
    return c


class Vorschlaege:
    def __init__(self, anwendung: Anwendung) -> None:
        self.a = anwendung

    async def anlegen(self, konto: Konto, board_id: Kennung, e: NeuerVorschlag) -> Antwort:
        """Ein neuer Vorschlag für ein Board, mit der nächsten Nummer wie jede Karte."""

        def arbeit(k: Kontext) -> str:
            b = k.board_mit_recht(board_id, "karten.anlegen")
            entwurf = Kartenentwurf(titel=e.titel, beschreibung=e.beschreibung)
            entwurf_pruefen(entwurf)
            ziel = zielspalte(b, None)
            c = neue_karte(k, b, ziel, entwurf, "vorschlag")
            c.vorschlag = Vorschlag(**angaben(e))
            in_spalte_legen(k, b, ziel, [c])
            return f"{c.schluessel} vorgeschlagen für {b.name}"

        return await self.a.aendern(konto, arbeit)

    async def beschreiben(self, konto: Konto, karte_id: Kennung, e: Vorschlagsaenderung) -> Antwort:
        """Angaben eines Vorschlags ändern; eine offene Karte wird damit zum Vorschlag (ihre Timer enden und buchen)."""

        def arbeit(k: Kontext) -> str | None:
            c = karte_lesen(k, karte_id)
            k.board_mit_recht(c.board, "karten.bearbeiten")
            if c.abgeschlossen:
                raise Abgelehnt(f"{c.schluessel} ist erledigt und kann kein Vorschlag mehr werden")
            vorher = c.json_daten()
            neu = angaben(e)
            if e.titel is not None:
                titel = e.titel.strip()
                if not titel or len(titel) > TITEL_LAENGE:
                    raise Abgelehnt(f"Ein Vorschlag braucht einen Titel (höchstens {TITEL_LAENGE} Zeichen)")
                c.titel = titel
            gebucht = 0
            if c.art != "vorschlag":
                if c.gruppe:
                    raise Abgelehnt(f"{c.schluessel} ist mit anderen Karten verknüpft; löse sie zuerst")
                gebucht = zeiterfassung.timer_beenden(k, [c])
                c.art = "vorschlag"
                neu["entscheidung"] = "offen"
                vermerken(k, c, "hat sie zum Vorschlag gemacht")
            c.vorschlag = (c.vorschlag or Vorschlag()).model_copy(update=neu)
            if c.json_daten() == vorher:
                return None
            speichern(k, c)
            return f"Vorschlag {c.schluessel} gespeichert" + zeiterfassung.gestoppt(gebucht)

        return await self.a.aendern(konto, arbeit)

    async def entscheiden(self, konto: Konto, karte_id: Kennung, entscheidung: Entscheidung) -> Antwort:
        """Annehmen (oben in die erste offene Spalte), Später, Verwerfen oder wieder offen; jede Entscheidung lässt sich
        rückgängig machen."""

        def arbeit(k: Kontext) -> str | None:
            c = vorschlag_lesen(k, karte_id)
            if entscheidung == "angenommen":
                b = k.board_mit_recht(c.board, "karten.verschieben")
                return hinein(k, b, [c.id], zielspalte(b, None), None)
            k.board_mit_recht(c.board, "karten.bearbeiten")
            v = c.vorschlag or Vorschlag()
            if v.entscheidung == entscheidung:
                return None
            c.vorschlag = v.model_copy(update={"entscheidung": entscheidung})
            vermerken(k, c, f"Vorschlag {ENTSCHIEDEN[entscheidung]}")
            speichern(k, c)
            return f"{c.schluessel} {ENTSCHIEDEN[entscheidung]}"

        return await self.a.aendern(konto, arbeit)
