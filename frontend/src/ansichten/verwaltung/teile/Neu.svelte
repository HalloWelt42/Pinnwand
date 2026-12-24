<script lang="ts">
  // Etwas Neues anlegen (Spalte, Label, Feld, Rolle, Ordner): erst nur ein Knopf, ein Klick öffnet daneben das Feld für
  // den Namen. Alles Weitere stellt man danach in der neuen Zeile ein. Enter legt an, Escape schließt.
  import type { Snippet } from "svelte";
  import { enter } from "../../../teile/taste";

  let { was, pruefen = () => "", anlegen, children }: {
    /** wie es heißt: "Spalte" */
    was: string;
    /** Grund, warum der Name nicht geht; leer: er geht */
    pruefen?: (name: string) => string;
    anlegen: (name: string) => Promise<boolean>;
    /** weitere Wahl hinter dem Namen (etwa die Rechte einer Rolle) */
    children?: Snippet;
  } = $props();

  let offen = $state(false);
  let name = $state("");
  const fehler = $derived(name.trim() ? pruefen(name) : "");
  const fokus = (feld: HTMLInputElement) => feld.focus();

  function schliessen(): void {
    offen = false;
    name = "";
  }
  async function los(): Promise<void> {
    if (name.trim() && !fehler && (await anlegen(name))) schliessen();
  }
</script>

<div class="pw-e-neu">
  {#if offen}
    <input name="neuer-name" class="eingabe" bind:value={name} use:fokus placeholder="Name" aria-label="Name: {was}" aria-invalid={!!fehler}
           onkeydown={(e) => { if (enter(e)) void los(); if (e.key === "Escape") schliessen(); }} />
    {@render children?.()}
    <button type="button" class="knopf" disabled={!name.trim() || !!fehler} onclick={los}><i class="fa-solid fa-check"></i>Anlegen</button>
    <button type="button" class="knopf ohne symbol" title="Abbrechen" aria-label="Abbrechen" onclick={schliessen}><i class="fa-solid fa-xmark"></i></button>
    {#if fehler}<span class="pw-e-fehler" role="alert">{fehler}</span>{/if}
  {:else}
    <button type="button" class="knopf ohne buendig" onclick={() => (offen = true)}><i class="fa-solid fa-plus"></i>{was}</button>
  {/if}
</div>
