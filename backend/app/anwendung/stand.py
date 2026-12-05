"""Was eine Person sieht, in einem Zug für den Start der Oberfläche: ihre Boards (Mitglied), deren Karten (offene Spalten
ganz, Erledigt-Spalten bis zur Archivgrenze), Gruppen, Konten, ihre Ordner, Hinweise, Vorlagen und Einstellungen, der
Papierkorb ihrer Boards; dazu Timer, Zeiteinträge, Zeitkonten und Abwesenheiten nach der Regel in sicht.py. Archivierte
Karten und einzelne Karten kommen über eigene Abfragen (seitenweise, einzeln), die Tagessummen des Teams ebenso."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable

from ..modell import MODULE_DA, Board, Karte, Kartenname, Kennung, Konto, Modell, Terminname
from ..regeln.arbeitszeit import ist_freizeit
from ..regeln.board import hat_recht, im_archiv
from ..regeln.tage import ist_tag, tage_zwischen
from .hinweise import ARTEN_DA, WEGE_DA, vorgabe
from .rahmen import Abgelehnt, Anwendung
from .sicht import mitglieder, sichtbare_konten, sichtbare_personen, sieht_abwesenheit, sieht_zeit
from .zuschnitt import fuer_geraete, karte_fuer_listen

#: längster Zeitraum einer Abfrage des Teams (Tage)
TEAM_TAGE = 62


#: so viele Wörter nimmt die Kommentarsuche höchstens
SUCHWOERTER = 12


class Stand(Modell):
    jetzt: str
    ich: Kennung
    #: Module, die sich einschalten lassen (die übrigen bietet diese Fassung nicht an)
    module_da: list[str]
    konten: list[dict]
    boards: list[dict]
    karten: list[dict]
    gruppen: list[dict]
    laufnummern: list[dict]
    ordner: list[dict]
    hinweise: list[dict]
    vorlagen: list[dict]
    papierkorb: list[dict]
    entfernt: list[dict]
    einstellungen: dict
    timer: list[dict]
    zeiteintraege: list[dict]
    zeitkonten: list[dict]
    abwesenheiten: list[dict]
    kartennamen: list[Kartenname]
    serien: list[dict]
    termine: list[dict]
    terminnamen: list[Terminname]
    berichte: list[dict]
    #: Commits an den Karten deiner Boards (HELF-35)
    commitbezuege: list[dict] = []
    hinweiswege: Hinweiswege
    #: ob die Vorschläge der KI gehen (Leitstelle eingerichtet); sonst zeigt die Oberfläche keine
    ki_bereit: bool
    #: du bist Besitzer der App (dir gehört ihr App-Schlüssel): du kannst alle Konten zurücksetzen und löschen
    app_besitzer: bool = False
    #: wo die Transkription liegt (leer: nicht eingerichtet, die Oberfläche zeigt keine Transkripte)
    transkription_adresse: str
    #: wo die Vertonung zum Vorlesen liegt (leer: nicht eingerichtet, die Oberfläche zeigt kein Vorlesen)
    vorlesen_adresse: str


class Hinweiswege(Modell):
    """Welche Wege diese Fassung für Hinweise anbietet und was je Art gilt, solange die Person nichts schaltet."""

    da: list[str]
    vorgabe: dict[str, dict[str, bool]]


class Team(Modell):
    """Tagessummen gebuchter Zeit aus allen Boards je Person, die du in einem Board siehst."""

    personen: list[Kennung]
    ist: dict[Kennung, dict[str, int]]


class Abfragen:
    def __init__(self, anwendung: Anwendung, ki_bereit: Callable[[], bool] = lambda: False,
                 transkription_adresse: Callable[[], str] = lambda: "", vorlesen_adresse: Callable[[], str] = lambda: "",
                 besitzer: Callable[[], str | None] = lambda: None) -> None:
        self.a = anwendung
        self.besitzer = besitzer
        self.ki_bereit = ki_bereit
        self.transkription_adresse = transkription_adresse
        self.vorlesen_adresse = vorlesen_adresse

    async def alle_boards(self) -> list[Board]:
        return [Board.model_validate(d) for d in await self.a.v.alle("boards")]

    async def stand(self, konto: Konto) -> Stand:
        heute = self.a.uhr.heute()
        alle_boards = await self.alle_boards()
        boards = [b for b in alle_boards if konto.id in mitglieder(b)]
        ids = [b.id for b in boards]
        frage = ",".join("?" * len(ids))
        karten: list[dict] = []
        gruppen: list[dict] = []
        laufnummern: list[dict] = []
        papierkorb: list[dict] = []
        entfernt: list[dict] = []
        if ids:
            einstellungen = {b.id: b.einstellungen for b in boards}
            karten = [d for d in await self.a.v.alle("karten", f"board IN ({frage})", tuple(ids), "spalte, reihe")
                      if not (d.get("abgeschlossen") and im_archiv(_karte(d), einstellungen[d["board"]], heute))]
            gruppen = await self.a.v.alle("gruppen", f"board IN ({frage})", tuple(ids))
            # in der Reihenfolge der Boards, damit Zähler und Board zusammen lesbar sind (die Ansichtsprüfung baut so den Weg einer Karte)
            stelle = {b: i for i, b in enumerate(ids)}
            laufnummern = sorted(await self.a.v.alle("laufnummern", f"board IN ({frage})", tuple(ids)), key=lambda d: stelle[d["board"]])
            papierkorb = await self.a.v.alle("papierkorb", f"board IN ({frage})", tuple(ids), "am DESC")
            entfernt = await self.a.v.alle("entfernt", f"board IN ({frage})", tuple(ids))
        # gelöschte Boards, die ich wiederherstellen könnte, liegen im Papierkorb der App
        papierkorb += [d for d in await self.a.v.alle("papierkorb", "board NOT IN (" + frage + ")" if ids else "", tuple(ids), "am DESC")
                       if d.get("art") == "board" and _darf_board_zurueck(d, konto.id)]
        vorlagen = [d for d in await self.a.v.alle("vorlagen") if not d.get("konto") or d.get("konto") == konto.id]
        timer, zeiteintraege = await self._zeit(konto, boards)
        serien = await self.a.v.alle("serien", f"board IN ({frage})", tuple(ids)) if ids else []
        termine = await self.a.v.alle("termine", f"board IN ({frage})", tuple(ids), "datum") if ids else []
        personen = sichtbare_personen(alle_boards, konto.id)
        hinweise = await self.a.v.alle("hinweise", "konto=?", (konto.id,), "zeit DESC")
        zeitkonten = await self._von_personen("zeitkonten", personen)
        abwesenheiten = await self._von_personen("abwesenheiten", personen)
        bezuege = await self._kontobezuege(ids) | _konten_in(karten, papierkorb, hinweise, timer, zeiteintraege, serien,
                                                              termine, zeitkonten, abwesenheiten)
        return Stand(
            jetzt=self.a.uhr.jetzt(), ich=konto.id, module_da=list(MODULE_DA),
            konten=sichtbare_konten(await self.a.v.alle("konten"), boards, konto.id, self.besitzer(), bezuege),
            boards=[b.json_daten() for b in boards],
            karten=[karte_fuer_listen(d) for d in karten],
            gruppen=gruppen,
            laufnummern=laufnummern,
            ordner=await self.a.v.alle("ordner", "konto=?", (konto.id,), "reihe"),
            hinweise=hinweise,
            vorlagen=vorlagen,
            papierkorb=[fuer_geraete("papierkorb", d) for d in papierkorb],
            entfernt=entfernt,
            einstellungen=(await self.a.v.lies("person_einstellungen", konto.id)) or {"id": konto.id, "hinweise": {}},
            timer=timer,
            zeiteintraege=zeiteintraege,
            zeitkonten=zeitkonten,
            abwesenheiten=abwesenheiten,
            kartennamen=await self._kartennamen({d["karte"] for d in [*zeiteintraege, *timer] if d.get("karte")}
                                                - {d["id"] for d in karten}),
            serien=serien,
            termine=termine,
            berichte=await self.a.v.alle("berichte", "konto=?", (konto.id,), "erstellt DESC"),
            commitbezuege=await self.a.v.alle("commitbezuege", f"board IN ({frage})", tuple(ids)) if ids else [],
            hinweiswege=Hinweiswege(da=list(WEGE_DA), vorgabe={a: {w: vorgabe(a, w) for w in WEGE_DA} for a in ARTEN_DA}),
            ki_bereit=self.ki_bereit(),
            app_besitzer=bool(self.besitzer()) and konto.kellerwolke_konto == self.besitzer(),
            transkription_adresse=self.transkription_adresse(),
            vorlesen_adresse=self.vorlesen_adresse(),
            terminnamen=await self._terminnamen({d["termin"] for d in zeiteintraege if d.get("termin")}
                                                - {d["id"] for d in termine}),
        )

    async def _kontobezuege(self, boards: list[Kennung]) -> set[Kennung]:
        """Wer in Kommentaren und Verlauf der Karten dieser Boards vorkommt, auch archivierter: die geöffnete Karte zeigt
        sie mit Namen, auch wenn sie das Board längst verlassen haben."""
        if not boards:
            return set()
        frage = ",".join("?" * len(boards))
        zeilen = await self.a.v.db.zeilen(
            f"SELECT DISTINCT json_extract(e.value, '$.von') AS konto FROM karten, json_each(karten.daten, '$.kommentare') e "
            f"WHERE karten.board IN ({frage}) UNION "
            f"SELECT DISTINCT json_extract(e.value, '$.von') FROM karten, json_each(karten.daten, '$.verlauf') e "
            f"WHERE karten.board IN ({frage})", (*boards, *boards))
        return {z["konto"] for z in zeilen if z["konto"]}

    async def _zeit(self, konto: Konto, boards: list[Board]) -> tuple[list[dict], list[dict]]:
        """Timer und Zeiteinträge: eigene überall, fremde in Boards mit dem Recht "Zeiten anderer sehen"."""
        sehen = [b.id for b in boards if sieht_zeit(b, konto.id)]
        frage = ",".join("?" * len(sehen))
        fremd = f" OR board IN ({frage})" if sehen else ""
        timer = await self.a.v.alle("timer", f"konto=?{fremd}", (konto.id, *sehen))
        zeiteintraege = await self.a.v.alle("zeiteintraege", f"konto=?{fremd}", (konto.id, *sehen), "datum, id")
        return timer, zeiteintraege

    async def _von_personen(self, tabelle: str, personen: set[Kennung]) -> list[dict]:
        liste = sorted(personen)
        return await self.a.v.alle(tabelle, f"konto IN ({','.join('?' * len(liste))})", tuple(liste))

    async def _kartennamen(self, fehlend: set[Kennung]) -> list[Kartenname]:
        """Namen der Karten, auf die Einträge zeigen, die nicht im Stand sind: archiviert, in einem Board, das man
        verlassen hat, im Papierkorb oder entfernt."""
        if not fehlend:
            return []
        liste = sorted(fehlend)
        frage = ",".join("?" * len(liste))
        gefunden = {d["id"]: (d, "da") for d in await self.a.v.alle("karten", f"id IN ({frage})", tuple(liste))}
        gefunden |= {d["id"]: (d, "entfernt") for d in await self.a.v.alle("entfernt", f"id IN ({frage})", tuple(liste))}
        for eintrag in await self.a.v.alle("papierkorb"):
            gefunden |= {c["id"]: (c, "papierkorb") for c in eintrag.get("karten", []) if c["id"] in fehlend}
        return [Kartenname(karte=i, board=d["board"], schluessel=d["schluessel"], titel=d["titel"], zustand=z)
                for i, (d, z) in gefunden.items()]

    async def _terminnamen(self, fehlend: set[Kennung]) -> list[Terminname]:
        """Namen der Termine, auf die eigene Einträge zeigen, die nicht im Stand sind (Board verlassen)."""
        if not fehlend:
            return []
        liste = sorted(fehlend)
        zeilen = await self.a.v.alle("termine", f"id IN ({','.join('?' * len(liste))})", tuple(liste))
        return [Terminname(termin=d["id"], board=d["board"], titel=d["titel"], datum=d["datum"]) for d in zeilen]

    async def team(self, konto: Konto, board_id: Kennung, von: str, bis: str) -> Team:
        """Gebuchte Stunden je Tag aus allen Boards außer denen für Freizeit (HELF-339): mit dem Recht "Abwesenheiten
        sehen" für alle Mitglieder des Boards, sonst nur für dich; keine Einträge, nur Summen."""
        d = await self.a.v.lies("boards", board_id)
        if d is None or konto.id not in mitglieder(d):
            raise Abgelehnt("Dieses Board siehst du nicht", 403)
        if not (ist_tag(von) and ist_tag(bis)) or not 0 <= tage_zwischen(von, bis) < TEAM_TAGE:
            raise Abgelehnt(f"Ein Zeitraum von höchstens {TEAM_TAGE} Tagen, von vor bis")
        b = Board.model_validate(d)
        personen = [m.konto for m in b.mitglieder if m.konto] if sieht_abwesenheit(b, konto.id) else [konto.id]
        ist: dict[Kennung, dict[str, int]] = {p: defaultdict(int) for p in personen}
        frage = ",".join("?" * len(personen))
        boards = {x["id"]: Board.model_validate(x) for x in await self.a.v.alle("boards")}
        for e in await self.a.v.alle("zeiteintraege", f"konto IN ({frage}) AND datum>=? AND datum<=?", (*personen, von, bis)):
            if not ist_freizeit(boards, e["board"]):
                ist[e["konto"]][e["datum"]] += e["sekunden"]
        return Team(personen=personen, ist={p: dict(t) for p, t in ist.items()})

    async def karte(self, konto: Konto, schluessel: str) -> dict:
        """Eine Karte einzeln über ihren Schlüssel, auch eine archivierte oder umgezogene (ein direkter Pfad öffnet jede
        Karte, M-09)."""
        gesucht = schluessel.upper()
        zeilen = await self.a.v.alle("karten", "schluessel=?", (gesucht,))
        if not zeilen:
            # in ein anderes Board gezogen: der alte Schlüssel führt weiter zu ihr
            zeilen = [d for d in await self.a.v.alle("karten", "daten LIKE ?", (f'%"{gesucht}"%',))
                      if gesucht in d.get("frueher", [])]
        if not zeilen:
            raise Abgelehnt(f"Die Karte {schluessel} gibt es nicht", 404)
        d = zeilen[0]
        b = await self.a.v.lies("boards", d["board"])
        if b is None or not any(m.get("konto") == konto.id for m in b.get("mitglieder", [])):
            raise Abgelehnt(f"Die Karte {schluessel} liegt in einem Board, in dem du nicht Mitglied bist", 403)
        return d

    async def kommentarsuche(self, konto: Konto, woerter: list[str]) -> dict[Kennung, list[str]]:
        """Welche Suchwörter in den Kommentaren welcher Karte stehen (HELF-339): der Stand trägt keine Kommentartexte
        mehr, die Volltextsuche der Geräte fragt hier nach und zählt ein Wort als gefunden, wenn es in den Feldern der
        Karte oder in ihren Kommentaren steht. Alle Karten der Boards, in denen die Person Mitglied ist, auch archivierte;
        ohne Unterschied von Groß und Klein. Nur Karten mit mindestens einem Treffer."""
        woerter = list(dict.fromkeys(w.lower() for w in woerter if w.strip()))[:SUCHWOERTER]
        ids = [b.id for b in await self.alle_boards() if konto.id in mitglieder(b)]
        if not woerter or not ids:
            return {}
        frage = ",".join("?" * len(ids))
        zeilen = await self.a.v.db.zeilen(
            "SELECT k.id AS karte, group_concat(json_extract(c.value, '$.text'), char(10)) AS text "
            f"FROM karten k, json_each(k.daten, '$.kommentare') c WHERE k.board IN ({frage}) GROUP BY k.id", tuple(ids))
        treffer: dict[Kennung, list[str]] = {}
        for z in zeilen:
            text = (z["text"] or "").lower()
            if gefunden := [w for w in woerter if w in text]:
                treffer[z["karte"]] = gefunden
        return treffer

    async def archiv(self, konto: Konto, board_id: Kennung, versatz: int = 0, grenze: int = 50) -> dict:
        """Archivierte Karten eines Boards, neueste zuerst, seitenweise, mit der Gesamtzahl."""
        b = await self.a.v.lies("boards", board_id)
        if b is None or not any(m.get("konto") == konto.id for m in b.get("mitglieder", [])):
            raise Abgelehnt("Dieses Board siehst du nicht", 403)
        board = Board.model_validate(b)
        heute = self.a.uhr.heute()
        alle = [d for d in await self.a.v.alle("karten", "board=?", (board_id,)) if d.get("abgeschlossen")
                and im_archiv(_karte(d), board.einstellungen, heute)]
        alle.sort(key=lambda d: d["abgeschlossen"], reverse=True)
        return {"gesamt": len(alle), "karten": [karte_fuer_listen(d) for d in alle[versatz:versatz + grenze]]}


