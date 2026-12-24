<script lang="ts">
  // Ganze Zahl in Grenzen (Tage, Karten, Grenze einer Spalte): Textfeld in der Zahlenschrift ohne Drehknöpfe; eine
  // Eingabe außerhalb der Grenzen wird nicht übernommen und sagt, warum. Leer heißt "keine", wo das erlaubt ist. Mit
  // `schritte` stehen Minus und Plus am Feld; mehrere Klicke hintereinander gelten als eine Änderung.
  import { onDestroy } from "svelte";

  let { wert, setzen, min, max, leer, name, einheit = "", schritte = false }: {
    wert: number | undefined;
    setzen: (n: number | undefined) => void;
    min: number;
    max: number;
    /** Text für ein leeres Feld (etwa "keine"); ohne ist leer nicht erlaubt */
    leer?: string;
    name: string;
    einheit?: string;
    schritte?: boolean;
  } = $props();

  /** so lange Ruhe nach dem letzten Klick auf Minus oder Plus, bis der Wert gilt (Millisekunden) */
  const RUHE_MS = 500;
  let fehler = $state("");
  /** geklickter, noch nicht übernommener Wert; null: keiner, undefined: leer */
  let geklickt = $state<number | undefined | null>(null);
  let warten: ReturnType<typeof setTimeout> | undefined;
  const gezeigt = $derived(geklickt === null ? wert : geklickt);

  function geklicktUebernehmen(): void {
    clearTimeout(warten);
    if (geklickt === null) return;
    const neu = geklickt;
    geklickt = null;
    if (neu !== wert) setzen(neu);
  }
  onDestroy(geklicktUebernehmen);

  /** ein Schritt; unter dem kleinsten Wert steht leer, wo das erlaubt ist */
  function schritt(d: 1 | -1): void {
    const n = gezeigt === undefined ? (d > 0 ? min : undefined) : gezeigt + d;
    geklickt = n === undefined ? undefined : n < min ? (leer !== undefined ? undefined : min) : Math.min(n, max);
    fehler = "";
    clearTimeout(warten);
    warten = setTimeout(geklicktUebernehmen, RUHE_MS);
  }

  function uebernehmen(e: Event): void {
    clearTimeout(warten);
    geklickt = null;
    const feld = e.currentTarget as HTMLInputElement;
    const t = feld.value.trim();
    if (!t && leer !== undefined) { fehler = ""; setzen(undefined); return; }
    const n = Number(t);
    if (!/^\d+$/.test(t) || n < min || n > max) {
      fehler = `Ganze Zahl von ${min} bis ${max.toLocaleString("de-DE")}${leer !== undefined ? `, leer: ${leer}` : ""}`;
      feld.value = wert === undefined ? "" : String(wert);
      return;
    }
    fehler = "";
    setzen(n);
  }
</script>

{#snippet feld()}
  <input name="zahl" class="eingabe" inputmode="numeric" value={gezeigt ?? ""} placeholder={leer ?? ""} aria-label={name} aria-invalid={!!fehler}
         onchange={uebernehmen} />
{/snippet}

<span class="pw-zahlfeld" class:schritte>
  {#if schritte}
    <span class="reihe">
      <button type="button" title="Weniger" aria-label="{name} verringern" disabled={gezeigt === undefined || (gezeigt <= min && leer === undefined)}
              onclick={() => schritt(-1)}><i class="fa-solid fa-minus"></i></button>
      {@render feld()}
      <button type="button" title="Mehr" aria-label="{name} erhöhen" disabled={gezeigt !== undefined && gezeigt >= max} onclick={() => schritt(1)}>
        <i class="fa-solid fa-plus"></i></button>
    </span>
  {:else}{@render feld()}{/if}
  <span class="einheit">{einheit ?? ""}</span>
  {#if fehler}<span class="fehler" role="alert">{fehler}</span>{/if}
</span>
