<script lang="ts">
  // Rahmen aller Einstellungen, der eigenen, der ganzen Pinnwand und eines Boards (HELF-585): links die Themen, rechts
  // das gewählte in einer Spalte mit eigenem Rollfeld. Keine Kästen, keine Linien: Abstand und Schrift gliedern, und
  // Name und Bedienelement stehen auf jeder Seite in derselben Flucht (Zeile, Klappe).
  import { Hilfepunkt } from "appkern-oberflaeche";
  import type { Snippet } from "svelte";
  import type { Farbe } from "../../../modell";
  import type { Themengruppe } from "../daten";

  let { titel, farbe, gruppen, pfad, thema, ueberschrift, hilfe, zurueck, zustand = "", knoepfe, unten, children }: {
    titel: string;
    /** Farbpunkt vor dem Titel (Board) */
    farbe?: Farbe;
    gruppen: readonly Themengruppe[];
    /** Adresse eines Themas */
    pfad: (id: string) => string;
    /** gewähltes Thema */
    thema: string;
    ueberschrift: string;
    /** Stelle der Hilfe: Thema und Abschnitt */
    hilfe: readonly [string, string];
    /** eine Seite unter einem Thema: der Weg zurück dorthin */
    zurueck?: { pfad: string; name: string };
    /** ein Wort zum Zustand neben der Überschrift (etwa nur ansehen) */
    zustand?: string;
    /** Knöpfe rechts neben der Überschrift */
    knoepfe?: Snippet;
    /** feste Leiste unter dem Rollfeld */
    unten?: Snippet;
    children: Snippet;
  } = $props();
</script>

<div class="pw-e">
  <div class="pw-e-raster">
    <nav class="pw-e-themen" aria-label={titel}>
      <h1>{#if farbe}<span class="pw-farbpunkt" data-farbe={farbe}></span>{/if}<span>{titel}</span></h1>
      {#each gruppen as g (g.name)}
        <div class="gruppe">
          {#if g.name}<span class="name">{g.name}</span>{/if}
          {#each g.themen as t (t.id)}
            <a href={pfad(t.id)} class:aktiv={t.id === thema} aria-current={t.id === thema ? "page" : undefined}>
              <i class="fa-solid {t.symbol}"></i>{t.name}</a>
          {/each}
        </div>
      {/each}
    </nav>
    <div class="pw-e-seite">
      <header class="pw-e-kopf">
        {#if zurueck}<a class="knopf ohne symbol klein" href={zurueck.pfad} title="Zurück zu {zurueck.name}" aria-label="Zurück zu {zurueck.name}">
          <i class="fa-solid fa-chevron-left"></i></a>{/if}
        <h2>{ueberschrift}<Hilfepunkt thema={hilfe[0]} abschnitt={hilfe[1]} titel="Hilfe zu {ueberschrift}" /></h2>
        {#if zustand}<span class="zustand"><i class="fa-solid fa-eye"></i>{zustand}</span>{/if}
        {#if knoepfe}<span class="rechts">{@render knoepfe()}</span>{/if}
      </header>
      <div class="rollfeld"><div class="pw-e-inhalt">{@render children()}</div></div>
      {#if unten}{@render unten()}{/if}
    </div>
  </div>
</div>
