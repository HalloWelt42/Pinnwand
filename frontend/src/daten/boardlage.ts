// Lage aller deiner Boards für die Übersicht (HELF-582), am Rechner und am Telefon gleich gerechnet: was läuft, was
// hängt, was in den letzten sieben Tagen fertig wurde. Ein Durchgang durch die Karten, die Ansichten zeigen nur.
import type { Board, Karte } from "../modell";
import { haengt } from "../regeln/board";
import { plusTage } from "../regeln/tage";
import { jeBoard, meinTag } from "./abfragen";
import { ICH } from "./ich";
import { stand } from "./stand.svelte";
import { uhr } from "./uhr.svelte";

/** Zeitraum für "Fertig" und "Diese Woche bewegt": heute und die sechs Tage davor */
export const LAGE_TAGE = 7;

export interface Laufend {
  karte: Karte;
  seit: string;
}

export interface Boardlage {
  board: Board;
  /** Karten mit laufender Uhr, die jüngste zuerst; verwaiste Uhren zählen unter haengt */
  laeuft: Laufend[];
  offen: number;
  /** wichtig und lange nicht bewegt, oder eine Uhr, an der niemand mehr arbeitet; am längsten still zuerst */
  haengt: Karte[];
  vorschlaege: number;
  /** in den letzten sieben Tagen erledigt, neueste zuerst */
  fertig: Karte[];
  /** erledigte je Tag, der älteste zuerst */
  tage: number[];
  /** zuletzt erledigte Karte, auch ältere */
  letzte?: Karte;
  /** in den letzten sieben Tagen angelegt, verschoben oder erledigt */
  bewegt: boolean;
}

const neuerFertig = (a: Karte, b: Karte): number =>
  (b.abgeschlossen ?? "").localeCompare(a.abgeschlossen ?? "") || b.bewegtAm.localeCompare(a.bewegtAm);

function lage(board: Board, karten: Karte[], uhren: Map<string, { seit: string; verwaist: boolean }>): Boardlage {
  const erledigt = new Set(board.spalten.filter((s) => s.erledigt).map((s) => s.id));
  const ab = plusTage(uhr.heute, 1 - LAGE_TAGE);
  const l: Boardlage = { board, laeuft: [], offen: 0, haengt: [], vorschlaege: 0, fertig: [], tage: Array(LAGE_TAGE).fill(0), bewegt: false };
  for (const k of karten) {
    if (k.art === "vorschlag") {
      if ((k.vorschlag?.entscheidung ?? "offen") === "offen") l.vorschlaege++;
      continue;
    }
    l.bewegt ||= k.bewegtAm.slice(0, 10) >= ab;
    if (erledigt.has(k.spalte)) {
      if (!l.letzte || neuerFertig(k, l.letzte) < 0) l.letzte = k;
      if ((k.abgeschlossen ?? "") >= ab) l.fertig.push(k);
      continue;
    }
    l.offen++;
    const u = uhren.get(k.id);
    if (u && !u.verwaist) l.laeuft.push({ karte: k, seit: u.seit });
    else if (u || haengt(k, board.einstellungen, uhr.heute)) l.haengt.push(k);
  }
  l.laeuft.sort((a, b) => b.seit.localeCompare(a.seit));
  l.haengt.sort((a, b) => a.bewegtAm.localeCompare(b.bewegtAm));
  l.fertig.sort(neuerFertig);
  l.tage = l.tage.map((_, i) => l.fertig.filter((k) => k.abgeschlossen === plusTage(ab, i)).length);
  return l;
}

/** Alle Boards, in denen du Mitglied bist, die mit den meisten fertigen Karten der Woche zuerst */
export function boardlagen(): Boardlage[] {
  const uhren = new Map(stand.timer.filter((t) => t.seit).map((t) => [t.karte, { seit: t.seit!, verwaist: !!t.verwaist }]));
  const je = jeBoard(stand.karten);
  return stand.boards.filter((b) => b.mitglieder.some((m) => m.konto === ICH))
    .map((b) => lage(b, je.get(b.id) ?? [], uhren))
    .sort((a, b) => b.fertig.length - a.fertig.length || b.offen - a.offen || a.board.name.localeCompare(b.board.name, "de", { numeric: true }));
}

/** Die drei Gruppen der Übersicht; jedes Board steht in genau einer */
export function lagegruppen(lagen: Boardlage[]): { arbeit: Boardlage[]; bewegt: Boardlage[]; ruht: Boardlage[] } {
  return {
    arbeit: lagen.filter((l) => l.laeuft.length),
    bewegt: lagen.filter((l) => !l.laeuft.length && l.bewegt),
    ruht: lagen.filter((l) => !l.laeuft.length && !l.bewegt),
  };
}

export interface Kennzahlen {
  arbeit: number;
  fragen: number;
  haengt: number;
  fertig: number;
  vorschlaege: number;
}

export function kennzahlen(lagen: Boardlage[]): Kennzahlen {
  const summe = (zahl: (l: Boardlage) => number): number => lagen.reduce((n, l) => n + zahl(l), 0);
  return {
    arbeit: summe((l) => l.laeuft.length), haengt: summe((l) => l.haengt.length), fertig: summe((l) => l.fertig.length),
    vorschlaege: summe((l) => l.vorschlaege), fragen: meinTag().amZug.filter((e) => e.zug.art === "frage").length,
  };
}
