<script lang="ts">
  // Stand einer Karte in den Listen (HELF-582): was fertig ist und was fehlt, je eine Zeile mit Symbol. Steht im Board und
  // am Telefon dort, wo sonst der Anfang der Beschreibung steht.
  import type { Kartenstand } from "../modell";

  let { stand }: { stand: Kartenstand } = $props();
</script>

<span class="pw-standzeilen">
  {#if stand.fertig}<i class="fa-solid fa-circle-check fertig" title="Fertig"></i><span>{stand.fertig}</span>{/if}
  {#if stand.fehlt}<i class="fa-solid fa-circle-half-stroke fehlt" title="Fehlt"></i><span>{stand.fehlt}</span>{/if}
</span>
