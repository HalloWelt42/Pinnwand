<script lang="ts">
  // Eine Person bearbeiten (HELF-339), aufgeklappt unter ihrer Zeile in Personen: Kürzel und Farbe (deine, als Besitzer
  // der App die jeder Person), Rolle je Board und austragen (nur wo du Mitglieder verwalten darfst; vorher die Folgen:
  // offene Karten, an denen ihre Zuständigkeit wegfällt, und ein laufender Timer), in weitere deiner Boards aufnehmen,
  // Konto zurücksetzen oder löschen mit der Vorschau des Servers.
  import { aussehenSetzen, kontoLoeschen, kontoZuruecksetzen } from "../../../daten/anwendung/konten.svelte";
  import { mitgliedEntfernen, rolleSetzen } from "../../../daten/anwendung/boards.svelte";
  import { inBoardsEinladen } from "../../../daten/anwendung/personen.svelte";
  import { laufendAuf } from "../../../daten/abfragen";
  import { ICH } from "../../../daten/ich";
  import { stand } from "../../../daten/stand.svelte";
  import type { Board, Boardrolle, Farbe, Person } from "../../../modell";
  import Endgueltig from "../../../teile/Endgueltig.svelte";
  import Farbwahl from "../../../teile/Farbwahl.svelte";
  import Kontofolgen from "../../../teile/Kontofolgen.svelte";
  import { boardPfad } from "../../../weg.svelte";
  import Boardwahl from "../teile/Boardwahl.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Zeile from "../teile/Zeile.svelte";

  let { person: p, verwaltbar, geschlossen }: {
    person: Person;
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
  let aufnehmen = $state(false);

  /** lange Listen erst auf Wunsch: eine Person kann in Dutzenden Boards sein */
  const KURZ = 6;
  let alleBoards = $state(false);
  const gezeigt = $derived(alleBoards || p.boards.length <= KURZ ? p.boards : []);

  // --- Konto ----------------------------------------------------------------------------------------------------------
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

{#if kontoDarf}
  <Zeile name="Kürzel" hinweis="Ein bis drei Buchstaben, gilt sofort für alle"><input name="kuerzel" class="eingabe kurz" value={p.kuerzel ?? ""} maxlength="3"
    aria-label="Kürzel von {p.name}" onchange={kuerzelSetzen} /></Zeile>
  <Zeile name="Farbe"><Farbwahl wert={p.farbe} waehlen={farbeSetzen} reihe wofuer="Farbe von {p.name}" /></Zeile>
{/if}

{#if p.boards.length > KURZ}
  <Zeile name="Boards"><button class="knopf klein" aria-expanded={alleBoards} onclick={() => (alleBoards = !alleBoards)}>
    <i class="fa-solid fa-chevron-{alleBoards ? 'up' : 'down'}"></i>{alleBoards ? "Zuklappen" : `${p.boards.length} Boards zeigen`}</button></Zeile>
{:else if !p.boards.length}
  <Zeile name="Boards"><span class="zusatz">Kein Board</span></Zeile>
{/if}
{#each gezeigt as br (br.board)}
  <div class="pw-e-zeile">
    <a class="name mit-punkt" href={boardPfad(br.kuerzel)}><span class="pw-farbpunkt" data-farbe={br.farbe}></span>{br.name}</a>
    <div class="wert">
      {#if br.verwalten && board(br.board)}
        <select name="rolle-{br.kuerzel}" class="eingabe mittel" value={br.rolle} disabled={einziger(br)} aria-label="Rolle von {p.name} in {br.name}"
                title={einziger(br) ? "Einziger Besitzer: erst den Besitz übertragen" : undefined} onchange={(e) => rolleWaehlen(br, e)}>
          {#each board(br.board)!.rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
        </select>
        {#if einziger(br)}
          <a class="knopf klein ohne" href={boardPfad(br.kuerzel, "einstellungen/personen")}><i class="fa-solid fa-crown"></i>Besitz übertragen</a>
        {:else}
          <button class="knopf klein ohne" disabled={austragen === br.board} onclick={() => (austragen = br.board)}>
            <i class="fa-solid fa-user-minus"></i>{p.zustand === "wartet" ? "Einladung zurücknehmen" : "Austragen"}</button>
        {/if}
      {:else}
        <span class="zusatz">{br.rollenname}, nur ansehen</span>
      {/if}
    </div>
  </div>
  {#if austragen === br.board}
    {@const f = folgen(br.board)}
    {#if p.zustand === "wartet"}
      <Loeschfrage frage="Die Einladung an {p.name} in {br.name} zurücknehmen?" knopf="Zurücknehmen" symbol="fa-user-minus"
                   bestaetigen={() => austragenBestaetigen(br.board)} abbrechen={() => (austragen = null)}>
        {p.name} sieht {br.name} dann auch nach der ersten Anmeldung nicht. Rückgängig ist danach möglich.</Loeschfrage>
    {:else}
      <Loeschfrage frage="{du ? 'Dich' : p.name} aus {br.name} austragen?" knopf="Austragen" symbol="fa-user-minus"
                   bestaetigen={() => austragenBestaetigen(br.board)} abbrechen={() => (austragen = null)}>
        {br.name} verschwindet aus der Seitenleiste {du ? "bei dir" : `von ${p.name}`}.
        {#if f.offen.length}Die Zuständigkeit fällt weg an {f.offen.join(", ")}.{:else}An keiner offenen Karte ist {du ? "du" : p.name} zuständig.{/if}
        {#if f.timer.length}Der laufende Timer an {f.timer.join(", ")} hält an und bucht.{/if}
        Rückgängig ist danach möglich.</Loeschfrage>
    {/if}
  {/if}
{/each}

{#if aufnehmen && frei.length}
  <Boardwahl boards={frei} knopf="Aufnehmen" symbol="fa-user-plus" ausfuehren={async (ids, rolle) => {
    const ok = await inBoardsEinladen(p.kellerwolke, ids, rolle);
    if (ok) aufnehmen = false;
    return ok;
  }} />
{/if}

<div class="pw-e-knoepfe">
  {#if frei.length}
    <button class="knopf ohne klein" aria-expanded={aufnehmen} onclick={() => (aufnehmen = !aufnehmen)}><i class="fa-solid fa-plus"></i>In Boards aufnehmen</button>
  {/if}
  {#if kontoDarf}
    <button class="knopf ohne klein" disabled={konto_ !== null} onclick={() => (konto_ = "zuruecksetzen")}><i class="fa-solid fa-rotate-left"></i>Konto zurücksetzen</button>
    <button class="knopf ohne klein gefahr" disabled={konto_ !== null} onclick={() => (konto_ = "loeschen")}><i class="fa-solid fa-user-xmark"></i>Konto löschen</button>
  {/if}
</div>
{#if konto_ && p.konto}
  <Endgueltig frage={konto_ === "loeschen" ? `Konto ${p.name} löschen?` : `Konto ${p.name} zurücksetzen?`} wort={p.name}
              knopf={konto_ === "loeschen" ? "Konto löschen" : "Konto zurücksetzen"} bestaetigen={kontoAusfuehren} abbrechen={() => (konto_ = null)}>
    <Kontofolgen konto={p.konto} loeschen={konto_ === "loeschen"} {du} />
    {konto_ === "loeschen" ? "Danach ist das Konto aus der Pinnwand verschwunden und abgemeldet; meldet es sich wieder an, ist es neu."
      : "Danach ist es wie bei der ersten Anmeldung."} Das lässt sich nicht rückgängig machen.
  </Endgueltig>
{/if}
