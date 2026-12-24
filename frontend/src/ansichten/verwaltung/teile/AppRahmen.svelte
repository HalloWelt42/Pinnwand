<script lang="ts">
  // Rahmen einer Seite der Einstellungen: Themenliste, Überschrift und Hilfe aus der Kennung der Seite; Seiten unter
  // einem Thema (Ordner, Papierkorb) tragen den Weg zurück. Mit `app` liest er die Einstellungen der ganzen Pinnwand
  // und zeigt unten die Leiste zum Speichern.
  import { einstellungenLaden } from "appkern-oberflaeche";
  import type { Snippet } from "svelte";
  import { APP_THEMEN, UNTERSEITEN } from "../daten";
  import Rahmen from "./Rahmen.svelte";
  import Speicherleiste from "./Speicherleiste.svelte";

  let { seite, app = false, knoepfe, children }: { seite: string; app?: boolean; knoepfe?: Snippet; children: Snippet } = $props();

  const unter = $derived(UNTERSEITEN[seite]);
  const thema = $derived(APP_THEMEN.flatMap((g) => g.themen).find((t) => t.id === (unter?.unter ?? seite))!);
  const pfad = (id: string) => `/einstellungen/${id}`;

  let fehler = $state("");
  $effect(() => {
    if (app) einstellungenLaden().then(() => (fehler = ""), () => (fehler = "Die Einstellungen ließen sich nicht laden, die Pinnwand antwortet gerade nicht."));
  });
</script>

{#snippet leiste()}<Speicherleiste />{/snippet}

<Rahmen titel="Einstellungen" gruppen={APP_THEMEN} {pfad} thema={thema.id} ueberschrift={unter?.name ?? thema.name}
        hilfe={["einstellungen", seite]} zurueck={unter && { pfad: pfad(thema.id), name: thema.name }} {knoepfe} unten={app ? leiste : undefined}>
  {#if fehler}<p class="pw-e-fehler" role="alert">{fehler}</p>{/if}
  {@render children()}
</Rahmen>
