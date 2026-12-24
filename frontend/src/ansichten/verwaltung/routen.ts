// Wege dieses Bereichs: Pfad der App auf Ansicht (siehe src/routen.ts).
// /board/<kürzel>/einstellungen[/<thema>], /boards/neu, /einstellungen[/<thema>]; ohne Thema: allgemein
import type { Route } from "../../routen";
import { boardAusKuerzel } from "../../routen";
import { stand } from "../../daten/stand.svelte";
import BoardEinstellungen from "./BoardEinstellungen.svelte";
import BoardNeu from "./BoardNeu.svelte";
import { appSeite, boardThema } from "./daten";
import Einstellungen from "./Einstellungen.svelte";

export const ROUTEN: Route[] = [
  {
    geraet: "rechner",
    muster: /^\/board\/([a-z0-9]+)\/einstellungen(?:\/([a-z]+))?$/,
    ansicht: (m) => {
      const b = boardAusKuerzel(m[1]);
      const thema = boardThema(m[2] ?? "allgemein", stand.moduleDa);
      return b && thema ? { navi: b.id, komponente: BoardEinstellungen, werte: { boardId: b.id, thema } } : null;
    },
  },
  {
    geraet: "rechner",
    muster: /^\/boards\/neu$/,
    ansicht: () => ({ navi: "board-neu", komponente: BoardNeu, werte: {} }),
  },
  {
    geraet: "rechner",
    muster: /^\/einstellungen(?:\/([a-z]+))?$/,
    ansicht: (m) => {
      const seite = appSeite(m[1] ?? "allgemein");
      return seite ? { navi: "einstellungen", komponente: Einstellungen, werte: { seite } } : null;
    },
  },
];
