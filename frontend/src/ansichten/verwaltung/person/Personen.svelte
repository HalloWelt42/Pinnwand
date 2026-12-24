<script lang="ts">
  // Personen (HELF-339): alle Personen deiner Boards, als Besitzer der App alle Personen samt wartender Einladungen,
  // App-Zugängen und wer die App nutzen darf. Einladen in mehrere Boards auf einmal; je Person aufklappbar: Kürzel und
  // Farbe, Rolle je Board, austragen, in weitere Boards aufnehmen, Konto zurücksetzen oder löschen. Ändern geht nur in
  // Boards, in denen du Mitglieder verwalten darfst (der Server prüft es). Die Übersicht liest der Server; sie wird neu
  // gelesen, sobald sich Boards oder Konten im Stand ändern. Darunter, wer sich überhaupt anmelden darf.
  import { Stufenwahl } from "appkern-oberflaeche";
  import { darf, kellerwolkePersonen, nachName } from "../../../daten/abfragen";
  import { inBoardsEinladen, personenLesen } from "../../../daten/anwendung/personen.svelte";
  import { ICH } from "../../../daten/ich";
  import { konto, stand } from "../../../daten/stand.svelte";
  import Person from "../../../board/Person.svelte";
  import type { KellerwolkePerson, Person as PersonDaten, Personen, Zugangsart } from "../../../modell";
  import { ANMELDUNG } from "../appfelder";
  import AppFelder from "../teile/AppFelder.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";
  import Boardwahl from "../teile/Boardwahl.svelte";
  import Einladungsperson from "../teile/Einladungsperson.svelte";
  import Klappe from "../teile/Klappe.svelte";
  import Zeile from "../teile/Zeile.svelte";
  import PersonBearbeiten from "./PersonBearbeiten.svelte";

  let liste = $state<Personen | null>(null);
  let fehler = $state("");
  const zeichen = $derived(stand.boards.map((b) => b.id + b.mitglieder.map((m) => m.kellerwolke + m.rolle + m.konto).join()).join("|")
    + stand.konten.map((k) => k.id + k.kuerzel + k.farbe).join());
  $effect(() => {
    void zeichen;
    const ab = new AbortController();
    personenLesen(ab.signal).then((p) => { liste = p; fehler = ""; }, (e: Error) => { if (!ab.signal.aborted) fehler = e.message; });
    return () => ab.abort();
  });

  // --- Auswahl: erst ab einer langen Liste nötig ----------------------------------------------------------------------
  const FILTER_AB = 9;
  type Filter = "alle" | "menschen" | "apps" | "wartet";
  let filter = $state<Filter>("alle");
  const passt: Record<Filter, (p: PersonDaten) => boolean> = {
    alle: () => true,
    menschen: (p) => p.zustand === "angemeldet" && !p.app,
    apps: (p) => !!p.app,
    wartet: (p) => p.zustand !== "angemeldet",
  };
  const personen = $derived(liste?.personen ?? []);
  const lang = $derived(personen.length >= FILTER_AB);
  const stufen = $derived(([["alle", "Alle"], ["menschen", "Menschen"], ["apps", "Apps"], ["wartet", "Wartet"]] as [Filter, string][])
    .map(([wert, name]) => ({ wert, titel: `${name} ${personen.filter(passt[wert]).length}` })));
  const gezeigt = $derived(lang ? personen.filter(passt[filter]) : personen);
  let offen = $state<string | null>(null);

  const ZUGANG: Record<Zugangsart, [string, string]> = {
    besitzer: ["Besitzer", "Besitzt die App und darf sie immer nutzen"],
    freigeschaltet: ["Freigeschaltet", "Darf die App nutzen, seit der ersten Einladung"],
    app: ["App-Zugang", "Meldet sich mit seinem App-Schlüssel an, ohne Freischaltung"],
    keiner: ["Kein Zugang", "Kommt erst nach einer neuen Einladung wieder in die App"],
  };
  function zugang(p: PersonDaten): [string, string] {
    if (p.zustand === "wartet") return ["Wartet", "Eingeladen, wartet auf die erste Anmeldung"];
    const [wort, satz] = p.zugang ? ZUGANG[p.zugang] : p.app ? ZUGANG.app : ["Angemeldet", "War schon in der Pinnwand"];
    return [wort, p.inhaber ? `${satz}; gehört ${konto(p.inhaber).name}` : satz];
  }
  const anzahl = (n: number) => (n ? `${n} ${n === 1 ? "Board" : "Boards"}` : "Kein Board");

  // --- Einladen in mehrere Boards --------------------------------------------------------------------------------------
  const verwaltbar = $derived(stand.boards.filter((b) => darf(b, "mitglieder.verwalten")).sort(nachName));
  let einladen = $state(false);
  let person = $state<KellerwolkePerson | null>(null);
  /** Vorschläge: Konten der Pinnwand, dazu wer wartet oder freigeschaltet ist */
  const kandidaten = $derived([...kellerwolkePersonen(), ...personen.filter((p) => !p.konto).map((p) => ({ kennung: p.kellerwolke, name: p.name }))]);
  async function los(ids: string[], rolle: string): Promise<boolean> {
    const ok = !!person && (await inBoardsEinladen(person.kennung, ids, rolle));
    if (ok) einladen = false;
    return ok;
  }
</script>

<AppRahmen seite="personen" app>
  {#snippet knoepfe()}
    {#if verwaltbar.length}<button class="knopf klein" aria-expanded={einladen} onclick={() => (einladen = !einladen)}><i class="fa-solid fa-user-plus"></i>Einladen</button>{/if}
  {/snippet}
  {#if einladen}
    <div class="pw-e-innen frei">
      <Zeile name="Person"><Einladungsperson bind:person {kandidaten} /></Zeile>
      <Boardwahl boards={verwaltbar} schonDrin={(b) => !!person && b.mitglieder.some((m) => m.kellerwolke === person!.kennung)}
                 knopf="Einladen" symbol="fa-paper-plane" bereit={!!person} ausfuehren={los} />
    </div>
  {/if}
  <section>
    {#if lang}<Stufenwahl wert={filter} optionen={stufen} beschriftung="Personen zeigen" anzeige="text" onwahl={(f) => (filter = f)} />{/if}
    <div class="pw-e-liste">
      <div class="pw-e-reihe person spk"><span>Name</span><span>Zugang</span><span>Boards</span><span></span></div>
      {#if fehler}<p class="pw-e-fehler" role="alert">Die Personen ließen sich nicht lesen: {fehler}</p>{/if}
      {#each gezeigt as p (p.kellerwolke)}
        {@const [wort, satz] = zugang(p)}
        <Klappe name={p.name} spalten="person" stift offen={offen === p.kellerwolke} umschalten={() => (offen = offen === p.kellerwolke ? null : p.kellerwolke)}>
          {#snippet kopf()}
            <span class="name" title={p.kellerwolke}>{#if p.konto}<Person id={p.konto} />{:else}<span class="pw-personenwahl-neu"><i class="fa-solid fa-user-clock"></i></span>{/if}
              <span class="wort">{p.name}{p.konto === ICH ? " (du)" : ""}</span></span>
            <span class="neben" title={satz}>{wort}</span>
            <span class="neben" title={p.boards.map((b) => `${b.name}: ${b.rollenname}`).join(", ")}>{anzahl(p.boards.length)}</span>
          {/snippet}
          <PersonBearbeiten person={p} {verwaltbar} geschlossen={() => (offen = null)} />
        </Klappe>
      {/each}
    </div>
  </section>
  <section><h3>Anmeldung</h3><AppFelder felder={ANMELDUNG} /></section>
</AppRahmen>
