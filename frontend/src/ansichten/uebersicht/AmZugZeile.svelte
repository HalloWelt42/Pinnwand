<script lang="ts">
  // Eine Karte unter "Am Zug" in Heute (HELF-339): links die Art (Prüfen oder Frage), dann Schlüssel, Titel, Board und
  // seit wann sie wartet; rechts die eine Handlung, die den Zug beendet. Prüfen nimmt ab (nach Erledigt, wie das Abhaken),
  // Frage öffnet die Karte zum Antworten. Ohne Verbindung ist Abnehmen gesperrt.
  import { kartenNummer, type AmZugEintrag } from "../../daten/abfragen";
  import { erledigen } from "../../daten/anwendung/karten.svelte";
  import { wann } from "../../daten/format";
  import { boardPfad } from "../../weg.svelte";
  import BoardMarke from "./BoardMarke.svelte";

  let { eintrag, gesperrt = false }: { eintrag: AmZugEintrag; gesperrt?: boolean } = $props();

  const k = $derived(eintrag.karte);
  const b = $derived(eintrag.board);
  const pfad = $derived(boardPfad(b.kuerzel, kartenNummer(k)));
  const ziel = $derived(b.spalten.find((s) => s.erledigt)?.name ?? "Erledigt");
  const pruefen = $derived(eintrag.zug.art === "pruefen");
</script>

<div class="pw-uebersicht-zeile pw-amzug-zeile">
  <span class="pw-amzug-art" class:frage={!pruefen}>
    <i class="fa-solid {pruefen ? 'fa-magnifying-glass' : 'fa-comment-dots'}"></i>{pruefen ? "Prüfen" : "Frage"}</span>
  <div class="inhalt">
    <a class="titel" href={pfad}><span class="pw-schluessel">{k.schluessel}</span> {k.titel}</a>
    <div class="angaben">
      <BoardMarke board={b} />
      <span class="pw-angabe" title={pruefen ? "Seit dem Verschieben zur Prüfung" : "Seit der Frage"}><i class="fa-regular fa-clock"></i>{wann(eintrag.zug.seit)}</span>
    </div>
  </div>
  <div class="rechts">
    {#if pruefen}
      <button class="knopf klein" disabled={gesperrt} title="Abnehmen: nach {ziel} in {b.name}" onclick={() => erledigen(k.id)}>
        <i class="fa-solid fa-check"></i>Abnehmen</button>
    {:else}
      <a class="knopf klein" href={pfad} title="Karte öffnen und antworten"><i class="fa-solid fa-reply"></i>Antworten</a>
    {/if}
  </div>
</div>
