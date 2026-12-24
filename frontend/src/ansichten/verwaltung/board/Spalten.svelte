<script lang="ts">
  // Spalten: je Spalte eine Zeile (Reihenfolge per Ziehen am Griff, wie im Board), offen ist nur die gewählte. Darin
  // Name, Farbe, Symbol (Status im Kartendetail), Aufgabe (keine, hier läuft die Zeit, wartet auf Prüfung, erledigt; genau
  // eine Erledigt-Spalte je Board), Sortierung, Grenze oder Zeitfenster. Löschen fragt und sagt, wohin die Karten gehen:
  // verschieben (derselbe Weg wie Ziehen: Alter neu, Gruppe zieht mit, Grenze warnt) oder mit der Spalte in den Papierkorb
  // (Wiederherstellen an der alten Stelle, mit Zeiten). Die Erledigt-Spalte und die letzte Spalte bleiben.
  import { Stufenwahl } from "appkern-oberflaeche";
  import { dragHandle, dragHandleZone, type DndEvent } from "svelte-dnd-action";
  import { darf, laufendAuf, sortierungVorgabe, zeitDerKarte } from "../../../daten/abfragen";
  import { spalteAendern, spalteAnlegen, spaltenOrdnen, zurErledigtSpalte } from "../../../daten/anwendung/boards.svelte";
  import { spalteLoeschen } from "../../../daten/anwendung/papierkorb.svelte";
  import { dauer } from "../../../daten/format";
  import { kartenDerSpalte, stand } from "../../../daten/stand.svelte";
  import { SPALTENSORTIERUNGEN, spaltenSymbol, spaltensymbolStufen, ZEITFENSTER, ZEITFENSTER_VORGABE } from "../../../anzeige";
  import type { Board, Spalte, Spaltensortierung, Zeitfenster } from "../../../modell";
  import Farbwahl from "../../../teile/Farbwahl.svelte";
  import { EINSTELLUNG_GRENZEN as GRENZEN } from "../../../regeln/board";
  import Zahlfeld from "../../../teile/Zahlfeld.svelte";
  import Klappe from "../teile/Klappe.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Neu from "../teile/Neu.svelte";
  import Zeile from "../teile/Zeile.svelte";
  import BoardRahmen from "../teile/BoardRahmen.svelte";

  let { board }: { board: Board } = $props();

  // Ziehen ordnet erst die Anzeige, das Ablegen ruft den Anwendungsfall (wie im Board); bis zur Antwort bleibt die neue
  // Reihenfolge stehen, danach gilt die des Boards (bei einer Ablehnung wieder die alte)
  let items = $state<Spalte[]>([]);
  $effect(() => { items = [...board.spalten]; });
  const ziehen = $derived(darf(board, "board.verwalten"));
  function erwaegen(e: CustomEvent<DndEvent<Spalte>>): void { items = e.detail.items; }
  async function abgelegt(e: CustomEvent<DndEvent<Spalte>>): Promise<void> {
    items = e.detail.items;
    await spaltenOrdnen(board.id, items.map((s) => s.id));
    items = [...board.spalten];
  }

  const anzahl = (n: number, eins: string, viele: string) => `${n} ${n === 1 ? eins : viele}`;

  async function umbenennen(s: Spalte, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (feld.value.trim() === s.name || !(await spalteAendern(board.id, s.id, { name: feld.value }))) feld.value = s.name;
  }

  // Rückfrage beim Löschen: eine Ansichtssache, die Änderung kommt erst mit dem Knopf
  let loeschen = $state<string | null>(null);
  let weg = $state<"verschieben" | "papierkorb">("verschieben");
  let ziel = $state("");

  function fragen(id: string): void {
    const i = board.spalten.findIndex((s) => s.id === id);
    if (i < 0) return;
    loeschen = id;
    weg = "verschieben";
    ziel = (board.spalten.slice(0, i).reverse().find((s) => !s.erledigt) ?? board.spalten.find((s, j) => j > i && !s.erledigt))?.id ?? "";
  }
  async function bestaetigen(): Promise<void> {
    if (loeschen && await spalteLoeschen(board.id, loeschen, weg === "verschieben" ? ziel : undefined)) loeschen = null;
  }

  const fort = $derived(board.spalten.find((s) => s.id === loeschen));
  const betroffen = $derived(loeschen ? kartenDerSpalte(loeschen) : []);
  const zielSpalte = $derived(board.spalten.find((s) => s.id === ziel));
  const erste = $derived(board.spalten.find((s) => s.id !== loeschen));
  const gruppen = $derived(new Set(betroffen.map((k) => k.gruppe).filter(Boolean)));
  const mitgezogen = $derived(stand.karten.filter((k) => k.board === board.id && k.gruppe && gruppen.has(k.gruppe)
    && k.spalte !== loeschen && k.spalte !== ziel));
  const laufend = $derived(betroffen.filter((k) => laufendAuf(k.id).length));
  const zeit = $derived(betroffen.reduce((s, k) => s + zeitDerKarte(k.id), 0));
  const serien = $derived(stand.serien.filter((s) => s.board === board.id && s.zielspalte === loeschen));
  const danach = $derived(zielSpalte ? kartenDerSpalte(zielSpalte.id).length + betroffen.length + mitgezogen.length : 0);
  const ueberGrenze = $derived(zielSpalte?.grenze !== undefined && danach > zielSpalte.grenze);

  let offen = $state<string | null>(null);
  function umschalten(id: string): void {
    offen = offen === id ? null : id;
    loeschen = null;
  }

  // Aufgabe der Spalte: im Server zwei Schalter und die Erledigt-Spalte, hier eine Wahl
  type Aufgabe = "keine" | "zeit" | "pruefung" | "erledigt";
  const aufgabe = (s: Spalte): Aufgabe => (s.erledigt ? "erledigt" : s.pruefung ? "pruefung" : s.misst && board.module.zeiterfassung ? "zeit" : "keine");
  const AUFGABEN: Record<Aufgabe, [string, string]> = {
    keine: ["Keine", ""],
    zeit: ["Zeit läuft", "Ist ein Helfer-Zugang zuständig, läuft hier seine Zeit und bucht, wenn die Karte die Spalte verlässt"],
    pruefung: ["Prüfung", "Wer zuständig ist, ist am Zug: die Karte steht in Heute zum Abnehmen"],
    erledigt: ["Erledigt", "Genau eine je Board: ihre Karten gelten als erledigt, die bisherige wird offen"],
  };
  const aufgaben = $derived((["keine", "zeit", "pruefung", "erledigt"] as const).filter((a) => a !== "zeit" || board.module.zeiterfassung)
    .map((wert) => ({ wert, titel: AUFGABEN[wert][0], hinweis: AUFGABEN[wert][1] })));
  function aufgabeSetzen(s: Spalte, a: Aufgabe): void {
    if (a === "erledigt") void zurErledigtSpalte(board.id, s.id);
    else void spalteAendern(board.id, s.id, { pruefung: a === "pruefung", ...(board.module.zeiterfassung ? { misst: a === "zeit" } : {}) });
  }

  // neue Spalte: ans Ende, ohne Grenze, offen; alles andere stellt man danach in ihrer Zeile ein
  async function anlegen(name: string): Promise<boolean> {
    const ok = await spalteAnlegen(board.id, name, "himmel");
    if (ok) offen = board.spalten.at(-1)?.id ?? null;
    return ok;
  }
