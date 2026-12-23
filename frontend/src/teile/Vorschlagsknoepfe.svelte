<script lang="ts">
  // Entscheiden über einen Vorschlag (HELF-582): Annehmen, Später, Verwerfen; aus Später und Verworfen auch zurück nach
  // Offen. Jede Entscheidung geht sofort und lässt sich in der Meldung rückgängig machen; gelöscht wird nichts.
  import { darf } from "../daten/abfragen";
  import { entscheiden } from "../daten/anwendung/karten.svelte";
  import type { Board, Entscheidung, Karte } from "../modell";

  let { karte: k, board, telefon = false, betont = false }: { karte: Karte; board: Board; telefon?: boolean; betont?: boolean } = $props();

  const jetzt = $derived(k.vorschlag?.entscheidung ?? "offen");
  const ANDERE: [Entscheidung, string, string, string][] = [
    ["offen", "Zurück", "fa-rotate-left", "Wieder zu den offenen Vorschlägen"],
    ["spaeter", "Später", "fa-clock", "Auf Später legen: steht dann im Reiter Später"],
    ["verworfen", "Verwerfen", "fa-xmark", "Verwerfen: steht dann im Reiter Verworfen, nichts wird gelöscht"],
  ];
  /** offen: Später und Verwerfen; sonst zuerst Zurück, dann was es nicht schon ist */
  const andere = $derived(ANDERE.filter(([id]) => id !== jetzt && !(jetzt === "verworfen" && id === "spaeter")));
  const ziel = $derived(board.spalten.find((s) => !s.erledigt)?.name ?? "");
</script>

<div class="pw-vorschlag-entscheiden" class:telefon>
  <button class="knopf" class:klein={!telefon} class:haupt={betont} disabled={!darf(board, "karten.verschieben")}
          title="Annehmen: die Karte kommt nach {ziel} in {board.name}" onclick={() => entscheiden(k.id, "angenommen")}>
    <i class="fa-solid fa-check"></i>Annehmen</button>
  {#each andere as [id, name, symbol, titel] (id)}
    <button class="knopf" class:klein={!telefon} class:symbol={telefon} disabled={!darf(board, "karten.bearbeiten")} title={titel} aria-label={name}
            onclick={() => entscheiden(k.id, id)}>{#if telefon}<i class="fa-solid {symbol}"></i>{:else}{name}{/if}</button>
  {/each}
</div>
