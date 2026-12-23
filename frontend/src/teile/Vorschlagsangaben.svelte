<script lang="ts">
  // Was ein Vorschlag genauer sagt (HELF-582): wie es heute ist, wie es danach wäre, woher er kommt. Fehlen Heute und
  // Danach, steht die Beschreibung der Karte da.
  import type { Karte } from "../modell";
  import { markdownHtml } from "./markdown";

  let { karte: k, pfad, mitBeschreibung = true }: {
    karte: Karte;
    /** Weg zu einer Karte aus ihrem Schlüssel */
    pfad: (schluessel: string) => string;
    /** im Kartendetail steht die Beschreibung schon selbst */
    mitBeschreibung?: boolean;
  } = $props();

  const v = $derived(k.vorschlag);
  const genau = $derived(!!v?.heute || !!v?.danach);
</script>

{#if genau || v?.aus || mitBeschreibung}
  <div class="pw-vorschlag-angaben">
    {#if v?.heute}<b>Heute</b><span>{v.heute}</span>{/if}
    {#if v?.danach}<b>Danach</b><span>{v.danach}</span>{/if}
    {#if !genau && mitBeschreibung}
      <b>Inhalt</b>
      {#if k.beschreibung}<div class="pw-md">{@html markdownHtml(k.beschreibung)}</div>{:else}<span class="schwach">Keine Beschreibung.</span>{/if}
    {/if}
    {#if v?.aus}<b>Aus</b><span><a href={pfad(v.aus)}>{v.aus}</a></span>{/if}
  </div>
{/if}
