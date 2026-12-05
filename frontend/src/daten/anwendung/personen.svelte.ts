// Personen über alle Boards (HELF-339): die Übersicht nach deinem Recht (Server), in mehrere Boards einladen und die
// Folgen vor dem Zurücksetzen oder Löschen eines Kontos lesen. Rolle ändern und austragen laufen über die Wege des
// Boards (boards.svelte.ts), Kürzel, Farbe, Zurücksetzen und Löschen über konten.svelte.ts.
import { hole } from "appkern-oberflaeche";
import type { Kennung, Kontofolgen, Personen } from "../../modell";
import { aendern, senden } from "./meldung.svelte";

/** Die Personen deiner Boards, als Besitzer der App alle; liest nur */
export function personenLesen(signal?: AbortSignal): Promise<Personen> {
  return hole<Personen>("/personen", { signal });
}

/** In jedes gewählte Board, in dem die Person fehlt; alles oder nichts, ein Rückgängig */
export async function inBoardsEinladen(kellerwolke: string, boards: Kennung[], rolle: Kennung): Promise<boolean> {
  return (await aendern(() => senden("/personen/einladen", { kellerwolke, boards, rolle }))) !== null;
}

/** Was Zurücksetzen oder Löschen mit dem Konto täte; liest nur */
export function kontoFolgen(kontoId: Kennung, loeschen: boolean): Promise<Kontofolgen> {
  return hole<Kontofolgen>(`/konten/${kontoId}/folgen?loeschen=${loeschen}`);
}
