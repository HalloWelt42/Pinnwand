<script lang="ts" generics="T">
  // Eine lange Liste schrittweise zeigen (HELF-339, Oberfläche für die Menge): zuerst `schritt` Einträge, darunter
  // "Mehr zeigen" für die nächsten. Hunderte Zeilen auf einmal kosten bei jedem Öffnen der Seite spürbar Zeit, und
  // gelesen wird ohnehin von oben. Die Zahl der Liste steht im Kopf des Abschnitts, hier nur, wie viele noch fehlen.
  // Wird die Liste kürzer (abgehakt, verschoben), bleibt die Stufe; neu beginnt sie erst beim nächsten Öffnen der Seite.
  import type { Snippet } from "svelte";

  let { liste, schritt, schluessel, eintrag, leer }: {
    liste: T[];
    schritt: number;
    schluessel: (t: T) => string;
    eintrag: Snippet<[T]>;
    leer?: Snippet;
  } = $props();

  let stufen = $state(1);
  const gezeigt = $derived(liste.slice(0, stufen * schritt));
  const weitere = $derived(liste.length - gezeigt.length);
</script>

{#each gezeigt as t (schluessel(t))}
  {@render eintrag(t)}
{:else}
  {@render leer?.()}
{/each}
{#if weitere > 0}
  <button class="knopf ohne klein pw-schrittweise" onclick={() => stufen++} title="Zeigt die nächsten {Math.min(weitere, schritt)} von {weitere}">
    <i class="fa-solid fa-angles-down"></i>Mehr zeigen ({Math.min(weitere, schritt)} weitere)</button>
{/if}
