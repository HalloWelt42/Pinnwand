<script lang="ts">
  // Rahmen einer Seite in den Einstellungen eines Boards: Themenliste, Überschrift und Hilfe aus dem Thema, "Zum Board"
  // im Kopf. Wer das Recht des Themas nicht hat (Personen: "Mitglieder verwalten", sonst "Board verwalten"), sieht es
  // nur: alle Bedienelemente sind gesperrt, aufklappen geht weiter. Der Server prüft dasselbe.
  import type { Snippet } from "svelte";
  import { darf } from "../../../daten/abfragen";
  import { RECHTE } from "../../../daten/konstanten";
  import { stand } from "../../../daten/stand.svelte";
  import type { Board } from "../../../modell";
  import { boardPfad } from "../../../weg.svelte";
  import { boardThemen } from "../daten";
  import Rahmen from "./Rahmen.svelte";
  import { sperreSetzen } from "./sperre";

  let { board, seite, recht = "board.verwalten", knoepfe, children }: {
    board: Board; seite: string; recht?: string;
    /** Knöpfe im Kopf vor "Zum Board"; nur mit dem Recht des Themas */
    knoepfe?: Snippet;
    children: Snippet;
  } = $props();

  const themen = $derived(boardThemen(stand.moduleDa));
  const thema = $derived(themen.find((t) => t.id === seite)!);
  const gesperrt = $derived(!darf(board, recht));
  sperreSetzen(() => gesperrt);
  const hilfe = $derived<[string, string]>(seite === "module" ? ["module", "einschalten"] : ["boardeinstellungen", seite]);
</script>

<Rahmen titel={board.name} farbe={board.farbe} gruppen={[{ name: "", themen }]} thema={seite} ueberschrift={thema.name}
        pfad={(id) => boardPfad(board.kuerzel, `einstellungen/${id}`)} {hilfe}
        zustand={gesperrt ? `nur ansehen: dir fehlt das Recht ${RECHTE.find((r) => r.id === recht)?.name}` : ""} knoepfe={kopfknoepfe}>
  <fieldset class="pw-e-sperre" disabled={gesperrt} aria-label={thema.name}>{@render children()}</fieldset>
</Rahmen>

{#snippet kopfknoepfe()}
  {#if knoepfe && !gesperrt}{@render knoepfe()}{/if}
  <a class="knopf klein" href={boardPfad(board.kuerzel)}><i class="fa-solid fa-table-columns"></i>Zum Board</a>
{/snippet}
