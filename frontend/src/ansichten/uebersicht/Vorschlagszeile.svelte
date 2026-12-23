<script lang="ts">
  // Ein Vorschlag in der Liste (HELF-582): Schlüssel, Titel und Nutzen, Aufwand, die Entscheidung. Ein Klick auf den Titel
  // klappt Heute, Danach und Aus auf; der Schlüssel öffnet die Karte.
  import type { Board, Karte } from "../../modell";
  import Aufwand from "../../teile/Aufwand.svelte";
  import Vorschlagsangaben from "../../teile/Vorschlagsangaben.svelte";
  import Vorschlagsknoepfe from "../../teile/Vorschlagsknoepfe.svelte";
  import { boardPfad } from "../../weg.svelte";

  let { karte: k, board }: { karte: Karte; board: Board } = $props();

  let auf = $state(false);
  function pfad(schluessel: string): string {
    const [kuerzel, nr] = schluessel.split("-");
    return boardPfad(kuerzel, nr);
  }
</script>

<div class="pw-vorschlagszeile">
  <a class="pw-schluessel" href={pfad(k.schluessel)} title="Karte öffnen">{k.schluessel}</a>
  <button class="was" aria-expanded={auf} title={auf ? "Zuklappen" : "Mehr dazu"} onclick={() => (auf = !auf)}>
    <span class="titel">{k.titel}</span>{#if k.vorschlag?.nutzen}<span class="nutzen">{k.vorschlag.nutzen}</span>{/if}</button>
  <Aufwand aufwand={k.vorschlag?.aufwand} />
  <Vorschlagsknoepfe karte={k} {board} betont={auf} />
  {#if auf}<div class="mehr"><Vorschlagsangaben karte={k} {pfad} /></div>{/if}
</div>
