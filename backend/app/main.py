"""Pinnwand: plant Arbeit auf Boards. Backend auf dem Gerüst des Appkerns.

    uvicorn app.main:app --port 8420
"""

import os
from pathlib import Path

import httpx
from fastapi import FastAPI

from appkern.app import Geruest

from .anwendung import Dienste, Start
from .anwendung.hinweise import Faelligkeit
from .anwendung.serien import Vorbuchung
from .einstellungen import AppEinstellungen
from .fassung import FASSUNG, WURZEL
from .schnittstelle import anhaenge, transkripte
from .schnittstelle.ablage import KellerwolkeAblage
from .schnittstelle.rest import router
from .schnittstelle.sprachausgabe import VorlesenUeberVertonung
from .schnittstelle.sprachmodell import LeitstellenModell
from .schnittstelle.transkription import VerbundTranskription
from .schnittstelle.zugang import GeruestZugang
from .uhr import Uhr


def app_bauen(daten: Path, transport: httpx.AsyncBaseTransport | None = None, uhr: Uhr | None = None,
              sicherungen: Path | None = None) -> FastAPI:
    """`transport` und `uhr` nur für Tests (Kellerwolke und Leitstelle nachgestellt, feste Uhr). Die Sicherung des
    Appkerns (wöchentlich nach der Regel, Einstellungen, Sicherung) schreibt nach `sicherungen` (ohne Angabe neben den
    Daten: im Container /app/sicherungen)."""
    geruest = Geruest(name="Pinnwand", kennung="pinnwand", rolle="plant Arbeit auf Boards", symbol="fa-thumbtack", symbolbild="/symbol-frei.svg", farbe="#2f8f86", fassung=FASSUNG,
                      daten=daten, einstellungen=AppEinstellungen, oberflaeche=WURZEL / "frontend" / "dist",
                      push=True, sicherungen=sicherungen, transport=transport)
    ablage = KellerwolkeAblage(geruest)
    transkription = VerbundTranskription(geruest)
    sprachausgabe = VorlesenUeberVertonung(geruest)   # Felder, Angebote und Verbindung der Vertonung
    dienste = Dienste.bauen(geruest.db, GeruestZugang(geruest), ablage, uhr, push=geruest.push,
                            sprachmodell=LeitstellenModell(geruest), transkription=transkription,
                            sprachausgabe=sprachausgabe,
                            sitzung_still_sek=lambda: geruest.einstellungen.stand.sitzung_still_stunden * 3600)
    geruest.einstellungen.anbieten("ki_modell", geruest.leitstelle_angebot("text"))
    geruest.einstellungen.anbieten("transkription_adresse", geruest.verbund.angebot("Transkription", "transkription", transkription.adresse))
    geruest.verbund.anmelden("Transkription", transkription.adresse)
    geruest.begleiter_anmelden(Start(geruest.db), Vorbuchung(dienste.serien), Faelligkeit(dienste.hinweise), dienste.mitteilungen)
    app = geruest.fastapi()
    app.state.geruest = geruest
    app.state.dienste = dienste
    app.include_router(router(geruest, dienste))
    app.include_router(anhaenge.inhalt(geruest, dienste, ablage))
    app.include_router(transkripte.inhalt(geruest, dienste, transkription))
    geruest.oberflaeche_ausliefern(app)
    return app


def daten_ordner() -> Path:
    """Wo die App ihre Daten hält: `PINNWAND_DATEN` (im Container /app/daten), sonst daten/ im Repo."""
    return Path(os.environ.get("PINNWAND_DATEN") or WURZEL / "daten")


app = app_bauen(daten_ordner())
