<script lang="ts">
  // Welche Hinweise auf welchem Weg kommen: je Art eine Zeile, je Weg, den diese Pinnwand anbietet, ein Schalter. Gilt
  // am Konto, auf allen Geräten; am Rechner und am Telefon dieselbe Tafel.
  import { artenDa, hinweisWegSetzen, wegAn, wegeDa } from "../daten/anwendung/hinweise.svelte";

  const arten = $derived(artenDa());
  const wege = $derived(wegeDa());
</script>

<div class="pw-hinweiswege" style="--wege: {wege.length}">
  <div class="wege"><span></span>{#each wege as w (w.id)}<span class="weg" title={w.text}>{w.kurz}</span>{/each}</div>
  {#each arten as a (a.art)}
    <div class="art">
      <span class="name" title={a.text}><i class="fa-solid {a.symbol}"></i>{a.name}</span>
      {#each wege as w (w.id)}
        {@const an = wegAn(a.art, w.id)}
        <span class="weg"><button class="schalter" class:an role="switch" aria-checked={an} aria-label="{a.name}: {w.name}"
                                  onclick={() => hinweisWegSetzen(a.art, w.id, !an)}></button></span>
      {/each}
    </div>
  {/each}
</div>
