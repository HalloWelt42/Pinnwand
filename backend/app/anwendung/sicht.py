"""Wer welche Zeile sieht: eine Regel für den Stand, die Ereignisse und die Antwort einer Änderung (BAU.md, Abschnitt 7).

- Boards und ihre Zeilen (Karten, Gruppen, Laufnummern, Papierkorb, Entferntes, Serien, Termine, Commits an Karten):
  die Mitglieder des Boards.
- Zeilen einer Person (Ordner, Hinweise, eigene Vorlagen, Berichte, Einstellungen): nur sie.
- Zeiteinträge und Timer: die Person selbst und die Mitglieder des Boards mit dem Recht "Zeiten anderer sehen".
- Zeitkonten und Abwesenheiten: die Person selbst und, wer mit ihr in einem Board ist und dort das Recht
  "Abwesenheiten sehen" hat (das Recht gilt nur mit dem Modul Arbeitszeit).
- Konten (HELF-339): das eigene, die Mitglieder der eigenen Boards, wer in den Zeilen vorkommt, die man sieht (etwa
  ein früheres Mitglied in Kommentaren), die eigenen App-Zugänge und die Inhaber sichtbarer App-Zugänge. Der Besitzer
  der App sieht alle, weil er sie verwaltet. Ändern sich die Mitglieder eines Boards, lädt die Oberfläche den ganzen
  Stand neu und bekommt so die Konten neuer Mitglieder.

Die Rechte gelten nur, solange ihr Modul im Board an ist (`hat_recht`)."""

from __future__ import annotations

from collections.abc import Callable, Iterable

from ..modell import Board, Kennung, Konto
from ..regeln.board import hat_recht
from ..verzeichnis import Schreiber

#: Tabellen, deren Zeilen einem Board gehören, mit dem Feld des Boards
JE_BOARD = {"karten": "board", "gruppen": "board", "laufnummern": "board", "papierkorb": "board", "entfernt": "board",
            "serien": "board", "termine": "board", "commitbezuege": "board"}
#: Tabellen, deren Zeilen einer Person gehören, mit dem Feld der Person
JE_KONTO = {"ordner": "konto", "hinweise": "konto", "vorlagen": "konto", "berichte": "konto"}
#: Zeit auf Karten: gehört einer Person, liegt in einem Board
ZEIT = {"zeiteintraege", "timer"}
#: Arbeitszeit einer Person, ohne Board
ARBEITSZEIT = {"zeitkonten", "abwesenheiten"}
#: Zähler des Servers (Gesamtnummer) und die eingespielten Commits: niemand bekommt sie zu sehen
INTERN = {"zaehler", "commits"}


def mitglieder(b: Board | dict | None) -> set[Kennung]:
    if b is None:
        return set()
    if isinstance(b, Board):
        return {m.konto for m in b.mitglieder if m.konto}
    return {m["konto"] for m in b.get("mitglieder", []) if m.get("konto")}


def sieht_zeit(b: Board, betrachter: Kennung) -> bool:
    """Sieht jemand in diesem Board die Zeiten anderer?"""
    return hat_recht(b, "zeit.andere.sehen", betrachter)


def zeit_seher(b: Board) -> set[Kennung]:
    return {k for k in mitglieder(b) if sieht_zeit(b, k)}


def sieht_abwesenheit(b: Board, betrachter: Kennung) -> bool:
    return hat_recht(b, "abwesenheit.sehen", betrachter)


def abwesenheit_seher(boards: Iterable[Board], person: Kennung) -> set[Kennung]:
    """Wer die Arbeitszeit einer Person sieht: in jedem gemeinsamen Board, wer dort das Recht hat."""
    wer: set[Kennung] = set()
    for b in boards:
        leute = mitglieder(b)
        if person in leute:
            wer |= {k for k in leute if sieht_abwesenheit(b, k)}
    return wer


def sichtbare_personen(boards: Iterable[Board], betrachter: Kennung) -> set[Kennung]:
    """Wessen Arbeitszeit jemand sieht (die Umkehrung von `abwesenheit_seher`), sich selbst eingeschlossen."""
    wer = {betrachter}
    for b in boards:
        if betrachter in mitglieder(b) and sieht_abwesenheit(b, betrachter):
            wer |= mitglieder(b)
    return wer


def ist_besitzer_der_app(konto: dict, besitzer: str | None) -> bool:
    """Gehört dem Konto der App-Schlüssel? Ein App-Zugang zählt wie seine Person."""
    return bool(besitzer) and Konto.model_validate(konto).kellerwolke_konto == besitzer


