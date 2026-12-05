// Suche in Kommentaren über den Server (HELF-339, Datenmenge). Der Stand trägt keine Kommentartexte mehr; die
// Volltextsuche (passt in daten/abfragen.ts) zählt ein Wort trotzdem als gefunden, wenn es in einem Kommentar der Karte
// steht. Dafür fragt dieses Modul GET /suche/kommentare mit den Wörtern und hält die Antwort: je Karte die Wörter, die in
// ihren Kommentaren stehen. Neu gefragt wird, wenn sich die Wörter ändern oder Kommentare dazukommen oder gehen; bis die
// Antwort da ist, gilt die letzte (was sie über ein Wort sagt, stimmt weiter). Die Filter laufen neu, sobald sie kommt.

import { hole } from "appkern-oberflaeche";
import type { Kennung } from "../../modell";
import { stand } from "../stand.svelte";

/** so lange nach der letzten Taste wird gefragt */
const WARTEN_MS = 250;

const antwort = $state<{ karten: Record<Kennung, string[]> }>({ karten: {} });
/** ändert sich, wenn irgendwo ein Kommentar dazukommt oder geht */
const kommentarstand = $derived.by(() => {
  let zahl = 0;
  let zuletzt = "";
  for (const k of stand.karten) {
    zahl += k.kommentarzahl;
    if (k.letzterKommentar && k.letzterKommentar.zeit > zuletzt) zuletzt = k.letzterKommentar.zeit;
  }
  return `${zahl}|${zuletzt}`;
});

let gefragt = "";
let uhr: ReturnType<typeof setTimeout> | undefined;
let steuerung: AbortController | null = null;

function fragen(woerter: string[], frage: string): void {
  clearTimeout(uhr);
  steuerung?.abort();
  uhr = setTimeout(() => {
    const s = new AbortController();
    steuerung = s;
    const weg = `/suche/kommentare?${woerter.map((w) => `wort=${encodeURIComponent(w)}`).join("&")}`;
    hole<Record<Kennung, string[]>>(weg, { signal: s.signal })
      .then((karten) => { antwort.karten = karten; })
      .catch(() => { if (!s.signal.aborted && gefragt === frage) gefragt = ""; });   // beim nächsten Lesen noch einmal
  }, WARTEN_MS);
}

/** Welche der Suchwörter in den Kommentaren dieser Karte stehen (kleingeschrieben, wie `woerter` sie liefert). */
export function inKommentaren(karteId: Kennung, woerter: string[]): string[] {
  const frage = `${woerter.join(" ")}#${kommentarstand}`;
  if (frage !== gefragt) {
    gefragt = frage;
    fragen(woerter, frage);
  }
  return antwort.karten[karteId] ?? [];
}
