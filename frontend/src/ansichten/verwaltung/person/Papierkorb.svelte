<script lang="ts">
  // Papierkorb der App: gelöschte Boards mit allem, was daran hing (Spalten, Karten, Verknüpfungen, Ordner), soweit du
  // sie wiederherstellen darfst (Recht "Board verwalten" im gelöschten Board). Wiederherstellen bringt das Board zurück,
  // auch in die Ordner, in denen es lag; endgültig entfernen fragt vorher und gibt sein Kürzel frei. Karten und Spalten
  // liegen im Papierkorb ihres Boards.
  import { boardsImPapierkorb } from "../../../daten/abfragen";
  import { entfernen, rechtZumWiederherstellen, wiederherstellen } from "../../../daten/anwendung/papierkorb.svelte";
  import { ICH } from "../../../daten/ich";
  import { wann } from "../../../daten/format";
  import { konto, stand } from "../../../daten/stand.svelte";
  import type { Geloescht } from "../../../modell";
  import { hatRecht } from "../../../regeln/board";
  import AppRahmen from "../teile/AppRahmen.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";

  function darf(e: Geloescht, recht: string): boolean {
    return !!e.inhalt && hatRecht(e.inhalt.board, recht, ICH, stand.moduleDa);
  }

  const liste = $derived(boardsImPapierkorb().filter((e) => darf(e, rechtZumWiederherstellen(e))));
  let frage = $state("");
  const karten = (n: number) => `${n} ${n === 1 ? "Karte" : "Karten"}`;
</script>

<AppRahmen seite="papierkorb">
  <div class="pw-e-liste">
    {#each liste as e (e.id)}
      {@const b = e.inhalt!.board}
      <div class="pw-e-reihe papierkorb">
        <span class="name"><span class="pw-farbpunkt" data-farbe={b.farbe}></span><span class="wort">{b.name}</span></span>
        <span class="neben">{karten(e.karten.length)}</span>
        <span class="neben" title="Gelöscht von {konto(e.von).name}">{konto(e.von).name}, {wann(e.am)}</span>
        <span class="tasten">
          <button class="knopf ohne klein" onclick={() => wiederherstellen(e.id)}><i class="fa-solid fa-rotate-left"></i>Wiederherstellen</button>
          {#if darf(e, "papierkorb.leeren")}
            <button class="knopf ohne symbol klein gefahr" title="Endgültig entfernen" aria-label="{b.name} endgültig entfernen" onclick={() => (frage = e.id)}>
              <i class="fa-solid fa-trash-can"></i></button>
          {/if}
        </span>
      </div>
      {#if frage === e.id}
        <Loeschfrage frage="{b.name} endgültig entfernen?" knopf="Endgültig entfernen" bestaetigen={() => { entfernen([e.id]); frage = ""; }} abbrechen={() => (frage = "")}>
          Das Board mit {karten(e.karten.length)} ist danach weg und lässt sich nicht zurückholen; sein Kürzel {b.kuerzel} wird wieder frei.</Loeschfrage>
      {/if}
    {:else}
      <p class="leise">Der Papierkorb ist leer.</p>
    {/each}
  </div>
</AppRahmen>
