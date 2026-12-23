<script lang="ts">
  // Kommentare und Verlauf der Karte (M-61, M-64). Kommentare in einfachem Markdown, Erwähnungen mit @ hervorgehoben (der
  // volle Name im Hinweis). Enter sendet, Umschalt und Enter macht eine neue Zeile; das Feld leert sich erst, wenn der
  // Kommentar gespeichert ist. Neueste zuerst (HELF-50: nach unten in die Vergangenheit): das Feld für einen neuen
  // Kommentar steht oben, darunter der jüngste. Der Verlauf zeigt, was die Anwendungsfälle vermerkt haben, ebenso.
  // HELF-339: Commits sind der dritte Reiter (nur, wenn es an der Karte welche gibt oder man verknüpfen kann). Lange
  // Kommentare stehen eingeklappt (ab LANG_ZEILEN Zeilen) und klappen mit "Ganz lesen" auf; eigene klappen beim Bearbeiten auf.
  import { darf } from "../daten/abfragen";
  import { commitsDer } from "../daten/anwendung/commits.svelte";
  import { ganzeKarte } from "../daten/anwendung/ganzekarte.svelte";
  import Commits from "./Commits.svelte";
  import { kommentieren } from "../daten/anwendung/karten.svelte";
  import { kommentareText, liest, verlaufText, vorlesen, vorlesenDa } from "../daten/anwendung/vorlesen.svelte";
  import { ICH } from "../daten/ich";
  import { wann } from "../daten/format";
  import { konto } from "../daten/stand.svelte";
  import type { Board, Karte } from "../modell";
  import Person from "../board/Person.svelte";
  import Kommentarbilder from "../teile/Kommentarbilder.svelte";
  import KommentarAendern from "../teile/KommentarAendern.svelte";
  import KommentarKopieren from "../teile/KommentarKopieren.svelte";
  import { klickBearbeitet } from "../teile/klickBearbeitet";
  import MarkdownLeiste from "../teile/MarkdownLeiste.svelte";
  import { markdownHtml, markdownText, type MarkdownOptionen } from "../teile/markdown";
  import { verwerfbar } from "../teile/verwerfen";
  import { enter } from "../teile/taste";

  let { karte, board, optionen, schreiben, commits }: {
    karte: Karte; board: Board; optionen: MarkdownOptionen;
    /** darf die Karte bearbeiten (Commits verknüpfen und lösen) */
    schreiben: boolean;
    /** Reiter Commits anbieten */
    commits: boolean;
  } = $props();

  let reiter = $state<"kommentare" | "verlauf" | "commits">("kommentare");
  $effect(() => { if (reiter === "commits" && !commits) reiter = "kommentare"; });

  /** ab so vielen Zeilen steht ein Kommentar eingeklappt */
  const LANG_ZEILEN = 8;
  const zeilen = (text: string): number => text.split("\n").length;
  /** aufgeklappte lange Kommentare (Kennungen); gilt, solange die Karte offen ist */
  let ganz = $state<string[]>([]);
  let text = $state("");
  let eingabe = $state<HTMLTextAreaElement>();
  /** Kennung des eigenen Kommentars, der gerade bearbeitet wird (HELF-94) */
  let bearbeite = $state<string | null>(null);
  /** neueste zuerst; was im selben Augenblick geschah, in der Folge, in der es geschah, von hinten */
  // Kommentare und Verlauf holt die geöffnete Karte selbst (HELF-339); die Zahlen stehen schon im Stand
  const geladen = ganzeKarte(() => karte);
  const verlauf = $derived([...(geladen.ganz?.verlauf ?? [])].reverse().sort((a, b) => b.zeit.localeCompare(a.zeit)));
  /** Kommentare neueste zuerst, mit ihrer Stelle an der Karte (die Kennung des Vorlesens hängt daran) */
  const kommentare = $derived((geladen.ganz?.kommentare ?? []).map((c, i) => ({ c, i })).reverse());
  /** noch nicht da, aber es gibt welche: statt "Noch keine" steht "wird geladen" da */
  const laedt = $derived(!geladen.ganz && !geladen.fehler);

  /** das Feld leert sich sofort; lehnt der Server ab, steht der Text wieder da */
  async function senden(): Promise<void> {
    const t = text;
    text = "";
    if (!(await kommentieren(karte.id, t)) && !text) text = t;
  }

  function taste(e: KeyboardEvent): void {
    if (enter(e) && !e.shiftKey) {
      e.preventDefault();
      void senden();
    }
  }
</script>

