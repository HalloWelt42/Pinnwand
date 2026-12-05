"""Einstellungen von Pinnwand. Kellerwolke, Leitstelle und weitere Konten bringt das Gerüst mit; eigene Felder kommen
hier dazu (mit `Field(title=..., description=...)`, Auswahl über `Literal`, Geheimnisse als `SecretStr`). Die Seite
Einstellungen der Oberfläche entsteht daraus von selbst."""

from pydantic import Field

from appkern.app import Grundeinstellungen
from appkern.app.einstellungen import VERBINDUNGEN
from appkern.vorlesen import VorlesenEinstellungen

KI = {"gruppe": "KI an der Karte"}


class AppEinstellungen(Grundeinstellungen, VorlesenEinstellungen):
    transkription_adresse: str = Field("", title="Transkription", json_schema_extra=VERBINDUNGEN,
                                       description="Adresse der Transkription: Transkripte an Karten, Abspielen ab der "
                                                   "Stelle und die Spracheingabe beim Erfassen. Leer: ohne "
                                                   "Transkripte und Spracheingabe.")
    sitzung_still_stunden: int = Field(3, ge=1, le=72, title="Sitzung gilt als beendet nach",
                                       json_schema_extra={"gruppe": "Zeiterfassung", "einheit": "Stunden"},
                                       description="So lange ohne Aktivität, und eine Sitzung des Helfers gilt als "
                                                   "beendet: ihre laufenden Uhren stehen in Heute als verwaist und "
                                                   "lassen sich bis zur letzten Aktivität buchen.")
    ki_modell: str = Field("", title="Modell", json_schema_extra=KI,
                           description="Textmodell der Leitstelle für Zusammenfassung, Checkliste, Labels und Karten aus "
                                       "Text. Die App nennt es bei jeder Anfrage; ohne Modell bleibt die KI aus (die "
                                       "Leitstelle wählt keins).")
