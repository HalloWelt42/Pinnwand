<script lang="ts">
  // Hinweise einstellen am Telefon: je Art und Weg ein Schalter (gilt am Konto), darunter die Mitteilungen dieses Telefons.
  import { wegeDa } from "../../daten/anwendung/hinweise.svelte";
  import Hinweiswege from "../../teile/Hinweiswege.svelte";
  import Mitteilungen from "../../teile/Mitteilungen.svelte";
  import TelefonSchale from "./TelefonSchale.svelte";
  import { telPfad } from "./weg";

  const mitPush = $derived(wegeDa().some((w) => w.id === "push"));
</script>

<TelefonSchale titel="Hinweise" zurueck={telPfad("/einstellungen")} glocke={false}>
  <div class="pw-tel-einst">
    <Hinweiswege />
    {#if mitPush}<h2>Dieses Telefon</h2><Mitteilungen nurDieses />{/if}
  </div>
</TelefonSchale>
