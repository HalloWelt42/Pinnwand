"""Personen der Pinnwand, wie eine Person sie sehen darf (HELF-339): jede sieht die Personen ihrer Boards mit deren
Rolle dort, der Besitzer der App alle Personen mit allen Boards, dazu wartende Einladungen und wer die App nutzen darf.
Ändern (Rolle, austragen, aufnehmen) geht nur in Boards, in denen die lesende Person Mitglieder verwalten darf; die
Übersicht sagt es je Board. Reine Regel ohne Speicher."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Literal

from ..modell import Board, Farbe, Kennung, Konto, Modell
from .board import hat_recht

#: das Recht, mit dem man in einem Board Mitglieder aufnimmt, ihre Rolle ändert und sie austrägt
MITGLIEDER_VERWALTEN = "mitglieder.verwalten"

Personzustand = Literal["angemeldet", "wartet", "zugang"]
Zugangsart = Literal["besitzer", "freigeschaltet", "app", "keiner"]


class Boardrolle(Modell):
    """Ein Board einer Person mit ihrer Rolle dort."""

    board: Kennung
    name: str
    kuerzel: str
    farbe: Farbe
    rolle: Kennung
    rollenname: str
    #: darf die lesende Person hier Mitglieder verwalten (Rolle ändern, austragen)?
    verwalten: bool


class Person(Modell):
    """Eine Person, wie die lesende Person sie sieht. Schlüssel ist der Kontoname der Kellerwolke (bei App-Zugängen
    Konto/Zugang), denn Eingeladene haben noch kein Konto."""

    kellerwolke: str
    #: Konto der Pinnwand; fehlt, solange eine Einladung auf die erste Anmeldung wartet
    konto: Kennung | None = None
    name: str
    kuerzel: str | None = None
    farbe: Farbe | None = None
    app: str | None = None
    inhaber: Kennung | None = None
    #: angemeldet: hat ein Konto; wartet: eingeladen, noch nie angemeldet; zugang: darf die App nutzen, ohne Board
    zustand: Personzustand
    #: nur für den Besitzer der App: wie die Person in die App kommt
    zugang: Zugangsart | None = None
    boards: list[Boardrolle] = []


class Personen(Modell):
    personen: list[Person]
    #: sieht die lesende Person alle (Besitzer der App) oder nur die ihrer Boards?
    alle: bool


def _boardrolle(b: Board, rolle: Kennung, ich: Kennung) -> Boardrolle:
    r = next((x for x in b.rollen if x.id == rolle), None)
    return Boardrolle(board=b.id, name=b.name, kuerzel=b.kuerzel, farbe=b.farbe, rolle=rolle, rollenname=r.name if r else rolle,
                      verwalten=hat_recht(b, MITGLIEDER_VERWALTEN, ich))


def _zugang(p: Person, besitzer: str | None, freigeschaltet: set[str]) -> Zugangsart:
    if p.app:
        return "app"
    if besitzer and p.kellerwolke == besitzer:
        return "besitzer"
    return "freigeschaltet" if p.kellerwolke in freigeschaltet else "keiner"


def _reihe(p: Person, ich: Kennung) -> tuple:
    """Du zuerst, dann Menschen, App-Zugänge, wartende Einladungen und Freigeschaltete ohne Board, je nach Namen."""
    stufe = 0 if p.konto == ich else 1 if p.zustand == "angemeldet" and not p.app else 2 if p.app else 3 if p.zustand == "wartet" else 4
    return (stufe, p.name.casefold())


def personen_sehen(boards: Iterable[Board], konten: Iterable[Konto], ich: Konto, *, alle: bool,
                   freigeschaltet: Iterable[str] = (), besitzer: str | None = None) -> Personen:
    """Die Personen, die `ich` sieht: aus den eigenen Boards, als Besitzer der App (`alle`) aus allen Boards, dazu jedes
    Konto und jeder freigeschaltete Kontoname ohne Board. Je Person ihre sichtbaren Boards mit Rolle."""
    nach_id = {k.id: k for k in konten}
    personen: dict[str, Person] = {}

    def person(name: str, konto: Kennung | None) -> Person:
        if name not in personen:
            k = nach_id.get(konto) if konto else None
            personen[name] = (Person(kellerwolke=name, konto=k.id, name=k.name, kuerzel=k.kuerzel, farbe=k.farbe, app=k.app,
                                     inhaber=k.inhaber, zustand="angemeldet") if k
                              else Person(kellerwolke=name, name=name, zustand="wartet"))
        return personen[name]

    for b in sorted(boards, key=lambda x: x.name.casefold()):
        if not alle and not any(m.konto == ich.id for m in b.mitglieder):
            continue
        for m in b.mitglieder:
            person(m.kellerwolke, m.konto or None).boards.append(_boardrolle(b, m.rolle, ich.id))
    person(ich.kellerwolke, ich.id)
    if alle:
        for k in nach_id.values():
            person(k.kellerwolke, k.id)
        frei = set(freigeschaltet)
        for name in frei - personen.keys():
            personen[name] = Person(kellerwolke=name, name=name, zustand="zugang")
        for p in personen.values():
            p.zugang = _zugang(p, besitzer, frei)
    return Personen(personen=sorted(personen.values(), key=lambda p: _reihe(p, ich.id)), alle=alle)
