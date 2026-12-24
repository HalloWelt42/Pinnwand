<script lang="ts">
  // Was die Rollen dürfen: je Recht eine Zeile, je Rolle eine Spalte; ein Klick wirkt sofort für alle Mitglieder mit der
  // Rolle. Gezeigt werden die Rechte des Kerns und der eingeschalteten Module; Rechte abgeschalteter Module bleiben
  // gespeichert und stehen beim Einschalten wieder da. Besitzer behalten "Board verwalten" und "Mitglieder verwalten",
  // damit immer jemand das Board führen kann. Der Name einer Rolle öffnet sie: umbenennen, die eigenen auch löschen.
  import {
    BESITZER_FEST, rechtSetzen, rolleAnlegen, rolleLoeschen, rolleUmbenennen, rolleVergeben,
  } from "../../../daten/anwendung/boards.svelte";
  import { RECHTE } from "../../../daten/konstanten";
  import { stand } from "../../../daten/stand.svelte";
  import type { Board, Rolle } from "../../../modell";
  import { modulAn } from "../../../regeln/board";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Neu from "../teile/Neu.svelte";
  import Zeile from "../teile/Zeile.svelte";

  let { board }: { board: Board } = $props();

  const rechte = $derived(RECHTE.filter((r) => r.modul === "kern" || modulAn(board, r.modul, stand.moduleDa)));
  const fest = (rolle: Rolle, recht: string) => rolle.id === "besitzer" && BESITZER_FEST.includes(recht);

  let offen = $state<string | null>(null);
  const rolle = $derived(board.rollen.find((r) => r.id === offen));
  const leute = $derived(board.mitglieder.filter((m) => m.rolle === offen).length);
  let loeschen = $state(false);
  let ersatz = $state("mitglied");
  function umschalten(id: string): void {
    offen = offen === id ? null : id;
    loeschen = false;
    ersatz = "mitglied";
  }

  async function umbenennen(r: Rolle, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (feld.value.trim() === r.name || !(await rolleUmbenennen(board.id, r.id, feld.value))) feld.value = r.name;
  }
  async function loeschenBestaetigen(r: Rolle): Promise<void> {
    if (await rolleLoeschen(board.id, r.id, ersatz)) umschalten(r.id);
  }
  function pruefen(name: string): string {
    const doppelt = rolleVergeben(board, name);
    return doppelt ? `Die Rolle ${doppelt} gibt es schon.` : "";
  }
  let kopie = $state("mitglied");
</script>

<div class="pw-e-liste pw-e-rollen" style="--rollen: {board.rollen.length}">
  <div class="pw-e-reihe rechte spk"><span></span>
    {#each board.rollen as r (r.id)}
      <button type="button" class="pw-e-rolle" class:an={offen === r.id} aria-expanded={offen === r.id} title="{r.name} bearbeiten" onclick={() => umschalten(r.id)}>{r.name}</button>
    {/each}
  </div>
  {#if rolle}
    <div class="pw-e-innen frei">
      {#key rolle.id}<Zeile name="Name"><input name="rollenname" class="eingabe" value={rolle.name} aria-label="Name der Rolle {rolle.name}" onchange={(e) => umbenennen(rolle, e)} />
        {#if rolle.vorgabe}<span class="zusatz">hat jedes Board</span>{/if}</Zeile>{/key}
      {#if !rolle.vorgabe}
        <div class="pw-e-knoepfe"><button class="knopf ohne klein gefahr" disabled={loeschen} onclick={() => (loeschen = true)}>
          <i class="fa-solid fa-trash-can"></i>Rolle löschen</button></div>
        {#if loeschen}
          <Loeschfrage frage="Rolle {rolle.name} löschen?" knopf="Rolle löschen" bestaetigen={() => loeschenBestaetigen(rolle)} abbrechen={() => (loeschen = false)}>
            {#if leute}{leute === 1 ? "Eine Person hat" : `${leute} Personen haben`} sie; neue Rolle dafür:
              <select name="ersatzrolle" class="eingabe mittel" bind:value={ersatz} aria-label="Neue Rolle für die Personen">
                {#each board.rollen.filter((x) => x.id !== rolle.id && x.id !== "besitzer") as x (x.id)}<option value={x.id}>{x.name}</option>{/each}
              </select>{:else}Niemand hat sie.{/if}</Loeschfrage>
        {/if}
      {/if}
    </div>
  {/if}
  {#each rechte as recht (recht.id)}
    <div class="pw-e-reihe rechte">
      <span class="recht" title={recht.erklaerung}>{recht.name}</span>
      {#each board.rollen as r (r.id)}
        {@const an = r.rechte.includes(recht.id)}
        <button type="button" class="pw-e-haken" class:an role="checkbox" aria-checked={an} aria-label="{r.name}: {recht.name}" disabled={fest(r, recht.id)}
                title={fest(r, recht.id) ? "Besitzer behalten das immer, damit jemand das Board führen kann" : `${r.name}: ${recht.name}`}
                onclick={() => rechtSetzen(board.id, r.id, recht.id, !an)}><i class="fa-solid {an ? 'fa-check' : 'fa-minus'}"></i></button>
      {/each}
    </div>
  {/each}
</div>
<Neu was="Rolle" {pruefen} anlegen={(name) => rolleAnlegen(board.id, name, kopie)}>
  <span class="zusatz">Rechte wie</span>
  <select name="rechte-von" class="eingabe mittel" bind:value={kopie} aria-label="Rechte übernehmen von">
    {#each board.rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
  </select>
</Neu>
