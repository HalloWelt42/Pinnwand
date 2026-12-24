<script lang="ts">
  // Allgemein: Farbschema und Schriftgröße dieses Geräts, dein Konto mit Kürzel, Abmelden; das eigene Konto zurücksetzen
  // oder löschen, bestätigt mit dem Namen (ohne Rückweg), vorher mit den Folgen vom Server.
  import { abmelden, Stufenwahl } from "appkern-oberflaeche";
  import Person from "../../../board/Person.svelte";
  import { darstellung, darstellungSetzen, FARBSCHEMATA, SCHRIFTGROESSEN } from "../../../darstellung.svelte";
  import { aussehenSetzen, kontoLoeschen, kontoZuruecksetzen } from "../../../daten/anwendung/konten.svelte";
  import { ICH } from "../../../daten/ich";
  import { konto } from "../../../daten/stand.svelte";
  import Endgueltig from "../../../teile/Endgueltig.svelte";
  import Kontofolgen from "../../../teile/Kontofolgen.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";
  import Zeile from "../teile/Zeile.svelte";

  const ich = $derived(konto(ICH));

  let offen = $state<"zuruecksetzen" | "loeschen" | null>(null);
  async function ausfuehren(bestaetigung: string): Promise<boolean> {
    const ok = offen === "loeschen" ? await kontoLoeschen(ICH, bestaetigung) : await kontoZuruecksetzen(ICH, bestaetigung);
    if (ok) offen = null;
    return ok;
  }
  async function kuerzelSetzen(e: Event): Promise<void> {
    const feld = e.currentTarget as HTMLInputElement;
    await aussehenSetzen(ICH, { kuerzel: feld.value });
    feld.value = ich.kuerzel;
  }
</script>

<AppRahmen seite="allgemein">
  <section>
    <h3>Darstellung<span class="zusatz">nur auf diesem Gerät</span></h3>
    <Zeile name="Farbschema"><Stufenwahl wert={darstellung.thema} optionen={FARBSCHEMATA} beschriftung="Farbschema" anzeige="text"
      onwahl={(thema) => darstellungSetzen({ thema })} /></Zeile>
    <Zeile name="Schriftgröße" hinweis="Ändert alle Schriften und Abstände zusammen"><Stufenwahl wert={darstellung.schrift} optionen={SCHRIFTGROESSEN}
      beschriftung="Schriftgröße" anzeige="text" onwahl={(schrift) => darstellungSetzen({ schrift })} /></Zeile>
  </section>
  <section>
    <h3>Konto</h3>
    <Zeile name="Angemeldet als" hinweis="Name und Kennung kommen aus der Kellerwolke"><Person id={ICH} /><b>{ich.name}</b>
      <span class="zusatz">Kellerwolke-Konto {ich.kellerwolke}</span></Zeile>
    <Zeile name="Kürzel auf Karten" hinweis="Ein bis drei Buchstaben, gilt sofort für alle">
      <input name="kuerzel" class="eingabe kurz" value={ich.kuerzel} maxlength="3" aria-label="Dein Kürzel" onchange={kuerzelSetzen} /></Zeile>
  </section>
  <div class="pw-e-abschluss">
    <button class="knopf" onclick={abmelden}><i class="fa-solid fa-right-from-bracket"></i>Abmelden</button>
    <button class="knopf ohne" disabled={offen !== null} onclick={() => (offen = "zuruecksetzen")}><i class="fa-solid fa-rotate-left"></i>Zurücksetzen</button>
    <button class="knopf ohne gefahr" disabled={offen !== null} onclick={() => (offen = "loeschen")}><i class="fa-solid fa-user-xmark"></i>Konto löschen</button>
  </div>
  {#if offen}
    <Endgueltig frage={offen === "loeschen" ? "Dein Konto löschen?" : "Dein Konto zurücksetzen?"} wort={ich.name}
                knopf={offen === "loeschen" ? "Konto löschen" : "Konto zurücksetzen"} bestaetigen={ausfuehren} abbrechen={() => (offen = null)}>
      <Kontofolgen konto={ICH} loeschen={offen === "loeschen"} du />
      {offen === "loeschen" ? "Danach bist du abgemeldet; meldest du dich wieder an, bist du neu." : "Danach ist es wie bei der ersten Anmeldung."}
      Das lässt sich nicht rückgängig machen.
    </Endgueltig>
  {/if}
</AppRahmen>
