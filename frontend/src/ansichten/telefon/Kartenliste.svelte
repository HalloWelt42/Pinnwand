<script lang="ts">
  // Karten hinter einer Kennzahl der Boards am Telefon (HELF-582): was in Arbeit ist oder was hängt, je Board.
  import { boardlagen, type Boardlage } from "../../daten/boardlage";
  import type { Karte } from "../../modell";
  import TelefonSchale from "./TelefonSchale.svelte";
  import TelKarte from "./TelKarte.svelte";
  import { telPfad } from "./weg";

  let { teil }: { teil: "arbeit" | "haengt" } = $props();

  const karten = (l: Boardlage): Karte[] => (teil === "haengt" ? l.haengt : l.laeuft.map((x) => x.karte));
  const lagen = $derived(boardlagen().filter((l) => karten(l).length));
  const anzahl = $derived(lagen.reduce((n, l) => n + karten(l).length, 0));
</script>

<TelefonSchale titel={teil === "haengt" ? "Hängt" : "In Arbeit"} unter="{anzahl} {anzahl === 1 ? 'Karte' : 'Karten'}" reiter="boards" zurueck={telPfad("/boards")}>
  {#each lagen as l (l.board.id)}
    <section class="pw-tel-abschnitt" aria-label={l.board.name}>
      <div class="etikett"><span class="pw-farbpunkt" data-farbe={l.board.farbe}></span>{l.board.name}<span class="zaehler">{karten(l).length}</span></div>
      {#each karten(l) as k (k.id)}<TelKarte karte={k} von={teil} />{/each}
    </section>
  {:else}
    <div class="leer"><i class="fa-solid fa-circle-check"></i><h2>{teil === "haengt" ? "Nichts hängt." : "Gerade läuft nichts."}</h2></div>
  {/each}
</TelefonSchale>