</script>

<BoardRahmen {board} seite="spalten">
<div class="pw-e-liste" use:dragHandleZone={{ items, flipDurationMs: 160, type: "spalte", dropTargetStyle: {}, dragDisabled: !ziehen }}
     onconsider={erwaegen} onfinalize={abgelegt}>
  {#each items as s (s.id)}
    {@const n = kartenDerSpalte(s.id).length}
    {@const auf = aufgabe(s)}
    <div>
      <Klappe name="Spalte {s.name}" spalten="spalte" offen={offen === s.id} umschalten={() => umschalten(s.id)}>
        {#snippet kopf()}
          <span class="pw-e-griff" use:dragHandle aria-label="Spalte {s.name} ziehen zum Umsortieren" title="Ziehen zum Umsortieren"><i class="fa-solid fa-grip-vertical"></i></span>
          <span class="name" data-farbe={s.farbe}><i class="fa-solid {spaltenSymbol(s) || 'fa-circle klein-punkt'} farbig"></i><span class="wort">{s.name}</span></span>
          <span class="neben">{anzahl(n, "Karte", "Karten")}</span>
          <span class="neben">{auf === "keine" ? "" : AUFGABEN[auf][0]}</span>
          <span class="neben">{SPALTENSORTIERUNGEN[sortierungVorgabe(s)].name}</span>
        {/snippet}
        <Zeile name="Name"><input name="spaltenname" class="eingabe" value={s.name} aria-label="Name der Spalte" onchange={(e) => umbenennen(s, e)} /></Zeile>
        <Zeile name="Farbe"><Farbwahl wert={s.farbe} waehlen={(f) => f && spalteAendern(board.id, s.id, { farbe: f })} reihe wofuer="Farbe der Spalte {s.name}" /></Zeile>
        <Zeile name="Symbol" hinweis="Zeichen der Spalte im Status des Kartendetails">
          <Stufenwahl wert={spaltenSymbol(s)} optionen={spaltensymbolStufen(s.farbe)} beschriftung="Symbol der Spalte {s.name}"
                      onwahl={(x) => spalteAendern(board.id, s.id, { symbol: x })} /></Zeile>
        <Zeile name="Aufgabe" hinweis={s.erledigt ? "Die Erledigt-Spalte gibt ihre Aufgabe ab, wenn eine andere sie bekommt" : ""}>
          <Stufenwahl wert={auf} optionen={aufgaben} gesperrt={s.erledigt} beschriftung="Aufgabe der Spalte {s.name}" anzeige="text"
                      onwahl={(a) => aufgabeSetzen(s, a)} /></Zeile>
        <Zeile name="Sortierung" hinweis="Im Board stellt jede Person es für sich um">
          <select name="sortierung" class="eingabe mittel" value={sortierungVorgabe(s)} aria-label="Sortierung der Spalte {s.name}"
                  onchange={(e) => spalteAendern(board.id, s.id, { sortierung: e.currentTarget.value as Spaltensortierung })}>
            {#each Object.entries(SPALTENSORTIERUNGEN) as [w, so] (w)}<option value={w} title={so.erklaerung}>{so.name}</option>{/each}
          </select></Zeile>
        {#if s.erledigt}
          <Zeile name="Zuerst zeigen" hinweis="Welche erledigten Karten das Board zuerst zeigt; im Board stellt jede Person es für sich um">
            <select name="zeitfenster" class="eingabe mittel" value={s.zeitfenster ?? ZEITFENSTER_VORGABE} aria-label="Zeitfenster der Spalte {s.name}"
                    onchange={(e) => spalteAendern(board.id, s.id, { zeitfenster: e.currentTarget.value as Zeitfenster })}>
              {#each Object.entries(ZEITFENSTER) as [w, t] (w)}<option value={w}>{t}</option>{/each}
            </select></Zeile>
        {:else}
          <Zeile name="Warnen ab" hinweis="Warnt, sobald mehr offene Karten in der Spalte liegen; hält nichts auf">
            <Zahlfeld schritte wert={s.grenze} setzen={(g) => spalteAendern(board.id, s.id, { grenze: g ?? null })} min={GRENZEN.grenze[0]} max={GRENZEN.grenze[1]}
                      leer="aus" name="Warnen ab" einheit="Karten" /></Zeile>
        {/if}
        <Zeile name="Anfangs eingeklappt" hinweis="Jede Person klappt sie im Board für sich um">
          <button class="schalter" class:an={!!s.eingeklappt} role="switch" aria-checked={!!s.eingeklappt} aria-label="Spalte {s.name} anfangs eingeklappt"
                  onclick={() => spalteAendern(board.id, s.id, { eingeklappt: !s.eingeklappt })}></button></Zeile>
        <Zeile name="Nur abgehakt" hinweis="Eine Karte mit offenem Punkt der Checkliste kommt nicht in diese Spalte; kommt hier einer dazu, geht sie zurück">
          <button class="schalter" class:an={!!s.nurAbgehakt} role="switch" aria-checked={!!s.nurAbgehakt} aria-label="Spalte {s.name} nimmt nur Karten mit abgehakter Checkliste"
                  onclick={() => spalteAendern(board.id, s.id, { nurAbgehakt: !s.nurAbgehakt })}></button></Zeile>
        {#if !s.erledigt && board.spalten.length > 1}
          <div class="pw-e-knoepfe"><button class="knopf ohne klein gefahr" disabled={loeschen === s.id} onclick={() => fragen(s.id)}>
            <i class="fa-solid fa-trash-can"></i>Spalte löschen</button></div>
        {/if}
        {#if loeschen === s.id && fort}
          <Loeschfrage frage="Spalte {fort.name} löschen?" knopf="Spalte löschen" bestaetigen={bestaetigen} abbrechen={() => (loeschen = null)}>
            {#if betroffen.length}Sie hat {anzahl(betroffen.length, "Karte", "Karten")}. Wohin damit?{:else}Sie ist leer.{/if}
            {#if betroffen.length}
              <div class="wahl pw-verwaltung-wahl">
                <label class:an={weg === "verschieben"}>
                  <input type="radio" name="wohin-{s.id}" value="verschieben" bind:group={weg} /><span class="kreis"></span>
                  <div><b>Karten verschieben nach
                    <select name="zielspalte" class="eingabe mittel" bind:value={ziel} aria-label="Zielspalte der Karten">
                      {#each board.spalten.filter((x) => x.id !== s.id) as x (x.id)}<option value={x.id}>{x.name}</option>{/each}
                    </select></b>
                    <span>Wie beim Ziehen: das Alter im Status beginnt neu, verknüpfte Karten ziehen mit.
                      {#if zielSpalte?.erledigt}Sie gelten dann als erledigt, laufende Timer halten an und buchen.{/if}
                      {#each mitgezogen as m (m.id)}{m.schluessel} zieht aus {board.spalten.find((x) => x.id === m.spalte)?.name} mit. {/each}</span>
                    {#if ueberGrenze && zielSpalte}
                      <span class="warnung">{zielSpalte.name} hat danach {danach} offene Karten, gewarnt wird ab {zielSpalte.grenze}.</span>
                    {/if}
                  </div>
                </label>
                <label class:an={weg === "papierkorb"}>
                  <input type="radio" name="wohin-{s.id}" value="papierkorb" bind:group={weg} /><span class="kreis"></span>
                  <div><b>Mit der Spalte in den Papierkorb</b>
                    <span>Samt {zeit ? `${dauer(zeit)} Stunden gebuchter Zeit, ` : ""}Kommentaren und Anhängen. Wiederherstellen bringt die Spalte an ihre alte
                      Stelle zurück, mit allem.{laufend.length ? ` Laufende Timer (${laufend.map((k) => k.schluessel).join(", ")}) halten an und buchen.` : ""}</span>
                  </div>
                </label>
              </div>
            {/if}
            {#each serien as se (se.id)}
              <p>Die Serie {se.titel} legt ihre Karten bisher hier an, künftig in {weg === "verschieben" && zielSpalte ? zielSpalte.name : erste?.name}.</p>
            {/each}
          </Loeschfrage>
        {/if}
      </Klappe>
    </div>
  {/each}
</div>
<Neu was="Spalte" {anlegen} />
</BoardRahmen>
