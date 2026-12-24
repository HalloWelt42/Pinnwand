<script lang="ts">
  // Personen des Boards: Mitglieder mit ihrer Rolle, darunter, was die Rollen dürfen. Einladen öffnet sich aus dem Kopf.
  import type { Board } from "../../../modell";
  import BoardRahmen from "../teile/BoardRahmen.svelte";
  import Einladen from "./Einladen.svelte";
  import Mitglieder from "./Mitglieder.svelte";
  import Rollen from "./Rollen.svelte";

  let { board }: { board: Board } = $props();
  let einladen = $state(false);
</script>

<BoardRahmen {board} seite="personen" recht="mitglieder.verwalten">
  {#snippet knoepfe()}<button class="knopf klein" aria-expanded={einladen} onclick={() => (einladen = !einladen)}><i class="fa-solid fa-user-plus"></i>Einladen</button>{/snippet}
  {#if einladen}<Einladen {board} fertig={() => (einladen = false)} />{/if}
  <section><Mitglieder {board} /></section>
  <section><h3>Rollen</h3><Rollen {board} /></section>
</BoardRahmen>
