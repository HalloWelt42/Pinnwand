<script lang="ts">
  // Einstellungen eines Boards (/board/<kürzel>/einstellungen/<thema>). Jede Änderung läuft über einen Anwendungsfall,
  // gilt sofort für alle Mitglieder und kommt mit Rückgängig; einen Speichern-Knopf gibt es nicht.
  import type { Component } from "svelte";
  import { board } from "../../daten/stand.svelte";
  import type { Board } from "../../modell";
  import Allgemein from "./board/Allgemein.svelte";
  import Karten from "./board/Karten.svelte";
  import Module from "./board/Module.svelte";
  import Personen from "./board/Personen.svelte";
  import Spalten from "./board/Spalten.svelte";
  import type { Thema } from "./daten";

  let { boardId, thema }: { boardId: string; thema: Thema } = $props();

  const SEITEN: Record<string, Component<{ board: Board }>> = {
    allgemein: Allgemein, spalten: Spalten, karten: Karten, module: Module, personen: Personen,
  };
  const Seite = $derived(SEITEN[thema.id]);
</script>

{#key boardId}<Seite board={board(boardId)} />{/key}