#: Felder, in denen Zeilen des Stands auf Konten zeigen (eine Kennung oder eine Liste)
KONTOFELDER = ("konto", "von", "zustaendig", "teilnehmer", "zugesagt", "bestaetigt", "angelegtVon")


def _konten_in(*listen: list[dict]) -> set[Kennung]:
    """Alle Konten, auf die diese Zeilen zeigen, auch in verschachtelten (Karten im Papierkorb, letzter Kommentar)."""
    gefunden: set[Kennung] = set()

    def durch(w: object) -> None:
        if isinstance(w, dict):
            for feld, wert in w.items():
                if feld in KONTOFELDER:
                    gefunden.update(x for x in (wert if isinstance(wert, list) else [wert]) if isinstance(x, str))
                elif isinstance(wert, (dict, list)):
                    durch(wert)
        elif isinstance(w, list):
            for x in w:
                durch(x)

    for liste in listen:
        durch(liste)
    return gefunden


def _karte(d: dict) -> Karte:
    return Karte.model_validate(d)


def _darf_board_zurueck(eintrag: dict, konto: Kennung) -> bool:
    inhalt = eintrag.get("inhalt") or {}
    board = inhalt.get("board")
    return bool(board) and hat_recht(Board.model_validate(board), "board.verwalten", konto)
