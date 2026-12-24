<script lang="ts">
  // Labels & Felder: womit sich die Karten dieses Boards auszeichnen lassen.
  import type { Board } from "../../../modell";
  import BoardRahmen from "../teile/BoardRahmen.svelte";
  import Felder from "./Felder.svelte";
  import Labels from "./Labels.svelte";

  let { board }: { board: Board } = $props();
</script>

<BoardRahmen {board} seite="karten">
  <section><h3>Labels</h3><Labels {board} /></section>
  <section><h3>Eigene Felder</h3><Felder {board} /></section>
</BoardRahmen>
