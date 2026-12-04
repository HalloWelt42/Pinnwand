"""Konten der Pinnwand: wer sich mit dem Kellerwolke-Konto anmeldet, bekommt beim ersten Mal ein Konto der Pinnwand
(Kennung, Name, Kürzel, Farbe, Kennung der Anlage); Einladungen, die auf den Kontonamen warten, gelten ab dann mit der Kennung.
Ein Konto lässt sich zurücksetzen (danach wie bei der ersten Anmeldung) und löschen (es verschwindet; meldet es sich
wieder an, ist es neu): selbst oder durch den Besitzer der App, bestätigt mit dem Namen des Kontos.

Ein App-Zugang einer Person (HELF-43, etwa der Helfer) ist eine eigene Person der Pinnwand: Name des Zugangs, eigenes
Kürzel und eigene Farbe, eingeladen als "Konto/Zugang" (admin/Helfer); Kommentare, Verlauf, Zeiten, Timer und
Zuständigkeit laufen unter ihr. Beim ersten Anmelden übernimmt sie, was schon unter ihrem Namen lief: Zeiten, deren
Notiz mit "Zugang:" beginnt, und die Mitgliedschaft im Board, das wie der Zugang heißt."""

from __future__ import annotations

import re

from appkern.anmeldung.dienst import Konto as Anmeldekonto
from appkern.push import Push

from ..modell import Board, Farbe, Kennung, Konto, Mitglied, Modell
from ..regeln.kuerzel import PERSON_KUERZEL, person_kuerzel, person_kuerzel_frei
from ..verzeichnis import Schreiber
from .boards import Zugang
from .mitglieder import BESITZER, austragen, mitglied_name, nachfolger, offene_zustaendigkeiten
from .papierkorb import board_ablegen, endgueltig
from .rahmen import Abgelehnt, Antwort, Anwendung, Kontext, neue_kennung

#: was einem Konto allein gehört und beim Zurücksetzen und Löschen ganz geht (gebuchte Zeiten eingeschlossen)
EIGENES = ("zeiteintraege", "timer", "zeitkonten", "abwesenheiten", "hinweise", "ordner", "vorlagen", "berichte")

def app_kennung(person: Kennung, zugang: str) -> Kennung:
    """Kennung der Person eines App-Zugangs: die Kennung der Person und der Name des Zugangs."""
    return f"{person}.app-{re.sub(r'[^a-z0-9]+', '-', zugang.lower()).strip('-')}"


def vorlaeufiges_konto(angemeldet: Anmeldekonto) -> Konto:
    """Das Konto zu einer Anmeldung, wie es beim ersten Mal entsteht: ein Mensch, oder die Person eines App-Zugangs
    (angemeldet mit dem App-Schlüssel, nicht im Auftrag eines Menschen)."""
    if angemeldet.app and not angemeldet.im_auftrag:
        return Konto(id=app_kennung(angemeldet.id, angemeldet.app), name=angemeldet.app, kuerzel=person_kuerzel(angemeldet.app),
                     kellerwolke=f"{angemeldet.name}/{angemeldet.app}", app=angemeldet.app, inhaber=angemeldet.id)
    return Konto(id=angemeldet.id, name=angemeldet.name, kuerzel=angemeldet.kuerzel or person_kuerzel(angemeldet.name),
                 kellerwolke=angemeldet.name)


def app_nachtrag(k: Kontext, person: Konto) -> None:
    """Was ein App-Zugang vor seiner eigenen Person unter seinem Inhaber tat, geht einmal auf ihn über, nur das sicher
    Erkennbare: Zeiten des Inhabers, deren Notiz mit "Zugang:" beginnt, und die Mitgliedschaft im Board, das wie der
    Zugang heißt und in dem der Inhaber Mitglied ist (als Mitglied)."""
    vorsatz = f"{person.app}:".lower()
    for d in k.s.alle("zeiteintraege", "konto=?", (person.inhaber,)):
        if (d.get("notiz") or "").strip().lower().startswith(vorsatz):
            k.s.schreib("zeiteintraege", {**d, "konto": person.id})
    for d in k.s.alle("boards"):
        b = Board.model_validate(d)
        if b.name.strip().lower() != (person.app or "").lower() or not any(m.konto == person.inhaber for m in b.mitglieder):
            continue
        if not any(m.konto == person.id or m.kellerwolke == person.kellerwolke for m in b.mitglieder):
            b.mitglieder.append(Mitglied(konto=person.id, kellerwolke=person.kellerwolke, rolle="mitglied", seit=k.heute))
            k.s.schreib("boards", b.json_daten())


