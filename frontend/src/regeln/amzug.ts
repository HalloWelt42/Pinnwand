// Am Zug (HELF-339, HELF-578): woran die Pinnwand erkennt, dass eine Karte auf eine Person wartet. Zwei Anlässe, beide
// nur, solange die Karte nicht erledigt ist:
//   Frage:  der letzte Kommentar ist ausdrücklich als Frage gestellt. Fragt ein App-Zugang (etwa der Helfer), wartet die
//           Karte auf seinen Inhaber, auch wenn der Helfer zuständig bleibt; fragt ein Mensch, auf die Zuständigen.
//           Jeder neuere Kommentar beendet das. Gewöhnliche Berichte des Helfers sind keine Frage.
//   Prüfen: die Person ist zuständig und die Karte steht in einer Spalte, die auf Prüfung wartet (Schalter an der Spalte,
//           vorgegeben aus).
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
  if (!spalte || spalte.erledigt) return null;
  const zustaendig = karte.zustaendig.includes(ich);
  const letzter = karte.letzterKommentar;
  if (letzter?.frage && letzter.von !== ich) {
    const von = konto(letzter.von);
    if (von?.app ? von.inhaber === ich : zustaendig) return { art: "frage", seit: letzter.zeit };
  }
  return spalte.pruefung && zustaendig ? { art: "pruefen", seit: karte.bewegtAm } : null;
}
