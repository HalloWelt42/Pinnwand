"""Regeln des Moduls Arbeitszeit, soweit der Server sie braucht: Namen der Abwesenheiten für Meldungen, die
Bundesländer, die Prüfung eines Zeitkontos und das Soll eines Tags (für Berichte), gleich frontend/src/regeln/
arbeitszeit.ts. Urlaubstage und Brückentage rechnet nur die Oberfläche."""

from __future__ import annotations

from dataclasses import dataclass

from ..modell import Abwesenheit, Board, Kennung, Konto, Zeitkonto, Zeitkontoangabe
from .feiertage import feiertag
from .tage import ist_tag, wochentag

#: Namen der Arten wie ARTEN in frontend/src/regeln/arbeitszeit.ts (name und knapp)
ARTEN: dict[str, tuple[str, str]] = {
    "urlaub": ("Urlaub", "Urlaub"),
    "krank": ("Krank", "Krank"),
    "frei": ("Frei (Ausgleich)", "Ausgleich"),
    "fortbildung": ("Fortbildung", "Fortbildung"),
    "feiertag": ("Betrieblich frei", "Betrieb frei"),
}

#: Faktor auf das Soll des Tags je Art: 0 Soll entfällt, 1 bleibt (Ausgleich baut Überstunden ab), wie ARTEN.soll
SOLL_FAKTOR: dict[str, float] = {"urlaub": 0, "krank": 0, "frei": 1, "fortbildung": 0, "feiertag": 0}

BUNDESLAENDER = (
    "Baden-Württemberg", "Bayern", "Berlin", "Brandenburg", "Bremen", "Hamburg", "Hessen", "Mecklenburg-Vorpommern",
    "Niedersachsen", "Nordrhein-Westfalen", "Rheinland-Pfalz", "Saarland", "Sachsen", "Sachsen-Anhalt",
    "Schleswig-Holstein", "Thüringen",
)

#: Tage je Monat für die Prüfung einer Halbtagsregel (der 29. Februar ist erlaubt)
TAGE_IM_MONAT = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def art_name(a: Abwesenheit) -> str:
    """Name einer Abwesenheit mit ihrem Anteil: "Urlaub", "Halber Tag Urlaub"."""
    name, knapp = ARTEN[a.art]
    return f"Halber Tag {knapp}" if a.anteil == 0.5 else name


def abwesenheit_fehler(von: str, bis: str, anteil: float | None) -> str | None:
    """Grund, warum eine Abwesenheit so nicht geht, sonst None. Halbe Tage gelten für jeden Tag des Zeitraums."""
    if not ist_tag(von) or not ist_tag(bis):
        return "Von und bis müssen Tage sein"
    if bis < von:
        return "Bis liegt vor von"
    if anteil is not None and anteil != 0.5:
        return "Ein Tag zählt ganz oder halb"
    return None


#: höchstens so viele Minuten an einem Tag des Wochenplans
TAG_MINUTEN = 24 * 60


def zeitkonto_fehler(a: Zeitkontoangabe) -> str | None:
    """Grund, warum ein Zeitkonto so nicht geht, sonst None."""
    if not ist_tag(a.ab):
        return "Gilt ab muss ein Tag sein"
    if a.bundesland not in BUNDESLAENDER:
        return "Unbekanntes Bundesland"
    if a.modell == "ohne-soll":
        return None
    if a.modell == "wochenplan":
        if len(a.plan) != 7 or any(not 0 <= m <= TAG_MINUTEN for m in a.plan):
            return "Der Wochenplan hat je Tag 0 bis 24 Stunden"
    else:
        if not 0 <= a.wochenstunden <= 80:
            return "Wochenstunden von 0 bis 80"
        if len(set(a.tage)) != len(a.tage) or any(t not in range(7) for t in a.tage):
            return "Arbeitstage sind Wochentage, jeder einmal"
    if not 0 <= a.urlaubsanspruch <= 366 or not 0 <= a.resturlaub_vorjahr <= 366:
        return "Urlaubstage von 0 bis 366"
    for r in a.halbtage:
        if not 1 <= r.monat <= 12 or not 1 <= r.tag <= TAGE_IM_MONAT[r.monat - 1] or not r.name.strip():
            return "Ein halber Tag braucht Tag, Monat und Namen"
    return None


def zeitkonto_aus(id: Kennung, konto: Kennung, a: Zeitkontoangabe) -> Zeitkonto:
    """Die Fassung aus einer Angabe: beim Wochenplan Arbeitstage und Wochenstunden aus dem Plan, ohne Soll ohne
    Arbeitstage, Stunden und Urlaub; was das Modell nicht braucht, fällt weg."""
    gemeinsam = {"id": id, "konto": konto, "ab": a.ab, "modell": a.modell, "bundesland": a.bundesland}
    if a.modell == "ohne-soll":
        return Zeitkonto(**gemeinsam, wochenstunden=0, tage=[], urlaubsanspruch=0)
    urlaub = {"urlaubsanspruch": a.urlaubsanspruch, "resturlaub_vorjahr": a.resturlaub_vorjahr, "halbtage": a.halbtage}
    if a.modell == "wochenplan":
        return Zeitkonto(**gemeinsam, **urlaub, plan=list(a.plan), tage=[t for t in range(7) if a.plan[t] > 0],
                         wochenstunden=round(sum(a.plan) / 60, 2))
    return Zeitkonto(**gemeinsam, **urlaub, wochenstunden=a.wochenstunden, tage=sorted(a.tage))


