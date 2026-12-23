<script lang="ts">
  // Vorschlag im Kartendetail (HELF-582): Nutzen, Aufwand, Heute und Danach, darunter die Entscheidung. Nach dem Annehmen
  // bleiben die Angaben stehen, die Knöpfe gehen.
  import { boardPfad } from "../weg.svelte";
  import type { Board, Karte } from "../modell";
  import Aufwand from "../teile/Aufwand.svelte";
  import Vorschlagsangaben from "../teile/Vorschlagsangaben.svelte";
  import Vorschlagsknoepfe from "../teile/Vorschlagsknoepfe.svelte";
  import { telPfad } from "../ansichten/telefon/weg";

  let { karte: k, board, telefon = false }: { karte: Karte; board: Board; telefon?: boolean } = $props();

  const v = $derived(k.vorschlag);
  const LAGE = { offen: "Vorschlag", spaeter: "Vorschlag, auf Später", verworfen: "Vorschlag, verworfen", angenommen: "Vorschlag, angenommen" };
  const inhalt = $derived(!!(v?.nutzen || v?.aufwand || v?.heute || v?.danach || v?.aus));
  function pfad(schluessel: string): string {
    const [kuerzel, nr] = schluessel.split("-");
    return telefon ? telPfad(boardPfad(kuerzel, nr)) : boardPfad(kuerzel, nr);
  }
</script>

{#if k.art === "vorschlag" || inhalt}
  <section class="pw-kartenvorschlag" aria-label="Vorschlag">
    <div class="etikett"><i class="fa-solid fa-lightbulb"></i>{LAGE[v?.entscheidung ?? "offen"]}<Aufwand aufwand={v?.aufwand} /></div>
    {#if v?.nutzen}<div class="nutzen">{v.nutzen}</div>{/if}
    <Vorschlagsangaben karte={k} {pfad} mitBeschreibung={false} />
    {#if k.art === "vorschlag"}<Vorschlagsknoepfe karte={k} {board} {telefon} betont />{/if}
  </section>
{/if}
