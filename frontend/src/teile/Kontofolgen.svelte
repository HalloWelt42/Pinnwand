<script lang="ts">
  // Folgen vor dem Zurücksetzen oder Löschen eines Kontos (HELF-339), aus derselben Rechnung des Servers wie die Tat:
  // welche Boards mit wie vielen Karten gehen, aus welchen das Konto ausgetragen wird (wer den Besitz übernimmt, an
  // welchen offenen Karten die Zuständigkeit wegfällt), was ihm allein gehört und ob sein Zugang zur App geht. Steht in
  // der Rückfrage (Endgueltig) über dem Feld zum Eintippen.
  import { kontoFolgen } from "../daten/anwendung/personen.svelte";
  import { dauer } from "../daten/format";
  import type { Kennung, Kontofolgen } from "../modell";

  let { konto, loeschen, du = false }: { konto: Kennung; loeschen: boolean; du?: boolean } = $props();

  let folgen = $state<Kontofolgen | null>(null);
  let fehler = $state("");
  $effect(() => {
    folgen = null;
    fehler = "";
    kontoFolgen(konto, loeschen).then((f) => (folgen = f), (e: Error) => (fehler = e.message || "Die Folgen ließen sich nicht lesen"));
  });

  const zahl = (n: number, eins: string, viele: string) => `${n} ${n === 1 ? eins : viele}`;
  const wer = $derived(du ? "du" : (folgen?.name ?? ""));
</script>

{#if fehler}
  <p class="pw-kontofolgen-fehler" role="alert"><i class="fa-solid fa-triangle-exclamation"></i>{fehler}. Ohne Vorschau lieber abbrechen.</p>
{:else if !folgen}
  <p class="schwach">Liest, was geschehen würde ...</p>
{:else}
  <div class="pw-kontofolgen">
    {#if folgen.boardsWeg.length}
      <div class="teil"><b><i class="fa-solid fa-trash-can"></i>{zahl(folgen.boardsWeg.length, "Board geht", "Boards gehen")} ganz</b>
        <span class="schwach">Außer {du ? "dir" : wer} hat sich dort niemand angemeldet; Karten, Serien, Termine und offene Einladungen gehen mit.</span>
        <ul>{#each folgen.boardsWeg as b (b.id)}<li><span class="pw-schluessel">{b.kuerzel}</span> {b.name}, {zahl(b.karten, "Karte", "Karten")}</li>{/each}</ul></div>
    {/if}
    {#if folgen.boardsRaus.length}
      <div class="teil"><b><i class="fa-solid fa-right-from-bracket"></i>Ausgetragen aus {zahl(folgen.boardsRaus.length, "Board", "Boards")}</b>
        <span class="schwach">Die Boards bleiben für die anderen.</span>
        <ul>{#each folgen.boardsRaus as b (b.id)}
          <li><span class="pw-schluessel">{b.kuerzel}</span> {b.name}{#if b.besitzAn}, Besitz geht an {b.besitzAn}{/if}{#if b.frei.length},
            nicht mehr zuständig für {b.frei.join(", ")}{/if}</li>{/each}</ul></div>
    {/if}
    {#if folgen.eigenes.length}
      <div class="teil"><b><i class="fa-solid fa-box-archive"></i>Geht ganz</b>
        <ul>{#each folgen.eigenes as p (p.was)}<li>{p.anzahl} {p.was}{p.was.startsWith("Zeiteintr") && folgen.sekunden ? ` (${dauer(folgen.sekunden)} gebucht)` : ""}</li>{/each}</ul></div>
    {/if}
    {#if !folgen.boardsWeg.length && !folgen.boardsRaus.length && !folgen.eigenes.length}
      <div class="teil"><span class="schwach">{du ? "Du hast" : `${wer} hat`} weder Boards noch eigene Einträge; nur das Konto selbst ist betroffen.</span></div>
    {/if}
    {#if folgen.zugangEntzogen}
      <div class="teil"><b><i class="fa-solid fa-door-closed"></i>Zugang zur App geht</b>
        <span class="schwach">{folgen.zugangEntzogen} darf sich erst nach einer neuen Einladung wieder anmelden.</span></div>
    {/if}
  </div>
{/if}
