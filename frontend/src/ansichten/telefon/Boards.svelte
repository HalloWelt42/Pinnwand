<script lang="ts">
  // Boards am Telefon (HELF-582): oben die Kennzahlen, jede öffnet ihre Karten; darunter alle deine Boards in drei Gruppen
  // wie in der Übersicht am Rechner: in Arbeit, diese Woche bewegt, ruht. Ein Tippen öffnet das Board spaltenweise.
  import { boardlagen, kennzahlen, lagegruppen, type Boardlage } from "../../daten/boardlage";
  import { boardPfad } from "../../weg.svelte";
  import TelefonSchale from "./TelefonSchale.svelte";
  import { telPfad } from "./weg";

  const lagen = $derived(boardlagen());
  const gruppen = $derived(lagegruppen(lagen));
  const z = $derived(kennzahlen(lagen));
  const KENNZAHLEN = $derived([
    { name: "In Arbeit", zahl: z.arbeit, pfad: "/uebersicht/arbeit", warnt: false },
    { name: "Fragen", zahl: z.fragen, pfad: "/heute", warnt: false },
    { name: "Hängt", zahl: z.haengt, pfad: "/uebersicht/haengt", warnt: z.haengt > 0 },
    { name: "Vorschläge", zahl: z.vorschlaege, pfad: "/vorschlaege", warnt: false },
  ]);
</script>

{#snippet abschnitt(name: string, liste: Boardlage[])}
  {#if liste.length}
    <section class="pw-tel-abschnitt" aria-label={name}>
      <div class="etikett">{name}<span class="zaehler">{liste.length}</span></div>
      {#each liste as l (l.board.id)}
        <a class="pw-tel-lage" href={telPfad(boardPfad(l.board.kuerzel))}>
          <span class="board"><span class="pw-farbpunkt" data-farbe={l.board.farbe}></span>{l.board.name}</span>
          <span class="zahlen">{#if l.haengt.length}<span class="haengt">{l.haengt.length} hängt</span>{/if}<span>{l.offen} offen</span></span>
          {#if l.laeuft.length}<span class="laeuft"><span class="punkt lebt"></span><span>{l.laeuft[0].karte.titel}</span></span>{/if}
        </a>
      {/each}
    </section>
  {/if}
{/snippet}

<TelefonSchale titel="Boards" unter="{lagen.length} {lagen.length === 1 ? 'Board' : 'Boards'}" reiter="boards">
  {#if lagen.length}
    <nav class="pw-tel-kennzahlen" aria-label="Kennzahlen">
      {#each KENNZAHLEN as k (k.name)}<a href={telPfad(k.pfad)} class:warnt={k.warnt}><b class="zahl">{k.zahl}</b>{k.name}</a>{/each}
    </nav>
    {@render abschnitt("In Arbeit", gruppen.arbeit)}
    {@render abschnitt("Diese Woche bewegt", gruppen.bewegt)}
    {@render abschnitt("Ruht", gruppen.ruht)}
  {:else}
    <div class="leer"><i class="fa-solid fa-table-columns"></i><h2>Noch kein Board</h2>
      <p>Boards legst du am Rechner an; wer dich einlädt, dessen Board erscheint hier sofort.</p></div>
  {/if}
</TelefonSchale>
