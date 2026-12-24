<script lang="ts">
  // Einstellungen am Telefon: Darstellung dieses Geräts, der Weg zu den Hinweisen und Abmelden. Boards, Personen,
  // Verbindungen und Betrieb richtet man am Rechner ein.
  import { abmelden, Stufenwahl } from "appkern-oberflaeche";
  import Person from "../../board/Person.svelte";
  import { darstellung, darstellungSetzen, FARBSCHEMATA, SCHRIFTGROESSEN } from "../../darstellung.svelte";
  import { ICH } from "../../daten/ich";
  import { konto } from "../../daten/stand.svelte";
  import TelefonSchale from "./TelefonSchale.svelte";
  import { telPfad } from "./weg";
</script>

<TelefonSchale titel="Einstellungen" zurueck={telPfad("/heute")} glocke={false}>
  <div class="pw-tel-einst">
    <h2>Darstellung</h2>
    <div class="wahl"><span class="name">Farbschema</span><Stufenwahl gross wert={darstellung.thema} optionen={FARBSCHEMATA} beschriftung="Farbschema"
      anzeige="text" onwahl={(thema) => darstellungSetzen({ thema })} /></div>
    <div class="wahl"><span class="name">Schriftgröße</span><Stufenwahl gross wert={darstellung.schrift} optionen={SCHRIFTGROESSEN} beschriftung="Schriftgröße"
      anzeige="text" onwahl={(schrift) => darstellungSetzen({ schrift })} /></div>
    <h2>Mehr</h2>
    <a class="weiter" href={telPfad("/einstellungen/hinweise")}><i class="fa-solid fa-bell"></i>Hinweise<i class="fa-solid fa-chevron-right"></i></a>
    <div class="weiter"><Person id={ICH} />{konto(ICH).name}<button class="knopf ohne" onclick={abmelden}>Abmelden</button></div>
  </div>
</TelefonSchale>
