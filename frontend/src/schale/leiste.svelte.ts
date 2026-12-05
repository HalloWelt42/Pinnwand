// Merker der Seitenleiste (HELF-339): die zuletzt geöffneten Boards und die eingeklappten Ordner. Sie gehören der
// Person an diesem Gerät, nicht dem Konto: sie liegen im Browser und gelten nach dem Neuladen weiter. Jeder Zugriff auf
// den Speicher ist geschützt; ohne Speicher gelten sie bis zum Neuladen. Wird das Konto neu angelegt, vergisst
// daten/stand.svelte.ts sie mit den anderen Merkern.
import type { Kennung } from "../modell";

/** so viele Boards stehen unter "Zuletzt" */
export const ZULETZT_ANZAHL = 3;
/** "Zuletzt" erscheint erst ab so vielen Boards; bei wenigen stünde fast jedes doppelt in der Leiste */
export const ZULETZT_AB = 6;
const SPEICHER = "pinnwand_leiste";

interface Leiste {
  zuletzt: Kennung[];
  eingeklappt: Kennung[];
}

function lesen(): Leiste {
  try {
    const d = JSON.parse(localStorage.getItem(SPEICHER) ?? "null") as Partial<Leiste> | null;
    const liste = (x: unknown): Kennung[] => (Array.isArray(x) ? x.filter((w): w is string => typeof w === "string") : []);
    return { zuletzt: liste(d?.zuletzt), eingeklappt: liste(d?.eingeklappt) };
  } catch {
    return { zuletzt: [], eingeklappt: [] };
  }
}

export const leiste = $state<Leiste>(lesen());

function schreiben(): void {
  try {
    localStorage.setItem(SPEICHER, JSON.stringify(leiste));
  } catch {
    // ohne Speicher (privates Fenster, gesperrt, voll): gilt bis zum Neuladen
  }
}

/** Ein Board wurde geöffnet: es rückt unter "Zuletzt" nach vorn */
export function boardGeoeffnet(id: Kennung): void {
  if (leiste.zuletzt[0] === id) return;
  leiste.zuletzt = [id, ...leiste.zuletzt.filter((x) => x !== id)].slice(0, ZULETZT_ANZAHL * 2);
  schreiben();
}

export function ordnerUmklappen(id: Kennung): void {
  leiste.eingeklappt = leiste.eingeklappt.includes(id) ? leiste.eingeklappt.filter((x) => x !== id) : [...leiste.eingeklappt, id];
  schreiben();
}
