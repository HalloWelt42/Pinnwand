<script lang="ts" module>
  import type { Aufwand } from "../modell";

  export const AUFWAND: Record<Aufwand, { name: string; stufe: number }> = {
    klein: { name: "klein", stufe: 1 }, mittel: { name: "mittel", stufe: 2 }, gross: { name: "groß", stufe: 3 },
  };
</script>

<script lang="ts">
  // Aufwand eines Vorschlags (HELF-582): drei Stufen, dazu das Wort. Ohne Angabe bleibt der Platz leer.
  let { aufwand }: { aufwand?: Aufwand } = $props();
</script>

<span class="pw-aufwand" title={aufwand ? `Aufwand: ${AUFWAND[aufwand].name}` : "Aufwand nicht geschätzt"}>
  {#if aufwand}<span class="stufen" aria-hidden="true">{#each [1, 2, 3] as s (s)}<i class:an={s <= AUFWAND[aufwand].stufe}></i>{/each}</span>{AUFWAND[aufwand].name}{/if}
</span>
