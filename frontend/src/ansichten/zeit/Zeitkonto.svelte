<script lang="ts">
  // Zeitkonto: Soll und Ist heute, in der Woche, im Monat und im Jahr, Überstunden und Resturlaub; darunter die Monate
  // mit laufendem Saldo und die Einstellungen des Kontos. Ist ist die gebuchte Zeit aus allen Boards, Soll entsteht je Tag
  // aus der dann gültigen Fassung des Zeitkontos (regeln/arbeitszeit.ts). Eine geänderte Einstellung ist eine neue
  // Fassung ab einem Tag; frühere Tage behalten ihr Soll. Ohne Zeitkonto steht statt der Zahlen ein Hinweis, und die
  // Einstellungen legen die erste Fassung an. HELF-339: jede Fassung hat ein Arbeitszeitmodell (Ohne Soll, Wochenstunden,
  // Wochenplan); ohne Soll fallen Soll, Überstunden und Urlaub weg. Ist ist nur Arbeit; Zeit auf Boards für Freizeit
  // steht als eigene Zahl der Woche daneben.
  import { differenzAm, istAm, istBereich, mitSoll, saldo, sollBereich, sollTag, timerVon, urlaub } from "../../daten/abfragen";
  import { zeitkontoSpeichern } from "../../daten/anwendung/abwesenheiten.svelte";
  import { datum, datumJahr, dauer, differenz, tageZahl } from "../../daten/format";
  import { ICH } from "../../daten/ich";
  import { stand } from "../../daten/stand.svelte";
  import { uhr } from "../../daten/uhr.svelte";
  import type { Arbeitszeitmodell, Halbtagsregel, Zeitkonto } from "../../modell";
  import { ARTEN, fassungAm, istFreizeit, MODELLE } from "../../regeln/arbeitszeit";
  import { BUNDESLAENDER } from "../../regeln/feiertage";
  import { monatsende, MONATE, montagVon, plusTage, tageVon, TAGE_KURZ, TAGE_LANG, WOCHE_AB_MONTAG } from "../../regeln/tage";
  import DatumFeld from "../../teile/DatumFeld.svelte";

  const heuteTag = $derived(uhr.heute);
  const jahr = $derived(Number(heuteTag.slice(0, 4)));
  const gestern = $derived(plusTage(heuteTag, -1));
  const montag = $derived(montagVon(heuteTag));
  const monat = $derived(Number(heuteTag.slice(5, 7)));
  const k = $derived(fassungAm(stand.zeitkonten, ICH, heuteTag));
  const fassungen = $derived(stand.zeitkonten.filter((z) => z.konto === ICH).sort((a, b) => a.ab.localeCompare(b.ab)));
  const timer = $derived(timerVon(ICH));

  const heute = $derived({ ist: istAm(ICH, heuteTag), soll: sollTag(ICH, heuteTag)?.sollSek ?? 0 });
  const woche = $derived({ ist: istBereich(ICH, montag, plusTage(montag, 6)), soll: sollBereich(ICH, montag, plusTage(montag, 6)) });
  const imMonat = $derived({ ist: istBereich(ICH, heuteTag.slice(0, 8) + "01", monatsende(heuteTag)), soll: sollBereich(ICH, heuteTag.slice(0, 8) + "01", monatsende(heuteTag)) });
  const imJahr = $derived({ ist: istBereich(ICH, `${jahr}-01-01`, `${jahr}-12-31`), soll: sollBereich(ICH, `${jahr}-01-01`, `${jahr}-12-31`) });
  const ueber = $derived(saldo(ICH, gestern));
  const u = $derived(urlaub(ICH));
  const soll = $derived(mitSoll(ICH));
  /** Freizeit der Woche: nur, wenn eines deiner Boards für Freizeit ist */
  const freizeitBoards = $derived(stand.boards.filter((b) => istFreizeit(b)));
  const freizeitWoche = $derived(istBereich(ICH, montag, plusTage(montag, 6), "freizeit"));
  /** Differenz eines Zeitraums: nur Tage mit Soll */
  const differenzBereich = (von: string, bis: string) => tageVon(von, bis).reduce((s, t) => s + (differenzAm(ICH, t) ?? 0), 0);

  /** Hat der Zeitraum mindestens einen Tag, an dem eine Fassung mit Soll gilt? */
  const mitSollTagen = (von: string, bis: string) => tageVon(von, bis).some((t) => { const x = sollTag(ICH, t); return !!x && x.grund !== "ohne-soll"; });

  /** Monate mit Soll, Ist und laufendem Saldo; der laufende Monat bis gestern, spätere nur mit Soll. Ein Monat ganz ohne
   *  Soll (Modell ohne Soll) lässt Soll und Differenz leer wie der Stundenzettel */
  const monate = $derived.by(() => {
    let lauf = 0;
    return MONATE.map((name, i) => {
      const von = `${jahr}-${String(i + 1).padStart(2, "0")}-01`;
      const ende = monatsende(von);
      const bis = ende < gestern ? ende : gestern;
      if (von > gestern) return { name, teil: "", sollSek: mitSollTagen(von, ende) ? sollBereich(ICH, von, ende) : null, ist: null, diff: null, saldo: null };
      const teil = bis < ende ? `bis ${datum(bis)}` : "", ist = istBereich(ICH, von, bis);
      if (!mitSollTagen(von, bis)) return { name, teil, sollSek: null, ist, diff: null, saldo: lauf };
      const diff = differenzBereich(von, bis);
      lauf += diff;
      return { name, teil, sollSek: sollBereich(ICH, von, bis), ist, diff, saldo: lauf };
    });
  });

  // Einstellungen: der Entwurf einer neuen Fassung, ausgehend von der jüngsten; sie gilt ab dem gewählten Tag. Ohne
  // Zeitkonto ein Vorschlag für die erste Fassung (das Bundesland wählt die Person), gültig ab Jahresbeginn: die erste
  // Fassung bestimmt das Soll auch der Tage vor ihr
  /** Stunden als Text ("8", "4,5") aus Minuten und zurück; vor dem Entwurf, der sie beim Anlegen braucht */
  const stundenText = (min: number) => String(Math.round((min / 60) * 100) / 100).replace(".", ",");
  const LEERER_PLAN = [0, 8, 8, 8, 8, 8, 0].map((h) => stundenText(h * 60));
  const jungste = $derived(fassungen[fassungen.length - 1]);
  // svelte-ignore state_referenced_locally
  let entwurfFassung = $state(jungste ? neueFassung(jungste) : ersteFassung());
  let neuTag = $state("");
  let neuName = $state("");

  function neueFassung(z: Zeitkonto) {
    const naechsteWoche = plusTage(montagVon(uhr.heute), 7);
    return { modell: z.modell as Arbeitszeitmodell, plan: z.plan.length === 7 ? z.plan.map(stundenText) : [...LEERER_PLAN],
             wochenstunden: String(z.wochenstunden), tage: [...z.tage], land: z.bundesland, anspruch: String(z.urlaubsanspruch),
             vorjahr: String(z.resturlaubVorjahr), halbe: z.halbtage.map((r) => ({ ...r })) as Halbtagsregel[],
             ab: naechsteWoche > z.ab ? naechsteWoche : plusTage(z.ab, 1) };
  }
  function ersteFassung() {
    return { modell: "wochenstunden" as Arbeitszeitmodell, plan: [...LEERER_PLAN],
             wochenstunden: "40", tage: [1, 2, 3, 4, 5], land: "", anspruch: "30", vorjahr: "0", halbe: [] as Halbtagsregel[],
             ab: `${uhr.heute.slice(0, 4)}-01-01` };
  }
  const zahl = (t: string) => Number(t.replace(",", "."));
  const planMinuten = $derived(entwurfFassung.plan.map((h) => Math.round(zahl(h) * 60)));
  const planFalsch = (h: string) => Number.isNaN(zahl(h)) || zahl(h) < 0 || zahl(h) > 24;
  const jeTag = $derived(entwurfFassung.tage.length ? (zahl(entwurfFassung.wochenstunden) * 3600) / entwurfFassung.tage.length : 0);
  const gueltig = $derived(entwurfFassung.land !== "" && (entwurfFassung.modell === "ohne-soll"
    || ((entwurfFassung.modell === "wochenplan" ? !entwurfFassung.plan.some(planFalsch) : zahl(entwurfFassung.wochenstunden) >= 0)
      && zahl(entwurfFassung.anspruch) >= 0 && zahl(entwurfFassung.vorjahr) >= 0
      && !Number.isNaN(zahl(entwurfFassung.wochenstunden) + zahl(entwurfFassung.anspruch) + zahl(entwurfFassung.vorjahr)))));
  const geaendert = $derived(!jungste || entwurfFassung.modell !== jungste.modell
    || (entwurfFassung.modell === "wochenplan" && planMinuten.join() !== jungste.plan.join())
    || zahl(entwurfFassung.wochenstunden) !== jungste.wochenstunden || entwurfFassung.tage.join() !== jungste.tage.join()
    || entwurfFassung.land !== jungste.bundesland || zahl(entwurfFassung.anspruch) !== jungste.urlaubsanspruch
    || zahl(entwurfFassung.vorjahr) !== jungste.resturlaubVorjahr || JSON.stringify(entwurfFassung.halbe) !== JSON.stringify(jungste.halbtage));

  function tagUmschalten(t: number): void {
    entwurfFassung.tage = entwurfFassung.tage.includes(t) ? entwurfFassung.tage.filter((x) => x !== t) : [...entwurfFassung.tage, t].sort();
  }
  function halbHinzu(): void {
    const m = neuTag.trim().match(/^(\d{1,2})\.(\d{1,2})\.?$/);
    if (!m) return;
    entwurfFassung.halbe = [...entwurfFassung.halbe, { tag: Number(m[1]), monat: Number(m[2]), name: neuName.trim() || "Halber Tag" }];
    neuTag = ""; neuName = "";
  }
  function speichern(): void {
    if (!gueltig) return;
    const f = $state.snapshot(entwurfFassung);
    zeitkontoSpeichern({ ab: f.ab, modell: f.modell, wochenstunden: zahl(f.wochenstunden), tage: f.tage, plan: planMinuten,
      bundesland: f.land, urlaubsanspruch: zahl(f.anspruch), resturlaubVorjahr: zahl(f.vorjahr), halbtage: f.halbe });
  }

  /** Eine Fassung in Worten für die Liste der Fassungen */
  function fassungText(f: Zeitkonto): string {
    if (f.modell === "ohne-soll") return "ohne Soll";
    const stunden = `${String(f.wochenstunden).replace(".", ",")} Stunden`;
    return f.modell === "wochenplan" ? `Wochenplan, ${stunden}` : `${stunden} an ${f.tage.length} Tagen`;
  }
