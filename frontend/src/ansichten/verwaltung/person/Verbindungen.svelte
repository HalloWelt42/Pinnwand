<script lang="ts">
  // Verbindungen der ganzen Pinnwand: je Dienst eine Zeile mit dem Stand, den der Server gerade geprüft hat, zum
  // Bearbeiten aufklappbar. Gespeichert wird mit der Leiste unten.
  import { einstellungen, verbindungen, verbindungenPruefen } from "appkern-oberflaeche";
  import { DIENSTE, type Dienst } from "../appfelder";
  import AppFelder from "../teile/AppFelder.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";
  import Klappe from "../teile/Klappe.svelte";

  let offen = $state("");
  $effect(() => { void verbindungenPruefen(); });

  /** Lampe und Wort: verbunden, gestört (mit Grund) oder nicht eingerichtet (dann fehlt der Dienst in der Liste) */
  function lage(d: Dienst): { art: string; wort: string; grund: string; fehlt?: boolean } {
    const v = verbindungen.liste.find((x) => x.name === d.name);
    if (v?.ok) return { art: "gut", wort: "verbunden", grund: v.meldung };
    if (!v && !verbindungen.geprueft) return { art: "", wort: "wird geprüft", grund: "" };
    if (!v || v.meldung === "nicht eingerichtet") return { art: "", wort: "nicht eingerichtet", grund: "", fehlt: true };
    return { art: "gefahr", wort: "gestört", grund: v.meldung };
  }
</script>

<AppRahmen seite="verbindungen" app>
  <div class="pw-e-liste">
    {#each DIENSTE as d (d.name)}
      {@const l = lage(d)}
      <Klappe name={d.name} spalten="dienst" offen={offen === d.name} umschalten={() => (offen = offen === d.name ? "" : d.name)}>
        {#snippet kopf()}
          <span class="name"><i class="fa-solid {d.symbol}"></i>{d.name}</span>
          <span class="verbindung" title={l.grund || undefined}><span class="lampe {l.art}"></span>{l.wort}</span>
          <span class="neben">{l.art === "gefahr" ? l.grund : d.wofuer}</span>
        {/snippet}
        {#if einstellungen.felder.length}<AppFelder felder={d.felder.filter((f) => !(l.fehlt && f.erstMitDienst))} />{/if}
      </Klappe>
    {/each}
  </div>
</AppRahmen>
