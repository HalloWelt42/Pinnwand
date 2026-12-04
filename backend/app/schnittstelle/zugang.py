"""Zugang über das Gerüst: Eingeladene kommen in die Einstellung "Weitere Konten", damit sie sich anmelden dürfen.
Wird ihr Konto in der Pinnwand gelöscht, geht der Name dort heraus (HELF-339); sonst wird nur von Hand entzogen."""

from __future__ import annotations

from collections.abc import Iterable

from appkern.app import Geruest


class GeruestZugang:
    def __init__(self, geruest: Geruest) -> None:
        self.g = geruest

    def besitzer(self) -> str | None:
        return self.g.besitzer

    async def freischalten(self, namen: Iterable[str]) -> None:
        weitere = list(self.g.einstellungen.stand.weitere_konten)
        # App-Zugänge (Konto/Zugang) melden sich mit ihrem App-Schlüssel an, als ihr Konto: nichts freizuschalten
        neu = [n for n in dict.fromkeys(namen) if n and "/" not in n and n != self.g.besitzer and n not in weitere]
        if neu:
            await self.g.einstellungen.aendern({"weitere_konten": [*weitere, *neu]})

    async def entziehen(self, name: str) -> bool:
        weitere = list(self.g.einstellungen.stand.weitere_konten)
        if name not in weitere:
            return False
        await self.g.einstellungen.aendern({"weitere_konten": [n for n in weitere if n != name]})
        return True

    def freigeschaltet(self) -> list[str]:
        return list(self.g.einstellungen.stand.weitere_konten)
