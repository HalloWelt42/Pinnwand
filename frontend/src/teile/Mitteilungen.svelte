<script lang="ts">
  // Mitteilungen aufs Telefon: dieses Gerät ein- und ausschalten (oder warum es nicht geht), die eingerichteten Geräte
  // zum Entfernen und die Testmitteilung. Am Rechner und am Telefon derselbe Baustein.
  import { push } from "appkern-oberflaeche";
  import {
    geraetEntfernen, geraeteLaden, mitteilungenAusschalten, mitteilungenErlauben, mitteilungenHindernis, mitteilungsgeraete, testmitteilung,
  } from "../daten/anwendung/mitteilungen.svelte";
  import { wann } from "../daten/format";

  let { nurDieses = false }: {
    /** nur dieses Gerät, ohne die Liste der anderen (Telefon) */
    nurDieses?: boolean;
  } = $props();

  const hindernis = mitteilungenHindernis();
  const geraete = $derived(mitteilungsgeraete.liste ?? []);
  let unterwegs = $state(false);
  $effect(() => { void geraeteLaden(); });

  async function tun(was: () => Promise<void>): Promise<void> {
    unterwegs = true;
    await was();
    unterwegs = false;
  }
</script>

<div class="pw-mitteilungen">
  <div class="geraet">
    <span class="name">{#if nurDieses}Mitteilungen{:else}<i class="fa-solid fa-bell"></i>Dieses Gerät{/if}</span>
    {#if hindernis}<span class="grund">{hindernis}</span>{:else}
      <button class="schalter" class:an={!!push.an} role="switch" aria-checked={!!push.an} aria-label="Mitteilungen auf diesem Gerät"
              disabled={unterwegs || push.an === null} onclick={() => tun(push.an ? mitteilungenAusschalten : mitteilungenErlauben)}></button>{/if}
  </div>
  {#each nurDieses ? [] : geraete as g (g.id)}
    <div class="geraet">
      <span class="name"><i class="fa-solid fa-mobile-screen"></i>{g.name}</span>
      <span class="seit" title="Eingerichtet {wann(g.angelegt)}">{g.zuletzt ? `zuletzt ${wann(g.zuletzt)}` : `seit ${wann(g.angelegt)}`}</span>
      <button class="knopf ohne symbol klein" title="{g.name} entfernen: bekommt dann keine Mitteilungen mehr" aria-label="{g.name} entfernen"
              onclick={() => geraetEntfernen(g)}><i class="fa-solid fa-xmark"></i></button>
    </div>
  {/each}
  <button class="knopf" disabled={!geraete.length || unterwegs} onclick={() => tun(testmitteilung)}
          title={geraete.length ? "An alle deine Geräte mit Mitteilungen" : "Erst, wenn ein Gerät Mitteilungen erlaubt"}>
    <i class="fa-solid fa-paper-plane"></i>Testmitteilung</button>
</div>
