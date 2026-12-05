<script lang="ts">
  // Eine Person bearbeiten (HELF-339), aufgeklappt unter ihrer Zeile in Personen: Kürzel und Farbe (deine, als Besitzer
  // der App die jeder Person), Rolle je Board und austragen (nur wo du Mitglieder verwalten darfst; vorher die Folgen:
  // offene Karten, an denen ihre Zuständigkeit wegfällt, und ein laufender Timer), in weitere deiner Boards aufnehmen,
  // ihr Zugang zur App (nur für den Besitzer der App) und Konto zurücksetzen oder löschen mit der Vorschau des Servers.
  import { aussehenSetzen, kontoLoeschen, kontoZuruecksetzen } from "../../../daten/anwendung/konten.svelte";
  import { mitgliedEntfernen, rolleSetzen } from "../../../daten/anwendung/boards.svelte";
  import { inBoardsEinladen } from "../../../daten/anwendung/personen.svelte";
  import { laufendAuf } from "../../../daten/abfragen";
  import { ICH } from "../../../daten/ich";
  import { konto, stand } from "../../../daten/stand.svelte";
  import type { Board, Boardrolle, Farbe, Person } from "../../../modell";
  import Endgueltig from "../../../teile/Endgueltig.svelte";
  import Farbwahl from "../../../teile/Farbwahl.svelte";
  import Kontofolgen from "../../../teile/Kontofolgen.svelte";
  import { boardPfad } from "../../../weg.svelte";

  let { person: p, alle, verwaltbar, geschlossen }: {
    person: Person;
    /** siehst du alle Personen (Besitzer der App)? */
    alle: boolean;
    /** deine Boards, in denen du Mitglieder verwalten darfst */
    verwaltbar: Board[];
    /** nach dem Löschen des Kontos: die Zeile gibt es nicht mehr */
    geschlossen: () => void;
  } = $props();

  const du = $derived(p.konto === ICH);
  /** Kürzel, Farbe und Konto: deine eigenen, als Besitzer der App die jeder Person */
  const kontoDarf = $derived(!!p.konto && (du || stand.appBesitzer));
  const board = (id: string) => stand.boards.find((b) => b.id === id);

  // --- Kürzel und Farbe ---------------------------------------------------------------------------------------------
  async function kuerzelSetzen(e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (p.konto && !(await aussehenSetzen(p.konto, { kuerzel: feld.value }))) feld.value = p.kuerzel ?? "";
  }
  function farbeSetzen(f: Farbe | undefined): void {
    if (p.konto && f) void aussehenSetzen(p.konto, { farbe: f });
  }

  // --- Rolle und austragen ------------------------------------------------------------------------------------------
  /** der einzige Besitzer gibt Rolle und Board erst ab, wenn er den Besitz im Board überträgt */
  function einziger(br: Boardrolle): boolean {
    const b = board(br.board);
    return br.rolle === "besitzer" && !!b && b.mitglieder.filter((m) => m.rolle === "besitzer").length === 1;
  }
  async function rolleWaehlen(br: Boardrolle, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLSelectElement;
    if (!(await rolleSetzen(br.board, p.kellerwolke, feld.value))) feld.value = br.rolle;
  }
  let austragen = $state<string | null>(null);
  /** offene Karten im Board, an denen die Person zuständig ist, und Karten mit ihrem laufenden Timer */
  function folgen(boardId: string): { offen: string[]; timer: string[] } {
    const b = board(boardId);
    if (!b || !p.konto) return { offen: [], timer: [] };
    const karten = stand.karten.filter((k) => k.board === boardId);
    const erledigt = new Set(b.spalten.filter((s) => s.erledigt).map((s) => s.id));
    return {
      offen: karten.filter((k) => k.zustaendig.includes(p.konto!) && !erledigt.has(k.spalte)).map((k) => k.schluessel),
      timer: karten.filter((k) => laufendAuf(k.id).some((t) => t.konto === p.konto)).map((k) => k.schluessel),
    };
  }
  async function austragenBestaetigen(boardId: string): Promise<void> {
    if (await mitgliedEntfernen(boardId, p.kellerwolke)) austragen = null;
  }

  // --- in weitere Boards aufnehmen ----------------------------------------------------------------------------------
  const frei = $derived(verwaltbar.filter((b) => !b.mitglieder.some((m) => m.kellerwolke === p.kellerwolke)));
  let neue = $state<string[]>([]);
  let rolle = $state("mitglied");
  const gewaehlt = $derived(frei.filter((b) => neue.includes(b.id)));
  const rollen = $derived.by(() => {
    const quelle = gewaehlt.length ? gewaehlt : frei.slice(0, 1);
    return (quelle[0]?.rollen ?? []).filter((r) => quelle.every((b) => b.rollen.some((x) => x.id === r.id)));
  });
  $effect(() => { if (rollen.length && !rollen.some((r) => r.id === rolle)) rolle = rollen.find((r) => r.id === "mitglied")?.id ?? rollen[0].id; });
  async function aufnehmen(): Promise<void> {
    if (gewaehlt.length && (await inBoardsEinladen(p.kellerwolke, gewaehlt.map((b) => b.id), rolle))) neue = [];
  }

  // --- Zugang und Konto ---------------------------------------------------------------------------------------------
  const ZUGANG: Record<string, [string, string]> = {
    besitzer: ["fa-key", "Besitzt die App und darf sie immer nutzen."],
    freigeschaltet: ["fa-door-open", "Darf die App nutzen (freigeschaltet mit der ersten Einladung). Löschen des Kontos nimmt den Zugang zurück."],
    app: ["fa-robot", "App-Zugang: meldet sich mit seinem App-Schlüssel an, ohne Freischaltung."],
    keiner: ["fa-door-closed", "Nicht freigeschaltet: kommt erst nach einer neuen Einladung wieder in die App."],
  };
  let konto_ = $state<"zuruecksetzen" | "loeschen" | null>(null);
  async function kontoAusfuehren(bestaetigung: string): Promise<boolean> {
    if (!p.konto) return false;
    const loeschen = konto_ === "loeschen";
    const ok = loeschen ? await kontoLoeschen(p.konto, bestaetigung) : await kontoZuruecksetzen(p.konto, bestaetigung);
    if (ok) {
      konto_ = null;
      if (loeschen) geschlossen();
    }
    return ok;
  }
