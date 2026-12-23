<script lang="ts">
  // Stand der Arbeit oben im Kartendetail (HELF-582): was fertig ist, was fehlt, der Fortschritt der Checkliste, wer ihn
  // wann schrieb. Der Stift öffnet die beiden Felder an Ort und Stelle; Strg und Enter speichert, Escape verwirft.
  import { tick } from "svelte";
  import { standSchreiben } from "../daten/anwendung/karten.svelte";
  import { wann } from "../daten/format";
  import { konto } from "../daten/stand.svelte";
  import type { Karte } from "../modell";
  import { enter } from "../teile/taste";

  let { karte: k, schreiben }: { karte: Karte; schreiben: boolean } = $props();

  /** wie im Server (STAND_LAENGE) */
  const LAENGE = 300;
  const s = $derived(k.stand);
  const punkte = $derived(k.checkliste.filter((p) => p.erledigt).length);
  let offen = $state(false);
  let fertig = $state("");
  let fehlt = $state("");
  let feld = $state<HTMLTextAreaElement>();

  async function oeffnen(): Promise<void> {
    fertig = s?.fertig ?? "";
    fehlt = s?.fehlt ?? "";
    offen = true;
    await tick();
    feld?.focus();
  }
  async function speichern(): Promise<void> {
    if (await standSchreiben(k.id, fertig, fehlt)) offen = false;
  }
  function taste(e: KeyboardEvent): void {
    if (e.key === "Escape" && !e.isComposing) { e.preventDefault(); e.stopPropagation(); offen = false; }
    if (enter(e) && (e.ctrlKey || e.metaKey)) { e.preventDefault(); void speichern(); }
  }
</script>

{#if offen}
  <section class="pw-stand" aria-label="Stand ändern">
    <label class="standzeile"><i class="fa-solid fa-circle-check fertig"></i><b>Fertig</b>
      <textarea name="stand-fertig" class="eingabe" rows="2" maxlength={LAENGE} bind:this={feld} bind:value={fertig} onkeydown={taste}></textarea></label>
    <label class="standzeile"><i class="fa-solid fa-circle-half-stroke fehlt"></i><b>Fehlt</b>
      <textarea name="stand-fehlt" class="eingabe" rows="2" maxlength={LAENGE} bind:value={fehlt} onkeydown={taste}></textarea></label>
    <div class="knoepfe"><button class="knopf haupt klein" onclick={speichern}>Speichern</button>
      <button class="knopf ohne klein" onclick={() => (offen = false)}>Abbrechen</button></div>
  </section>
{:else if s}
  <section class="pw-stand" aria-label="Stand">
    {#if s.fertig}<div class="standzeile"><i class="fa-solid fa-circle-check fertig"></i><b>Fertig</b><span>{s.fertig}</span></div>{/if}
    {#if s.fehlt}<div class="standzeile"><i class="fa-solid fa-circle-half-stroke fehlt"></i><b>Fehlt</b><span>{s.fehlt}</span></div>{/if}
    <div class="fusszeile">
      {#if k.checkliste.length}
        <span class="pw-fortschritt" title="{punkte} von {k.checkliste.length} Punkten erledigt"><span style="width: {(100 * punkte) / k.checkliste.length}%"></span></span>
        <span class="zahl">{punkte}/{k.checkliste.length}</span>
      {/if}
      <span>{konto(s.von).name}, {wann(s.zeit)}</span>
      {#if schreiben}<button class="knopf ohne symbol klein" title="Stand ändern" aria-label="Stand ändern" onclick={oeffnen}><i class="fa-solid fa-pen"></i></button>{/if}
    </div>
  </section>
{:else if schreiben}
  <button class="knopf ohne klein pw-stand-neu" title="Was ist fertig, was fehlt? Steht dann auch auf der Karte im Board" onclick={oeffnen}>
    <i class="fa-solid fa-pen"></i>Stand schreiben</button>
{/if}
