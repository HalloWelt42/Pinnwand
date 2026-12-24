<script lang="ts">
  // Betrieb der ganzen Pinnwand: Sicherung, Aufräumen, Netzwerk; dazu Felder des Servers, die noch keinen Platz haben.
  import { einstellungen } from "appkern-oberflaeche";
  import { BETRIEB, weitere } from "../appfelder";
  import AppFelder from "../teile/AppFelder.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";

  const rest = $derived(weitere(einstellungen.felder));
</script>

<AppRahmen seite="betrieb" app>
  {#each BETRIEB as g (g.name)}
    <section><h3>{g.name}</h3><AppFelder felder={g.felder} /></section>
  {/each}
  {#if rest.length}<section><h3>Weitere</h3><AppFelder felder={rest} /></section>{/if}
</AppRahmen>
