<script lang="ts">
  // Letzte Entscheidung vor dem Entfernen (oder, ohne Gefahr, vor einer Übergabe): die Frage, darunter die Folgen
  // mit den betroffenen Dingen, dann Ausführen oder Abbrechen. Steht dort, wo der Knopf gedrückt wurde, und rollt ganz
  // ins Bild.
  import type { Snippet } from "svelte";

  let { frage, knopf, symbol = "fa-trash-can", gefahr = true, bestaetigen, abbrechen, children }: {
    frage: string; knopf: string; symbol?: string; gefahr?: boolean; bestaetigen: () => void; abbrechen: () => void; children: Snippet;
  } = $props();

  const insBild = (kasten: HTMLElement) => kasten.scrollIntoView({ block: "nearest" });
</script>

<div class="pw-e-frage" class:ruhig={!gefahr} role="alert" use:insBild>
  <b>{frage}</b>
  <div class="folgen">{@render children()}</div>
  <div class="knoepfe">
    <button type="button" class="knopf klein" class:gefahr-voll={gefahr} onclick={bestaetigen}><i class="fa-solid {symbol}"></i>{knopf}</button>
    <button type="button" class="knopf ohne klein" onclick={abbrechen}>Abbrechen</button>
  </div>
</div>
