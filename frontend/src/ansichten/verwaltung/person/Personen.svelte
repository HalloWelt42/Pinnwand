<script lang="ts">
  // Personen (HELF-339): alle Personen deiner Boards mit ihrer Rolle je Board, als Besitzer der App alle Personen samt
  // wartender Einladungen, App-Zugängen und wer die App nutzen darf. Oben einladen in mehrere Boards auf einmal; je
  // Person aufklappbar: Kürzel und Farbe, Rolle je Board, austragen, in weitere Boards aufnehmen, Konto zurücksetzen oder
  // löschen. Ändern geht nur in Boards, in denen du Mitglieder verwalten darfst (der Server prüft es). Die Übersicht
  // liest der Server; sie wird neu gelesen, sobald sich Boards oder Konten im Stand ändern.
  import { Hilfepunkt } from "appkern-oberflaeche";
  import { darf, kellerwolkePersonen } from "../../../daten/abfragen";
  import { kontonameOk, personAusText } from "../../../daten/anwendung/boards.svelte";
  import { inBoardsEinladen, personenLesen } from "../../../daten/anwendung/personen.svelte";
  import { ICH } from "../../../daten/ich";
  import { stand } from "../../../daten/stand.svelte";
  import Person from "../../../board/Person.svelte";
  import type { Board, KellerwolkePerson, Person as PersonDaten, Personen } from "../../../modell";
  import Personenwahl from "../../../teile/Personenwahl.svelte";
  import PersonBearbeiten from "./PersonBearbeiten.svelte";
  import { gleichBreit } from "../../../teile/gleichbreit";

  const VERWALTEN = "mitglieder.verwalten";

  // --- Übersicht vom Server, neu gelesen bei jeder Änderung an Boards, Mitgliedern oder Konten im Stand ---------------
  let liste = $state<Personen | null>(null);
  let fehler = $state("");
  const zeichen = $derived(stand.boards.map((b) => b.id + b.mitglieder.map((m) => m.kellerwolke + m.rolle + m.konto).join()).join("|")
    + stand.konten.map((k) => k.id + k.kuerzel + k.farbe).join());
  $effect(() => {
    void zeichen;
    const ab = new AbortController();
    personenLesen(ab.signal).then((p) => { liste = p; fehler = ""; }, (e: Error) => { if (!ab.signal.aborted) fehler = e.message; });
    return () => ab.abort();
  });

  type Filter = "alle" | "menschen" | "apps" | "wartet";
  let filter = $state<Filter>("alle");
  const passt: Record<Filter, (p: PersonDaten) => boolean> = {
    alle: () => true,
    menschen: (p) => p.zustand === "angemeldet" && !p.app,
    apps: (p) => !!p.app,
    wartet: (p) => p.zustand !== "angemeldet",
  };
  const FILTER: [Filter, string][] = [["alle", "Alle"], ["menschen", "Menschen"], ["apps", "Apps"], ["wartet", "Wartet"]];
  const personen = $derived(liste?.personen ?? []);
  const gezeigt = $derived(personen.filter(passt[filter]));
  let offen = $state<string | null>(null);

  // --- Einladen in mehrere Boards -----------------------------------------------------------------------------------
  /** deine Boards, in denen du Mitglieder verwalten darfst */
  const verwaltbar = $derived(stand.boards.filter((b) => darf(b, VERWALTEN)).sort((a, b) => a.name.localeCompare(b.name, "de")));
  let suche = $state("");
  let gewaehlt = $state<KellerwolkePerson | null>(null);
  let boards = $state<string[]>([]);
  let rolle = $state("mitglied");
  /** Vorschläge: Konten der Pinnwand, dazu wer wartet oder freigeschaltet ist */
  const kandidaten = $derived([...kellerwolkePersonen(),
    ...personen.filter((p) => !p.konto).map((p) => ({ kennung: p.kellerwolke, name: p.name }))]);
  const getippt = $derived(suche.trim());
  const einzuladen = $derived(gewaehlt ?? (getippt ? personAusText(getippt, kandidaten) : null));
  const nameFalsch = $derived(!gewaehlt && !!getippt && !kontonameOk(getippt));
  const gewaehlteBoards = $derived(verwaltbar.filter((b) => boards.includes(b.id)));
  /** Rollen, die es in allen gewählten Boards gibt (Namen aus dem ersten) */
  const rollen = $derived.by(() => {
    const quelle: Board[] = gewaehlteBoards.length ? gewaehlteBoards : verwaltbar.slice(0, 1);
    return (quelle[0]?.rollen ?? []).filter((r) => quelle.every((b) => b.rollen.some((x) => x.id === r.id)));
  });
  $effect(() => { if (rollen.length && !rollen.some((r) => r.id === rolle)) rolle = rollen.find((r) => r.id === "mitglied")?.id ?? rollen[0].id; });
  /** Boards, in denen die gewählte Person schon ist: dort gibt es nichts einzuladen */
  const schonDrin = (b: Board) => !!einzuladen && b.mitglieder.some((m) => m.kellerwolke === einzuladen.kennung);

  function umschalten(id: string): void {
    boards = boards.includes(id) ? boards.filter((x) => x !== id) : [...boards, id];
  }
  const einladbar = $derived(!!einzuladen && !nameFalsch && gewaehlteBoards.some((b) => !schonDrin(b)));
  async function einladen(): Promise<void> {
    if (!einzuladen || !einladbar) return;
    if (await inBoardsEinladen(einzuladen.kennung, gewaehlteBoards.filter((b) => !schonDrin(b)).map((b) => b.id), rolle)) {
      gewaehlt = null; suche = ""; boards = [];
    }
  }

  const ZUSTAND: Record<string, [string, string]> = {
    angemeldet: ["fertig", "angemeldet"], wartet: ["wartet", "wartet"], zugang: ["wartet", "ohne Board"],
  };
  /** Rolle als ein Buchstabe neben dem Board, der volle Name im Hinweis */
  const zeichenRolle = (name: string) => name.slice(0, 1).toUpperCase();
