<script lang="ts">
  // Commits an der Karte (HELF-35): je Commit der kurze Hash, die erste Zeile der Nachricht, Repo, Person und Zeit. Mit
  // Verweis öffnet der Knopf den Commit in seiner Git-Verwaltung; ein lokaler Commit (ohne Verweis) klappt hier auf und
  // zeigt die ganze Nachricht und die geänderten Dateien. Der Besitzer der App sucht unter den bekannten Commits (Anfang
  // des Hashs oder Wörter der Nachricht) und verknüpft von Hand; wer die Karte bearbeiten darf, löst einen (mit
  // Rückgängig). Andere sehen nur, was schon an der Karte hängt.
  // Vorschläge (unsichere Zuordnungen aus dem Nachtrag) stehen darunter mit ihrem Grund: übernehmen oder verwerfen.
  // Seit HELF-339 holt die Karte Nachricht, Dateien und Fundorte beim Öffnen; ein Commit aus Repo und Arbeitskopien steht
  // einmal da, mit dem ersten Fundort und der Zahl der weiteren.
  import { Hilfepunkt, Suchfeld } from "appkern-oberflaeche";
  import { bestaetigen, betreff, commitsDerKarte, fundort, fundorte, loesen, suchen, verknuepfen } from "../daten/anwendung/commits.svelte";
  import { wann } from "../daten/format";
  import { stand } from "../daten/stand.svelte";
  import type { Commit, Karte } from "../modell";
  import { verwerfen } from "../teile/verwerfen";
  import { gleichBreit } from "../teile/gleichbreit";

  // Seit HELF-339 steht die Liste als Reiter unter Kommentare, Verlauf und Commits (Aktivitaet.svelte); `eingebettet`
  // lässt dann die eigene Überschrift weg, der Reiter trägt Namen und Zahl.
  let { karte, schreiben, eingebettet = false }: { karte: Karte; schreiben: boolean; eingebettet?: boolean } = $props();

  const geladen = commitsDerKarte(() => karte.id);
  const liste = $derived(geladen.liste);
  const vorschlaege = $derived(geladen.vorschlaege);
  let offen = $state<string | null>(null);

  /** so lange nach der letzten Taste wird gesucht */
  const WARTEN_MS = 220;
  let text = $state("");
  let treffer = $state<Commit[] | null>(null);
  let sucht = $state(false);
  let fehler = $state("");
  let uhr: ReturnType<typeof setTimeout> | undefined;
  let steuerung: AbortController | null = null;
  $effect(() => () => { steuerung?.abort(); clearTimeout(uhr); });

  function eingabe(): void {
    clearTimeout(uhr);
    steuerung?.abort();
    const t = text.trim();
    if (!t) {
      treffer = null;
      fehler = "";
      sucht = false;
      return;
    }
    uhr = setTimeout(() => void holen(t), WARTEN_MS);
  }

  async function holen(t: string): Promise<void> {
    const s = new AbortController();
    steuerung = s;
    sucht = true;
    try {
      const ergebnis = await suchen(karte.id, t, s.signal);
      if (!s.signal.aborted) {
        treffer = ergebnis;
        fehler = "";
      }
    } catch (f) {
      if (!s.signal.aborted) {
        treffer = null;
        fehler = f instanceof Error ? f.message : "Die Suche ging nicht";
      }
    } finally {
      if (steuerung === s) sucht = false;
    }
  }

  async function anhaengen(c: Commit): Promise<void> {
    if (await verknuepfen(karte.id, c.id)) {
      text = "";
      treffer = null;
    }
  }
  const verknuepft = (c: Commit) => stand.commitbezuege.some((x) => x.karte === karte.id && !x.geloest && x.hash === c.hash);
</script>

