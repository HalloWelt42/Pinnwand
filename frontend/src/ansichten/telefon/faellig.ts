// Schnellwahl der Fälligkeit am Telefon (Erfassen und Bearbeiten): Heute, Morgen, der nächste Freitag (donnerstags ist
// das schon Morgen und steht nur einmal da); "Ohne" leert.
import { datum } from "../../daten/format";
import { plusTage, wochentag } from "../../regeln/tage";

/** Name und Tag (ISO) der Schnellwahl ab `heute` */
export function faelligWahl(heute: string): [string, string][] {
  const freitag = plusTage(heute, ((5 - wochentag(heute) + 6) % 7) + 1);
  const morgen = plusTage(heute, 1);
  const wahl: [string, string][] = [["Heute", heute], ["Morgen", morgen]];
  if (freitag !== morgen) wahl.push([datum(freitag, true), freitag]);
  return wahl;
}