</script>

<div class="rollfeld">
  <div class="pw-verwaltung-flaeche">
    <p class="pw-verwaltung-satz"><i class="fa-solid fa-circle-info"></i>{#if liste?.alle}Du besitzt die App: hier stehen alle Personen der Pinnwand mit
      ihren Boards, auch Boards, in denen du nicht bist. Ändern kannst du nur in Boards, in denen du Mitglieder verwalten darfst.{:else}Hier stehen
      die Personen deiner Boards mit ihrer Rolle je Board. Ändern kannst du nur in Boards, in denen du Mitglieder verwalten darfst.{/if}<Hilfepunkt
      thema="einstellungen" abschnitt="personen" /></p>

    {#if verwaltbar.length}
      <section class="bereich">
        <h2 class="etikett">Einladen</h2>
        <div class="pw-personen-einladen">
          <span class="etikett klein">Person</span>
          <div class="pw-verwaltung-formular">
            {#if gewaehlt}
              <span class="chip pw-verwaltung-gewaehlt">{#if gewaehlt.konto}<Person id={gewaehlt.konto} />{:else}<span class="pw-personenwahl-neu"><i class="fa-solid fa-user"></i></span>{/if}
                {gewaehlt.name}<button class="knopf ohne symbol klein" title="Andere Person wählen" aria-label="Andere Person wählen"
                                       onclick={() => (gewaehlt = null)}><i class="fa-solid fa-xmark"></i></button></span>
            {:else}
              <Personenwahl bind:text={suche} {kandidaten} platzhalter="Name oder Kontoname" waehlen={(p) => (gewaehlt = p)} />
            {/if}
          </div>
          <span class="etikett klein">Boards</span>
          <div class="pw-chipreihe">
            {#each verwaltbar as b (b.id)}
              <button class="chip" class:aktiv={boards.includes(b.id)} aria-pressed={boards.includes(b.id)} disabled={schonDrin(b)}
                      title={schonDrin(b) ? `${einzuladen?.name} ist schon in ${b.name}` : undefined} onclick={() => umschalten(b.id)}>
                <span class="pw-farbpunkt" data-farbe={b.farbe}></span>{b.name}</button>
            {/each}
          </div>
          <span class="etikett klein">Rolle</span>
          <div class="pw-verwaltung-formular">
            <select name="rolle" class="eingabe" bind:value={rolle} aria-label="Rolle in den gewählten Boards">
              {#each rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
            </select>
            <button class="knopf haupt" disabled={!einladbar} onclick={einladen}><i class="fa-solid fa-paper-plane"></i>Einladen</button>
          </div>
        </div>
        {#if nameFalsch && !/\s/.test(getippt)}
          <span class="pw-verwaltung-fehler" role="alert">"{getippt}" ist kein Kontoname der Kellerwolke: nur Buchstaben, Ziffern, Punkt, Bindestrich,
            Unterstrich und @, ohne Leerzeichen.</span>
        {:else if einzuladen && !einzuladen.konto && !nameFalsch}
          <p class="pw-verwaltung-satz"><i class="fa-solid fa-user-clock"></i>{einzuladen.kennung} war noch nie in der Pinnwand: die Person steht ab
            sofort in den Boards und sieht sie, sobald sie sich mit diesem Kellerwolke-Konto das erste Mal anmeldet.</p>
        {/if}
        <p class="pw-verwaltung-satz">Angeboten werden Boards, in denen du Mitglieder verwalten darfst; die Rolle gibt es in allen gewählten Boards.</p>
      </section>
    {/if}

    <section class="bereich">
      <div class="pw-personen-kopf">
        <h2 class="etikett">Personen <span class="zaehler">{personen.length}</span></h2>
        <div class="stufen" role="group" aria-label="Personen zeigen">
          {#each FILTER as [f, name] (f)}
            <button class:an={filter === f} aria-pressed={filter === f} onclick={() => (filter = f)}>{name} {personen.filter(passt[f]).length}</button>
          {/each}
        </div>
      </div>
      {#if fehler}
        <p class="pw-verwaltung-fehler" role="alert">Die Personen ließen sich nicht lesen: {fehler}</p>
      {:else if !liste}
        <p class="schwach">Liest die Personen ...</p>
      {/if}
      <div class="pw-verwaltung-liste" use:gleichBreit={".oben > .zustand"}>
      {#each gezeigt as p (p.kellerwolke)}
        <article class="pw-verwaltung-eintrag pw-personen-eintrag" aria-label="Person {p.name}">
          <div class="oben">
            {#if p.konto}<Person id={p.konto} gross />{:else}<span class="pw-personenwahl-neu gross"><i class="fa-solid fa-user-clock"></i></span>{/if}
            <div class="wer pw-konten-wer"><b>{p.name}{#if p.konto === ICH}<span class="zaehler akzent">du</span>{/if}</b>
              <span class="klein leise"><span class="pw-schluessel">{p.kellerwolke}</span>{#if p.app}, App-Zugang{/if}</span></div>
            <span class="zustand {ZUSTAND[p.zustand][0]}">{ZUSTAND[p.zustand][1]}</span>
            <span class="pw-personen-boards">
              {#each p.boards as b (b.board)}
                <span class="pw-boardrolle" title="{b.name}: {b.rollenname}"><span class="pw-farbpunkt" data-farbe={b.farbe}></span>{b.kuerzel}<b>{zeichenRolle(b.rollenname)}</b></span>
              {:else}
                <span class="schwach klein">kein Board</span>
              {/each}
            </span>
            <button class="knopf klein" aria-expanded={offen === p.kellerwolke} onclick={() => (offen = offen === p.kellerwolke ? null : p.kellerwolke)}>
              <i class="fa-solid {offen === p.kellerwolke ? 'fa-chevron-up' : 'fa-pen'}"></i>{offen === p.kellerwolke ? "Zuklappen" : "Bearbeiten"}</button>
          </div>
          {#if offen === p.kellerwolke}
            <PersonBearbeiten person={p} alle={!!liste?.alle} {verwaltbar} geschlossen={() => (offen = null)} />
          {/if}
        </article>
      {:else}
        {#if liste}<p class="schwach">Niemand in dieser Auswahl.</p>{/if}
      {/each}
      </div>
    </section>
  </div>
</div>
