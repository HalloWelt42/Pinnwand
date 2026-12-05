<script lang="ts">
  // Läuft gerade (HELF-339): wer in deinen Boards gerade woran arbeitet, mit jeder laufenden Uhr außer deiner eigenen
  // (die steht darüber). Uhren eines App-Zugangs nennen ihre Sitzung; ist sie beendet, steht die Uhr als verwaist da und
  // lässt sich bis zur letzten Aktivität der Sitzung buchen (wer Zeiten anderer bearbeiten darf oder die Uhr selbst hat).
  import { darf, kartenName, kartenNummer, sitzungSek } from "../../daten/abfragen";
  import { verwaistBuchen } from "../../daten/anwendung/timer.svelte";
  import { dauer, uhrzeit, wann } from "../../daten/format";
  import { ICH } from "../../daten/ich";
  import { board, konto } from "../../daten/stand.svelte";
  import Person from "../../board/Person.svelte";
  import type { Timer } from "../../modell";
  import { boardPfad } from "../../weg.svelte";
  import BoardMarke from "./BoardMarke.svelte";

  let { uhren, gesperrt = false }: { uhren: Timer[]; gesperrt?: boolean } = $props();
</script>

<section class="pw-uebersicht-gruppe" aria-label="Läuft gerade">
  <h2 title="Laufende Uhren in deinen Boards, außer deiner eigenen"><i class="fa-solid fa-person-digging"></i>Läuft gerade<span
    class="zaehler">{uhren.length}</span></h2>
  {#each uhren as t (t.id)}
    {@const k = kartenName(t.karte)}
    {@const b = board(t.board)}
    {@const wer = konto(t.konto)}
    <div class="pw-uebersicht-zeile pw-laeuft-zeile" class:verwaist={!!t.verwaist}>
      <Person id={t.konto} gross />
      <div class="inhalt">
        <a class="titel" href={boardPfad(b.kuerzel, kartenNummer(k))}><span class="pw-schluessel">{k.schluessel}</span> {k.titel}</a>
        <div class="angaben">
          <BoardMarke board={b} />
          <span class="pw-angabe" title={wer.app ? "App-Zugang" : "Person"}>{wer.name}</span>
          {#if t.sitzung}
            <span class="pw-angabe pw-laeuft-sitzung" title="Sitzung {t.sitzung.id}"><i class="fa-solid fa-terminal"></i>{t.sitzung.name || "Sitzung ohne Titel"}</span>
          {:else if wer.app}
            <span class="pw-angabe" title="Gestartet ohne Sitzung, etwa durch Verschieben von Hand"><i class="fa-solid fa-terminal"></i>ohne Sitzung</span>
          {/if}
          <span class="pw-angabe" title="Läuft seit"><i class="fa-regular fa-clock"></i>seit {wann(t.seit!)}</span>
        </div>
      </div>
      <div class="rechts">
        {#if t.verwaist}
          <span class="zustand wartet" title="Die Sitzung ist beendet; zuletzt aktiv {uhrzeit(t.verwaist)}">verwaist</span>
          <button class="knopf klein" disabled={gesperrt || !(t.konto === ICH || darf(b, "zeit.andere.bearbeiten"))}
                  title="Bis {uhrzeit(t.verwaist)} buchen (letzte Aktivität der Sitzung) und die Uhr beenden"
                  onclick={() => verwaistBuchen(t.id)}><i class="fa-solid fa-stopwatch"></i>Bis {uhrzeit(t.verwaist)} buchen</button>
        {:else}
          <span class="pw-angabe flaeche pw-laeuft-dauer" title="Läuft seit {uhrzeit(t.seit!)}"><span class="punkt lebt"></span>{dauer(sitzungSek(t))}</span>
        {/if}
      </div>
    </div>
  {/each}
</section>
