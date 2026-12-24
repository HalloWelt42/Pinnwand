// Themen der Einstellungen mit ihren Adressen (HELF-585). Jedes Ding hat genau einen Platz; frühere Adressen führen zu
// dem Thema, in dem ihr Inhalt heute steht.

export interface Thema {
  id: string;
  name: string;
  symbol: string;
}

export interface Themengruppe {
  /** Überschrift der Gruppe in der Liste; leer: ohne */
  name: string;
  themen: readonly Thema[];
}

/** Einstellungen eines Boards: /board/<kürzel>/einstellungen/<thema> */
const BOARD_THEMEN: readonly Thema[] = [
  { id: "allgemein", name: "Allgemein", symbol: "fa-sliders" },
  { id: "spalten", name: "Spalten", symbol: "fa-table-columns" },
  { id: "karten", name: "Labels & Felder", symbol: "fa-tags" },
  { id: "module", name: "Module", symbol: "fa-puzzle-piece" },
  { id: "personen", name: "Personen", symbol: "fa-users" },
];
const BOARD_FRUEHER: Record<string, string> = { labels: "karten", felder: "karten", rollen: "personen", mitglieder: "personen" };

/** Die Themen, die es gibt: Module nur, wenn diese Version welche anbietet */
export function boardThemen(moduleDa: readonly string[]): readonly Thema[] {
  return BOARD_THEMEN.filter((t) => t.id !== "module" || moduleDa.length > 0);
}

/** Thema zu einem Teil der Adresse, auch einem früheren; ohne Treffer keines */
export function boardThema(teil: string, moduleDa: readonly string[]): Thema | undefined {
  return boardThemen(moduleDa).find((t) => t.id === (BOARD_FRUEHER[teil] ?? teil));
}

/** Einstellungen: /einstellungen/<thema>, erst deine eigenen, dann die der ganzen Pinnwand */
export const APP_THEMEN: readonly Themengruppe[] = [
  { name: "Für dich", themen: [
    { id: "allgemein", name: "Allgemein", symbol: "fa-sliders" },
    { id: "hinweise", name: "Hinweise", symbol: "fa-bell" },
  ] },
  { name: "Pinnwand", themen: [
    { id: "boards", name: "Boards", symbol: "fa-table-columns" },
    { id: "personen", name: "Personen", symbol: "fa-users" },
    { id: "verbindungen", name: "Verbindungen", symbol: "fa-plug" },
    { id: "betrieb", name: "Betrieb", symbol: "fa-server" },
  ] },
];

/** Seiten unter einem Thema, mit eigener Adresse */
export const UNTERSEITEN: Record<string, { name: string; unter: string }> = {
  ordner: { name: "Ordner", unter: "boards" },
  papierkorb: { name: "Papierkorb", unter: "boards" },
};
const APP_FRUEHER: Record<string, string> = { darstellung: "allgemein", konto: "allgemein", gestaltung: "allgemein", app: "verbindungen" };

/** Seite zu einem Teil der Adresse, auch einem früheren; ohne Treffer keine */
export function appSeite(teil: string): string | undefined {
  const id = APP_FRUEHER[teil] ?? teil;
  return id in UNTERSEITEN || APP_THEMEN.some((g) => g.themen.some((t) => t.id === id)) ? id : undefined;
}
