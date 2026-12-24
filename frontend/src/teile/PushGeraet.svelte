<script lang="ts">
  // Band am Telefon über den Hinweisen, solange dieses Gerät keine Mitteilungen bekommt: erlauben, oder warum es nicht
  // geht. Dauerhaft ein- und ausschalten lässt es sich in den Einstellungen (teile/Mitteilungen.svelte).
  import { push } from "appkern-oberflaeche";
  import { mitteilungenErlauben, mitteilungenHindernis } from "../daten/anwendung/mitteilungen.svelte";

  const hindernis = mitteilungenHindernis();
  let unterwegs = $state(false);

  async function erlauben(): Promise<void> {
    unterwegs = true;
    await mitteilungenErlauben();
    unterwegs = false;
  }
</script>

<div class="pw-push-geraet">
  {#if hindernis}
    <i class="fa-solid fa-circle-info"></i><span>{hindernis}</span>
  {:else}
    <i class="fa-solid fa-bell"></i><span>Auf diesem Gerät kommen Hinweise noch nicht als Mitteilung an.</span>
    <button class="knopf haupt klein" disabled={unterwegs || push.an === null} onclick={erlauben}><i class="fa-solid fa-bell"></i>Mitteilungen erlauben</button>
  {/if}
</div>
