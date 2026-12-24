<script lang="ts">
  // Labels des Boards: je Label eine Zeile mit der Zahl seiner Karten, aufgeklappt Name, Farbe und Löschen. Umbenennen
  // und Umfärben gelten sofort auf allen Karten (Karten tragen das Label, nicht seinen Text); Löschen sagt vorher, an
  // welchen Karten es hängt. Namen sind ohne Beachtung von Groß und klein eindeutig.
  import { labelAendern, labelAnlegen, labelLoeschen, labelVergeben } from "../../../daten/anwendung/boards.svelte";
  import { stand } from "../../../daten/stand.svelte";
  import type { Board, Label } from "../../../modell";
  import Farbwahl from "../../../teile/Farbwahl.svelte";
  import Klappe from "../teile/Klappe.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Neu from "../teile/Neu.svelte";
  import Zeile from "../teile/Zeile.svelte";

  let { board }: { board: Board } = $props();

  const tragen = (id: string) => stand.karten.filter((k) => k.board === board.id && k.labels.includes(id));

  let offen = $state<string | null>(null);
  let loeschen = $state(false);
  function umschalten(id: string): void {
    offen = offen === id ? null : id;
    loeschen = false;
  }

  async function umbenennen(l: Label, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (feld.value.trim() === l.name || !(await labelAendern(board.id, l.id, { name: feld.value }))) feld.value = l.name;
  }
  async function loeschenBestaetigen(l: Label): Promise<void> {
    if (await labelLoeschen(board.id, l.id)) umschalten(l.id);
  }
  function pruefen(name: string): string {
    const doppelt = labelVergeben(board, name);
    return doppelt ? `Das Label ${doppelt} gibt es schon.` : "";
  }
  /** anlegen und gleich öffnen, um die Farbe zu wählen */
  async function anlegen(name: string): Promise<boolean> {
    const ok = await labelAnlegen(board.id, name, "himmel");
    if (ok) offen = board.labels.at(-1)?.id ?? null;
    return ok;
  }
</script>

<div class="pw-e-liste">
  {#each board.labels as l (l.id)}
    {@const karten = tragen(l.id)}
    <Klappe name="Label {l.name}" spalten="label" stift offen={offen === l.id} umschalten={() => umschalten(l.id)}>
      {#snippet kopf()}
        <span class="name"><span class="pw-farbpunkt" data-farbe={l.farbe}></span><span class="wort">{l.name}</span></span>
        <span class="neben">{karten.length} {karten.length === 1 ? "Karte" : "Karten"}</span>
      {/snippet}
      <Zeile name="Name"><input name="labelname" class="eingabe" value={l.name} aria-label="Name des Labels {l.name}" onchange={(e) => umbenennen(l, e)} /></Zeile>
      <Zeile name="Farbe"><Farbwahl wert={l.farbe} waehlen={(f) => f && labelAendern(board.id, l.id, { farbe: f })} reihe wofuer="Farbe des Labels {l.name}" /></Zeile>
      <div class="pw-e-knoepfe"><button class="knopf ohne klein gefahr" disabled={loeschen} onclick={() => (loeschen = true)}>
        <i class="fa-solid fa-trash-can"></i>Label löschen</button></div>
      {#if loeschen}
        <Loeschfrage frage="Label {l.name} löschen?" knopf="Label löschen" bestaetigen={() => loeschenBestaetigen(l)} abbrechen={() => (loeschen = false)}>
          {#if karten.length}Es hängt an {karten.length === 1 ? "einer Karte" : `${karten.length} Karten`} ({karten.map((k) => k.schluessel).join(", ")});
            dort fällt es weg, sonst ändert sich nichts an den Karten.{:else}Keine Karte trägt es.{/if}</Loeschfrage>
      {/if}
    </Klappe>
  {/each}
</div>
<Neu was="Label" {pruefen} {anlegen} />