</script>

<div class="pw-person-bearbeiten">
  {#if kontoDarf}
    <div class="teil">
      <h3 class="etikett klein">Wie {du ? "du erscheinst" : `${p.name} erscheint`}</h3>
      <div class="angaben">
        <label class="angabe">Kürzel <input name="kuerzel" class="eingabe pw-personen-kuerzel" value={p.kuerzel ?? ""} maxlength="3"
                                             aria-label="Kürzel von {p.name}" onchange={kuerzelSetzen} /></label>
        <span class="angabe">Farbe <Farbwahl wert={p.farbe} waehlen={farbeSetzen} kompakt wofuer="Farbe von {p.name}" /></span>
      </div>
    </div>
  {/if}

  <div class="teil">
    <h3 class="etikett klein">Boards</h3>
    {#each p.boards as br (br.board)}
      {@const f = austragen === br.board ? folgen(br.board) : null}
      <div class="pw-personen-boardzeile" class:gefahr={austragen === br.board}>
        <span class="name"><span class="pw-farbpunkt" data-farbe={br.farbe}></span><span class="pw-schluessel">{br.kuerzel}</span>{br.name}</span>
        {#if br.verwalten && board(br.board)}
          <select name="rolle-{br.kuerzel}" class="eingabe" value={br.rolle} disabled={einziger(br)} aria-label="Rolle von {p.name} in {br.name}"
                  onchange={(e) => rolleWaehlen(br, e)}>
            {#each board(br.board)!.rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
          </select>
          {#if einziger(br)}
            <a class="knopf klein ohne" href={boardPfad(br.kuerzel, "einstellungen/mitglieder")} title="Einziger Besitzer: erst den Besitz übertragen">
              <i class="fa-solid fa-crown"></i>Besitz übertragen</a>
          {:else}
            <button class="knopf klein gefahr" disabled={austragen === br.board} onclick={() => (austragen = br.board)}>
              <i class="fa-solid fa-user-minus"></i>{p.zustand === "wartet" ? "Einladung zurücknehmen" : "Austragen"}</button>
          {/if}
        {:else}
          <span class="rolle">{br.rollenname}</span><span class="schwach klein"><i class="fa-solid fa-eye"></i>nur ansehen</span>
        {/if}
      </div>
      {#if f}
        <div class="pw-personen-rueckfrage" role="alert">
          {#if p.zustand === "wartet"}
            <p><b>Die Einladung an {p.name} in {br.name} zurücknehmen?</b> {p.name} sieht {br.name} dann auch nach der ersten Anmeldung nicht.
              Rückgängig ist danach möglich.</p>
          {:else}
            <p><b>{du ? "Dich" : p.name} aus {br.name} austragen?</b> {br.name} verschwindet aus der Seitenleiste {du ? "bei dir" : `von ${p.name}`}.
              {#if f.offen.length}Die Zuständigkeit fällt weg an {f.offen.join(", ")}.{:else}An keiner offenen Karte ist {du ? "du" : p.name} zuständig.{/if}
              {#if f.timer.length}Der laufende Timer an {f.timer.join(", ")} hält an und bucht.{/if}
              Rückgängig ist danach möglich.</p>
          {/if}
          <div class="knoepfe">
            <button class="knopf gefahr" onclick={() => austragenBestaetigen(br.board)}><i class="fa-solid fa-user-minus"></i>{p.zustand === "wartet" ? "Zurücknehmen" : "Austragen"}</button>
            <button class="knopf ohne" onclick={() => (austragen = null)}>Abbrechen</button>
          </div>
        </div>
      {/if}
    {:else}
      <p class="schwach klein">In keinem Board{#if alle}; die App nutzen darf {p.name} trotzdem{/if}.</p>
    {/each}
  </div>

  {#if frei.length}
    <div class="teil">
      <h3 class="etikett klein">In weitere Boards aufnehmen</h3>
      <div class="pw-chipreihe">
        {#each frei as b (b.id)}
          <button class="chip" class:aktiv={neue.includes(b.id)} aria-pressed={neue.includes(b.id)}
                  onclick={() => (neue = neue.includes(b.id) ? neue.filter((x) => x !== b.id) : [...neue, b.id])}>
            <span class="pw-farbpunkt" data-farbe={b.farbe}></span>{b.name}</button>
        {/each}
      </div>
      <div class="pw-verwaltung-formular">
        <select name="rolle-neu" class="eingabe" bind:value={rolle} aria-label="Rolle in den gewählten Boards">
          {#each rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
        </select>
        <button class="knopf" disabled={!gewaehlt.length} onclick={aufnehmen}><i class="fa-solid fa-user-plus"></i>Aufnehmen</button>
      </div>
    </div>
  {/if}

  {#if alle && p.zugang}
    <div class="teil">
      <h3 class="etikett klein">Zugang zur App</h3>
      <p class="pw-verwaltung-satz"><i class="fa-solid {ZUGANG[p.zugang][0]}"></i>{ZUGANG[p.zugang][1]}{#if p.app && p.inhaber} Gehört {konto(p.inhaber).name}.{/if}</p>
    </div>
  {/if}

  {#if kontoDarf}
    <div class="teil">
      <h3 class="etikett klein">Konto</h3>
      <div class="pw-verwaltung-formular">
        <button class="knopf klein" disabled={konto_ !== null} onclick={() => (konto_ = "zuruecksetzen")}><i class="fa-solid fa-rotate-left"></i>Zurücksetzen</button>
        <button class="knopf klein gefahr" disabled={konto_ !== null} onclick={() => (konto_ = "loeschen")}><i class="fa-solid fa-user-xmark"></i>Löschen</button>
      </div>
      {#if konto_ && p.konto}
        <Endgueltig frage={konto_ === "loeschen" ? `Konto ${p.name} löschen?` : `Konto ${p.name} zurücksetzen?`} wort={p.name}
                    knopf={konto_ === "loeschen" ? "Konto löschen" : "Konto zurücksetzen"} bestaetigen={kontoAusfuehren} abbrechen={() => (konto_ = null)}>
          <Kontofolgen konto={p.konto} loeschen={konto_ === "loeschen"} {du} />
          {konto_ === "loeschen" ? "Danach ist das Konto aus der Pinnwand verschwunden und abgemeldet; meldet es sich wieder an, ist es neu."
            : "Danach ist es wie bei der ersten Anmeldung."} Das lässt sich nicht rückgängig machen.
        </Endgueltig>
      {/if}
    </div>
  {/if}
</div>
