<script lang="ts">
  // Eine Zeile einer Liste, die sich zum Bearbeiten aufklappt: zu trägt sie nur Name und das Wichtigste in festen
  // Spalten (Klasse der Spalten vom Aufrufer), offen darunter ihre Einstellungen auf einer ruhigen Fläche. Die ganze
  // Zeile klappt; Bedienelemente darin behalten ihren eigenen Klick. Der Öffner ist kein <button>: aufklappen und
  // ansehen darf auch, wem das Recht zum Ändern fehlt (gesperrtes fieldset im BoardRahmen).
  import type { Snippet } from "svelte";
  import { sperreLesen } from "./sperre";

  let { name, spalten, stift = false, offen, umschalten, kopf, children }: {
    /** wofür die Zeile steht, für Vorleser */
    name: string;
    /** Klasse mit den Spalten der Zeile (stil/einstellungen.css) */
    spalten: string;
    /** Stift statt Pfeil: die Zeile ist selbst das Ding, nicht eine Gruppe von Einstellungen */
    stift?: boolean;
    offen: boolean;
    umschalten: () => void;
    kopf: Snippet;
    children: Snippet;
  } = $props();

  const gesperrt = sperreLesen();
  const tun = $derived(offen ? "Zuklappen" : gesperrt() ? "Ansehen" : "Bearbeiten");

  function taste(e: KeyboardEvent): void {
    if (e.key !== "Enter" && e.key !== " ") return;
    e.preventDefault();
    umschalten();
  }
</script>

<article class="pw-e-klappe" class:offen aria-label={name}>
  <div class="pw-e-reihe {spalten}">
    {@render kopf()}
    <span role="button" tabindex="0" class="knopf ohne symbol klein oeffner" aria-expanded={offen} title={tun}
          aria-label="{name} {tun.toLowerCase()}" onclick={umschalten} onkeydown={taste}>
      <i class="fa-solid {offen ? 'fa-chevron-up' : stift && !gesperrt() ? 'fa-pen' : 'fa-chevron-down'}"></i></span>
  </div>
  {#if offen}<div class="pw-e-innen">{@render children()}</div>{/if}
</article>
