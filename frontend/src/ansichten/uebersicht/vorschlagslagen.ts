// Reiter der Vorschläge (HELF-582), gleich am Rechner, im Board und am Telefon; dazu die Boards, die gerade welche haben.
import { jeBoard, nachName, vorschlaege } from "../../daten/abfragen";
import { stand } from "../../daten/stand.svelte";
import type { Board, Entscheidung, Karte } from "../../modell";

export const LAGEN: { id: Entscheidung; name: string; pfad: string }[] = [
  { id: "offen", name: "Offen", pfad: "/vorschlaege" },
  { id: "spaeter", name: "Später", pfad: "/vorschlaege/spaeter" },
  { id: "verworfen", name: "Verworfen", pfad: "/vorschlaege/verworfen" },
];

export const LEER: Record<Entscheidung, string> = {
  offen: "Keine offenen Vorschläge.",
  spaeter: "Nichts auf Später gelegt.",
  verworfen: "Nichts verworfen.",
  angenommen: "Nichts angenommen.",
};

export interface Vorschlagsgruppe {
  board: Board;
  karten: Karte[];
}

/** Vorschläge je Board, das Board mit den meisten zuerst */
export function vorschlagsgruppen(entscheidung: Entscheidung): Vorschlagsgruppe[] {
  const je = jeBoard(vorschlaege(entscheidung));
  return stand.boards.flatMap((board) => (je.has(board.id) ? [{ board, karten: je.get(board.id)! }] : []))
    .sort((a, b) => b.karten.length - a.karten.length || nachName(a.board, b.board));
}
