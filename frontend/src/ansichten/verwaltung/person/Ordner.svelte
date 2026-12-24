<script lang="ts">
  // Ordner: deine Ordner der Seitenleiste in ihrer Reihenfolge (Ziehen am Griff), umbenennen, löschen (ein leerer sofort
  // mit Rückgängig, einer mit Boards nach der Rückfrage; seine Boards stehen danach ohne Ordner), neu anlegen. Welches
  // Board in welchem Ordner liegt, wählt man bei den Boards. Ordner tragen keine Rechte.
  import { dragHandle, dragHandleZone, type DndEvent } from "svelte-dnd-action";
  import { boardGruppen } from "../../../daten/abfragen";
  import { ordnerAnlegen, ordnerLoeschen, ordnerOrdnen, ordnerUmbenennen } from "../../../daten/anwendung/boards.svelte";
  import { stand } from "../../../daten/stand.svelte";
  import type { Ordner } from "../../../modell";
  import AppRahmen from "../teile/AppRahmen.svelte";
  import Loeschfrage from "../teile/Loeschfrage.svelte";
  import Neu from "../teile/Neu.svelte";

  // Ziehen ordnet erst die Anzeige, das Ablegen ruft den Anwendungsfall; danach gilt die Reihenfolge des Servers
  let items = $state<Ordner[]>([]);
  $effect(() => { items = [...stand.ordner]; });
  function erwaegen(e: CustomEvent<DndEvent<Ordner>>): void { items = e.detail.items; }
  async function abgelegt(e: CustomEvent<DndEvent<Ordner>>): Promise<void> {
    items = e.detail.items;
    await ordnerOrdnen(items.map((o) => o.id));
    items = [...stand.ordner];
  }

  /** Boards eines Ordners, die du siehst */
  const inhalt = (o: Ordner) => boardGruppen().find((g) => g.ordner?.id === o.id)?.boards ?? [];

  async function umbenennen(o: Ordner, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    if (feld.value.trim() === o.name || !(await ordnerUmbenennen(o.id, feld.value))) feld.value = o.name;
  }

  let loeschen = $state<string | null>(null);
  async function loeschenBestaetigen(o: Ordner): Promise<void> {
    if (await ordnerLoeschen(o.id)) loeschen = null;
  }
  function loeschenKlick(o: Ordner): void {
    if (inhalt(o).length) loeschen = o.id;
    else void ordnerLoeschen(o.id);
  }
</script>

<AppRahmen seite="ordner">
  <div class="pw-e-liste" use:dragHandleZone={{ items, flipDurationMs: 160, type: "ordner", dropTargetStyle: {} }}
       onconsider={erwaegen} onfinalize={abgelegt}>
    {#each items as o (o.id)}
      {@const drin = inhalt(o)}
      <div>
        <div class="pw-e-reihe ordner">
          <span class="pw-e-griff" use:dragHandle aria-label="Ordner {o.name} ziehen zum Umsortieren" title="Ziehen zum Umsortieren"><i class="fa-solid fa-grip-vertical"></i></span>
          <input name="ordnername" class="eingabe" value={o.name} aria-label="Name des Ordners {o.name}" onchange={(e) => umbenennen(o, e)} />
          <span class="neben" title={drin.map((b) => b.name).join(", ")}>{drin.length} {drin.length === 1 ? "Board" : "Boards"}</span>
          <button class="knopf ohne symbol klein" title="Ordner {o.name} löschen; seine Boards bleiben" aria-label="Ordner {o.name} löschen"
                  disabled={loeschen === o.id} onclick={() => loeschenKlick(o)}><i class="fa-solid fa-trash-can"></i></button>
        </div>
        {#if loeschen === o.id}
          <Loeschfrage frage="Ordner {o.name} löschen?" knopf="Ordner löschen" bestaetigen={() => loeschenBestaetigen(o)} abbrechen={() => (loeschen = null)}>
            {drin.length === 1 ? "Sein Board" : `Seine ${drin.length} Boards`} ({drin.map((b) => b.name).join(", ")})
            {drin.length === 1 ? "steht" : "stehen"} danach ohne Ordner; an den Boards ändert sich nichts.</Loeschfrage>
        {/if}
      </div>
    {/each}
  </div>
  {#if !items.length}<p class="leise">Noch kein Ordner.</p>{/if}
  <Neu was="Ordner" anlegen={ordnerAnlegen} />
</AppRahmen>
