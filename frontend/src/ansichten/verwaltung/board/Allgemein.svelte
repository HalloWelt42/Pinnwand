<script lang="ts">
  // Allgemein: Name, Farbe, Art neuer Karten, ob Zeiten als Arbeit oder Freizeit zählen; ab wann liegende Karten
  // auffallen; wie lange erledigte bleiben; als Vorlage speichern. Board löschen legt es in den Papierkorb, auf Wunsch
  // (Recht "Papierkorb leeren") gleich endgültig, bestätigt mit dem Kürzel. Alles über die Anwendungsfälle.
  import { laufendAuf } from "../../../daten/abfragen";
  import {
    alsVorlageSpeichern, boardFarbeSetzen, boardUmbenennen, einstellungenSetzen, kartenartSetzen,
  } from "../../../daten/anwendung/boards.svelte";
  import { boardEndgueltig, boardInPapierkorb } from "../../../daten/anwendung/papierkorb.svelte";
  import { darf } from "../../../daten/abfragen";
  import Endgueltig from "../../../teile/Endgueltig.svelte";
  import { laufnummer, stand } from "../../../daten/stand.svelte";
  import type { Board, BoardEinstellungen } from "../../../modell";
  import { EINSTELLUNG_GRENZEN as GRENZEN } from "../../../regeln/board";
  import { Stufenwahl } from "appkern-oberflaeche";
  import Farbwahl from "../../../teile/Farbwahl.svelte";
  import Zahlfeld from "../../../teile/Zahlfeld.svelte";
  import { gehe } from "../../../weg.svelte";
  import { enter } from "../../../teile/taste";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Zeile from "../teile/Zeile.svelte";
  import BoardRahmen from "../teile/BoardRahmen.svelte";

  let { board }: { board: Board } = $props();

  const KARTENARTEN = [{ wert: "arbeit" as const, titel: "Arbeit", symbol: "fa-briefcase" }, { wert: "idee" as const, titel: "Idee", symbol: "fa-lightbulb" }];
  const ZEITARTEN = [{ wert: "arbeit", titel: "Arbeit", symbol: "fa-briefcase" }, { wert: "freizeit", titel: "Freizeit", symbol: "fa-mug-hot" }];

  const e = $derived(board.einstellungen);
  const karten = $derived(stand.karten.filter((k) => k.board === board.id));
  const laufend = $derived(karten.filter((k) => laufendAuf(k.id).length));
  const serien = $derived(stand.serien.filter((s) => s.board === board.id));
  const mitModulen = $derived(stand.moduleDa.length > 0);
  let vorlageOffen = $state(false);
  let vorlageName = $state("");
  /** Board löschen: erst der Papierkorb zur Wahl, von dort aus endgültig */
  let loeschen = $state<"" | "papierkorb" | "endgueltig">("");

  async function umbenennen(ev: Event): Promise<void> {
    const feld = ev.currentTarget as HTMLInputElement;
    if (!(await boardUmbenennen(board.id, feld.value))) feld.value = board.name;
  }
  function setzen(teil: Partial<BoardEinstellungen>): void {
    void einstellungenSetzen(board.id, teil);
  }
  async function vorlageSpeichern(): Promise<void> {
    if (await alsVorlageSpeichern(board.id, vorlageName)) vorlageOffen = false;
  }
  // erst zu Heute (wie beim Papierkorb), sonst meldet der Weg das verschwundene Board statt des Löschens
  function endgueltigLoeschen(bestaetigung: string): Promise<boolean> {
    const id = board.id;
    gehe("/heute");
    return boardEndgueltig(id, bestaetigung);
  }
  async function wegwerfen(): Promise<void> {
    const id = board.id;
    gehe("/heute");
    await boardInPapierkorb(id);
  }

  const anzahl = (n: number, eins: string, viele: string) => `${n} ${n === 1 ? eins : viele}`;
</script>

<BoardRahmen {board} seite="allgemein">
<section>
  <Zeile name="Name"><input name="boardname" class="eingabe" value={board.name} aria-label="Name des Boards" onchange={umbenennen} />
    <span class="zusatz" title="Fest seit dem Anlegen; nächste Karte {board.kuerzel}-{laufnummer(board.id) + 1}">Kürzel {board.kuerzel}</span></Zeile>
  <Zeile name="Farbe"><Farbwahl wert={board.farbe} waehlen={(f) => f && boardFarbeSetzen(board.id, f)} reihe wofuer="Farbe des Boards" /></Zeile>
  <Zeile name="Neue Karten sind" hinweis="Vorgabe beim Anlegen; bestehende Karten bleiben, wie sie sind">
    <Stufenwahl wert={board.kartenart} optionen={KARTENARTEN} beschriftung="Art neuer Karten" anzeige="text" onwahl={(art) => kartenartSetzen(board.id, art)} /></Zeile>
  <Zeile name="Zeiten zählen als" hinweis="Freizeit zählt nie ins Ist, in Überstunden oder in die Auslastung">
    <Stufenwahl wert={e.freizeit ? "freizeit" : "arbeit"} optionen={ZEITARTEN} beschriftung="Zeiten zählen als" anzeige="text"
                onwahl={(w) => setzen({ freizeit: w === "freizeit" })} /></Zeile>
</section>

