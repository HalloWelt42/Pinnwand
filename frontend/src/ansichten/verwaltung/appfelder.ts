// Ordnung der Einstellungen der ganzen Pinnwand: welches Feld des Gerüsts auf welcher Seite steht und wie es dort heißt.
// Die Felder selbst (Art, Grenzen, Wert, Erklärung) kommen vom Server; ein Feld, das hier niemand nennt, steht unter
// Betrieb bei "Weitere", damit nie eines verschwindet.
import type { Feld } from "appkern-oberflaeche";

export interface AppFeld {
  /** Name des Feldes im Server */
  feld: string;
  name: string;
  /** Einheit hinter der Zahl; ohne: die des Servers */
  einheit?: string;
  /** nur zeigen, wenn der Dienst eingerichtet ist: vorher hat er nichts zur Wahl */
  erstMitDienst?: boolean;
}

export interface Dienst {
  /** Name, unter dem das Gerüst die Verbindung prüft */
  name: string;
  symbol: string;
  wofuer: string;
  felder: readonly AppFeld[];
}

export const DIENSTE: readonly Dienst[] = [
  { name: "Kellerwolke", symbol: "fa-cloud", wofuer: "Anmeldung & Dateien", felder: [
    { feld: "kellerwolke_adresse", name: "Adresse" }, { feld: "kellerwolke_schluessel", name: "Schlüssel" }] },
  { name: "Leitstelle", symbol: "fa-wand-magic-sparkles", wofuer: "KI an der Karte", felder: [
    { feld: "leitstelle_adresse", name: "Adresse" }, { feld: "leitstelle_schluessel", name: "Schlüssel" },
    { feld: "ki_modell", name: "Modell", erstMitDienst: true }, { feld: "leitstelle_extern", name: "Externe Modelle", erstMitDienst: true }] },
  { name: "Vertonung", symbol: "fa-volume-high", wofuer: "Vorlesen", felder: [
    { feld: "vertonung_adresse", name: "Adresse" }, { feld: "vorlesen_stimme", name: "Stimme", erstMitDienst: true }] },
  { name: "Transkription", symbol: "fa-microphone", wofuer: "Transkripte & Spracheingabe", felder: [
    { feld: "transkription_adresse", name: "Adresse" }] },
];

export const ANMELDUNG: readonly AppFeld[] = [
  { feld: "anmeldung", name: "Anmeldung" },
  { feld: "weitere_konten", name: "Wer sich anmelden darf" },
  { feld: "anmeldung_ausfall_h", name: "Ohne Kellerwolke angemeldet" },
];

export const BETRIEB: readonly { name: string; felder: readonly AppFeld[] }[] = [
  { name: "Sicherung", felder: [
    { feld: "sicherung_abstand_tage", name: "Sichern alle" },
    { feld: "sicherung_vor_ausrollen_ab_stunden", name: "Vor Updates, wenn älter als" },
    { feld: "sicherung_behalten", name: "Aufbewahren", einheit: "Sicherungen" }] },
  { name: "Aufräumen", felder: [
    { feld: "vorgaenge_aufbewahren_tage", name: "Beendete Jobs löschen nach", einheit: "Tagen" },
    { feld: "protokoll_aufbewahren_tage", name: "Protokoll löschen nach", einheit: "Tagen" },
    { feld: "sitzung_still_stunden", name: "Helfer-Uhr verwaist nach" }] },
  { name: "Netzwerk", felder: [
    { feld: "adresse", name: "Adresse der Pinnwand" },
    { feld: "ca_datei", name: "Eigenes Zertifikat" },
    { feld: "leitstelle_geduld_min", name: "Jobs warten bei Ausfall" },
    { feld: "leitstelle_wichtig_bestaetigen", name: "Vor \"Wichtig\" nachfragen" }] },
];

const VERTEILT = new Set([...DIENSTE.flatMap((d) => d.felder), ...ANMELDUNG, ...BETRIEB.flatMap((b) => b.felder)].map((f) => f.feld));

/** Felder des Servers, die noch keinen Platz haben, unter ihrem eigenen Namen */
export function weitere(felder: readonly Feld[]): AppFeld[] {
  return felder.filter((f) => !VERTEILT.has(f.name)).map((f) => ({ feld: f.name, name: f.titel }));
}