#: was einem Konto allein gehört, mit Namen für die Vorschau (Reihenfolge wie EIGENES)
EIGENES_NAMEN = {"zeiteintraege": ("Zeiteintrag", "Zeiteinträge"), "timer": ("laufender Timer", "laufende Timer"),
                 "zeitkonten": ("Fassung des Zeitkontos", "Fassungen des Zeitkontos"),
                 "abwesenheiten": ("Abwesenheit", "Abwesenheiten"), "hinweise": ("Hinweis", "Hinweise"),
                 "ordner": ("Ordner", "Ordner"), "vorlagen": ("eigene Vorlage", "eigene Vorlagen"),
                 "berichte": ("Bericht", "Berichte")}


class Boardfolge(Modell):
    """Ein Board, das Zurücksetzen oder Löschen eines Kontos berührt."""

    id: Kennung
    name: str
    kuerzel: str
    #: Karten, die mit dem Board gehen (nur bei Boards, in denen das Konto allein ist)
    karten: int = 0
    #: Schlüssel der offenen Karten, an denen die Zuständigkeit des Kontos wegfällt
    frei: list[str] = []
    #: Name des Mitglieds, das den Besitz übernimmt (wenn das Konto dort einziger Besitzer ist)
    besitz_an: str | None = None


class Posten(Modell):
    was: str
    anzahl: int


class Kontofolgen(Modell):
    """Vorschau auf Zurücksetzen oder Löschen eines Kontos, aus derselben Rechnung wie die Tat (HELF-339)."""

    konto: Kennung
    name: str
    kellerwolke: str
    app: str | None = None
    loeschen: bool
    #: Boards, in denen das Konto allein angemeldet ist: sie gehen mit allen Karten, Serien und Terminen
    boards_weg: list[Boardfolge] = []
    #: geteilte Boards, aus denen das Konto ausgetragen wird
    boards_raus: list[Boardfolge] = []
    #: was dem Konto allein gehört und ganz geht (nur, was es gibt)
    eigenes: list[Posten] = []
    #: Summe der gebuchten Zeit, die mit den Zeiteinträgen geht
    sekunden: int = 0
    #: Kontoname, der beim Löschen aus "Weitere Konten" geht; None: am Zugang ändert sich nichts
    zugang_entzogen: str | None = None


def konto_lesen(k: Kontext, konto_id: Kennung) -> Konto:
    d = k.s.lies("konten", konto_id)
    if d is None:
        raise Abgelehnt("Dieses Konto gibt es nicht (mehr)", 404)
    return Konto.model_validate(d)


def freies_kuerzel(k: Kontext, name: str, ausser: Kennung = "", wunsch: str | None = None) -> str:
    """Das Kürzel für ein Konto, eindeutig unter allen anderen: der Wunsch (etwa aus der Kellerwolke), wenn er frei ist,
    sonst eines aus dem Namen (HELF-339)."""
    vergeben = {str(d.get("kuerzel", "")).upper() for d in k.s.alle("konten") if d["id"] != ausser}
    if wunsch and PERSON_KUERZEL.match(wunsch.upper()) and wunsch.upper() not in vergeben:
        return wunsch.upper()
    return person_kuerzel_frei(name, vergeben)