def mit_app_verwandten(konten: Iterable[dict], ids: set[Kennung], ich: Kennung | None = None) -> set[Kennung]:
    """Ergänzt die Inhaber sichtbarer App-Zugänge (ihr Zeitkonto leitet sich von dem der Person ab) und, mit `ich`,
    die eigenen App-Zugänge."""
    konten = list(konten)
    ids = ids | {k["id"] for k in konten if ich and k.get("app") and k.get("inhaber") == ich}
    return ids | {k["inhaber"] for k in konten if k["id"] in ids and k.get("app") and k.get("inhaber")}


def sichtbare_konten(konten: list[dict], boards: Iterable[Board], ich: Kennung, besitzer: str | None,
                     bezuege: set[Kennung]) -> list[dict]:
    """Die Konten im Stand einer Person: ihre Boards sind schon die, in denen sie Mitglied ist; `bezuege` sind die
    Konten, die in den Zeilen ihres Stands und in Kommentaren und Verlauf ihrer Karten vorkommen."""
    eigenes = next((k for k in konten if k["id"] == ich), None)
    if eigenes and ist_besitzer_der_app(eigenes, besitzer):
        return konten
    ids = {ich} | bezuege
    for b in boards:
        ids |= mitglieder(b)
    ids = mit_app_verwandten(konten, ids, ich)
    return [k for k in konten if k["id"] in ids]


def konto_kenner(boards: Iterable[Board], konten: list[dict], besitzer: str | None, konto: dict) -> set[Kennung]:
    """Wer von einer Änderung an diesem Konto erfährt: es selbst, wer ein Board mit ihm teilt, der Besitzer der App,
    sein Inhaber oder seine App-Zugänge. Frühere Mitglieder in alten Kommentaren sehen die Änderung beim nächsten Laden."""
    wer = {konto["id"]} | {k["id"] for k in konten if ist_besitzer_der_app(k, besitzer)}
    for b in boards:
        leute = mitglieder(b)
        if konto["id"] in leute:
            wer |= leute
    if konto.get("app") and konto.get("inhaber"):
        wer.add(konto["inhaber"])
    return wer | {k["id"] for k in konten if k.get("app") and k.get("inhaber") == konto["id"]}


class Sicht:
    """Die Regel innerhalb einer Transaktion. Wer den alten Stand einer Zeile sah, richtet sich nach den Boards vor der
    Änderung, wer den neuen sieht, nach den Boards danach (wer ein Board verlässt, sah dessen Karten noch)."""

    def __init__(self, s: Schreiber, besitzer: Callable[[], str | None] = lambda: None) -> None:
        self.s = s
        self.besitzer = besitzer
        self._boards: dict[bool, list[Board]] = {}

    def _alle_boards(self, vorher: bool) -> list[Board]:
        if vorher not in self._boards:
            zeilen = self.s.alle_vorher("boards") if vorher else self.s.alle("boards")
            self._boards[vorher] = [Board.model_validate(d) for d in zeilen]
        return self._boards[vorher]

    def _board(self, board_id: Kennung, vorher: bool) -> dict | None:
        return self.s.lies_vorher("boards", board_id) if vorher else self.s.lies("boards", board_id)

    def wer(self, tabelle: str, d: dict, vorher: bool = False) -> set[Kennung] | None:
        """Wer diesen Stand einer Zeile sieht (`vorher`: ein Stand von vor der Änderung); None: alle."""
        if tabelle == "boards":
            return mitglieder(d)
        if tabelle in JE_BOARD:
            # liegt das Board selbst im Papierkorb, trägt sein Eintrag es mit seinen Mitgliedern
            return mitglieder(self._board(d[JE_BOARD[tabelle]], vorher) or (d.get("inhalt") or {}).get("board"))
        if tabelle in JE_KONTO:
            eigen = d.get(JE_KONTO[tabelle])
            return {eigen} if eigen else set()
        if tabelle == "person_einstellungen":
            return {d["id"]}
        if tabelle in ZEIT:
            b = self._board(d["board"], vorher)
            return {d["konto"]} | (zeit_seher(Board.model_validate(b)) if b else set())
        if tabelle in INTERN:
            return set()
        if tabelle in ARBEITSZEIT:
            return {d["konto"]} | abwesenheit_seher(self._alle_boards(vorher), d["konto"])
        if tabelle == "konten":
            konten = self.s.alle_vorher("konten") if vorher else self.s.alle("konten")
            return konto_kenner(self._alle_boards(vorher), konten, self.besitzer(), d)
        return None
