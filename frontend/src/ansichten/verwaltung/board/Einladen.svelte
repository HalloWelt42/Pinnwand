<script lang="ts">
  // In dieses Board einladen: Person aus den Vorschlägen oder per Kontoname der Kellerwolke, dazu die Rolle.
  import { kellerwolkePersonen } from "../../../daten/abfragen";
  import { einladen } from "../../../daten/anwendung/boards.svelte";
  import type { Board, KellerwolkePerson } from "../../../modell";
  import Einladungsperson from "../teile/Einladungsperson.svelte";
  import Zeile from "../teile/Zeile.svelte";

  let { board, fertig }: { board: Board; fertig: () => void } = $props();

  let person = $state<KellerwolkePerson | null>(null);
  let rolle = $state("mitglied");
  async function los(): Promise<void> {
    if (person && (await einladen(board.id, person, rolle))) fertig();
  }
</script>

<div class="pw-e-innen frei">
  <Zeile name="Person"><Einladungsperson bind:person kandidaten={kellerwolkePersonen()}
    ausser={board.mitglieder.flatMap((m) => (m.konto ? [m.konto] : []))} /></Zeile>
  <Zeile name="Rolle">
    <select name="rolle" class="eingabe mittel" bind:value={rolle} aria-label="Rolle der eingeladenen Person">
      {#each board.rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
    </select>
    <button class="knopf" disabled={!person} onclick={los}><i class="fa-solid fa-paper-plane"></i>Einladen</button></Zeile>
</div>
