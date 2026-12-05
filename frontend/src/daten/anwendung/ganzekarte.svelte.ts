// Die geöffnete Karte ganz, mit Kommentaren und Verlauf (HELF-339, Datenmenge). Stand und Ereignisse tragen Karten ohne
// beide; wer eine Karte öffnet, holt sie einzeln über GET /karten/{schluessel}. Ändert sich die Karte im Stand (ihre
// Fassung zählt hoch: ein Kommentar, ein Verschieben, auch von anderen), lädt sie neu; bis dahin bleibt der alte Inhalt
// stehen, damit nichts flackert.

import { hole } from "appkern-oberflaeche";
import type { Karte, KarteGanz } from "../../modell";

export interface GanzeKarte {
  /** die ganze Karte; null, solange sie noch nicht geladen ist */
  ganz: KarteGanz | null;
  fehler: string;
}

/** Lädt die Karte ganz und hält sie aktuell. Nur im Aufbau einer Komponente rufen. */
export function ganzeKarte(karte: () => Karte | undefined): GanzeKarte {
  const z = $state<GanzeKarte>({ ganz: null, fehler: "" });
  $effect(() => {
    const k = karte();
    if (!k) return;
    void k.fassung;                                  // neu laden, sobald die Karte sich ändert
    if (z.ganz && z.ganz.id !== k.id) z.ganz = null;  // eine andere Karte: den alten Inhalt nicht zeigen
    const s = new AbortController();
    hole<KarteGanz>(`/karten/${encodeURIComponent(k.schluessel)}`, { signal: s.signal })
      .then((g) => Object.assign(z, { ganz: g, fehler: "" }))
      .catch((f) => { if (!s.signal.aborted) z.fehler = f instanceof Error ? f.message : "Die Karte ließ sich nicht laden"; });
    return () => s.abort();
  });
  return z;
}
