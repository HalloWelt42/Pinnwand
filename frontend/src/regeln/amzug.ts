// Am Zug (HELF-339): woran die Pinnwand erkennt, dass eine Karte auf eine Person wartet. Zwei Anlässe, beide nur, wenn
// die Person zuständig ist und die Karte nicht erledigt ist:
//   Prüfen: die Karte steht in einer Spalte, die auf Prüfung wartet (Schalter an der Spalte, Vorlage Projekt: Prüfung);
//   Frage:  zuletzt hat einer ihrer eigenen App-Zugänge (etwa der Helfer) kommentiert und sie hat seither nicht geantwortet.
// Reine Regel ohne Stand: die Abfrage in daten/abfragen.ts sammelt die Karten und ordnet sie.
import type { Kennung, Karte, Konto, Spalte } from "../modell";

export type AmZugArt = "pruefen" | "frage";

export interface AmZug {
  art: AmZugArt;
  /** seit wann die Karte wartet: Prüfen seit dem Verschieben, Frage seit dem Kommentar */
  seit: string;
}

/** Wartet die Karte auf diese Person? Ohne Ergebnis: nicht am Zug. `konto` liefert die Konten der Kommentierenden. */
export function amZug(karte: Karte, spalte: Spalte | undefined, ich: Kennung, konto: (id: Kennung) => Konto | undefined): AmZug | null {
  if (!spalte || spalte.erledigt || !karte.zustaendig.includes(ich)) return null;
  if (spalte.pruefung) return { art: "pruefen", seit: karte.bewegtAm };
  const letzter = karte.kommentare.at(-1);
  const von = letzter && konto(letzter.von);
  if (letzter && von?.app && von.inhaber === ich) return { art: "frage", seit: letzter.zeit };
  return null;
}
