"""Das Fachmodell der Pinnwand, gleich dem der Oberfläche (frontend/src/modell.ts): dieselben Namen, im JSON in
derselben Schreibweise (camelCase über den Alias). Was sich aus anderen Werten ergibt, steht nicht darin, sondern wird
gerechnet."""

from __future__ import annotations

import secrets

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

Kennung = str
Farbe = Literal["tuerkis", "minze", "honig", "petrol", "rose", "koralle", "sand", "himmel", "flieder", "violett", "stahl"]
Zeitfenster = Literal["heute", "gestern", "woche", "monat", "jahr", "alle"]
#: Ordnung der Karten einer Spalte (HELF-50): Priorität (dann neueste), Fälligkeit, Arbeitsbeginn (zuletzt in die Spalte
#: gekommen), Erledigung, Anlage (je neueste oben) oder von Hand; gerechnet wird sie in der Oberfläche (`spaltenOrdnung`)
Spaltensortierung = Literal["prioritaet", "faellig", "arbeitsbeginn", "erledigung", "anlage", "hand"]
FeldArt = Literal["text", "zahl", "datum", "auswahl", "verweis"]
#: Klasse eines Symbols wie "fa-inbox" (HELF-165); die Auswahl mit Namen steht in der Oberfläche (anzeige.ts)
Symbol = Annotated[str, Field(pattern=r"^fa-[a-z0-9-]{1,40}$")]
ModulKennung = Literal["zeiterfassung", "arbeitszeit", "serien", "berichte", "transkripte", "vorlesen", "ki"]
Prioritaet = Literal["keine", "niedrig", "mittel", "hoch", "dringend"]
HinweisArt = Literal["zugewiesen", "faellig", "erwaehnt", "termin", "kommentar", "verschoben"]
HinweisWeg = Literal["pinnwand", "push", "assistent"]
MODULE: tuple[str, ...] = ("zeiterfassung", "arbeitszeit", "serien", "berichte", "transkripte", "vorlesen", "ki")
#: Module, die diese Fassung der Pinnwand anbietet; die übrigen lassen sich in keinem Board einschalten
MODULE_DA: tuple[str, ...] = ("zeiterfassung", "arbeitszeit", "serien", "berichte", "transkripte", "vorlesen", "ki")
Kartenart = Literal["arbeit", "idee"]
#: Art einer Karte: dazu "vorschlag" (HELF-582), solange niemand ihn angenommen hat. Er steht auf der Seite Vorschläge,
#: nicht im Board, und zählt nirgends als offene Karte; neue Karten eines Boards sind nie von selbst Vorschläge
ArtDerKarte = Literal["arbeit", "idee", "vorschlag"]
#: Entscheidung über einen Vorschlag; angenommen: die Karte ist jetzt Arbeit, die Angaben bleiben an ihr
Entscheidung = Literal["offen", "spaeter", "verworfen", "angenommen"]
Aufwand = Literal["klein", "mittel", "gross"]


