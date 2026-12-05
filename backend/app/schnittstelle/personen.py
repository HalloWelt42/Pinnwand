"""Wege der Personen über alle Boards (HELF-339): die Übersicht nach Recht und das Einladen in mehrere Boards. Rolle
ändern und austragen laufen über die Wege des jeweiligen Boards (mitglieder.py)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ..anwendung.rahmen import Antwort
from ..modell import Kennung, Konto, Modell
from ..regeln.personen import Personen
from .zugriff import Zugriff


class Mehrfacheinladung(Modell):
    kellerwolke: str
    boards: list[Kennung]
    rolle: Kennung = "mitglied"


def router(z: Zugriff) -> APIRouter:
    r = APIRouter()
    d, ich, tun = z.d, z.ich, z.tun

    @r.get("/personen", response_model=Personen)
    async def sehen(konto: Konto = Depends(ich)) -> Personen:
        return await tun(d.personen.sehen(konto))

    @r.post("/personen/einladen", response_model=Antwort)
    async def einladen(e: Mehrfacheinladung, konto: Konto = Depends(ich)) -> Antwort:
        return await tun(d.personen.einladen(konto, e.kellerwolke, e.boards, e.rolle))

    return r
