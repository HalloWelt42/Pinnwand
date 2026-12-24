<script lang="ts">
  // Eigene Felder des Boards: je Feld eine Zeile mit seiner Art, Reihenfolge per Ziehen am Symbol der Art (so stehen sie
  // im Kartendetail und auf der Karte). Aufgeklappt Name, Art, "auf der Karte zeigen", Optionen einer Auswahl, Löschen.
  // Die Art bleibt fest, sobald Karten Werte tragen; eine entfernte Option fällt an den Karten weg.
  import { dragHandle, dragHandleZone, type DndEvent } from "svelte-dnd-action";
  import { darf } from "../../../daten/abfragen";
  import {
    feldAendern, feldAnlegen, feldLoeschen, feldOption, felderOrdnen, kartenMitWert,
  } from "../../../daten/anwendung/boards.svelte";
  import type { Board, Feld, FeldArt } from "../../../modell";
  import { enter } from "../../../teile/taste";
  import Klappe from "../teile/Klappe.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Neu from "../teile/Neu.svelte";
  import Zeile from "../teile/Zeile.svelte";

  let { board }: { board: Board } = $props();

  const ARTEN: Record<FeldArt, { name: string; symbol: string; text: string }> = {
    text: { name: "Text", symbol: "fa-font", text: "Eine Zeile Text, etwa ein Kunde oder eine Auftragsnummer" },
    zahl: { name: "Zahl", symbol: "fa-hashtag", text: "Eine Zahl, etwa eine Stückzahl; die Liste sortiert sie der Größe nach" },
    datum: { name: "Datum", symbol: "fa-calendar-day", text: "Ein Tag, etwa ein Liefertermin" },
    auswahl: { name: "Auswahl", symbol: "fa-list", text: "Eine aus festen Optionen, etwa eine Maschine; im Filter wählbar" },
    verweis: { name: "Verweis", symbol: "fa-link", text: "Verweis auf eine andere Karte, etwa ihr Schlüssel" },
  };

  // Ziehen ordnet erst die Anzeige, das Ablegen ruft den Anwendungsfall
  let items = $state<Feld[]>([]);
  $effect(() => { items = [...board.felder]; });
  const ziehen = $derived(darf(board, "board.verwalten"));
  function erwaegen(e: CustomEvent<DndEvent<Feld>>): void { items = e.detail.items; }
  async function abgelegt(e: CustomEvent<DndEvent<Feld>>): Promise<void> {
    items = e.detail.items;
    await felderOrdnen(board.id, items.map((f) => f.id));
    items = [...board.felder];
  }

  const anzahl = (n: number) => `${n} ${n === 1 ? "Karte" : "Karten"}`;

  let offen = $state<string | null>(null);
  let loeschen = $state(false);
  let option = $state("");
  function umschalten(id: string): void {
    offen = offen === id ? null : id;
    loeschen = false;
    option = "";
  }

  async function umbenennen(f: Feld, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (feld.value.trim() === f.name || !(await feldAendern(board.id, f.id, { name: feld.value }))) feld.value = f.name;
  }
  /** Art wählen; abgelehnt steht wieder die bisherige im Feld */
  async function artWaehlen(f: Feld, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLSelectElement;
    if (!(await feldAendern(board.id, f.id, { art: feld.value as FeldArt }))) feld.value = f.art;
  }
  async function optionDazu(f: Feld): Promise<void> {
    if (await feldOption(board.id, f.id, option, true)) option = "";
  }
  async function loeschenBestaetigen(f: Feld): Promise<void> {
    if (await feldLoeschen(board.id, f.id)) umschalten(f.id);
  }
  /** anlegen als Text und gleich öffnen; ohne Werte lässt sich die Art noch wählen */
  async function anlegen(name: string): Promise<boolean> {
    const ok = await feldAnlegen(board.id, name, "text");
    if (ok) offen = board.felder.at(-1)?.id ?? null;
    return ok;
  }
</script>

<div class="pw-e-liste" use:dragHandleZone={{ items, flipDurationMs: 160, type: "feld", dropTargetStyle: {}, dragDisabled: !ziehen }}
     onconsider={erwaegen} onfinalize={abgelegt}>
  {#each items as f (f.id)}
    {@const mit = kartenMitWert(board.id, f.id)}
    <div>
      <Klappe name="Feld {f.name}" spalten="label" stift offen={offen === f.id} umschalten={() => umschalten(f.id)}>
        {#snippet kopf()}
          <span class="name"><span class="pw-e-griff" use:dragHandle aria-label="Feld {f.name} ziehen zum Umsortieren" title="Ziehen zum Umsortieren">
            <i class="fa-solid {ARTEN[f.art].symbol}"></i></span><span class="wort">{f.name}</span></span>
          <span class="neben">{ARTEN[f.art].name}</span>
        {/snippet}
        <Zeile name="Name"><input name="feldname" class="eingabe" value={f.name} aria-label="Name des Feldes" onchange={(e) => umbenennen(f, e)} /></Zeile>
        <Zeile name="Art" hinweis={ARTEN[f.art].text}>
          <select name="feldart" class="eingabe mittel" value={f.art} disabled={mit.length > 0} aria-label="Art des Feldes {f.name}" onchange={(e) => artWaehlen(f, e)}>
            {#each Object.entries(ARTEN) as [art, a] (art)}<option value={art} title={a.text}>{a.name}</option>{/each}
          </select>
          {#if mit.length}<span class="zusatz">fest, solange {anzahl(mit.length)} {mit.length === 1 ? "einen Wert trägt" : "Werte tragen"}</span>{/if}</Zeile>
        {#if f.art === "auswahl"}
          <Zeile name="Optionen">
            <div class="pw-e-chips">
              {#each f.optionen ?? [] as o (o)}
                <span class="chip">{o}<button class="knopf ohne symbol klein" title="Option {o} entfernen" aria-label="Option {o} entfernen"
                  onclick={() => feldOption(board.id, f.id, o, false)}><i class="fa-solid fa-xmark"></i></button></span>
              {/each}
              <input name="option" class="eingabe mittel" bind:value={option} placeholder="Option, Enter" aria-label="Option hinzufügen"
                     onkeydown={(e) => { if (enter(e)) void optionDazu(f); }} />
            </div></Zeile>
        {/if}
        <Zeile name="Auf der Karte" hinweis="Auch auf der Karte im Board zeigen, nicht nur im Kartendetail">
          <button class="schalter" class:an={f.aufKarte} role="switch" aria-checked={f.aufKarte} aria-label="{f.name} auf der Karte zeigen"
                  onclick={() => feldAendern(board.id, f.id, { aufKarte: !f.aufKarte })}></button></Zeile>
        <div class="pw-e-knoepfe"><button class="knopf ohne klein gefahr" disabled={loeschen} onclick={() => (loeschen = true)}>
          <i class="fa-solid fa-trash-can"></i>Feld löschen</button></div>
        {#if loeschen}
          <Loeschfrage frage="Feld {f.name} löschen?" knopf="Feld löschen" bestaetigen={() => loeschenBestaetigen(f)} abbrechen={() => (loeschen = false)}>
            {#if mit.length}{anzahl(mit.length)} {mit.length === 1 ? "trägt" : "tragen"} einen Wert ({mit.map((k) => k.schluessel).join(", ")});
              die Werte fallen mit dem Feld weg.{:else}Keine Karte trägt einen Wert.{/if}</Loeschfrage>
        {/if}
      </Klappe>
    </div>
  {/each}
</div>
<Neu was="Feld" {anlegen} />
