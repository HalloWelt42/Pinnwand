// Nur ansehen: der BoardRahmen sagt den Bausteinen darin, ob das Recht zum Ändern fehlt, damit etwa eine Zeile
// "Ansehen" statt "Bearbeiten" anbietet. Ohne BoardRahmen ist nichts gesperrt.
import { getContext, setContext } from "svelte";

const SCHLUESSEL = Symbol("nur ansehen");

export const sperreSetzen = (gesperrt: () => boolean): void => { setContext(SCHLUESSEL, gesperrt); };
export const sperreLesen = (): (() => boolean) => getContext<(() => boolean) | undefined>(SCHLUESSEL) ?? (() => false);