</script>

<div class="rollfeld pw-arbeitszeit-konto">
  {#if k && u}
    <div class="kennzahlen">
      <div class="kennzahl" class:laeuft={!!timer?.seit}><span>Heute</span><b>{dauer(heute.ist)}</b><small>{soll ? `von ${dauer(heute.soll)} Soll` : "Arbeit"}{timer?.seit ? ", Timer läuft" : ""}</small></div>
      <div class="kennzahl"><span>Woche</span><b>{dauer(woche.ist)}</b><small>{soll ? `von ${dauer(woche.soll)} Soll` : "Arbeit"}</small></div>
      {#if freizeitBoards.length}
        <div class="kennzahl" title="Zeit auf Boards für Freizeit ({freizeitBoards.map((b) => b.name).join(', ')}); zählt nie als Arbeit">
          <span>Freizeit Woche</span><b>{dauer(freizeitWoche)}</b><small>{freizeitBoards.map((b) => b.name).join(", ")}</small></div>
      {/if}
      <div class="kennzahl"><span>{MONATE[monat - 1]}</span><b>{dauer(imMonat.ist)}</b><small>{soll ? `von ${dauer(imMonat.soll)} Soll` : "Arbeit"}</small></div>
      <div class="kennzahl"><span>{jahr}</span><b>{dauer(imJahr.ist)}</b><small>{soll ? `von ${dauer(imJahr.soll)} Soll` : "Arbeit"}</small></div>
      {#if soll}
        <div class="kennzahl" class:erfolg={ueber >= 0} class:fehler={ueber < 0} title="Ist minus Soll vom 1. Januar bis gestern"><span>Überstunden</span><b>{differenz(ueber)}</b><small>Stand {datum(gestern, true)} abends</small></div>
        <a class="kennzahl pw-zeiten-verweis" href="/arbeitszeit/urlaub" title="Anspruch {k.urlaubsanspruch} plus {k.resturlaubVorjahr} aus {jahr - 1}, genommen {tageZahl(u.genommen)}">
          <span>Resturlaub</span><b>{tageZahl(u.anspruch - u.genommen)} Tage</b><small>davon {tageZahl(u.geplant)} geplant, {tageZahl(u.rest)} frei</small></a>
      {/if}
    </div>
  {:else}
    <div class="hinweis"><i class="fa-solid fa-scale-balanced"></i>
      <div><b>Noch kein Zeitkonto.</b> Stelle ein, wie du arbeitest: Wochenstunden, Arbeitstage, Bundesland und Urlaub. Danach
        rechnet die Pinnwand dein Soll, Überstunden und Resturlaub aus der gebuchten Zeit aller Boards. Willst du nur erfassen,
        wähle Ohne Soll.</div>
    </div>
  {/if}

  <div class="pw-arbeitszeit-paar">
    {#if k}
      <section class="bereich" data-bereich>
        <h2 class="pw-arbeitszeit-titel">Monate {jahr}</h2>
        <div class="tabellen-raum">
          <table class="tabelle">
            <thead><tr><th>Monat</th><th class="zahl">Soll</th><th class="zahl">Ist</th><th class="zahl">Differenz</th><th class="zahl" title="Laufender Saldo seit Jahresbeginn">Überstunden</th></tr></thead>
            <tbody>
              {#each monate as m (m.name)}
                <tr class:spaeter={m.ist === null}>
                  <td>{m.name} {#if m.teil}<span class="schwach">{m.teil}</span>{/if}{#if m.ist === null}<span class="schwach"> geplant</span>{/if}</td>
                  <td class="zahl">{m.sollSek === null ? "" : dauer(m.sollSek)}</td>
                  <td class="zahl">{m.ist === null ? "" : dauer(m.ist)}</td>
                  <td class="zahl pw-arbeitszeit-diff" class:plus={(m.diff ?? 0) > 0} class:minus={(m.diff ?? 0) < 0}>{m.diff === null ? "" : differenz(m.diff)}</td>
                  <td class="zahl">{m.saldo === null ? "" : differenz(m.saldo)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
        <p class="schwach klein pw-arbeitszeit-regel">Soll je Arbeitstag: Wochenstunden geteilt durch Arbeitstage, im Wochenplan der Eintrag des Tags; ohne
          Soll kein Soll und keine Differenz. Feiertage in {k.bundesland}, Urlaub, Krank und Fortbildung 0, halbe Tage halb;
          {ARTEN.frei.name} lässt das Soll stehen und baut so Überstunden ab. Ist ist nur Arbeit, Zeit auf Boards für Freizeit zählt nicht.</p>
      </section>
    {/if}

    <section class="bereich pw-arbeitszeit-einstellungen" data-bereich>
      <h2 class="pw-arbeitszeit-titel">Zeitkonto einstellen</h2>
      {#if fassungen.length}
        <div class="pw-arbeitszeit-fassungen" title="Jede Fassung gilt ab ihrem Tag bis zur nächsten">
          <span class="etikett">Fassungen</span>
          {#each fassungen as f (f.ab)}
            <span class="zustand" class:fertig={f.ab === k?.ab}>ab {datumJahr(f.ab)}: {fassungText(f)}{f.ab === k?.ab ? ", gilt heute" : ""}</span>
          {/each}
        </div>
      {/if}
      <div class="einstellung pw-arbeitszeit-breit">
        <div><div class="name">Arbeitszeitmodell</div><div class="erklaerung">{MODELLE[entwurfFassung.modell].erklaerung}</div></div>
        <div class="wert"><div class="stufen" role="group" aria-label="Arbeitszeitmodell">
          {#each Object.entries(MODELLE) as [m, x] (m)}
            <button class:an={entwurfFassung.modell === m} aria-pressed={entwurfFassung.modell === m}
                    onclick={() => (entwurfFassung.modell = m as Arbeitszeitmodell)}>{x.name}</button>
          {/each}
        </div></div>
      </div>
      {#if entwurfFassung.modell === "wochenstunden"}
        <div class="einstellung">
          <div><div class="name">Wochenstunden</div><div class="erklaerung">Soll der Woche, gleich verteilt auf die Arbeitstage</div></div>
          <div class="wert"><input name="wochenstunden" class="eingabe" class:falsch={Number.isNaN(zahl(entwurfFassung.wochenstunden))} bind:value={entwurfFassung.wochenstunden} inputmode="decimal" /><span class="einheit">Stunden</span></div>
        </div>
        <div class="einstellung">
          <div><div class="name">Arbeitstage</div><div class="erklaerung">Je Tag {dauer(jeTag)} Soll; andere Tage sind frei</div></div>
          <div class="wert"><div class="stufen" role="group" aria-label="Arbeitstage">
            {#each WOCHE_AB_MONTAG as t (t)}<button class:an={entwurfFassung.tage.includes(t)} aria-pressed={entwurfFassung.tage.includes(t)} onclick={() => tagUmschalten(t)}>{TAGE_KURZ[t]}</button>{/each}
          </div></div>
        </div>
      {:else if entwurfFassung.modell === "wochenplan"}
        <div class="einstellung pw-arbeitszeit-breit">
          <div><div class="name">Wochenplan</div><div class="erklaerung">Stunden je Tag; 0 ist frei. Woche {dauer(planMinuten.reduce((s, m) => s + (m || 0), 0) * 60)}</div></div>
          <div class="wert pw-arbeitszeit-plantage">
            {#each WOCHE_AB_MONTAG as t (t)}
              <label class="pw-arbeitszeit-plantag"><span>{TAGE_KURZ[t]}</span>
                <input name="plan-{t}" class="eingabe" class:falsch={planFalsch(entwurfFassung.plan[t])} bind:value={entwurfFassung.plan[t]}
                       inputmode="decimal" aria-label="Stunden am {TAGE_LANG[t]}" /></label>
            {/each}
          </div>
        </div>
      {/if}
      <div class="einstellung">
        <div><div class="name">Bundesland</div><div class="erklaerung">Bestimmt die Feiertage</div></div>
        <div class="wert"><select name="land" class="eingabe" class:falsch={entwurfFassung.land === ""} bind:value={entwurfFassung.land}>
          {#if entwurfFassung.land === ""}<option value="" disabled>Bitte wählen</option>{/if}
          {#each BUNDESLAENDER as b (b)}<option value={b}>{b}</option>{/each}
        </select></div>
      </div>
      {#if entwurfFassung.modell !== "ohne-soll"}
      <div class="einstellung">
        <div><div class="name">Urlaubsanspruch</div><div class="erklaerung">Tage im Jahr</div></div>
        <div class="wert"><input name="anspruch" class="eingabe" class:falsch={Number.isNaN(zahl(entwurfFassung.anspruch))} bind:value={entwurfFassung.anspruch} inputmode="decimal" /><span class="einheit">Tage</span></div>
      </div>
      <div class="einstellung">
        <div><div class="name">Resturlaub {jahr - 1}</div><div class="erklaerung">Übertrag aus dem Vorjahr</div></div>
        <div class="wert"><input name="vorjahr" class="eingabe" class:falsch={Number.isNaN(zahl(entwurfFassung.vorjahr))} bind:value={entwurfFassung.vorjahr} inputmode="decimal" /><span class="einheit">Tage</span></div>
      </div>
      <div class="einstellung">
        <div><div class="name">Halbe Tage</div><div class="erklaerung">Jedes Jahr ein halber Arbeitstag; Urlaub zählt dort halb</div></div>
        <div class="wert pw-arbeitszeit-halbe">
          {#each entwurfFassung.halbe as r, i (`${r.monat}-${r.tag}`)}
            <span class="chip">{r.tag}.{r.monat}. {r.name}
              <button class="knopf ohne symbol klein" title="Entfernen" onclick={() => (entwurfFassung.halbe = entwurfFassung.halbe.filter((_, j) => j !== i))}><i class="fa-solid fa-xmark"></i></button></span>
          {/each}
          <span class="pw-arbeitszeit-neu">
            <input name="feiertag-tag" class="eingabe" bind:value={neuTag} placeholder="TT.MM." title="Tag und Monat, etwa 11.11." />
            <input name="feiertag-name" class="eingabe" bind:value={neuName} placeholder="Name" />
            <button class="knopf klein" disabled={!neuTag.trim()} onclick={halbHinzu}><i class="fa-solid fa-plus"></i>Tag</button>
          </span>
        </div>
      </div>
      {/if}
      <div class="pw-arbeitszeit-speichern">
        <span class="schwach klein">Gilt ab</span><DatumFeld tag={entwurfFassung.ab} ontag={(t) => (entwurfFassung.ab = t)} breite="170px" />
        <button class="knopf haupt" disabled={!geaendert || !gueltig} onclick={speichern} title="Neue Fassung ab diesem Tag; frühere Tage behalten ihr Soll, das Saldo ändert sich nicht rückwirkend">Speichern</button>
      </div>
    </section>
  </div>
</div>
