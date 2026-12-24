<script lang="ts">
  // Mitglieder des Boards: je Person ihre Rolle, seit wann, und entfernen (vorher die Folgen an den Karten; eine
  // wartende Einladung wird zurückgenommen). Ein Board hat immer einen Besitzer: Wählt der einzige für sich eine andere
  // Rolle, fragt die Zeile, wer den Besitz übernimmt.
  import { laufendAuf } from "../../../daten/abfragen";
  import { besitzUebertragen, mitgliedEntfernen, rolleSetzen } from "../../../daten/anwendung/boards.svelte";
  import { ICH } from "../../../daten/ich";
  import { datum } from "../../../daten/format";
  import { konto, stand } from "../../../daten/stand.svelte";
  import Person from "../../../board/Person.svelte";
  import type { Board, Mitglied } from "../../../modell";
  import { modulAn } from "../../../regeln/board";
  import Loeschfrage from "../teile/Loeschfrage.svelte";

  let { board }: { board: Board } = $props();

  /** Name eines Mitglieds: aus seinem Konto, sonst (wartet noch) sein Kontoname der Kellerwolke */
  const name = (m: Mitglied) => (m.konto ? konto(m.konto).name : m.kellerwolke);
  const einziger = (m: Mitglied) => m.rolle === "besitzer" && board.mitglieder.filter((x) => x.rolle === "besitzer").length === 1;
  /** an wen der Besitz gehen kann: wer schon angemeldet war, außer dir */
  const nachfolger = $derived(board.mitglieder.filter((m) => m.konto && m.konto !== ICH));
  const zeiten = $derived(modulAn(board, "zeiterfassung", stand.moduleDa));
  const offeneKarten = (k: string) => stand.karten.filter((x) => x.board === board.id && x.art !== "vorschlag" && x.zustaendig.includes(k)
    && !board.spalten.find((s) => s.id === x.spalte)?.erledigt);
  const timer = (k: string) => stand.karten.filter((x) => x.board === board.id && laufendAuf(x.id).some((t) => t.konto === k));

  /** warum die Rolle feststeht; leer: sie lässt sich wählen */
  function fest(m: Mitglied): string {
    if (!einziger(m)) return "";
    if (m.konto !== ICH) return "Einziger Besitzer: den Besitz überträgt nur die Person selbst";
    return nachfolger.length ? "" : "Einziger Besitzer: erst muss sich ein weiteres Mitglied einmal angemeldet haben";
  }

  let entfernen = $state<string | null>(null);
  /** deine Rolle nach der Übergabe; null: keine Übergabe offen */
  let ichWerde = $state<string | null>(null);
  let an = $state("");

  async function rolleWaehlen(m: Mitglied, e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLSelectElement;
    const neu = feld.value;
    if (einziger(m)) {
      feld.value = m.rolle;
      ichWerde = neu;
      an = nachfolger[0]?.kellerwolke ?? "";
      return;
    }
    if (!(await rolleSetzen(board.id, m.kellerwolke, neu))) feld.value = m.rolle;
  }
  async function entfernenBestaetigen(m: Mitglied): Promise<void> {
    if (await mitgliedEntfernen(board.id, m.kellerwolke)) entfernen = null;
  }
  async function uebertragenBestaetigen(): Promise<void> {
    if (ichWerde && (await besitzUebertragen(board.id, an, ichWerde))) ichWerde = null;
  }
</script>

<div class="pw-e-liste">
  {#each board.mitglieder as m (m.kellerwolke)}
    <div class="pw-e-reihe mitglied">
      <span class="name" title={m.kellerwolke}>{#if m.konto}<Person id={m.konto} />{:else}<span class="pw-personenwahl-neu"><i class="fa-solid fa-user-clock"></i></span>{/if}
        <span class="wort">{name(m)}{m.konto === ICH ? " (du)" : ""}</span></span>
      <select name="mitgliedsrolle" class="eingabe" value={m.rolle} disabled={!!fest(m)} aria-label="Rolle von {name(m)}" title={fest(m) || undefined}
              onchange={(e) => rolleWaehlen(m, e)}>
        {#each board.rollen as r (r.id)}<option value={r.id}>{r.name}</option>{/each}
      </select>
      <span class="neben" title={m.konto ? undefined : "Eingeladen, wartet auf die erste Anmeldung"}>{m.konto ? `seit ${datum(m.seit)}` : "wartet"}</span>
      {#if einziger(m)}<span></span>{:else}
        <button class="knopf ohne symbol klein" title={m.konto ? `${name(m)} entfernen` : "Einladung zurücknehmen"}
                aria-label={m.konto ? `${name(m)} entfernen` : `Einladung an ${name(m)} zurücknehmen`} disabled={entfernen === m.kellerwolke}
                onclick={() => (entfernen = m.kellerwolke)}><i class="fa-solid fa-xmark"></i></button>{/if}
    </div>
    {#if entfernen === m.kellerwolke}
      {@const offen = m.konto ? offeneKarten(m.konto) : []}
      {@const laeuft = m.konto ? timer(m.konto) : []}
      {#if m.konto}
        <Loeschfrage frage="{name(m)} aus dem Board entfernen?" knopf="Entfernen" symbol="fa-user-xmark" bestaetigen={() => entfernenBestaetigen(m)}
                     abbrechen={() => (entfernen = null)}>
          Das Board verschwindet aus der Seitenleiste von {name(m)}.
          {#if offen.length}An {offen.length === 1 ? "einer offenen Karte" : `${offen.length} offenen Karten`} ({offen.map((k) => k.schluessel).join(", ")})
            fällt die Zuständigkeit weg.{/if}
          {#if laeuft.length}Der laufende Timer an {laeuft.map((k) => k.schluessel).join(", ")} hält an und bucht.{/if}
          {#if zeiten}Gebuchte Zeiten bleiben an den Karten und im Zeitkonto.{/if}</Loeschfrage>
      {:else}
        <Loeschfrage frage="Einladung an {m.kellerwolke} zurücknehmen?" knopf="Zurücknehmen" symbol="fa-user-xmark" bestaetigen={() => entfernenBestaetigen(m)}
                     abbrechen={() => (entfernen = null)}>
          Die Person hat sich noch nie angemeldet; das Board steht dann nicht mehr für sie bereit.</Loeschfrage>
      {/if}
    {/if}
    {#if ichWerde && einziger(m)}
      <Loeschfrage frage="Besitz übertragen?" knopf="Übertragen" symbol="fa-crown" gefahr={false} bestaetigen={uebertragenBestaetigen} abbrechen={() => (ichWerde = null)}>
        Du wirst {board.rollen.find((r) => r.id === ichWerde)?.name}. Board, Rollen und Mitglieder verwaltet dann
        <select name="neuer-besitzer" class="eingabe mittel" bind:value={an} aria-label="Neuer Besitzer">
          {#each nachfolger as x (x.kellerwolke)}<option value={x.kellerwolke}>{name(x)}</option>{/each}
        </select></Loeschfrage>
    {/if}
  {/each}
</div>
