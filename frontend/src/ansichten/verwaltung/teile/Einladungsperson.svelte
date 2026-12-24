<script lang="ts">
  // Wen einladen: Kontoname der Kellerwolke mit Vorschlägen bekannter Personen; jeder andere Kontoname geht auch. Gibt
  // die Person nach außen, sobald sie feststeht, und sagt, wenn der Name keiner ist oder sie noch nie da war.
  import { personAusText, kontonameOk } from "../../../daten/anwendung/boards.svelte";
  import Person from "../../../board/Person.svelte";
  import type { KellerwolkePerson, Kennung } from "../../../modell";
  import Personenwahl from "../../../teile/Personenwahl.svelte";

  let { kandidaten, ausser = [], person = $bindable(null) }: {
    kandidaten: KellerwolkePerson[]; ausser?: Kennung[]; person?: KellerwolkePerson | null;
  } = $props();

  let suche = $state("");
  let gewaehlt = $state<KellerwolkePerson | null>(null);
  const getippt = $derived(suche.trim());
  const falsch = $derived(!gewaehlt && !!getippt && !kontonameOk(getippt));
  const gemeint = $derived(gewaehlt ?? (getippt && !falsch ? personAusText(getippt, kandidaten) : null));
  $effect(() => { person = gemeint; });

  /** nach dem Einladen wieder leer */
  export function leeren(): void {
    gewaehlt = null;
    suche = "";
  }
</script>

<div class="pw-e-person">
  {#if gewaehlt}
    <span class="chip">{#if gewaehlt.konto}<Person id={gewaehlt.konto} />{:else}<span class="pw-personenwahl-neu"><i class="fa-solid fa-user"></i></span>{/if}
      {gewaehlt.name}<button class="knopf ohne symbol klein" title="Andere Person wählen" aria-label="Andere Person wählen"
                             onclick={() => (gewaehlt = null)}><i class="fa-solid fa-xmark"></i></button></span>
  {:else}
    <Personenwahl bind:text={suche} {kandidaten} {ausser} platzhalter="Name oder Kontoname" waehlen={(p) => (gewaehlt = p)} />
  {/if}
  {#if falsch && !/\s/.test(getippt)}
    <span class="pw-e-fehler" role="alert">Kein Kontoname der Kellerwolke: nur Buchstaben, Ziffern, Punkt, Bindestrich, Unterstrich und @.</span>
  {:else if gemeint && !gemeint.konto}
    <span class="zusatz">War noch nie in der Pinnwand; sieht das Board ab der ersten Anmeldung.</span>
  {/if}
</div>