<section class="pw-abschnitt">
  <div class="reiter pw-detail-reiter">
    <button class:aktiv={reiter === "kommentare"} onclick={() => (reiter = "kommentare")}><i class="fa-regular fa-comment"></i>Kommentare<span class="zaehler">{karte.kommentarzahl}</span></button>
    <button class:aktiv={reiter === "verlauf"} onclick={() => (reiter = "verlauf")}><i class="fa-solid fa-clock-rotate-left"></i>Verlauf<span class="zaehler">{karte.verlaufzahl}</span></button>
    {#if commits}
      <button class:aktiv={reiter === "commits"} onclick={() => (reiter = "commits")}><i class="fa-solid fa-code-commit"></i>Commits<span class="zaehler">{commitsDer(karte.id).length}</span></button>
    {/if}
    {#if vorlesenDa(board) && geladen.ganz && reiter !== "commits" && (reiter === "verlauf" ? karte.verlaufzahl : karte.kommentarzahl)}
      {@const voll = geladen.ganz}
      {@const kennung = `${reiter}-${karte.id}`}
      <button class="knopf ohne symbol klein pw-aktivitaet-vorlesen" aria-pressed={liest(kennung)}
              title={liest(kennung) ? "Vorlesen anhalten" : reiter === "verlauf" ? "Ganzen Verlauf vorlesen, neueste zuerst" : "Alle Kommentare vorlesen, neueste zuerst"}
              onclick={() => vorlesen(kennung, reiter === "verlauf" ? verlaufText(voll) : kommentareText(voll), board.id)}>
        <i class="fa-solid {liest(kennung) ? 'fa-stop' : 'fa-volume-high'}"></i></button>
    {/if}
  </div>
  {#if geladen.fehler && reiter !== "commits"}
    <div class="hinweis warnung"><i class="fa-solid fa-triangle-exclamation"></i><div>{geladen.fehler}</div></div>
  {/if}
  {#if reiter === "kommentare"}
    {#if darf(board, "kommentieren")}
      <div class="pw-kommentar"><Person id={ICH} />
        <div class="pw-kommentar-neu">
          <MarkdownLeiste feld={eingabe} bind:text {optionen}>
            <textarea name="kommentar" class="eingabe" rows="3" bind:this={eingabe} bind:value={text} use:verwerfbar onkeydown={taste} aria-label="Kommentar"
                      placeholder="Kommentar schreiben, @ erwähnt eine Person"
                      title="Enter sendet, Umschalt und Enter macht eine neue Zeile; Markdown wie **fett**, *kursiv*, - Liste, - [ ] Häkchen, > Zitat, | Tabelle |"></textarea>
          </MarkdownLeiste>
          <div><button class="knopf klein" disabled={!text.trim()} onclick={senden}><i class="fa-solid fa-paper-plane"></i>Senden</button></div>
        </div>
      </div>
    {/if}
    {#each kommentare as { c, i } (c.id)}
      <div class="pw-kommentar"><Person id={c.von} />
        <div class="blase"><div class="kopf-zeile"><b>{konto(c.von).name}</b><span>{wann(c.zeit)}</span>
          {#if c.frage}<span class="pw-kommentar-frage"><i class="fa-solid fa-comment-dots"></i>Frage</span>{/if}
          {#if c.bearbeitet}<span title="Zuletzt bearbeitet; die alte Fassung steht im Verlauf">bearbeitet {wann(c.bearbeitet)}</span>{/if}
          <KommentarKopieren text={c.text} klasse="klein pw-kommentar-kopieren" />
          {#if c.von === ICH && darf(board, "kommentieren") && bearbeite !== c.id}
            <button class="knopf ohne symbol klein pw-kommentar-bearbeiten" title="Kommentar bearbeiten" aria-label="Kommentar bearbeiten"
                    onclick={() => (bearbeite = c.id)}><i class="fa-solid fa-pen"></i></button>
          {/if}
          {#if vorlesenDa(board)}
            {@const kennung = `kommentar-${karte.id}-${i}`}
            <button class="knopf ohne symbol klein pw-kommentar-vorlesen" title={liest(kennung) ? "Vorlesen anhalten" : "Kommentar vorlesen"}
                    aria-pressed={liest(kennung)} onclick={() => vorlesen(kennung, `${konto(c.von).name} schrieb: ${markdownText(c.text)}`, board.id)}>
              <i class="fa-solid {liest(kennung) ? 'fa-stop' : 'fa-volume-high'}"></i></button>
          {/if}</div>
          {#if bearbeite === c.id}
            <KommentarAendern karte={karte.id} kommentar={c} {optionen} enterSpeichert fertig={() => (bearbeite = null)} />
          {:else}
            {@const lang = zeilen(c.text) >= LANG_ZEILEN}
            {@const zu = lang && !ganz.includes(c.id)}
            {#if c.von === ICH && darf(board, "kommentieren") && !zu}
              <div class="pw-md pw-kommentar-klickbar" title="Klicken zum Bearbeiten" use:klickBearbeitet={() => (bearbeite = c.id)}>{@html markdownHtml(c.text, optionen)}</div>
            {:else}
              <div class="pw-md" class:pw-kommentar-zu={zu}>{@html markdownHtml(c.text, optionen)}</div>
            {/if}
            {#if lang}
              <button class="knopf ohne klein pw-kommentar-ganz" aria-expanded={!zu}
                      onclick={() => (ganz = zu ? [...ganz, c.id] : ganz.filter((x) => x !== c.id))}>
                <i class="fa-solid {zu ? 'fa-chevron-down' : 'fa-chevron-up'}"></i>{zu ? `Ganz lesen, ${zeilen(c.text)} Zeilen` : "Einklappen"}</button>
            {/if}
          {/if}
          {#if c.bilder?.length}<Kommentarbilder {karte} namen={c.bilder} />{/if}</div></div>
    {:else}
      <div class="schwach pw-detail-leer">{laedt && karte.kommentarzahl ? "Kommentare werden geladen" : "Noch keine Kommentare."}</div>
    {/each}
  {:else if reiter === "commits"}
    <Commits {karte} {schreiben} eingebettet />
  {:else}
    <div class="pw-verlauf">
      {#each verlauf as e, i (i)}
        <div class="pw-verlauf-zeile"><span class="zeit">{wann(e.zeit)}</span><span><b title={konto(e.von).name}>{konto(e.von).kuerzel}</b> {e.text}
          {#if e.vorher}<details class="pw-verlauf-vorher"><summary>Alte Fassung</summary><div class="pw-md">{@html markdownHtml(e.vorher, optionen)}</div></details>{/if}</span></div>
      {:else}
        <div class="schwach pw-detail-leer">{laedt && karte.verlaufzahl ? "Verlauf wird geladen" : "Noch kein Verlauf."}</div>
      {/each}
    </div>
  {/if}
</section>
