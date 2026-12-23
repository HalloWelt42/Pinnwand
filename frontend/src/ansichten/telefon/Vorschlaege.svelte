<script lang="ts">
  // Vorschläge am Telefon (HELF-582): je Vorschlag Titel, Nutzen und Aufwand, darunter Annehmen, Später, Verwerfen.
  // Ein Tippen auf den Text öffnet die Karte mit allen Angaben. Boardfilter wie am Rechner im Weg (?board=helf).
  import { kartenNummer } from "../../daten/abfragen";
  import type { Entscheidung } from "../../modell";
  import Aufwand from "../../teile/Aufwand.svelte";
  import Vorschlagsknoepfe from "../../teile/Vorschlagsknoepfe.svelte";
  import { boardPfad, gehe, wert } from "../../weg.svelte";
  import { LAGEN, LEER, vorschlagsgruppen } from "../uebersicht/vorschlagslagen";
  import TelefonSchale from "./TelefonSchale.svelte";
  import { telPfad } from "./weg";

  let { teil }: { teil: Entscheidung } = $props();

  /** Alle, zwei Boards und der Umschalter füllen eine Reihe */
  const ZUERST = 2;
  const gruppen = $derived(vorschlagsgruppen(teil));
  const gesamt = $derived(gruppen.reduce((n, g) => n + g.karten.length, 0));
  const pfad = $derived(LAGEN.find((l) => l.id === teil)!.pfad);
  const nur = $derived(gruppen.find((g) => g.board.kuerzel.toLowerCase() === wert("board").toLowerCase()));
  const gezeigt = $derived(nur ? [nur] : gruppen);
  let alleBoards = $state(false);
  const filter = $derived(alleBoards || gruppen.length <= ZUERST + 1 ? gruppen
    : nur && !gruppen.slice(0, ZUERST).includes(nur) ? [gruppen[0], nur] : gruppen.slice(0, ZUERST));
  function waehlen(kuerzel: string): void {
    alleBoards = false;
    gehe(telPfad(pfad, kuerzel ? { board: kuerzel.toLowerCase() } : {}), true);
  }
</script>

<TelefonSchale titel="Vorschläge" unter="{gesamt} {LAGEN.find((l) => l.id === teil)!.name.toLowerCase()}" reiter="boards" zurueck={telPfad("/boards")}>
  {#snippet leiste()}
    <nav class="pw-tel-lagen" aria-label="Vorschläge nach Entscheidung">
      {#each LAGEN as l (l.id)}<a class:aktiv={l.id === teil} aria-current={l.id === teil ? "page" : undefined} href={telPfad(l.pfad)}>{l.name}</a>{/each}
    </nav>
  {/snippet}
  {#if gruppen.length > 1}
    <div class="pw-tel-boardfilter" aria-label="Nach Board filtern">
      <button class="chip" class:aktiv={!nur} aria-pressed={!nur} onclick={() => waehlen("")}>Alle</button>
      {#each filter as g (g.board.id)}
        <button class="chip" class:aktiv={nur === g} aria-pressed={nur === g} aria-label={g.board.name} onclick={() => waehlen(g.board.kuerzel)}>
          <span class="pw-farbpunkt" data-farbe={g.board.farbe}></span>{g.board.kuerzel}</button>
      {/each}
      {#if gruppen.length > ZUERST + 1}
        <button class="chip" aria-expanded={alleBoards} aria-label={alleBoards ? "Weniger Boards" : "Alle Boards zeigen"} onclick={() => (alleBoards = !alleBoards)}>
          {alleBoards ? "" : `+${gruppen.length - ZUERST}`}<i class="fa-solid {alleBoards ? 'fa-chevron-up' : 'fa-chevron-down'}"></i></button>
      {/if}
    </div>
  {/if}
  {#each gezeigt as g (g.board.id)}
    <section class="pw-tel-abschnitt" aria-label={g.board.name}>
      <div class="etikett"><span class="pw-farbpunkt" data-farbe={g.board.farbe}></span>{g.board.name}<span class="zaehler">{g.karten.length}</span></div>
      {#each g.karten as k (k.id)}
        <div class="pw-tel-vorschlag">
          <a href={telPfad(boardPfad(g.board.kuerzel, kartenNummer(k)), { von: "vorschlaege" })}>
            <span class="ort"><span class="pw-schluessel">{k.schluessel}</span><Aufwand aufwand={k.vorschlag?.aufwand} /></span>
            <span class="titel">{k.titel}</span>
            {#if k.vorschlag?.nutzen}<span class="nutzen">{k.vorschlag.nutzen}</span>{/if}</a>
          <Vorschlagsknoepfe karte={k} board={g.board} telefon />
        </div>
      {/each}
    </section>
  {:else}
    <div class="leer"><i class="fa-solid fa-lightbulb"></i><h2>{LEER[teil]}</h2></div>
  {/each}
</TelefonSchale>
