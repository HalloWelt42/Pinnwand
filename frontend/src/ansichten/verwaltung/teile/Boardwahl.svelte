<script lang="ts">
  // Eine Person in mehrere Boards auf einmal aufnehmen: Boards anklicken, eine Rolle wählen, die es in allen gewählten
  // gibt, dann ausführen. Zum Einladen einer neuen und zum Aufnehmen einer vorhandenen Person.
  import type { Board } from "../../../modell";
  import Zeile from "./Zeile.svelte";

  let { boards, schonDrin = () => false, knopf, symbol, bereit = true, ausfuehren }: {
    /** Boards zur Wahl: in denen du Mitglieder verwalten darfst */
    boards: Board[];
    /** Boards, in denen es nichts zu tun gibt */
    schonDrin?: (b: Board) => boolean;
    knopf: string;
    symbol: string;
    /** fehlt sonst noch etwas (etwa die Person)? */
    bereit?: boolean;
    ausfuehren: (ids: string[], rolle: string) => Promise<boolean>;
  } = $props();

  let gewaehlt = $state<string[]>([]);
  let rolle = $state("mitglied");
  const ziele = $derived(boards.filter((b) => gewaehlt.includes(b.id) && !schonDrin(b)));
  /** Rollen, die es in allen gewählten Boards gibt (Namen aus dem ersten) */
  const rollen = $derived.by(() => {
    const quelle = ziele.length ? ziele : boards.slice(0, 1);
    return (quelle[0]?.rollen ?? []).filter((r) => quelle.every((b) => b.rollen.some((x) => x.id === r.id)));
  });
  $effect(() => { if (rollen.length && !rollen.some((r) => r.id === rolle)) rolle = rollen.find((r) => r.id === "mitglied")?.id ?? rollen[0].id; });

  const umschalten = (id: string) => { gewaehlt = gewaehlt.includes(id) ? gewaehlt.filter((x) => x !== id) : [...gewaehlt, id]; };
  async function los(): Promise<void> {
    if (await ausfuehren(ziele.map((b) => b.id), rolle)) gewaehlt = [];
  }
</script>

<Zeile name="Boards">
  <div class="pw-e-chips">
    {#each boards as b (b.id)}
      <button class="chip" class:aktiv={gewaehlt.includes(b.id)} aria-pressed={gewaehlt.includes(b.id)} disabled={schonDrin(b)}
              title={schonDrin(b) ? `Schon in ${b.name}` : undefined} onclick={() => umschalten(b.id)}>
        <span class="pw-farbpunkt" data-farbe={b.farbe}></span>{b.name}</button>
    {/each}
  </div>
</Zeile>
<Zeile name="Rolle">
  <select name="rolle" class="eingabe mittel" bind:value={rolle} aria-label="Rolle in den gewählten Boards">
    {#each rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
  </select>
  <button class="knopf" disabled={!bereit || !ziele.length} onclick={los}><i class="fa-solid {symbol}"></i>{knopf}</button>
</Zeile>
