// Mitteilungen auf Geräten: dieses Gerät ein- und ausschalten, die eingerichteten Geräte, die Testmitteilung. Die Technik
// (Dienst, Erlaubnis, Abo) liegt im Appkern; hier stehen die Anwendungsfälle mit ihren Meldungen, einmal für
// Einstellungen und Telefon. Erlauben muss im Tippen geschehen, die Frage des Geräts kommt sofort.
import { pushAusschalten, pushEinschalten, pushGeraete, pushGeraetEntfernen, pushLage, pushProbe, type PushGeraet } from "appkern-oberflaeche";
import { melden } from "./meldung.svelte";

export const mitteilungsgeraete = $state<{ liste: PushGeraet[] | null }>({ liste: null });

const GRUND: Record<string, string> = {
  unsicher: "Mitteilungen gehen nur über die sichere Adresse der Pinnwand (https).",
  heimbildschirm: "Füge die Pinnwand zuerst zum Home-Bildschirm hinzu und öffne sie von dort; dann lassen sich Mitteilungen erlauben.",
  "nicht-unterstuetzt": "Dieser Browser kann keine Mitteilungen bekommen.",
  verweigert: "Mitteilungen der Pinnwand sind in den Einstellungen dieses Geräts verboten; dort lassen sie sich wieder erlauben.",
};

/** Warum dieses Gerät keine Mitteilungen bekommen kann; leer: es geht */
export const mitteilungenHindernis = (): string => GRUND[pushLage()] ?? "";

export async function geraeteLaden(): Promise<void> {
  try {
    mitteilungsgeraete.liste = await pushGeraete();
  } catch {
    mitteilungsgeraete.liste = [];
  }
}

export async function mitteilungenErlauben(): Promise<void> {
  const ergebnis = await pushEinschalten();
  if (ergebnis === "ok") melden("Dieses Gerät bekommt jetzt Mitteilungen");
  else melden(ergebnis === "verweigert" ? "Das Gerät hat Mitteilungen nicht erlaubt" : "Mitteilungen ließen sich nicht einschalten");
  await geraeteLaden();
}

export async function mitteilungenAusschalten(): Promise<void> {
  await pushAusschalten();
  melden("Dieses Gerät bekommt keine Mitteilungen mehr");
  await geraeteLaden();
}

export async function geraetEntfernen(g: PushGeraet): Promise<void> {
  await pushGeraetEntfernen(g.id);
  melden(`${g.name} bekommt keine Mitteilungen mehr`);
  await geraeteLaden();
}

export async function testmitteilung(): Promise<void> {
  try {
    const v = await pushProbe();
    melden(v.zugestellt ? `Testmitteilung an ${v.zugestellt} ${v.zugestellt === 1 ? "Gerät" : "Geräte"} gesendet`
      : "Kein Gerät hat die Testmitteilung angenommen");
    await geraeteLaden();
  } catch {
    melden("Die Testmitteilung ging nicht");
  }
}
