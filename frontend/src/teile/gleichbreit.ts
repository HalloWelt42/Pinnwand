// Gleiche Breite für Teile einer Liste (HELF-369): Kartenschlüssel wie HAUS-1 und PROBE-12 sind verschieden breit, und
// was dahinter steht (der Titel), stünde sonst in jeder Zeile woanders. Die Aktion misst die natürliche Breite aller
// passenden Teile im Knoten und setzt die größte als Marke am Knoten; das CSS gibt sie den Teilen als min-width.
// Neu gemessen wird, wenn sich Inhalt oder Breite des Knotens ändern (neue Zeilen, Schriftgröße, Fensterbreite) und
// wenn eine Schrift fertig geladen ist: vorher misst die Aktion mit der Ersatzschrift, und der Knoten selbst ändert dabei
// seine Breite nicht.
//
//   <tbody use:gleichBreit={".pw-schluessel"}>      .pw-schluessel { min-width: var(--gleich-breit, auto); }
//
// Mehrere Teile je mit eigener Marke: {".oben > .pw-personen": "--gleich-breit", ".oben > .rechte": "--gleich-breit-2"}

type Teile = string | Record<string, string>;

const paare = (teile: Teile): [string, string][] => (typeof teile === "string" ? [[teile, "--gleich-breit"]] : Object.entries(teile));

export function gleichBreit(knoten: HTMLElement, teile: Teile) {
  let bild = 0;
  function messen(): void {
    for (const [auswahl, marke] of paare(teile)) {
      knoten.style.removeProperty(marke);
      const breiten = [...knoten.querySelectorAll<HTMLElement>(auswahl)].map((t) => t.getBoundingClientRect().width);
      if (breiten.length) knoten.style.setProperty(marke, `${Math.ceil(Math.max(...breiten))}px`);
    }
  }
  const spaeter = () => { cancelAnimationFrame(bild); bild = requestAnimationFrame(messen); };
  const inhalt = new MutationObserver(spaeter);
  inhalt.observe(knoten, { childList: true, subtree: true, characterData: true });
  const groesse = new ResizeObserver(spaeter);
  groesse.observe(knoten);
  document.fonts?.addEventListener("loadingdone", spaeter);
  messen();
  return {
    update(neu: Teile) { teile = neu; spaeter(); },
    destroy() {
      cancelAnimationFrame(bild); inhalt.disconnect(); groesse.disconnect();
      document.fonts?.removeEventListener("loadingdone", spaeter);
    },
  };
}
