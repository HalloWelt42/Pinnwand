<script lang="ts">
  // Einstellungen der ganzen Pinnwand (Gerüst des Appkerns) als Zeilen dieser Seiten: Bedienelement, Entwurf und Prüfung
  // kommen vom Baustein des Appkerns, Name und Einheit aus unserer Ordnung (appfelder.ts). Geändertes wartet im
  // Entwurf, bis die Leiste unten es speichert (Speicherleiste).
  import { EinstellungsZeile, einstellungen } from "appkern-oberflaeche";
  import { melden } from "../../../daten/anwendung/meldung.svelte";
  import type { AppFeld } from "../appfelder";

  let { felder }: { felder: readonly AppFeld[] } = $props();

  const zeilen = $derived(felder.flatMap((f) => {
    const feld = einstellungen.felder.find((x) => x.name === f.feld);
    return feld ? [{ ...feld, titel: f.name, beschreibung: "", einheit: f.einheit ?? feld.einheit, hinweis: feld.beschreibung }] : [];
  }));
</script>

{#each zeilen as z (z.name)}
  <div class="pw-e-app" title={z.hinweis}><EinstellungsZeile feld={z} {melden} /></div>
{/each}
