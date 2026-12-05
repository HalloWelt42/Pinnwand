<script lang="ts">
  // Heute: alles für dich aus allen Boards, in denen du Mitglied bist (Vorbild "Was steht an" der alten App). Links deine
  // Karten nach Fälligkeit, darüber was auf dich wartet ("Am Zug": Prüfen und Fragen deiner App-Zugänge), rechts Termine und heute fällige Serienkarten (nur mit dem Modul Serien), oben dein Timer
  // (nur mit Zeiterfassung). Abhaken, Timer und Zusagen
  // laufen über die Anwendungsfälle; jede Karte öffnet über ihren Pfad. Ohne Verbindung bleibt der letzte Stand sichtbar
  // und alles Schreibende ist gesperrt, damit nichts scheinbar gespeichert wird.
  import { Hilfepunkt } from "appkern-oberflaeche";
  import { meinTag, modulIrgendwo, timerVon, type MeinTag, type TagEintrag } from "../../daten/abfragen";
  import { liest, tagesplanText, vorlesen, vorlesenDa } from "../../daten/anwendung/vorlesen.svelte";
  import { uhr } from "../../daten/uhr.svelte";
  import { ICH } from "../../daten/ich";
  import { datumJahr } from "../../daten/format";
  import { board, karte, stand } from "../../daten/stand.svelte";
  import AmZugZeile from "./AmZugZeile.svelte";
  import HeuteZeile from "./HeuteZeile.svelte";
  import LaeuftGerade from "./LaeuftGerade.svelte";
  import Laufend from "./Laufend.svelte";
  import TerminZeile from "./TerminZeile.svelte";
  import { gleichBreit } from "../../teile/gleichbreit";
  import Schrittweise from "../../teile/Schrittweise.svelte";

  /** So viele Karten zeigen Liegengeblieben, Blockiert und Ohne Datum zuerst; "Mehr zeigen" holt die nächsten. Fälliges
   *  und Am Zug stehen immer ganz da: das soll niemand übersehen. */
  const SCHRITT = 20;
  const kennung = (e: TagEintrag): string => e.karte.id;

  /** Alles, was fällig ist (überfällig, heute, diese Woche, Serien heute) */
  function faellige(t: MeinTag): TagEintrag[] {
    return [...t.ueberfaellig, ...t.heute, ...t.woche, ...t.serien];
  }

  const getrennt = $derived(stand.verbindung === "getrennt");
  const serien = $derived(modulIrgendwo("serien"));
  const vorlesbar = $derived(vorlesenDa());
  const g = $derived(meinTag());
  const nichtsFaellig = $derived(faellige(g).length === 0);
  const termine = $derived(g.termine);
  // Liegengeblieben und Blockiert als eigene Abschnitte (wie in der alten App), jede Karte nur einmal: was schon wegen
  // Fälligkeit steht, steht nicht noch einmal; was liegt, steht nicht noch unter Blockiert oder Ohne Datum
  const liegt = $derived(g.liegengeblieben);
  const blockiert = $derived(g.blockiert.filter((e) => !liegt.includes(e)));
  const ohneDatumRest = $derived(g.ohneDatum.filter((e) => !liegt.includes(e) && !blockiert.includes(e)));
  const timer = $derived(timerVon(ICH));
  const timerKarte = $derived(timer ? karte(timer.karte) : undefined);
  /** Läuft gerade: alle laufenden Uhren deiner Boards außer deiner eigenen, verwaiste zuerst, sonst die längsten oben */
  const andereUhren = $derived(stand.timer.filter((t) => t.seit && t.id !== timer?.id)
    .sort((a, b) => Number(!!b.verwaist) - Number(!!a.verwaist) || a.seit!.localeCompare(b.seit!)));
  const boardZahl = $derived(stand.boards.filter((b) => b.mitglieder.some((m) => m.konto === ICH)).length);
  const plan = $derived(liest("tagesplan"));

  // Am Zug: Segment nur, wenn beide Arten warten; die Wahl gilt bis zum Verlassen der Seite
  let zugArt = $state<"alle" | "frage" | "pruefen">("alle");
  const fragen = $derived(g.amZug.filter((e) => e.zug.art === "frage").length);
  const zuPruefen = $derived(g.amZug.length - fragen);
  const zug = $derived(zugArt === "alle" ? g.amZug : g.amZug.filter((e) => e.zug.art === zugArt));

  const gruppen = $derived([
    { name: "Überfällig", symbol: "fa-triangle-exclamation", gefahr: true, liste: g.ueberfaellig, ruhig: "Nichts überfällig.", titel: "" },
    { name: "Heute", symbol: "fa-calendar-day", gefahr: false, liste: g.heute, ruhig: "Heute ist keine Karte fällig.", titel: "" },
    { name: "Diese Woche", symbol: "fa-calendar-week", gefahr: false, liste: g.woche, ruhig: "In den nächsten sieben Tagen ist nichts fällig.",
      titel: "Fällig in den nächsten sieben Tagen" },
  ]);

  function serienzeit(e: TagEintrag): string {
    return stand.serien.find((s) => s.id === e.karte.serie)?.uhrzeit ?? "";
  }
