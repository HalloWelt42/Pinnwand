"""Die Anwendung der Pinnwand: Rahmen jeder Änderung, Ereignisstrom und die Anwendungsfälle je Bereich, zusammengesetzt
für das Gerüst. Beim Start richtet der Begleiter das Schema ein und legt die mitgelieferten Vorlagen an."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass

from appkern.app import Begleiter
from appkern.datenbank import Datenbank
from appkern.push import Push

from ..uhr import Uhr
from ..verzeichnis import Verzeichnis, einrichten
from ..vorlagen import MITGELIEFERT
from .anhaenge import Ablage, Anhaenge
from .arbeitszeit import Arbeitszeit
from .aufbau import Aufbau
from .berichte import Berichte
from .boards import Boards, Zugang
from .commits import Commits
from . import altbestand, arbeitszeitmodell, checklistensperre, commitbezuege, gesamtnummer, kommentarkennung, spaltenmessung
from .ereignisse import Ereignisse
from .hinweise import Hinweise
from .inhalt import Inhalte
from .karten import Karten
from .ki import KeinModell, Ki, Sprachmodell
from .konten import Konten
from .personen import Personenverwaltung
from .mitglieder import Mitglieder
from .mitteilungen import Mitteilungen
from .ordner import Persoenliches
from .papierkorb import Papierkorb
from .rahmen import Anwendung
from .serien import Serien
from .stand import Abfragen
from .termine import Termine
from .transkripte import KeineTranskription, Transkription, Transkripte
from .vorschlaege import Vorschlaege
from .vorlesen import KeineSprachausgabe, Sprachausgabe, Vorlesen
from .zeiterfassung import STILL_SEK, Zeiterfassung


@dataclass
class Dienste:
    anwendung: Anwendung
    ereignisse: Ereignisse
    konten: Konten
    personen: Personenverwaltung
    abfragen: Abfragen
    boards: Boards
    karten: Karten
    vorschlaege: Vorschlaege
    inhalte: Inhalte
    hinweise: Hinweise
    papierkorb: Papierkorb
    aufbau: Aufbau
    mitglieder: Mitglieder
    persoenlich: Persoenliches
    anhaenge: Anhaenge
    zeiterfassung: Zeiterfassung
    arbeitszeit: Arbeitszeit
    serien: Serien
    termine: Termine
    berichte: Berichte
    mitteilungen: Mitteilungen
    ki: Ki
    transkripte: Transkripte
    vorlesen: Vorlesen
    commits: Commits

    @classmethod
    def bauen(cls, db: Datenbank, zugang: Zugang, ablage: Ablage, uhr: Uhr | None = None, push: Push | None = None,
              sprachmodell: Sprachmodell | None = None, transkription: Transkription | None = None,
              sprachausgabe: Sprachausgabe | None = None, sitzung_still_sek: Callable[[], int] | None = None) -> Dienste:
        ereignisse = Ereignisse()
        a = Anwendung(Verzeichnis(db), ereignisse, uhr, zugang.besitzer)
        konten = Konten(a, zugang, push)
        transkription = transkription or KeineTranskription()
        sprachausgabe = sprachausgabe or KeineSprachausgabe()
        ki = Ki(a, sprachmodell or KeinModell(), transkription)
        return cls(anwendung=a, ereignisse=ereignisse, konten=konten, personen=Personenverwaltung(a, zugang, konten.besitzer_der_app), abfragen=Abfragen(a, ki.bereit, transkription.adresse, sprachausgabe.adresse, zugang.besitzer),
                   boards=Boards(a, zugang),
                   karten=Karten(a), vorschlaege=Vorschlaege(a), inhalte=Inhalte(a), hinweise=Hinweise(a), papierkorb=Papierkorb(a), aufbau=Aufbau(a),
                   mitglieder=Mitglieder(a), persoenlich=Persoenliches(a), anhaenge=Anhaenge(a, ablage),
                   zeiterfassung=Zeiterfassung(a, sitzung_still_sek or (lambda: STILL_SEK)), arbeitszeit=Arbeitszeit(a), serien=Serien(a), termine=Termine(a),
                   berichte=Berichte(a, ablage), mitteilungen=Mitteilungen(a, push), ki=ki,
                   transkripte=Transkripte(a, transkription), vorlesen=Vorlesen(a, sprachausgabe),
                   commits=Commits(a, konten.besitzer_der_app))


class Start(Begleiter):
    """Schema einrichten, fehlende Gesamtnummern der Karten einmal nachtragen, den Altbestand des Helfers einmal
    übertragen (HELF-43), Kommentaren ohne Kennung eine geben (HELF-94), Commit-Bezüge je Hash zusammenlegen (HELF-339) und die mitgelieferten Vorlagen anlegen oder auf den neuen Stand bringen."""

    def __init__(self, db: Datenbank) -> None:
        self.db = db

    async def starten(self) -> None:
        await einrichten(self.db)
        await self.db.transaktion(gesamtnummer.nachtragen)
        await self.db.transaktion(altbestand.uebertragen)
        await self.db.transaktion(kommentarkennung.nachtragen)
        await self.db.transaktion(spaltenmessung.nachtragen)
        await self.db.transaktion(checklistensperre.nachtragen)
        await self.db.transaktion(commitbezuege.zusammenlegen)
        await self.db.transaktion(arbeitszeitmodell.nachtragen)
        for v in MITGELIEFERT:
            await self.db.ausfuehren("INSERT INTO vorlagen (id, fassung, daten, konto) VALUES (?, 1, ?, NULL) "
                                     "ON CONFLICT(id) DO UPDATE SET daten=excluded.daten",
                                     (v.id, json.dumps(v.json_daten(), ensure_ascii=False)))