<section class:pw-abschnitt={!eingebettet} class="pw-commits" aria-label="Commits" use:gleichBreit={".pw-commit-hash"}>
  {#if !eingebettet}
    <div class="etikett">Commits<Hilfepunkt thema="kartendetail" abschnitt="commits" /> {#if liste.length}<span class="zaehler">{liste.length}</span>{/if}</div>
  {/if}
  {#if geladen.fehler}
    <div class="hinweis warnung"><i class="fa-solid fa-triangle-exclamation"></i><div>{geladen.fehler}</div></div>
  {:else if geladen.laedt && !liste.length && !vorschlaege.length}
    <div class="pw-vorschlag-text"><i class="fa-solid fa-spinner fa-spin-pulse"></i> Commits werden geladen</div>
  {/if}
  {#each liste as c (c.id)}
    <div class="pw-commit" class:offen={offen === c.id}>
      <div class="pw-anhang">
        <i class="fa-solid fa-code-commit"></i>
        <span class="pw-commit-hash" title={c.hash}>{c.hash.slice(0, 7)}</span>
        <span class="pw-commit-text">
          <span class="name" title={c.nachricht}>{betreff(c)}</span>
          <span class="meta" title="{fundorte(c)}\n{c.art === 'hand' ? 'von Hand verknüpft' : 'Schlüssel in der Nachricht'}">
            {fundort(c)} · {c.autor} · {wann(c.zeit)}</span></span>
        {#if c.orte[0]?.verweis}
          <a class="knopf ohne symbol klein" href={c.orte[0].verweis} target="_blank" rel="noopener" title="In {c.orte[0].quelle} öffnen"><i class="fa-solid fa-arrow-up-right-from-square"></i></a>
        {:else}
          <button class="knopf ohne symbol klein" aria-expanded={offen === c.id} title={offen === c.id ? "Zuklappen" : "Nachricht und Dateien zeigen (nur lokal)"}
                  onclick={() => (offen = offen === c.id ? null : c.id)}><i class="fa-solid {offen === c.id ? 'fa-chevron-up' : 'fa-chevron-down'}"></i></button>
        {/if}
        {#if schreiben}
          <button class="knopf ohne symbol klein" title="Lösen (Rückgängig möglich)" aria-label="Commit {c.hash.slice(0, 7)} lösen"
                  onclick={() => loesen(karte.id, c.id)}><i class="fa-solid fa-xmark"></i></button>
        {/if}
      </div>
      {#if offen === c.id}
        <div class="pw-commit-inhalt">
          <pre>{c.nachricht}</pre>
          {#if c.dateien.length}<ul>{#each c.dateien as d (d)}<li>{d}</li>{/each}</ul>{/if}
        </div>
      {/if}
    </div>
  {/each}

  {#if vorschlaege.length}
    <div class="pw-commit-vorschlaege" aria-label="Vorschläge">
      <div class="schwach">Vorschläge: diese Commits könnten zur Karte gehören</div>
      {#each vorschlaege as c (c.id)}
        <div class="pw-anhang pw-commit-vorschlag">
          <i class="fa-solid fa-code-commit"></i>
          <span class="pw-commit-hash" title={c.hash}>{c.hash.slice(0, 7)}</span>
          <span class="pw-commit-text">
            <span class="name" title={c.nachricht}>{betreff(c)}</span>
            <span class="meta" title={fundorte(c)}>{fundort(c)} · {wann(c.zeit)} · {c.grund}</span></span>
          {#if c.orte[0]?.verweis}
            <a class="knopf ohne symbol klein" href={c.orte[0].verweis} target="_blank" rel="noopener" title="In {c.orte[0].quelle} ansehen"><i class="fa-solid fa-arrow-up-right-from-square"></i></a>
          {/if}
          {#if schreiben}
            <button class="knopf ohne symbol klein" title="Übernehmen: gehört zur Karte" aria-label="Commit {c.hash.slice(0, 7)} übernehmen"
                    onclick={() => bestaetigen(karte.id, c.id)}><i class="fa-solid fa-check"></i></button>
            <button class="knopf ohne symbol klein" title="Verwerfen: gehört nicht dazu, kommt nicht wieder" aria-label="Vorschlag {c.hash.slice(0, 7)} verwerfen"
                    onclick={() => loesen(karte.id, c.id)}><i class="fa-solid fa-xmark"></i></button>
          {/if}
        </div>
      {/each}
    </div>
  {/if}

  {#if schreiben && stand.appBesitzer}
    <!-- suchen und von Hand verknüpfen: nur der Besitzer der App (die Suche reicht über alle Repos, auch private) -->
    <Suchfeld klasse="pw-detail-suche" symbol={sucht ? "fa-spinner fa-spin-pulse" : "fa-code-commit"} placeholder="Commit suchen: Hash oder Wörter der Nachricht"
              aria-label="Commit suchen" bind:wert={text} oninput={eingabe} {@attach verwerfen} />
    {#if fehler}
      <div class="hinweis warnung"><i class="fa-solid fa-triangle-exclamation"></i><div>{fehler}</div></div>
    {:else if treffer}
      <div class="pw-commit-treffer" aria-label="Treffer">
        {#each treffer as c (c.id)}
          <button class="fundstelle" disabled={verknuepft(c)} title={verknuepft(c) ? "Hängt schon an dieser Karte" : "Diesen Commit verknüpfen"}
                  onclick={() => anhaengen(c)}>
            <span class="zeit">{c.hash.slice(0, 7)}</span><span class="ausschnitt">{betreff(c)}</span><span class="meta">{c.reponame} · {wann(c.zeit)}</span></button>
        {:else}
          <div class="pw-vorschlag-text">Kein bekannter Commit passt zu "{text.trim()}".</div>
        {/each}
      </div>
    {/if}
  {/if}
</section>