def folgen_planen(k: Kontext, z: Konto, loeschen: bool) -> Kontofolgen:
    """Liest nur: welche Boards gehen, aus welchen das Konto ausgetragen wird (mit Nachfolger im Besitz und frei werdender
    Zuständigkeit) und was ihm allein gehört. Das Zurücksetzen handelt genau danach."""
    plan = Kontofolgen(konto=z.id, name=z.name, kellerwolke=z.kellerwolke, app=z.app, loeschen=loeschen)
    for bd in k.s.alle("boards"):
        b = Board.model_validate(bd)
        m = next((x for x in b.mitglieder if x.konto == z.id), None)
        if m is None:
            continue
        if not any(x.konto and x.konto != z.id for x in b.mitglieder):
            plan.boards_weg.append(Boardfolge(id=b.id, name=b.name, kuerzel=b.kuerzel,
                                              karten=len(k.s.alle("karten", "board=?", (b.id,)))))
            continue
        neu = nachfolger(b, m)
        plan.boards_raus.append(Boardfolge(id=b.id, name=b.name, kuerzel=b.kuerzel,
                                           frei=[c.schluessel for c in offene_zustaendigkeiten(k, b, z.id)],
                                           besitz_an=mitglied_name(k, neu) if neu else None))
    plan.boards_weg.sort(key=lambda f: f.name.casefold())
    plan.boards_raus.sort(key=lambda f: f.name.casefold())
    for tabelle in EIGENES:
        zeilen = k.s.alle(tabelle, "konto=?", (z.id,))
        if zeilen:
            eins, mehr = EIGENES_NAMEN[tabelle]
            plan.eigenes.append(Posten(was=eins if len(zeilen) == 1 else mehr, anzahl=len(zeilen)))
        if tabelle == "zeiteintraege":
            plan.sekunden = sum(int(d.get("sekunden") or 0) for d in zeilen)
    return plan


FARBNAMEN: dict[str, str] = {"tuerkis": "Türkis", "minze": "Minze", "honig": "Honig", "petrol": "Petrol", "rose": "Rose",
                             "koralle": "Koralle", "sand": "Sand", "himmel": "Himmel", "flieder": "Flieder",
                             "violett": "Violett", "stahl": "Stahl"}
FARBEN = ["himmel", "minze", "honig", "rose", "flieder", "petrol", "koralle", "tuerkis", "sand", "violett", "stahl"]


