<script lang="ts">
  // Einstellungen (/einstellungen/<thema>): deine eigenen (Allgemein, Hinweise) und die der ganzen Pinnwand (Boards,
  // Personen, Verbindungen, Betrieb). Was für ein Board gilt, steht in den Einstellungen des Boards.
  import type { Component } from "svelte";
  import Allgemein from "./person/Allgemein.svelte";
  import Betrieb from "./person/Betrieb.svelte";
  import Boards from "./person/Boards.svelte";
  import Hinweise from "./person/Hinweise.svelte";
  import Ordner from "./person/Ordner.svelte";
  import Papierkorb from "./person/Papierkorb.svelte";
  import Personen from "./person/Personen.svelte";
  import Verbindungen from "./person/Verbindungen.svelte";

  let { seite }: { seite: string } = $props();

  const SEITEN: Record<string, Component> = {
    allgemein: Allgemein, hinweise: Hinweise, boards: Boards, ordner: Ordner, papierkorb: Papierkorb, personen: Personen,
    verbindungen: Verbindungen, betrieb: Betrieb,
  };
  const Seite = $derived(SEITEN[seite]);
</script>

<Seite />
