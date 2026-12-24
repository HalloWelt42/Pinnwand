<script lang="ts">
  // Module des Boards: je Modul, das diese Version anbietet, eine Zeile mit Schalter; ausführlich steht jedes in der
  // Hilfe. Abschalten blendet ein Modul in Board, Karten und Rollen aus; seine Daten bleiben und sind beim Einschalten
  // wieder da. Fehlt einer Anbindung die Verbindung, sagt es ihre Zeile. Schalten über den Anwendungsfall.
  import { MODULE } from "../../../anzeige";
  import { modulSchalten } from "../../../daten/anwendung/boards.svelte";
  import { stand } from "../../../daten/stand.svelte";
  import type { Board, ModulKennung } from "../../../modell";
  import BoardRahmen from "../teile/BoardRahmen.svelte";

  let { board }: { board: Board } = $props();

  const GRUPPEN = [["fach", ""], ["anbindung", "Anbindungen"]] as const;
  const angeboten = (art: string) => MODULE.filter((m) => m.art === art && stand.moduleDa.includes(m.id));

  /** Verbindung, die einer Anbindung noch fehlt, damit sie wirkt; leer: alles da */
  function fehlt(id: ModulKennung): string {
    if (id === "ki" && !stand.kiBereit) return "Leitstelle";
    if (id === "transkripte" && !stand.transkriptionAdresse) return "Transkription";
    if (id === "vorlesen" && !stand.vorlesenAdresse) return "Vertonung";
    return "";
  }
</script>

<BoardRahmen {board} seite="module">
{#each GRUPPEN.filter(([art]) => angeboten(art).length) as [art, titel] (art)}
  <section>
    {#if titel}<h3>{titel}</h3>{/if}
    <div class="pw-e-liste">
      {#each angeboten(art) as m (m.id)}
        {@const an = !!board.module[m.id]}
        <div class="pw-e-reihe modul">
          <span class="name" title={m.text}><i class="fa-solid {m.symbol}"></i><span class="wort">{m.name}</span></span>
          <span class="neben">{#if fehlt(m.id)}<a class="warnung" href="/einstellungen/verbindungen">{fehlt(m.id)} nicht eingerichtet</a>{:else}{m.kurz}{/if}</span>
          <button class="schalter" class:an role="switch" aria-checked={an} aria-label="Modul {m.name}" onclick={() => modulSchalten(board.id, m.id, !an)}></button>
        </div>
      {/each}
    </div>
  </section>
{/each}
</BoardRahmen>