class Konten:
    def __init__(self, anwendung: Anwendung, zugang: Zugang | None = None, push: Push | None = None) -> None:
        self.a = anwendung
        self.zugang = zugang
        self.push = push
        self._bekannt: dict[str, Konto] = {}
        anwendung.beobachten("konten", lambda b: self.vergessen(b.id))

    async def ich(self, angemeldet: Anmeldekonto) -> Konto:
        """Das Konto der Pinnwand zur Anmeldung; legt es beim ersten Mal an und löst wartende Einladungen auf. Ein
        App-Zugang (mit seinem App-Schlüssel der Kellerwolke angemeldet) ist eine eigene Person."""
        vorlaeufig = vorlaeufiges_konto(angemeldet)
        if vorlaeufig.id in self._bekannt:
            return self._bekannt[vorlaeufig.id]
        gespeichert = await self.a.v.lies("konten", vorlaeufig.id)
        if gespeichert is None or await self._wartende_einladungen(vorlaeufig.kellerwolke):
            konto = await self._anlegen(vorlaeufig)
        else:
            konto = Konto.model_validate(gespeichert)
        self._bekannt[vorlaeufig.id] = konto
        return konto

    async def _wartende_einladungen(self, name: str) -> bool:
        boards = await self.a.v.alle("boards")
        return any(m.get("kellerwolke") == name and not m.get("konto") for b in boards for m in b.get("mitglieder", []))

    async def _anlegen(self, vorlaeufig: Konto) -> Konto:

        def arbeit(k: Kontext) -> str | None:
            gespeichert = k.s.lies("konten", vorlaeufig.id)
            if gespeichert is None:
                vergeben = {d.get("farbe") for d in k.s.alle("konten")}
                farbe = next((f for f in FARBEN if f not in vergeben), FARBEN[0])
                k.s.schreib("konten", {**vorlaeufig.json_daten(), "farbe": farbe, "anlage": neue_kennung("a"),
                                       "kuerzel": freies_kuerzel(k, vorlaeufig.name, vorlaeufig.id, vorlaeufig.kuerzel)})
                if vorlaeufig.app:
                    app_nachtrag(k, vorlaeufig)
            for d in k.s.alle("boards"):
                b = Board.model_validate(d)
                offen = [m for m in b.mitglieder if m.kellerwolke == vorlaeufig.kellerwolke and not m.konto]
                if offen:
                    for m in offen:
                        m.konto = vorlaeufig.id
                    k.s.schreib("boards", b.json_daten())
            return f"{vorlaeufig.name} ist angemeldet"

        await self.a.aendern(vorlaeufig, arbeit, rueckgaengig=False, melden=False)
        return Konto.model_validate(await self.a.v.lies("konten", vorlaeufig.id))

    def vergessen(self, konto_id: str) -> None:
        """Nach jeder Änderung am Konto (Kürzel, Farbe, auch Rückgängig) beim nächsten Mal neu lesen."""
        self._bekannt.pop(konto_id, None)

    # --- Kürzel und Farbe -------------------------------------------------------------------------------------------

    async def aussehen_setzen(self, wer: Konto, ziel_id: Kennung, *, kuerzel: str | None = None,
                              farbe: Farbe | None = None) -> Antwort:
        """Kürzel (ein bis drei Buchstaben, eindeutig unter den Personen) und Farbe einer Person; beides nur Anzeige auf
        Karten, in Listen und im Board (Zeiten, Kommentare und Rechte hängen am Konto). Die eigenen setzt jede Person,
        die anderer der Besitzer der App (HELF-339)."""
        if wer.id != ziel_id and not self.besitzer_der_app(wer):
            raise Abgelehnt("Kürzel und Farbe anderer setzt nur der Besitzer der App", 403)
        neu = kuerzel.strip().upper() if kuerzel is not None else None

        def arbeit(k: Kontext) -> str | None:
            z = konto_lesen(k, ziel_id)
            teile: list[tuple[str, str]] = []
            if neu is not None and neu != z.kuerzel:
                if not PERSON_KUERZEL.match(neu):
                    raise Abgelehnt("Ein Kürzel hat ein bis drei Buchstaben")
                andere = next((Konto.model_validate(d) for d in k.s.alle("konten")
                               if d["id"] != z.id and str(d.get("kuerzel", "")).upper() == neu), None)
                if andere is not None:
                    frei = freies_kuerzel(k, z.name)
                    raise Abgelehnt(f"{neu} hat schon {andere.name}; frei wäre etwa {frei}", 409)
                teile.append(("Kürzel", neu))
                z.kuerzel = neu
            if farbe is not None and farbe != z.farbe:
                teile.append(("Farbe", FARBNAMEN[farbe]))
                z.farbe = farbe
            if not teile:
                return None
            k.s.schreib("konten", z.json_daten())
            if z.id == wer.id:
                return ", ".join(f"{'Dein' if was == 'Kürzel' else 'Deine'} {was} ist jetzt {wert}" for was, wert in teile)
            return f"{z.name} hat jetzt " + " und ".join(f"{'das' if was == 'Kürzel' else 'die'} {was} {wert}" for was, wert in teile)

        return await self.a.aendern(wer, arbeit)

    # --- Zurücksetzen und löschen ----------------------------------------------------------------------------------

    def besitzer_der_app(self, konto: Konto) -> bool:
        """Dem Konto gehört der App-Schlüssel; ein App-Zugang zählt wie seine Person (der Commitsammler spielt so ein)."""
        return bool(self.zugang and self.zugang.besitzer() and konto.kellerwolke_konto == self.zugang.besitzer())

    def _darf(self, wer: Konto, ziel_id: Kennung) -> None:
        if wer.id != ziel_id and not self.besitzer_der_app(wer):
            raise Abgelehnt("Andere Konten setzt nur der Besitzer der App zurück oder löscht sie", 403)

    def _entzieht(self, z: Konto, loeschen: bool) -> str | None:
        """Der Kontoname, der beim Löschen aus den freigeschalteten geht: ein Mensch, nicht der Besitzer der App, und nur,
        wenn er dort steht. App-Zugänge melden sich mit ihrem App-Schlüssel an und stehen dort nie."""
        if not loeschen or z.app or not self.zugang:
            return None
        return z.kellerwolke if z.kellerwolke in self.zugang.freigeschaltet() else None

    async def folgen(self, wer: Konto, ziel_id: Kennung, *, loeschen: bool = False) -> Kontofolgen:
        """Was Zurücksetzen oder Löschen mit dem Konto täte, ohne etwas zu tun: die Vorschau vor der Bestätigung."""
        self._darf(wer, ziel_id)

        def lesen(s: Schreiber) -> Kontofolgen:
            k = Kontext(s, wer, self.a.uhr)
            return folgen_planen(k, konto_lesen(k, ziel_id), loeschen)

        plan, _ = await self.a.v.transaktion(lesen)
        plan.zugang_entzogen = self._entzieht(Konto(id=plan.konto, name=plan.name, kuerzel="", kellerwolke=plan.kellerwolke,
                                                    app=plan.app), loeschen)
        return plan

    async def zuruecksetzen(self, wer: Konto, ziel_id: Kennung, bestaetigung: str, *, loeschen: bool = False) -> Antwort:
        """Alles, was dem Konto in der Pinnwand gehört, geht ohne Rückweg, genau wie `folgen` es vorher zeigt: Boards, in
        denen es allein angemeldet ist (mit Karten, Serien und Terminen), in geteilten Boards seine Mitgliedschaft (als
        einziger Besitzer geht der Besitz an das nächste angemeldete Mitglied), seine Zeiten, Timer, Zeitkonten,
        Abwesenheiten, Hinweise, Ordner, Vorlagen, Berichte, Einstellungen, sein Rückgängig und seine Geräte für
        Mitteilungen. Zurücksetzen legt das Konto gleich neu an (wie bei der ersten Anmeldung, mit neuer `anlage`, damit
        die Oberfläche ihre Merker vergisst); Löschen nimmt es heraus, seine Oberfläche meldet sich ab, und sein Zugang zur
        App geht (HELF-339). Selbst oder als Besitzer der App, zur Sicherheit mit dem Namen des Kontos bestätigt."""
        self._darf(wer, ziel_id)
        tat = "gelöscht" if loeschen else "zurückgesetzt"
        entzogen: list[str] = []

        def arbeit(k: Kontext) -> str:
            z = konto_lesen(k, ziel_id)
            if bestaetigung.strip().casefold() != z.name.casefold():
                raise Abgelehnt(f"Zur Sicherheit den Namen {z.name} eintippen")
            plan = folgen_planen(k, z, loeschen)
            for f in plan.boards_weg:
                e, _, _ = board_ablegen(k, k.board(f.id))
                endgueltig(k, e)
            for f in plan.boards_raus:
                b = k.board(f.id)
                m = next(x for x in b.mitglieder if x.konto == z.id)
                if (neu := nachfolger(b, m)) is not None:
                    neu.rolle = BESITZER
                austragen(k, b, m)
                k.s.schreib("boards", b.json_daten())
            for tabelle in EIGENES:
                for zeile in k.s.alle(tabelle, "konto=?", (z.id,)):
                    k.s.loesch(tabelle, zeile["id"])
            if k.s.lies("person_einstellungen", z.id) is not None:
                k.s.loesch("person_einstellungen", z.id)
            k.s.journal_vergessen(z.id)
            if loeschen:
                k.s.loesch("konten", z.id)
                if (name := self._entzieht(z, loeschen)) is not None:
                    entzogen.append(name)
            else:
                k.s.schreib("konten", Konto(id=z.id, name=z.name, kuerzel=freies_kuerzel(k, z.name, z.id), farbe=z.farbe,
                                            kellerwolke=z.kellerwolke, anlage=neue_kennung("a")).json_daten())
            weg, raus = len(plan.boards_weg), len(plan.boards_raus)
            teile = [f"{weg} {'Board' if weg == 1 else 'Boards'} gelöscht"] if weg else []
            teile += [f"aus {raus} {'Board' if raus == 1 else 'Boards'} ausgetragen"] if raus else []
            teile += ["Zugang zur App entzogen"] if entzogen else []
            return f"Konto {z.name} {tat}" + (f": {', '.join(teile)}" if teile else "")

        antwort = await self.a.aendern(wer, arbeit, rueckgaengig=False)
        self.vergessen(ziel_id)
        if self.zugang:
            for name in entzogen:
                await self.zugang.entziehen(name)
        if self.push:
            for g in await self.push.geraete(ziel_id):
                await self.push.entfernen(ziel_id, geraet=g.id)
        return antwort