<section>
  <h3>Liegende Karten<span class="zusatz">0 schaltet aus</span></h3>
  <Zeile name="Sanduhr gelb ab" hinweis="Tage seit dem letzten Wechsel der Spalte">
    <Zahlfeld schritte wert={e.alterungWarnung} setzen={(n) => setzen({ alterungWarnung: n ?? 0 })} min={GRENZEN.alterung[0]} max={GRENZEN.alterung[1]}
              name="Sanduhr gelb ab" einheit="Tagen" /></Zeile>
  <Zeile name="Sanduhr rot ab" hinweis="Tage seit dem letzten Wechsel der Spalte">
    <Zahlfeld schritte wert={e.alterungGefahr} setzen={(n) => setzen({ alterungGefahr: n ?? 0 })} min={GRENZEN.alterung[0]} max={GRENZEN.alterung[1]}
              name="Sanduhr rot ab" einheit="Tagen" />
    {#if e.alterungWarnung > 0 && e.alterungGefahr > 0 && e.alterungGefahr <= e.alterungWarnung}<span class="zusatz warnung">kommt vor Gelb</span>{/if}</Zeile>
  <Zeile name="Hängt ab" hinweis="Karten mit Priorität Hoch oder Dringend, die so lange nicht bewegt wurden, stehen in der Übersicht unter Hängt">
    <Zahlfeld schritte wert={e.haengtTage} setzen={(n) => setzen({ haengtTage: n ?? 0 })} min={GRENZEN.haengtTage[0]} max={GRENZEN.haengtTage[1]}
              name="Hängt ab" einheit="Tagen, nur Hoch & Dringend" /></Zeile>
</section>

<section>
  <h3>Erledigte Karten</h3>
  <Zeile name="Ins Archiv nach" hinweis="Ältere stehen nur noch im Archiv; eine größere Zahl holt sie zurück">
    <Zahlfeld schritte wert={e.archivTage} setzen={(n) => n !== undefined && setzen({ archivTage: n })} min={GRENZEN.archivTage[0]} max={GRENZEN.archivTage[1]}
              name="Ins Archiv nach" einheit="Tagen" /></Zeile>
  <Zeile name="Auf einmal laden" hinweis="So viele lädt die Erledigt-Spalte, beim Rollen die nächsten">
    <Zahlfeld schritte wert={e.ladeschritt} setzen={(n) => n !== undefined && setzen({ ladeschritt: n })} min={GRENZEN.ladeschritt[0]} max={GRENZEN.ladeschritt[1]}
              name="Auf einmal laden" einheit="Karten" /></Zeile>
</section>

<div class="pw-e-abschluss">
  {#if vorlageOffen}
    <input name="vorlagenname" class="eingabe" bind:value={vorlageName} aria-label="Name der Vorlage" placeholder="Name der Vorlage"
           onkeydown={(ev) => { if (enter(ev)) void vorlageSpeichern(); if (ev.key === "Escape") vorlageOffen = false; }} />
    <button class="knopf" disabled={!vorlageName.trim()} onclick={vorlageSpeichern}><i class="fa-solid fa-check"></i>Vorlage speichern</button>
    <button class="knopf ohne" onclick={() => (vorlageOffen = false)}>Abbrechen</button>
  {:else}
    <button class="knopf" title="Aufbau ohne Karten und Mitglieder: {anzahl(board.spalten.length, 'Spalte', 'Spalten')}, {anzahl(board.felder.length, 'Feld', 'Felder')}, {anzahl(board.labels.length, 'Label', 'Labels')}{mitModulen ? ' und die Module' : ''}"
            onclick={() => { vorlageOffen = true; vorlageName = board.name; }}><i class="fa-solid fa-copy"></i>Als Vorlage speichern</button>
    <button class="knopf ohne gefahr" disabled={!!loeschen} onclick={() => (loeschen = "papierkorb")}><i class="fa-solid fa-trash-can"></i>Board löschen</button>
  {/if}
</div>

{#if loeschen === "papierkorb"}
  <Loeschfrage frage="{board.name} in den Papierkorb legen?" knopf="In den Papierkorb" bestaetigen={wegwerfen} abbrechen={() => (loeschen = "")}>
    {anzahl(karten.length, "Karte geht", "Karten gehen")} mit, samt Kommentaren und Anhängen; wiederherstellen lässt es sich in den Einstellungen
    unter Boards, Papierkorb.
    {#if board.mitglieder.length > 1}{board.mitglieder.length === 2 ? "Die andere Person sieht" : `Die ${board.mitglieder.length - 1} anderen Mitglieder sehen`} es bis dahin nicht mehr.{/if}
    {#if laufend.length}Laufende Timer ({laufend.map((k) => k.schluessel).join(", ")}) halten an und buchen.{/if}
    {#if serien.length}{anzahl(serien.length, "Serie ruht", "Serien ruhen")} so lange.{/if}
    {#if darf(board, "papierkorb.leeren")}
      <button class="pw-e-verweis" onclick={() => (loeschen = "endgueltig")}>Ohne Papierkorb endgültig löschen</button>
    {/if}
  </Loeschfrage>
{:else if loeschen === "endgueltig"}
  <Endgueltig frage="{board.name} endgültig löschen?" wort={board.kuerzel} knopf="Board endgültig löschen" bestaetigen={endgueltigLoeschen}
              abbrechen={() => (loeschen = "")}>
    {anzahl(karten.length, "Karte geht", "Karten gehen")} mit, samt Kommentaren, Anhängen, Serien und Terminen.
    {#if board.mitglieder.length > 1}{board.mitglieder.length === 2 ? "Die andere Person verliert" : `Die ${board.mitglieder.length - 1} anderen Mitglieder verlieren`} das
      Board ebenfalls.{/if}
    {#if laufend.length}Laufende Timer ({laufend.map((k) => k.schluessel).join(", ")}) halten an und buchen.{/if}
    Gebuchte Zeiten bleiben unter dem Namen ihrer Karte stehen; deine löschst du danach unter Zeiten. Das lässt sich nicht rückgängig machen.
  </Endgueltig>
{/if}
</BoardRahmen>
