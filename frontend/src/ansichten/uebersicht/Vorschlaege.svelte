<script lang="ts">
  // Vorschläge aus allen Boards (HELF-582): was dir jemand vorschlägt, etwa der Helfer, zum Annehmen, Aufschieben oder
  // Verwerfen, ohne die Karte zu öffnen. Reiter Offen, Später, Verworfen; der Boardfilter steht im Weg (?board=helf),
  // damit Zurück ihn wiederfindet.
  import { Hilfepunkt } from "appkern-oberflaeche";
  import type { Entscheidung } from "../../modell";
  import { gehe, wert } from "../../weg.svelte";
  import { LAGEN, LEER, vorschlagsgruppen } from "./vorschlagslagen";
  import Vorschlagszeile from "./Vorschlagszeile.svelte";

  let { teil }: { teil: Entscheidung } = $props();

  /** so viele Boards zeigt der Filter zuerst; der Rest klappt auf */
  const ZUERST = 6;
  const gruppen = $derived(vorschlagsgruppen(teil));
  const gesamt = $derived(gruppen.reduce((n, g) => n + g.karten.length, 0));
  const pfad = $derived(LAGEN.find((l) => l.id === teil)!.pfad);
  /** hat das gewählte Board keine mehr, gelten wieder alle */
  const nur = $derived(gruppen.find((g) => g.board.kuerzel.toLowerCase() === wert("board").toLowerCase()));
  const gezeigt = $derived(nur ? [nur] : gruppen);
  let alleBoards = $state(false);
  const filter = $derived(alleBoards ? gruppen : gruppen.filter((g, i) => i < ZUERST || g === nur));
  const waehlen = (kuerzel: string) => gehe(kuerzel ? `${pfad}?board=${kuerzel.toLowerCase()}` : pfad, true);
</script>

<div class="pw-uebersicht-seite">
  <div class="rahmen-kopf">
    <div class="seitenkopf pw-boardkopf">
      <h1>Vorschläge<Hilfepunkt thema="vorschlaege" abschnitt="entscheiden" /></h1>
      <nav class="reiter" aria-label="Vorschläge nach Entscheidung">
        {#each LAGEN as l (l.id)}<a class:aktiv={teil === l.id} href={l.pfad}>{l.name}</a>{/each}
      </nav>
    </div>
    {#if gruppen.length > 1}
      <div class="pw-vorschlag-filter kopf-filter" aria-label="Nach Board filtern">
        <button class="chip" class:aktiv={!nur} aria-pressed={!nur} onclick={() => waehlen("")}>Alle<span class="zaehler">{gesamt}</span></button>
        {#each filter as g (g.board.id)}
          <button class="chip" class:aktiv={nur === g} aria-pressed={nur === g} onclick={() => waehlen(g.board.kuerzel)}>
            <span class="pw-farbpunkt" data-farbe={g.board.farbe}></span>{g.board.name}<span class="zaehler">{g.karten.length}</span></button>
        {/each}
        {#if gruppen.length > ZUERST}
          <button class="chip" aria-expanded={alleBoards} onclick={() => (alleBoards = !alleBoards)}>
            {alleBoards ? "Weniger" : `${gruppen.length - filter.length} weitere`}<i class="fa-solid {alleBoards ? 'fa-chevron-up' : 'fa-chevron-down'}"></i></button>
        {/if}
      </div>
    {/if}
  </div>
  <div class="rollfeld">
    {#each gezeigt as g (g.board.id)}
      <section class="pw-uebersicht-gruppe" aria-label={g.board.name}>
        <h2><span class="pw-farbpunkt" data-farbe={g.board.farbe}></span>{g.board.name}<span class="zaehler">{g.karten.length}</span></h2>
        {#each g.karten as k (k.id)}<Vorschlagszeile karte={k} board={g.board} />{/each}
      </section>
    {:else}
      <div class="leer"><i class="fa-solid fa-lightbulb"></i><h2>{LEER[teil]}</h2></div>
    {/each}
  </div>
</div>