</script>

{#snippet ohneDatum()}
  <section class="pw-uebersicht-gruppe" aria-label="Ohne Datum">
    <h2 title="Dir zugewiesen, ohne Fälligkeit"><i class="fa-solid fa-inbox"></i>Ohne Datum<span class="zaehler">{ohneDatumRest.length}</span></h2>
    <Schrittweise liste={ohneDatumRest} schritt={SCHRITT} schluessel={kennung}>
      {#snippet eintrag(e)}<HeuteZeile eintrag={e} gesperrt={getrennt} />{/snippet}
      {#snippet leer()}<p class="pw-uebersicht-ruhig"><i class="fa-solid fa-circle-check"></i>Keine Karte ohne Fälligkeit.</p>{/snippet}
    </Schrittweise>
  </section>
{/snippet}

<div class="pw-uebersicht-seite">
  <div class="rahmen-kopf">
    <div class="seitenkopf">
      <h1>Heute<Hilfepunkt thema="heute" abschnitt="aufbau" /></h1>
      {#if vorlesbar}
        <div class="aktionen">
          <button class="knopf" class:aktiv={plan} aria-pressed={plan} title="Tagesplan vorlesen: Am Zug, Überfälliges, Heute, Termine und Serien"
                  onclick={() => vorlesen("tagesplan", tagesplanText(g, uhr.heute, serienzeit))}>
            <i class="fa-solid {plan ? 'fa-stop' : 'fa-volume-high'}"></i>{plan ? "Stopp" : "Vorlesen"}</button>
        </div>
      {/if}
      <div class="unterzeile">{datumJahr(uhr.heute, true)} · deine Karten{serien ? ", Termine und Serien" : ""} aus {boardZahl}
        {boardZahl === 1 ? "Board" : "Boards"}</div>
    </div>
    {#if getrennt || (timer && timerKarte)}
      <div class="pw-uebersicht-kopfteile">
        {#if getrennt}
          <div class="hinweis warnung"><i class="fa-solid fa-plug-circle-xmark"></i>
            <div><b>Keine Verbindung zum Server.</b> Du siehst den letzten Stand. Ändern ist gesperrt, bis sie wieder steht; was du
              jetzt tust, wird nicht gespeichert. Die Pinnwand verbindet sich von selbst neu.</div>
          </div>
        {/if}
        {#if timer && timerKarte}<Laufend {timer} karte={timerKarte} board={board(timerKarte.board)} gesperrt={getrennt} />{/if}
      </div>
    {/if}
  </div>

  <div class="spalten pw-uebersicht-spalten" class:einspaltig={!serien} use:gleichBreit={".titel > .pw-schluessel"}>
    <div class="rollfeld">
      {#if andereUhren.length}<LaeuftGerade uhren={andereUhren} gesperrt={getrennt} />{/if}
      {#if g.amZug.length}
        <section class="pw-uebersicht-gruppe" aria-label="Am Zug">
          <h2><i class="fa-solid fa-hand-point-right"></i>Am Zug<span class="zaehler">{g.amZug.length}</span><Hilfepunkt thema="heute" abschnitt="amzug" /></h2>
          <div class="pw-amzug-kopf">
            {#if fragen && zuPruefen}
              <div class="stufen" role="group" aria-label="Am Zug zeigen">
                {#each [["alle", "Alle", g.amZug.length], ["frage", "Fragen", fragen], ["pruefen", "Prüfen", zuPruefen]] as [w, n, z] (w)}
                  <button class:an={zugArt === w} aria-pressed={zugArt === w} onclick={() => (zugArt = w as typeof zugArt)}>{n} {z}</button>
                {/each}
              </div>
            {/if}
            <span class="pw-amzug-satz">Was auf dich wartet: Fragen deiner Helfer und Karten zur Prüfung, das Älteste unten.</span>
          </div>
          {#each zug as e (e.karte.id)}<AmZugZeile eintrag={e} gesperrt={getrennt} />{/each}
        </section>
      {/if}
      {#if nichtsFaellig}
        <div class="leer pw-uebersicht-nichts">
          <i class="fa-solid fa-mug-hot"></i>
          <h2>Heute ist nichts fällig</h2>
          <p>Keine überfällige Karte und nichts für heute oder die nächsten sieben Tage{serien ? ", keine Serie" : ""}. Was dir jemand
            zuweist, erscheint hier sofort.</p>
        </div>
      {:else}
        {#each gruppen as gr (gr.name)}
          <section class="pw-uebersicht-gruppe" aria-label={gr.name}>
            <h2 title={gr.titel || undefined} class:gefahr={gr.gefahr && gr.liste.length > 0}>
              <i class="fa-solid {gr.symbol}"></i>{gr.name}
              <span class="zaehler" class:gefahr={gr.gefahr && gr.liste.length > 0}>{gr.liste.length}</span></h2>
            {#each gr.liste as e (e.karte.id)}
              <HeuteZeile eintrag={e} gesperrt={getrennt} />
            {:else}
              <p class="pw-uebersicht-ruhig"><i class="fa-solid fa-circle-check"></i>{gr.ruhig}</p>
            {/each}
          </section>
        {/each}
      {/if}
      {#if liegt.length}
        <section class="pw-uebersicht-gruppe" aria-label="Liegengeblieben">
          <h2 title="Offen, ohne laufenden Timer und seit der Gefahrschwelle des Boards nicht bewegt"><i class="fa-solid fa-hourglass-end"></i>Liegengeblieben<span class="zaehler">{liegt.length}</span></h2>
          <Schrittweise liste={liegt} schritt={SCHRITT} schluessel={kennung}>
            {#snippet eintrag(e)}<HeuteZeile eintrag={e} gesperrt={getrennt} />{/snippet}
          </Schrittweise>
        </section>
      {/if}
      {#if blockiert.length}
        <section class="pw-uebersicht-gruppe" aria-label="Blockiert">
          <h2 title="Offen und blockiert, mit Grund"><i class="fa-solid fa-ban"></i>Blockiert<span class="zaehler">{blockiert.length}</span></h2>
          <Schrittweise liste={blockiert} schritt={SCHRITT} schluessel={kennung}>
            {#snippet eintrag(e)}<HeuteZeile eintrag={e} gesperrt={getrennt} />{/snippet}
          </Schrittweise>
        </section>
      {/if}
      {@render ohneDatum()}
    </div>
    {#if serien}
      <div class="rollfeld">
        <section class="pw-uebersicht-gruppe" aria-label="Termine heute">
          <h2><i class="fa-solid fa-calendar-check"></i>Termine heute<span class="zaehler">{termine.heute.length}</span></h2>
          {#each termine.heute as t (t.id)}
            <TerminZeile termin={t} gesperrt={getrennt} />
          {:else}
            <p class="pw-uebersicht-ruhig"><i class="fa-solid fa-circle-check"></i>Heute keine Termine.</p>
          {/each}
          {#if termine.woche.length}
            <div class="etikett">Nächste sieben Tage</div>
            {#each termine.woche as t (t.id)}<TerminZeile termin={t} mitTag gesperrt={getrennt} />{/each}
          {/if}
        </section>
        <section class="pw-uebersicht-gruppe" aria-label="Serien heute">
          <h2 title="Heute fällige Karten aus Serien"><i class="fa-solid fa-repeat"></i>Serien heute<span class="zaehler">{g.serien.length}</span></h2>
          {#each g.serien as e (e.karte.id)}
            <HeuteZeile eintrag={e} uhrzeit={serienzeit(e)} gesperrt={getrennt} />
          {:else}
            <p class="pw-uebersicht-ruhig"><i class="fa-solid fa-circle-check"></i>Heute ist keine Serie fällig.</p>
          {/each}
        </section>
      </div>
    {/if}
  </div>
</div>
