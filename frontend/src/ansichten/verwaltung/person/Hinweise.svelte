<script lang="ts">
  // Hinweise: welche Art auf welchem Weg kommt (gilt am Konto), darunter die Geräte mit Mitteilungen.
  import { wegeDa } from "../../../daten/anwendung/hinweise.svelte";
  import Hinweiswege from "../../../teile/Hinweiswege.svelte";
  import Mitteilungen from "../../../teile/Mitteilungen.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";

  const mitPush = $derived(wegeDa().some((w) => w.id === "push"));
</script>

<AppRahmen seite="hinweise">
  <section><Hinweiswege /></section>
  {#if mitPush}<section><h3>Telefone</h3><Mitteilungen /></section>{/if}
</AppRahmen>