def tages_sek(k: Zeitkonto, wt: int) -> float:
    """Soll eines Wochentags ohne Feiertag und Abwesenheit: beim Wochenplan sein Eintrag, sonst die Wochenstunden gleich
    auf die Arbeitstage verteilt; ohne Soll und an Tagen ohne Arbeit 0."""
    if k.modell == "ohne-soll" or wt not in k.tage:
        return 0
    if k.modell == "wochenplan":
        return k.plan[wt] * 60
    return round(k.wochenstunden * 3600 / len(k.tage))


def fassung_am(fassungen: list[Zeitkonto], konto: Kennung, tag: str, konten: dict[Kennung, Konto] | None = None) -> Zeitkonto | None:
    """Die Fassung des Zeitkontos, die an einem Tag gilt: die jüngste mit ab bis zu diesem Tag, sonst die erste (für das
    Bundesland vor dem Beginn), wie fassungAm der Oberfläche. Ein App-Zugang ohne eigene Fassung (etwa der Helfer) führt
    sein Zeitkonto ohne Soll, ab der Fassung seines Inhabers und mit dessen Bundesland (HELF-339); dafür braucht es die
    Konten."""
    eigene = sorted((z for z in fassungen if z.konto == konto), key=lambda z: z.ab)
    gueltig = [z for z in eigene if z.ab <= tag]
    if eigene:
        return gueltig[-1] if gueltig else eigene[0]
    zugang = (konten or {}).get(konto)
    basis = fassung_am(fassungen, zugang.inhaber, tag) if zugang and zugang.app and zugang.inhaber else None
    if basis is None:
        return None
    return Zeitkonto(id=f"app-{konto}", konto=konto, ab=basis.ab, modell="ohne-soll", wochenstunden=0, tage=[],
                     bundesland=basis.bundesland, urlaubsanspruch=0)


def ganztags_abwesend(liste: list[Abwesenheit], konto: Kennung, tag: str) -> str | None:
    """Name einer ganztägigen Abwesenheit der Person an diesem Tag, sonst None."""
    a = abwesenheit_am(liste, konto, tag)
    return art_name(a) if a and (a.anteil or 1) >= 1 else None


def ist_freizeit(boards: dict[Kennung, Board], board: Kennung) -> bool:
    """Zählt Zeit auf diesem Board als Freizeit (Schalter des Boards, HELF-339)? Freizeit steht im Stundenzettel, geht aber
    nicht ins Ist des Zeitkontos ein; ein unbekanntes Board zählt als Arbeit, wie istFreizeit der Oberfläche."""
    b = boards.get(board)
    return bool(b and b.einstellungen.freizeit)


def abwesenheit_am(liste: list[Abwesenheit], konto: Kennung, tag: str) -> Abwesenheit | None:
    return next((a for a in liste if a.konto == konto and a.von <= tag <= a.bis), None)


@dataclass(frozen=True)
class TagSoll:
    tag: str
    #: Soll ohne Abwesenheit (nach Arbeitstag, Feiertag, Halbtagsregel)
    basis_sek: float
    soll_sek: float
    grund: str
    feiertag: str | None = None
    regel: str | None = None
    abwesenheit: Abwesenheit | None = None


def soll_am(k: Zeitkonto, abwesenheiten: list[Abwesenheit], tag: str) -> TagSoll:
    """Soll eines Tags in klarer Reihenfolge: Arbeitstag des Kontos, Feiertag des Bundeslands, Halbtagsregel,
    Abwesenheit (wie sollAm der Oberfläche)."""
    wt = wochentag(tag)
    tages = tages_sek(k, wt)
    ft = feiertag(tag, k.bundesland)
    if k.modell == "ohne-soll":
        return TagSoll(tag, 0, 0, "ohne-soll", feiertag=ft)
    if wt not in k.tage:
        return TagSoll(tag, 0, 0, "wochenende" if wt in (0, 6) else "arbeitsfrei", feiertag=ft)
    if ft:
        return TagSoll(tag, 0, 0, "feiertag", feiertag=ft)
    regel = next((r for r in k.halbtage if int(tag[5:7]) == r.monat and int(tag[8:10]) == r.tag), None)
    basis = tages / 2 if regel else tages
    abw = abwesenheit_am(abwesenheiten, k.konto, tag)
    if abw:
        anteil = abw.anteil or 1
        return TagSoll(tag, basis, basis * (1 - anteil * (1 - SOLL_FAKTOR[abw.art])), abw.art,
                       regel=regel.name if regel else None, abwesenheit=abw)
    return TagSoll(tag, basis, basis, "halbtagsregel" if regel else "arbeitstag", regel=regel.name if regel else None)


def soll_tag(fassungen: list[Zeitkonto], abwesenheiten: list[Abwesenheit], konto: Kennung, tag: str,
             konten: dict[Kennung, Konto] | None = None) -> TagSoll | None:
    """Soll eines Tags aus der dann gültigen Fassung des Zeitkontos; ohne Zeitkonto und vor seiner ersten Fassung nichts."""
    k = fassung_am(fassungen, konto, tag, konten)
    return soll_am(k, abwesenheiten, tag) if k and k.ab <= tag else None
