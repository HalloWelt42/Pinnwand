"""Personen über alle Boards (HELF-339): die Übersicht, wie die Person sie sehen darf (siehe regeln/personen.py), und
eine Person in mehrere Boards auf einmal einladen. Rolle ändern und austragen bleiben die Anwendungsfälle je Board
(mitglieder.py); hier kommt nur hinzu, was über ein Board hinausgeht. Ändern geht immer nur mit dem Recht "Mitglieder
verwalten" im jeweiligen Board, auch für den Besitzer der App (Entscheidung des Nutzers vom 05.12.2026)."""

from __future__ import annotations

from collections.abc import Callable

from ..modell import Board, Kennung, Konto
from ..regeln.personen import MITGLIEDER_VERWALTEN, Personen, personen_sehen
from ..verzeichnis import Schreiber
from .boards import Einladung, Zugang, mitglied_hinzu
from .rahmen import Abgelehnt, Antwort, Anwendung, Kontext


def aufzaehlung(namen: list[str]) -> str:
    """A, B und C"""
    return namen[0] if len(namen) == 1 else f"{', '.join(namen[:-1])} und {namen[-1]}"


class Personenverwaltung:
    def __init__(self, anwendung: Anwendung, zugang: Zugang, besitzer_der_app: Callable[[Konto], bool]) -> None:
        self.a = anwendung
        self.zugang = zugang
        self.besitzer_der_app = besitzer_der_app

    async def sehen(self, wer: Konto) -> Personen:
        """Liest nur: die Personen deiner Boards, als Besitzer der App alle mit ihrem Zugang zur App."""
        alle = self.besitzer_der_app(wer)

        def lesen(s: Schreiber) -> Personen:
            boards = [Board.model_validate(d) for d in s.alle("boards")]
            konten = [Konto.model_validate(d) for d in s.alle("konten")]
            return personen_sehen(boards, konten, wer, alle=alle, freigeschaltet=self.zugang.freigeschaltet() if alle else (),
                                  besitzer=self.zugang.besitzer() if alle else None)

        ergebnis, _ = await self.a.v.transaktion(lesen)
        return ergebnis

    async def einladen(self, wer: Konto, kellerwolke: str, boards: list[Kennung], rolle: Kennung) -> Antwort:
        """Nimmt die Person in jedes gewählte Board auf, in dem sie noch fehlt, alles oder nichts und mit einem Rückgängig.
        Jedes Board braucht dein Recht "Mitglieder verwalten" und die gewählte Rolle."""
        name = kellerwolke.strip()
        if not boards:
            raise Abgelehnt("Wähle mindestens ein Board")

        def arbeit(k: Kontext) -> str:
            neu: list[str] = []
            schon: list[str] = []
            for board_id in dict.fromkeys(boards):
                b = k.board_mit_recht(board_id, MITGLIEDER_VERWALTEN)
                if mitglied_hinzu(k, b, Einladung(kellerwolke=name, rolle=rolle)):
                    k.s.schreib("boards", b.json_daten())
                    neu.append(b.name)
                else:
                    schon.append(b.name)
            if not neu:
                raise Abgelehnt(f"{name} ist schon in {aufzaehlung(schon)}", 409)
            satz = f"{name} ist in {aufzaehlung(neu)} eingeladen und sieht {'es' if len(neu) == 1 else 'sie'} ab sofort in der Seitenleiste"
            return satz + (f"; in {aufzaehlung(schon)} war {name} schon" if schon else "")

        antwort = await self.a.aendern(wer, arbeit)
        await self.zugang.freischalten([name])
        return antwort