class Modell(BaseModel):
    """Grundlage aller Modelle: Python schreibt snake_case, JSON trägt camelCase wie die Oberfläche."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="ignore")

    def json_daten(self) -> dict:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")


class Konto(Modell):
    """Eine Person mit ihrem Kellerwolke-Konto; die Pinnwand legt Konten nicht selbst an."""

    id: Kennung
    name: str
    kuerzel: str
    farbe: Farbe = "stahl"
    kellerwolke: str
    #: Kennung dieser Anlage des Kontos, neu bei jedem Zurücksetzen; ändert sie sich, vergisst die Oberfläche ihre Merker
    anlage: Kennung | None = None
    #: ein App-Zugang einer Person (HELF-43), etwa der Helfer: der Name des Zugangs; sonst ein Mensch
    app: str | None = None
    #: bei einem App-Zugang: die Kennung der Person, der er gehört
    inhaber: Kennung | None = None

    @property
    def kellerwolke_konto(self) -> str:
        """Das Kellerwolke-Konto dahinter (bei einem App-Zugang das seiner Person; `kellerwolke` ist dann Konto/Zugang)."""
        return self.kellerwolke.split("/")[0] if self.app else self.kellerwolke


class Ordner(Modell):
    """Persönlicher Ordner in der Seitenleiste: ordnet nur, trägt keine Rechte."""

    id: Kennung
    name: str
    boards: list[Kennung] = Field(default_factory=list)


class Label(Modell):
    id: Kennung
    name: str
    farbe: Farbe


class Spalte(Modell):
    id: Kennung
    name: str
    farbe: Farbe
    erledigt: bool = False
    grenze: int | None = None
    eingeklappt: bool | None = None
    zeitfenster: Zeitfenster | None = None
    #: Vorgabe der Ordnung für alle; ohne: Erledigt nach Erledigung, sonst nach Priorität (jede Person stellt für sich um)
    sortierung: Spaltensortierung | None = None
    #: Symbol im Status des Kartendetails (HELF-165); ohne: Farbpunkt, die Erledigt-Spalte mit Haken
    symbol: Symbol | None = None
    #: Zeit läuft hier (HELF-193, "Dran heißt, man arbeitet dran"): für jeden zuständigen App-Zugang (etwa den Helfer)
    #: läuft auf jeder Karte dieser Spalte ein eigener Timer; er bucht, wenn die Karte die Spalte verlässt
    misst: bool | None = None
    #: Nur mit vollständig abgehakter Checkliste (HELF-255, "ohne vollständiges Abarbeiten niemals fertig"): eine Karte
    #: mit offenem Punkt kommt nicht hinein; kommt hier ein Punkt dazu oder geht ein Haken weg, geht sie zurück
    nur_abgehakt: bool | None = None
    #: Wartet auf Prüfung (HELF-339): wer hier zuständig ist, ist am Zug und sieht die Karte in Heute unter "Am Zug"
    pruefung: bool | None = None


class Feld(Modell):
    id: Kennung
    name: str
    art: FeldArt
    optionen: list[str] | None = None
    auf_karte: bool = False


class Recht(Modell):
    id: Kennung
    modul: str
    name: str
    erklaerung: str


class Rolle(Modell):
    id: Kennung
    name: str
    rechte: list[Kennung] = Field(default_factory=list)
    vorgabe: bool | None = None


class Mitglied(Modell):
    """Mitglied eines Boards. Eingeladen wird per Kontoname der Kellerwolke; die Kennung des Kontos steht da, sobald die
    Person sich einmal angemeldet hat."""

    konto: Kennung = ""
    kellerwolke: str
    rolle: Kennung
    seit: str


class BoardEinstellungen(Modell):
    alterung_warnung: int = 4
    alterung_gefahr: int = 8
    ladeschritt: int = 50
    archiv_tage: int = 365
    #: eine wichtige Karte (hoch oder dringend), die so viele Tage in ihrer Spalte liegt, hängt (Übersicht, HELF-582);
    #: 0: nie
    haengt_tage: int = 14
    #: Zeiten auf Karten dieses Boards zählen als Freizeit, nicht als Arbeit (HELF-339): sie stehen im Stundenzettel,
    #: gehen aber nicht ins Ist des Zeitkontos ein (etwa ein Board für Haushalt oder Garten)
    freizeit: bool = False


class Board(Modell):
    id: Kennung
    name: str
    kuerzel: str
    farbe: Farbe
    #: Art neuer Karten, wenn beim Anlegen keine gewählt ist
    kartenart: Kartenart = "arbeit"
    spalten: list[Spalte] = Field(default_factory=list)
    labels: list[Label] = Field(default_factory=list)
    felder: list[Feld] = Field(default_factory=list)
    rollen: list[Rolle] = Field(default_factory=list)
    mitglieder: list[Mitglied] = Field(default_factory=list)
    module: dict[str, bool] = Field(default_factory=lambda: {m: False for m in MODULE})
    einstellungen: BoardEinstellungen = Field(default_factory=BoardEinstellungen)
    fassung: int = 0


class Punkt(Modell):
    text: str
    erledigt: bool = False


class Kommentar(Modell):
    #: feste Kennung (HELF-94): Bearbeiten und Löschen treffen den Kommentar über sie, nicht über seine Stelle
    id: Kennung = Field(default_factory=lambda: f"m-{secrets.token_hex(8)}")
    von: Kennung
    zeit: str
    text: str
    #: Bilder zum Kommentar (HELF-56): Namen hochgeladener Bild-Anhänge der Karte; die Dateien liegen wie jeder Anhang in
    #: der Kellerwolke (Ablage der Pinnwand, Ordner des Boards), der Kommentar zeigt sie von dort
    bilder: list[str] = Field(default_factory=list)
    #: wann die Person ihren Kommentar zuletzt bearbeitet hat (HELF-94); die alte Fassung steht im Verlauf der Karte
    bearbeitet: str | None = None
    #: eine ausdrückliche Frage (HELF-578): solange kein neuerer Kommentar folgt, wartet die Karte auf eine Antwort (Am Zug)
    frage: bool = False


AnhangArt = Literal["pdf", "bild", "tabelle", "text", "ton"]


class Anhang(Modell):
    """Eine Datei an einer Karte: hochgeladen in den Ordner des Boards in der Ablage der Pinnwand, oder aus der eigenen
    Kellerwolke verknüpft (die Datei bleibt, wo sie ist). Der Name ist an der Karte eindeutig."""

    name: str
    groesse: str
    art: AnhangArt
    verknuepft: bool | None = None
    #: Kennung der Datei in der Kellerwolke
    datei: str | None = None
    #: Weg der Datei in der Kellerwolke vom Konto aus, mit Namen ("Apps/Pinnwand/Haushalt/Skizze.png")
    pfad: str | None = None
    #: wer sie angehängt hat; bei einer verknüpften: in wessen Kellerwolke sie liegt
    von: Kennung | None = None


class TranskriptMarke(Modell):
    """Eine Stelle der Transkription an einer Karte (ohne Sekunde: das ganze Transkript). Name, Sprecher und Text des
    Abschnitts holt der Server beim Verknüpfen aus dem Transkript; die Notiz schreibt man selbst."""

    id: Kennung
    transkript: str
    name: str
    sekunde: float | None = None
    sprecher: str | None = None
    text: str | None = None
    notiz: str | None = None
    von: Kennung
    am: str


class Ereignis(Modell):
    """Eine Zeile im Verlauf einer Karte."""

    zeit: str
    von: Kennung
    text: str
    #: die vorige Fassung, wenn das Ereignis einen Text ersetzt (bearbeiteter Kommentar, HELF-94)
    vorher: str | None = None


class Vorschlagsangaben(Modell):
    """Was ein Vorschlag sagt (HELF-582), damit man ohne Öffnen der Karte entscheiden kann."""

    #: was es bringt, in einem Satz
    nutzen: str | None = None
    aufwand: Aufwand | None = None
    #: wie es heute ist und wie es danach wäre
    heute: str | None = None
    danach: str | None = None
    #: Schlüssel der Karte, bei der es auffiel
    aus: str | None = None


class Vorschlag(Vorschlagsangaben):
    entscheidung: Entscheidung = "offen"


class Kartenstand(Modell):
    """Stand einer Arbeit (HELF-582): was fertig ist und was fehlt, je ein Satz; wer ihn wann schrieb, setzt der Server."""

    fertig: str | None = None
    fehlt: str | None = None
    von: Kennung
    zeit: str


class Karte(Modell):
    id: Kennung
    board: Kennung
    schluessel: str
    #: Gesamtnummer über alle Boards ("# 101"): fortlaufend und lückenlos, nur vom Server vergeben (`Kontext.neue_karte`),
    #: bleibt bei Umzug, Papierkorb und Löschen; nie wiederverwendet
    nummer: int
    spalte: Kennung
    titel: str
    art: ArtDerKarte = "arbeit"
    #: Angaben und Entscheidung, wenn die Karte ein Vorschlag ist oder war
    vorschlag: Vorschlag | None = None
    stand: Kartenstand | None = None
    beschreibung: str | None = None
    notizen: str | None = None
    zustaendig: list[Kennung] = Field(default_factory=list)
    prioritaet: Prioritaet = "keine"
    start: str | None = None
    faellig: str | None = None
    labels: list[Kennung] = Field(default_factory=list)
    checkliste: list[Punkt] = Field(default_factory=list)
    kommentare: list[Kommentar] = Field(default_factory=list)
    cover: Farbe | None = None
    blockiert: str | None = None
    schaetzung_min: int | None = None
    bewegt_am: str
    erstellt_am: str
    abgeschlossen: str | None = None
    gruppe: Kennung | None = None
    serie: Kennung | None = None
    felder: dict[Kennung, str] = Field(default_factory=dict)
    anhaenge: list[Anhang] = Field(default_factory=list)
    transkripte: list[TranskriptMarke] = Field(default_factory=list)
    verlauf: list[Ereignis] = Field(default_factory=list)
    #: Platz in der Spalte (Gleitkomma mit Raum dazwischen); die Oberfläche ordnet danach
    reihe: float = 0
    #: Schlüssel aus Boards, in denen die Karte vorher lag; ein alter Verweis führt weiter zu ihr
    frueher: list[str] = Field(default_factory=list)
    fassung: int = 0


class Commit(Modell):
    """Ein Commit, wie der Commitsammler ihn einspielt (HELF-35); Kennung `repo@hash`. Für niemanden im Stand: an den
    Karten stehen seine Bezüge."""

    id: Kennung
    #: Kennung des Repos beim Sammler (Besitzer/Name oder lokal/Name)
    repo: str
    reponame: str
    #: Name der Git-Verwaltung, auf die der Verweis zeigt ("lokal": keine)
    quelle: str
    hash: str
    autor: str = ""
    zeit: str
    nachricht: str = ""
    dateien: list[str] = Field(default_factory=list)
    #: Adresse des Commits in seiner Git-Verwaltung; ohne zeigt die Pinnwand ihn selbst
    verweis: str | None = None


#: über den Schlüssel in der Nachricht, von Hand, oder ein Vorschlag, der noch bestätigt werden will (HELF-35, Stufe 2)
CommitArt = Literal["kennung", "hand", "vorschlag"]


class CommitBezug(Modell):
    """Ein Commit an einer Karte: nur der Bezug, je Hash und Karte einmal (HELF-339, Datenmenge). Derselbe Commit steht oft in
    mehreren Repos und Arbeitskopien; an der Karte zählt er einmal. Nachricht, Dateien und Fundorte stehen in der Tabelle
    `commits` und kommen erst mit der geöffneten Karte (`CommitAnKarte`). `art`: über den Schlüssel in der Nachricht, von
    Hand oder als Vorschlag; gelöst bleibt ein Bezug aus der Nachricht oder ein verworfener Vorschlag stehen, damit er nicht
    wiederkommt."""

    id: Kennung
    hash: str
    karte: Kennung
    board: Kennung
    art: CommitArt
    #: warum ein Vorschlag (Hash im Text der Karte, Repo im Titel während der Arbeit)
    grund: str | None = None
    geloest: bool = False
    #: wer ihn zuletzt verknüpft oder gelöst hat, und wann
    von: Kennung
    am: str


class CommitOrt(Modell):
    """Ein Repo, in dem ein Commit steht, mit Verweis in seine Git-Verwaltung (ohne: nur lokal)."""

    repo: str
    name: str
    quelle: str
    verweis: str | None = None


class CommitAnKarte(Modell):
    """Ein Commit, wie die geöffnete Karte ihn zeigt: der Bezug mit Nachricht, Dateien und allen Fundorten (der erste
    mit Verweis vorn, sonst der kürzeste Name, also eher das Repo als eine Arbeitskopie)."""

    id: Kennung
    hash: str
    art: CommitArt
    grund: str | None = None
    autor: str = ""
    zeit: str
    nachricht: str = ""
    dateien: list[str] = Field(default_factory=list)
    orte: list[CommitOrt]


class Gruppe(Modell):
    """Verknüpfte Karten eines Boards: ziehen zusammen und teilen auf Wunsch ihre Zeit."""

    id: Kennung
    board: Kennung
    zeit_teilen: bool = True


class Laufnummer(Modell):
    """Die letzte vergebene Kartennummer eines Boards (Kennung: die des Boards). Läuft nur vorwärts: eine Nummer wird
    nie wieder vergeben, auch nicht nach Rückgängig oder Löschen."""

    id: Kennung
    board: Kennung
    zahl: int = 0


class Hinweis(Modell):
    id: Kennung
    konto: Kennung
    art: HinweisArt
    zeit: str
    von: Kennung | None = None
    board: Kennung
    karte: Kennung | None = None
    #: Schlüssel der Karte beim Hinweis: führt auch zu einer archivierten oder umgezogenen Karte
    schluessel: str | None = None
    text: str
    gelesen: bool = False
    #: wann gelesen (Ortszeit); sieben Tage danach verschwindet der Hinweis aus der Liste (HELF-339). Ältere gelesene
    #: ohne diesen Wert zählen ab ihrer Zeit
    gelesen_am: str | None = None
    #: gebündelte Anlässe derselben Person an derselben Karte, solange ungelesen (HELF-54), etwa ["kommentiert",
    #: "nach Prüfung verschoben"]; der Text nennt sie alle
    teile: list[str] = Field(default_factory=list)


class PersonEinstellungen(Modell):
    hinweise: dict[str, dict[str, bool]] = Field(default_factory=dict)


class VorlageSpalte(Modell):
    name: str
    farbe: Farbe
    erledigt: bool = False
    grenze: int | None = None
    sortierung: Spaltensortierung | None = None
    symbol: Symbol | None = None
    misst: bool | None = None
    nur_abgehakt: bool | None = None
    pruefung: bool | None = None


class VorlageFeld(Modell):
    name: str
    art: FeldArt
    optionen: list[str] | None = None
    auf_karte: bool = False


class VorlageLabel(Modell):
    name: str
    farbe: Farbe


class Vorlage(Modell):
    id: Kennung
    name: str
    beschreibung: str
    symbol: str
    spalten: list[VorlageSpalte]
    kartenart: Kartenart = "arbeit"
    felder: list[VorlageFeld] = Field(default_factory=list)
    labels: list[VorlageLabel] = Field(default_factory=list)
    module: list[str] = Field(default_factory=list)
    eigen: bool | None = None
    #: eigene Vorlagen gehören einem Konto
    konto: Kennung | None = None


class Stelle(Modell):
    spalte: Kennung | None = None
    platz: int = 0


class Geloescht(Modell):
    """Was im Papierkorb liegt, damit Wiederherstellen alles an seine alte Stelle bringt."""

    id: Kennung
    board: Kennung
    art: Literal["karte", "spalte", "board"]
    spalte: Spalte | None = None
    karten: list[Karte] = Field(default_factory=list)
    stelle: Stelle = Field(default_factory=Stelle)
    von: Kennung
    am: str
    #: bei einem Board: das Board selbst und sein Ordner
    inhalt: dict | None = None


Herkunft = Literal["timer", "hand", "korrektur", "serie", "termin"]


class Sitzung(Modell):
    von: str
    bis: str


class Deckel(Modell):
    """Vermerk an Einträgen einer Sitzung, die länger als 12 Stunden lief: gebucht sind die ersten 12, bis die Person
    das echte Ende nennt oder die 12 bestätigt. Die echte Sitzung als Zeitpunkte."""

    seit: str
    bis: str
    sekunden: int


class Zeiteintrag(Modell):
    """Gebuchte Zeit einer Person an einem Tag, auf einer Karte oder einem bestätigten Termin (genau eins); die Zeit einer
    Karte ist die Summe ihrer Einträge. Das Board steht dabei, danach richtet sich, wer den Eintrag sieht."""

    id: Kennung
    karte: Kennung | None = None
    termin: Kennung | None = None
    board: Kennung
    konto: Kennung
    datum: str
    von: str | None = None
    bis: str | None = None
    sekunden: int
    herkunft: Herkunft
    notiz: str | None = None
    #: Timer-Sitzungen, die je Karte und Tag zu diesem einen Eintrag zusammengefasst sind
    sitzungen: list[Sitzung] | None = None
    #: an Mitternacht zerlegt: der andere Teil derselben Sitzung liegt an diesem Tag
    zerlegt: str | None = None
    gedeckelt: Deckel | None = None


class Arbeitssitzung(Modell):
    """Die Sitzung, in der ein App-Zugang arbeitet (etwa eine Sitzung des Helfers am Mac): ihre Kennung und ihr Titel,
    wie die Sitzung sie bei jeder Anfrage mitschickt (HELF-339, Uhren je Sitzung)."""

    id: str
    name: str = ""


class Timer(Modell):
    """Der eine Timer eines Menschen (Kennung gleich dem Konto): läuft seit `seit` oder ist angehalten. Ein App-Zugang
    (etwa der Helfer, der in mehreren Sitzungen parallel arbeitet) hat je Karte einen eigenen (Kennung Konto:Karte,
    HELF-193) und trägt die Sitzung, in der er lief. Ist sie beendet, steht in `verwaist`, bis wann sie zuletzt
    arbeitete: die Uhr läuft dann ohne Arbeit weiter, bis jemand sie bis dahin bucht."""

    id: Kennung
    konto: Kennung
    karte: Kennung
    board: Kennung
    seit: str | None = None
    sitzung: Arbeitssitzung | None = None
    verwaist: str | None = None


class Halbtagsregel(Modell):
    """Halber Arbeitstag an einem festen Tag im Jahr (etwa Heiligabend)."""

    monat: int
    tag: int
    name: str


#: Arbeitszeitmodell einer Fassung (HELF-339): ohne Soll (erfasst nur, ohne Über- und Minusstunden und ohne Urlaub),
#: feste Wochenstunden gleich verteilt auf die Arbeitstage, oder ein Wochenplan mit eigenen Stunden je Tag
Arbeitszeitmodell = Literal["ohne-soll", "wochenstunden", "wochenplan"]


class Zeitkontoangabe(Modell):
    """Was eine Person für eine Fassung ihres Zeitkontos angibt. Tage zählen ab Sonntag (0) bis Samstag (6) wie in der
    Oberfläche. Beim Wochenplan zählen `plan` (Minuten je Tag); Arbeitstage und Wochenstunden folgen daraus. Ohne Soll
    braucht nur das Bundesland (für Feiertage im Kalender)."""

    ab: str
    modell: Arbeitszeitmodell = "wochenstunden"
    wochenstunden: float = 0
    tage: list[int] = Field(default_factory=list)
    #: Wochenplan: Minuten je Wochentag ab Sonntag, sieben Werte
    plan: list[int] = Field(default_factory=list)
    bundesland: str
    urlaubsanspruch: float = 0
    resturlaub_vorjahr: float = 0
    halbtage: list[Halbtagsregel] = Field(default_factory=list)


class Zeitkonto(Modell):
    """Zeitkonto einer Person; eine neue Fassung gilt ab einem Tag, frühere Tage behalten ihr Soll. Tage zählen ab
    Sonntag (0) bis Samstag (6) wie in der Oberfläche. Arbeitstage und Wochenstunden stehen bei jedem Modell da (beim
    Wochenplan aus dem Plan abgeleitet, ohne Soll leer), damit Kalender und Brückentage nur sie lesen."""

    id: Kennung
    konto: Kennung
    ab: str
    modell: Arbeitszeitmodell = "wochenstunden"
    wochenstunden: float
    tage: list[int]
    plan: list[int] = Field(default_factory=list)
    bundesland: str
    urlaubsanspruch: float
    resturlaub_vorjahr: float = 0
    halbtage: list[Halbtagsregel] = Field(default_factory=list)


AbwesenheitArt = Literal["urlaub", "krank", "frei", "feiertag", "fortbildung"]


class Abwesenheit(Modell):
    id: Kennung
    konto: Kennung
    von: str
    bis: str
    art: AbwesenheitArt
    #: halber Tag: 0,5; leer: ganze Tage
    anteil: float | None = None
    notiz: str | None = None


Rhythmus = Literal["taeglich", "werktags", "woechentlich", "monatlich"]
Monatsregel = Literal["tag", "erster-werktag", "letzter-werktag"]


class Auslass(Modell):
    """Ein bewusst gelöschter Serientag: kommt nie wieder, auch nicht nach Ändern oder Fortsetzen."""

    tag: str
    von: Kennung
    am: str


class Serie(Modell):
    """Wiederkehrende Karte: der Server legt im Vorlauf ihre Karten in die Zielspalte, fällig am Termintag, die Dauer als
    Schätzung. Ob ein Tag angefasst ist, steht an seiner Karte (siehe regeln/serien.py)."""

    id: Kennung
    board: Kennung
    titel: str
    beschreibung: str | None = None
    labels: list[Kennung] = Field(default_factory=list)
    rhythmus: Rhythmus
    #: Wochentage bei wöchentlichem Rhythmus (0 Sonntag bis 6 Samstag)
    tage: list[int] | None = None
    monatsregel: Monatsregel | None = None
    #: Tag im Monat bei der Monatsregel "tag" (größer als der Monat: dessen letzter Tag)
    monatstag: int | None = None
    uhrzeit: str | None = None
    dauer_min: int
    zielspalte: Kennung
    teilnehmer: list[Kennung]
    #: Anker des Rhythmus: erster möglicher Tag
    ab: str
    #: letzter möglicher Tag; leer: ohne Ende
    bis: str | None = None
    #: so viele Tage im Voraus liegen die Karten (0: nur heute)
    vorlauf_tage: int = 0
    wochenenden_ueberspringen: bool = False
    feiertage_ueberspringen: bool = True
    pausiert_seit: str | None = None
    fortgesetzt: str | None = None
    auslass: list[Auslass] = Field(default_factory=list)
    #: vergangene Tage, die im Nachtrag verworfen wurden (fanden nicht statt)
    verworfen: list[str] = Field(default_factory=list)


class Termin(Modell):
    """Einmaliger Termin ohne Karte: vorher sagen Teilnehmer zu, danach bestätigt jeder seine Zeit (sie zählt dann)."""

    id: Kennung
    board: Kennung
    titel: str
    datum: str
    von: str
    bis: str
    teilnehmer: list[Kennung]
    ort: str | None = None
    zugesagt: list[Kennung] = Field(default_factory=list)
    bestaetigt: list[Kennung] = Field(default_factory=list)


class Kartenname(Modell):
    """Name einer Karte, auf die sichtbare Zeiteinträge zeigen, die selbst nicht im Stand ist: da (archiviert, Board
    verlassen), im Papierkorb oder entfernt (endgültig gelöscht, auch mit ihrem Board)."""

    karte: Kennung
    board: Kennung
    schluessel: str
    titel: str
    zustand: Literal["da", "papierkorb", "entfernt"] = "da"


class Terminname(Modell):
    """Ein Termin, auf den sichtbare Zeiteinträge zeigen, der selbst nicht im Stand ist (Board verlassen)."""

    termin: Kennung
    board: Kennung
    titel: str
    datum: str


BerichtArt = Literal["stundennachweis", "board", "erledigt"]
BerichtFormat = Literal["pdf", "tabelle", "markdown"]


class Bericht(Modell):
    """Ein erstellter Bericht: die Datei liegt in der Ablage der Pinnwand in der Kellerwolke (Ordner Berichte), der
    Eintrag gehört der Person, die ihn erstellt hat."""

    id: Kennung
    konto: Kennung
    art: BerichtArt
    titel: str
    zeitraum: str
    format: BerichtFormat
    #: Name der Datei
    datei: str
    #: Kennung der Datei in der Kellerwolke
    datei_id: str
    erstellt: str
    groesse: str


class Entfernt(Modell):
    """Eine endgültig entfernte Karte: ihr Name bleibt für die Zeiteinträge, die weiter gebucht sind."""

    karte: Kennung
    board: Kennung
    schluessel: str
    titel: str
    am: str
