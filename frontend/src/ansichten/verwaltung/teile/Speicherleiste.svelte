<script lang="ts">
  // Leiste zum Speichern der Einstellungen der ganzen Pinnwand: Adressen und Schlüssel gehören zusammen und werden
  // gemeinsam geprüft, darum gelten sie erst mit Speichern. Sie steht nur da, solange etwas offen ist.
  import { einstellungen, einstellungenSpeichern, einstellungenVerwerfen, verbindungenPruefen } from "appkern-oberflaeche";
  import { melden } from "../../../daten/anwendung/meldung.svelte";

  const offen = $derived(Object.keys(einstellungen.entwurf).length);

  async function speichern(): Promise<void> {
    try {
      const n = await einstellungenSpeichern();
      melden(`${n} ${n === 1 ? "Einstellung" : "Einstellungen"} gespeichert`);
      void verbindungenPruefen();
    } catch (f) {
      melden(`Nicht gespeichert: ${f instanceof Error ? f.message : "die Pinnwand antwortet nicht"}`);
    }
  }
</script>

{#if offen}
  <div class="pw-e-speichern" role="status">
    <span><b>{offen}</b> {offen === 1 ? "Änderung" : "Änderungen"}</span>
    <button class="knopf haupt" onclick={speichern}><i class="fa-solid fa-floppy-disk"></i>Speichern</button>
    <button class="knopf ohne" onclick={einstellungenVerwerfen}>Verwerfen</button>
  </div>
{/if}
