<script lang="ts">
  // Übersicht über alle deine Boards (HELF-582): oben vier Kennzahlen, darunter was in Arbeit ist, was sich diese Woche
  // bewegt hat und was ruht. Hängt und Fertig öffnen unter den Kennzahlen die Karten dahinter. Gerechnet wird in
  // daten/boardlage.ts.
  import { Hilfepunkt } from "appkern-oberflaeche";
  import { prioritaet } from "../../anzeige";
  import { kartenNummer } from "../../daten/abfragen";
  import { boardlagen, kennzahlen, lagegruppen, type Boardlage } from "../../daten/boardlage";
  import { alterTage, datum } from "../../daten/format";
  import type { Board, Karte } from "../../modell";
  import { boardPfad } from "../../weg.svelte";
  import Boardzeile from "./Boardzeile.svelte";

  let { teil }: { teil: "" | "haengt" | "fertig" } = $props();

  const lagen = $derived(boardlagen());
  const gruppen = $derived(lagegruppen(lagen));
  const z = $derived(kennzahlen(lagen));
  const boardZahl = $derived(gruppen.arbeit.length);
  const KENNZAHLEN = $derived([
    { name: "In Arbeit", zahl: z.arbeit, unter: `in ${boardZahl} ${boardZahl === 1 ? "Board" : "Boards"}`, pfad: "/uebersicht", an: teil === "", warnt: false },
    { name: "Fragen an dich", zahl: z.fragen, unter: "in Heute", pfad: "/heute", an: false, warnt: false },
    { name: "Hängt", zahl: z.haengt, unter: "wichtig & still", pfad: "/uebersicht/haengt", an: teil === "haengt", warnt: z.haengt > 0 },
    { name: "Fertig", zahl: z.fertig, unter: "in 7 Tagen", pfad: "/uebersicht/fertig", an: teil === "fertig", warnt: false },
  ]);
  const KOPF = ["Board", "In Arbeit", "Offen", "Hängt", "Vorschläge", "7 Tage fertig", "Zuletzt fertig"];
  const kartenVon = (l: Boardlage): Karte[] => (teil === "haengt" ? l.haengt : l.fertig);
  const mitKarten = $derived(teil ? lagen.filter((l) => kartenVon(l).length) : []);
  const kartenPfad = (b: Board, k: Karte): string => boardPfad(b.kuerzel, kartenNummer(k));
  const tage = (k: Karte): string => { const t = alterTage(k.bewegtAm); return `${t} ${t === 1 ? "Tag" : "Tage"}`; };
</script>

{#snippet tabelle(name: string, symbol: string, liste: Boardlage[])}
  {#if liste.length}
    <section class="pw-uebersicht-gruppe pw-lage" aria-label={name}>
      <h2><i class="fa-solid {symbol}"></i>{name}<span class="zaehler">{liste.length}</span></h2>
      <div class="pw-lage-kopf" aria-hidden="true">{#each KOPF as k, i (k)}<span class:zahlspalte={i > 1 && i < 5}>{k}</span>{/each}</div>
      {#each liste as l (l.board.id)}<Boardzeile lage={l} />{/each}
    </section>
  {/if}
{/snippet}

<div class="pw-uebersicht-seite">
  <div class="rahmen-kopf">
    <div class="seitenkopf"><h1>Übersicht<Hilfepunkt thema="alleboards" abschnitt="kennzahlen" /></h1>
      <div class="unterzeile">{lagen.length} {lagen.length === 1 ? "Board" : "Boards"}</div></div>
    <nav class="pw-kennzahlen" aria-label="Kennzahlen">
      {#each KENNZAHLEN as k (k.name)}
        <a href={k.pfad} class:aktiv={k.an} class:warnt={k.warnt} aria-current={k.an ? "page" : undefined}>
          <span class="zahl">{k.zahl}</span><span class="name">{k.name}</span><span class="unter">{k.unter}</span></a>
      {/each}
    </nav>
  </div>
  <div class="rollfeld">
    {#if teil}
      {#each mitKarten as l (l.board.id)}
        <section class="pw-uebersicht-gruppe" aria-label={l.board.name}>
          <h2><span class="pw-farbpunkt" data-farbe={l.board.farbe}></span>{l.board.name}<span class="zaehler">{kartenVon(l).length}</span></h2>
          {#each kartenVon(l) as k (k.id)}
            <a class="pw-lage-karte" href={kartenPfad(l.board, k)}>
              <span class="pw-schluessel">{k.schluessel}</span><span class="titel">{k.titel}</span>
              {#if teil === "haengt"}<span class="prio">{prioritaet(k.prioritaet).name}</span><span class="wann" title="Nicht bewegt seit">{tage(k)}</span>
              {:else}<span class="prio"></span><span class="wann">{datum(k.abgeschlossen!, true)}</span>{/if}
            </a>
          {/each}
        </section>
      {:else}
        <div class="leer"><i class="fa-solid fa-circle-check"></i><h2>{teil === "haengt" ? "Nichts hängt." : "In den letzten 7 Tagen wurde nichts fertig."}</h2></div>
      {/each}
    {:else}
      {@render tabelle("In Arbeit", "fa-person-digging", gruppen.arbeit)}
      {@render tabelle("Diese Woche bewegt", "fa-bolt", gruppen.bewegt)}
      {#if gruppen.ruht.length}
        <section class="pw-uebersicht-gruppe" aria-label="Ruht">
          <h2><i class="fa-solid fa-moon"></i>Ruht<span class="zaehler">{gruppen.ruht.length}</span></h2>
          <div class="pw-lage-ruht">
            {#each gruppen.ruht as l (l.board.id)}
              <a href={boardPfad(l.board.kuerzel)}><span class="pw-farbpunkt" data-farbe={l.board.farbe}></span><span class="name">{l.board.name}</span>
                <small>{l.offen} offen{#if l.haengt.length}, <span class="haengt">{l.haengt.length} hängt</span>{/if}</small></a>
            {/each}
          </div>
        </section>
      {/if}
    {/if}
  </div>
</div>
