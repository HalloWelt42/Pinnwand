// Commits an Karten über den Server (HELF-35): die Commits einer Karte, suchen, von Hand verknüpfen und lösen (mit
// Rückgängig). Eingespielt werden sie vom Commitsammler, einem eigenen kleinen Programm; die Pinnwand hängt jeden Commit
// an die Karte, deren Schlüssel in seiner Nachricht steht. Im Stand stehen nur die schlanken Bezüge (zählen, ob ein Board
// Commits hat); Nachricht, Dateien und Fundorte holt die geöffnete Karte (HELF-339, Datenmenge).

import { hole } from "appkern-oberflaeche";
import type { Board, Commit, CommitAnKarte, CommitBezug, Kennung } from "../../modell";
import { stand } from "../stand.svelte";
import { aendern, loeschenAn, senden } from "./meldung.svelte";

function bezuegeDer(karteId: Kennung, vorschlag: boolean): CommitBezug[] {
  return stand.commitbezuege.filter((c) => c.karte === karteId && !c.geloest && (c.art === "vorschlag") === vorschlag);
}

/** Die Commits einer Karte als Bezüge (ohne gelöste und ohne Vorschläge), zum Zählen */
export function commitsDer(karteId: Kennung): CommitBezug[] {
  return bezuegeDer(karteId, false);
}

/** Vorschläge für eine Karte zum Übernehmen oder Verwerfen, als Bezüge */
export function vorschlaegeDer(karteId: Kennung): CommitBezug[] {
  return bezuegeDer(karteId, true);
}

/** Gibt es in diesem Board Commits? Dann bietet jede Karte das Verknüpfen von Hand an */
export function commitsImBoard(b: Board): boolean {
  return stand.commitbezuege.some((c) => c.board === b.id);
}

export interface KartenCommits {
  /** Commits der Karte, neueste zuerst */
  liste: CommitAnKarte[];
  /** Vorschläge der Karte, neueste zuerst */
  vorschlaege: CommitAnKarte[];
  laedt: boolean;
  fehler: string;
}

/** Die Commits einer geöffneten Karte vom Server, mit Nachricht, Dateien und Fundorten. Lädt neu, sobald sich die Bezüge
 *  der Karte im Stand ändern (Einspielen, Verknüpfen, Lösen, auch von anderen). Nur im Aufbau einer Komponente rufen. */
export function commitsDerKarte(karteId: () => Kennung): KartenCommits {
  const z = $state<KartenCommits>({ liste: [], vorschlaege: [], laedt: false, fehler: "" });
  $effect(() => {
    const id = karteId();
    const zeichen = stand.commitbezuege.filter((c) => c.karte === id && !c.geloest).map((c) => `${c.id}:${c.art}`).sort().join(",");
    if (!zeichen) {
      Object.assign(z, { liste: [], vorschlaege: [], laedt: false, fehler: "" });
      return;
    }
    const s = new AbortController();
    z.laedt = true;
    hole<CommitAnKarte[]>(`/karten/${id}/commits`, { signal: s.signal })
      .then((alle) => Object.assign(z, { liste: alle.filter((c) => c.art !== "vorschlag"), vorschlaege: alle.filter((c) => c.art === "vorschlag"), fehler: "" }))
      .catch((f) => { if (!s.signal.aborted) z.fehler = f instanceof Error ? f.message : "Die Commits ließen sich nicht laden"; })
      .finally(() => { if (!s.signal.aborted) z.laedt = false; });
    return () => s.abort();
  });
  return z;
}

/** Wo ein Commit steht: der erste Fundort, dazu wie viele weitere (Arbeitskopien, andere Repos) */
export function fundort(c: CommitAnKarte): string {
  return c.orte.length > 1 ? `${c.orte[0].name} +${c.orte.length - 1}` : (c.orte[0]?.name ?? "");
}

/** Alle Fundorte als Text für den Hinweis beim Darüberfahren */
export function fundorte(c: CommitAnKarte): string {
  return c.orte.map((o) => `${o.repo} (${o.quelle === "lokal" ? "nur lokal" : o.quelle})`).join("\n");
}

/** Die erste Zeile der Nachricht */
export function betreff(c: Pick<Commit, "nachricht">): string {
  return c.nachricht.split("\n")[0] ?? "";
}

export function suchen(karteId: Kennung, text: string, signal: AbortSignal): Promise<Commit[]> {
  return hole<Commit[]>(`/karten/${karteId}/commits/suche?text=${encodeURIComponent(text)}`, { signal });
}

export async function verknuepfen(karteId: Kennung, commit: Kennung): Promise<boolean> {
  return !!(await aendern(() => senden(`/karten/${karteId}/commits`, { commit })));
}

/** Einen Vorschlag übernehmen (wie von Hand verknüpft) */
export async function bestaetigen(karteId: Kennung, bezugId: Kennung): Promise<boolean> {
  return !!(await aendern(() => senden(`/karten/${karteId}/commits/${bezugId}/bestaetigen`, {})));
}

/** Lösen, bei einem Vorschlag: verwerfen (kommt nicht wieder) */
export async function loesen(karteId: Kennung, bezugId: Kennung): Promise<boolean> {
  return !!(await aendern(() => loeschenAn(`/karten/${karteId}/commits/${bezugId}`)));
}
