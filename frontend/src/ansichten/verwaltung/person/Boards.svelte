<script lang="ts">
  // Boards: jedes deiner Boards mit seinen offenen Karten, deinem Ordner in der Seitenleiste und dem Weg zu seinen
  // Einstellungen; dazu die Seiten Ordner und Papierkorb. Ordner ordnen nur deine Seitenleiste.
  import { Suchfeld } from "appkern-oberflaeche";
  import { boardGruppen, boardsImPapierkorb, nachName, offeneKarten } from "../../../daten/abfragen";
  import { ordnerSetzen } from "../../../daten/anwendung/boards.svelte";
  import { ordnerVon, stand } from "../../../daten/stand.svelte";
  import { boardPfad } from "../../../weg.svelte";
  import AppRahmen from "../teile/AppRahmen.svelte";

  let suche = $state("");
  const boards = $derived(boardGruppen().flatMap((g) => g.boards).sort(nachName));
  const treffer = $derived.by(() => {
    const s = suche.trim().toLocaleLowerCase("de");
    return s ? boards.filter((b) => b.name.toLocaleLowerCase("de").includes(s) || b.kuerzel.toLocaleLowerCase("de").startsWith(s)) : boards;
  });
  const geloescht = $derived(boardsImPapierkorb().length);
</script>

<AppRahmen seite="boards">
  {#snippet knoepfe()}
    <a class="knopf ohne klein" href="/einstellungen/ordner"><i class="fa-solid fa-folder"></i>Ordner</a>
    <a class="knopf ohne klein" href="/einstellungen/papierkorb"><i class="fa-solid fa-trash-can"></i>Papierkorb{#if geloescht}<span class="zaehler">{geloescht}</span>{/if}</a>
    <a class="knopf klein" href="/boards/neu"><i class="fa-solid fa-plus"></i>Neues Board</a>
  {/snippet}
  <Suchfeld bind:wert={suche} klasse="pw-e-suche" placeholder="Board suchen" aria-label="Board suchen" />
  <div class="pw-e-liste">
    <div class="pw-e-reihe boards spk"><span>{treffer.length} {treffer.length === 1 ? "Board" : "Boards"}</span><span class="zahl">Offen</span><span>Ordner</span><span></span></div>
    {#each treffer as b (b.id)}
      <div class="pw-e-reihe boards">
        <a class="name" href={boardPfad(b.kuerzel, "einstellungen")} title="Einstellungen von {b.name}"><span class="pw-farbpunkt" data-farbe={b.farbe}></span><span class="wort">{b.name}</span></a>
        <span class="zahl">{offeneKarten(b) || ""}</span>
        <select name="ordner" class="eingabe" value={ordnerVon(b.id)?.id ?? ""} aria-label="Ordner von {b.name}"
                onchange={(e) => ordnerSetzen(b.id, e.currentTarget.value)}>
          <option value="">Kein Ordner</option>
          {#each stand.ordner as o (o.id)}<option value={o.id}>{o.name}</option>{/each}
        </select>
        <a class="knopf ohne symbol klein" href={boardPfad(b.kuerzel, "einstellungen")} title="Einstellungen von {b.name}" aria-label="Einstellungen von {b.name}">
          <i class="fa-solid fa-gear"></i></a>
      </div>
    {:else}
      <p class="leise">{suche.trim() ? "Kein Board passt dazu." : "Noch kein Board."}</p>
    {/each}
  </div>
</AppRahmen>
