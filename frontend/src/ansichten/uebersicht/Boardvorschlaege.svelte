<script lang="ts">
  // Vorschläge eines Boards als Ansicht neben Board und Liste (HELF-582): dieselben Zeilen wie auf der Seite Vorschläge,
  // mit Suche und Filter der Werkzeugleiste.
  import { kartePasst, vorschlaege } from "../../daten/abfragen";
  import type { BoardAnsichtWerte } from "../../board/ansichten";
  import type { Entscheidung } from "../../modell";
  import { LAGEN, LEER } from "./vorschlagslagen";
  import Vorschlagszeile from "./Vorschlagszeile.svelte";

  let { board, filter }: BoardAnsichtWerte = $props();

  let lage = $state<Entscheidung>("offen");
  const passend = (e: Entscheidung) => vorschlaege(e, board.id).filter((k) => kartePasst(k, board, filter));
  const liste = $derived(passend(lage));
</script>

<div class="rollfeld pw-boardvorschlaege">
  <section class="pw-uebersicht-gruppe" aria-label="Vorschläge für {board.name}">
    <div class="pw-vorschlag-filter">
      {#each LAGEN as l (l.id)}
        <button class="chip" class:aktiv={lage === l.id} aria-pressed={lage === l.id} onclick={() => (lage = l.id)}>{l.name}<span class="zaehler">{passend(l.id).length}</span></button>
      {/each}
    </div>
    {#each liste as k (k.id)}
      <Vorschlagszeile karte={k} {board} />
    {:else}
      <p class="pw-uebersicht-ruhig"><i class="fa-solid fa-circle-check"></i>{LEER[lage]}</p>
    {/each}
  </section>
</div>
