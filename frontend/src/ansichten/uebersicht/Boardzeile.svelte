<script lang="ts">
  // Ein Board in der Übersicht (HELF-582): was läuft, offene, hängende und vorgeschlagene Karten, die fertigen der letzten
  // sieben Tage und die zuletzt fertige. Die Zeile öffnet das Board; Karten und Zahlen darin führen zu sich selbst.
  import { kartenNummer } from "../../daten/abfragen";
  import type { Boardlage } from "../../daten/boardlage";
  import { wann } from "../../daten/format";
  import type { Karte } from "../../modell";
  import { boardPfad } from "../../weg.svelte";

  let { lage: l }: { lage: Boardlage } = $props();

  const b = $derived(l.board);
  const pfad = (k: Karte): string => boardPfad(b.kuerzel, kartenNummer(k));
  /** Höhe eines Tagesbalkens: Wurzel statt linear, damit ein Tag mit fünfzig Karten die mit zwei nicht verschluckt */
  const hoehe = (n: number): number => Math.max(2, Math.min(26, Math.round(3.4 * Math.sqrt(n))));
</script>

{#snippet zahl(n: number, ziel: string, name: string, klasse = "")}
  <span class="zahlspalte {klasse}" class:null={!n} title={name}>{#if n && ziel}<a href={ziel}>{n}</a>{:else}{n}{/if}</span>
{/snippet}

<div class="pw-lage-zeile">
  <a class="board" href={boardPfad(b.kuerzel)}><span class="pw-farbpunkt" data-farbe={b.farbe}></span><span>{b.name}</span></a>
  <div class="laeuft">
    {#if l.laeuft.length}
      <span class="punkt lebt"></span>
      <div><a class="kartentitel" href={pfad(l.laeuft[0].karte)}><span class="pw-schluessel">{l.laeuft[0].karte.schluessel}</span> {l.laeuft[0].karte.titel}</a>
        <small>{wann(l.laeuft[0].seit)}{l.laeuft.length > 1 ? ` · ${l.laeuft.length - 1} weitere` : ""}</small></div>
    {/if}
  </div>
  {@render zahl(l.offen, "", "Offene Karten")}
  {@render zahl(l.haengt.length, "/uebersicht/haengt", "Hängt: wichtig und lange nicht bewegt", "haengt")}
  {@render zahl(l.vorschlaege, boardPfad(b.kuerzel, "vorschlaege"), "Offene Vorschläge")}
  <span class="woche" title="Fertig in den letzten 7 Tagen, rechts heute: {l.tage.join(', ')}"><b>{l.fertig.length}</b>
    {#each l.tage as n, i (i)}<i class:null={!n} style="height: {hoehe(n)}px"></i>{/each}</span>
  <div class="zuletzt">{#if l.letzte}<i class="fa-solid fa-check" title="Zuletzt fertig"></i><a class="kartentitel" href={pfad(l.letzte)}><span class="pw-schluessel">{l.letzte.schluessel}</span> {l.letzte.titel}</a>{/if}</div>
</div>
