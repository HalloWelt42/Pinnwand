// Datenmodell der Oberfläche der neuen Pinnwand. In den Entwürfen kommen die Werte aus den Beispieldaten, in der App
// aus der Schnittstelle; die Ansichten kennen nur diese Typen. Was sich aus anderen Werten ergibt (gebuchte Zeit einer
// Karte, Urlaubstage, nächster Tag einer Serie), steht hier nicht, sondern wird gerechnet (daten/abfragen.ts).

export type Kennung = string;

/** Farben der Palette des Appkerns (Marken), für Spalten, Labels, Cover und Personen. */
export type Farbe = "tuerkis" | "minze" | "honig" | "petrol" | "rose" | "koralle" | "sand" | "himmel" | "flieder" | "violett" | "stahl";

/** Eine Person mit ihrem Kellerwolke-Konto; die Pinnwand legt Konten nicht selbst an */
export interface Konto {
  id: Kennung;
  name: string;
  kuerzel: string;
  farbe: Farbe;
  /** Kennung im Kellerwolke-Konto (Anmeldung, Einladen per Name) */
  kellerwolke: string;
  /** Kennung dieser Anlage, neu bei jedem Zurücksetzen (die Oberfläche vergisst dann ihre Merker) */
  anlage?: string;
  /** ein App-Zugang einer Person (HELF-43, etwa der Helfer): der Name des Zugangs; `kellerwolke` ist dann Konto/Zugang */
  app?: string;
  /** bei einem App-Zugang: die Person, der er gehört */
  inhaber?: Kennung;
}

/** Eine Person aus den Konten der Kellerwolke, gefunden per Name beim Einladen */
export interface KellerwolkePerson {
  kennung: string;
  name: string;
  /** Konto in der Pinnwand, wenn die Person schon in einem Board ist */
  konto?: Kennung;
}

/** Ein Eintrag deiner Kellerwolke, wie die Dateiwahl ihn zeigt (zum Verknüpfen an einer Karte): Ordner zum Hineingehen,
 *  Dateien zum Wählen */
export interface KellerwolkeDatei {
  /** Kennung in der Kellerwolke */
  id: string;
  typ: "ordner" | "datei";
  name: string;
  /** Ordner, in dem er liegt (null: Meine Dateien), und dessen Weg vom Konto aus ("Dokumente/Angebote") */
  ordner: string | null;
  pfad: string;
  groesse: string;
  art: Anhang["art"];
}

/** Ein Ordner deiner Kellerwolke in der Dateiwahl (id null: Meine Dateien) */
export interface KellerwolkeOrdner {
  id: string | null;
  /** Weg vom Konto bis hier: Meine Dateien, dann die Ordner */
  kette: { id: string | null; name: string }[];
  eintraege: KellerwolkeDatei[];
}

/** Persönlicher Ordner in der Seitenleiste: ordnet nur, trägt keine Rechte; jede Person ordnet ihre Boards selbst */
export interface Ordner {
  id: Kennung;
  name: string;
  boards: Kennung[];
}

export interface Label {
  id: Kennung;
  name: string;
  farbe: Farbe;
}

export type Zeitfenster = "heute" | "gestern" | "woche" | "monat" | "jahr" | "alle";
/** Ordnung der Karten einer Spalte (HELF-50): Priorität (dann neueste), Fälligkeit, Arbeitsbeginn (zuletzt in die
 *  Spalte gekommen), Erledigung, Anlage (je neueste oben) oder von Hand */
export type Spaltensortierung = "prioritaet" | "faellig" | "arbeitsbeginn" | "erledigung" | "anlage" | "hand";

export interface Spalte {
  id: Kennung;
  name: string;
  farbe: Farbe;
  /** Erledigt-Spalten laden gefenstert nach Abschlussdatum, mit Zeitfilter und Archiv */
  erledigt: boolean;
  /** Grenze offener Karten (Warnung beim Überschreiten), leer: keine */
  grenze?: number;
  eingeklappt?: boolean;
  /** Vorgabe des Zeitfensters einer Erledigt-Spalte */
  zeitfenster?: Zeitfenster;
  /** Vorgabe der Ordnung für alle; ohne: Erledigt nach Erledigung, sonst nach Priorität */
  sortierung?: Spaltensortierung;
  /** Symbol im Status des Kartendetails (HELF-165), aus SPALTENSYMBOLE; ohne: Farbpunkt, die Erledigt-Spalte mit Haken */
  symbol?: string;
  /** Zeit läuft hier (HELF-193): zuständige App-Zugänge wie der Helfer haben auf jeder Karte einen eigenen Timer */
  misst?: boolean;
  /** Nur mit vollständig abgehakter Checkliste (HELF-255): eine Karte mit offenem Punkt kommt nicht hinein; kommt dort ein
   *  Punkt dazu oder geht ein Haken weg, geht sie zurück */
  nurAbgehakt?: boolean;
  /** Wartet auf Prüfung (HELF-339): wer hier zuständig ist, ist am Zug und sieht die Karte in Heute unter "Am Zug" */
  pruefung?: boolean;
}

export type FeldArt = "text" | "zahl" | "datum" | "auswahl" | "verweis";

/** Eigenes Feld eines Boards */
export interface Feld {
  id: Kennung;
  name: string;
  art: FeldArt;
  optionen?: string[];
  /** auf der Karte im Board sichtbar, nicht nur im Detail */
  aufKarte: boolean;
}

export type ModulKennung = "zeiterfassung" | "arbeitszeit" | "serien" | "berichte" | "transkripte" | "vorlesen" | "ki";

/** Ein Recht, erklärt von einem Modul (Kern oder Fachmodul) */
export interface Recht {
  id: Kennung;
  modul: "kern" | ModulKennung;
  name: string;
  erklaerung: string;
}

export interface Rolle {
  id: Kennung;
  name: string;
  rechte: Kennung[];
  /** Start-Rolle jedes Boards (Besitzer, Mitglied, Leser); umbenennbar, nicht löschbar */
  vorgabe?: boolean;
}

export interface Mitglied {
  /** Konto der Pinnwand; leer, bis die eingeladene Person sich das erste Mal anmeldet */
  konto: Kennung;
  /** Kontoname der Kellerwolke, unter dem eingeladen wurde */
  kellerwolke: string;
  rolle: Kennung;
  /** Tag des Beitritts */
  seit: string;
}

/** Einstellungen eines Boards (in der alten App global, jetzt je Board) */
export interface BoardEinstellungen {
  /** Sanduhr auf der Karte als Warnung ab so vielen Tagen im Status, 0: aus */
  alterungWarnung: number;
  /** als Gefahr ab so vielen Tagen, 0: aus; unabhängig von der Warnung */
  alterungGefahr: number;
  /** Karten je Ladeschritt einer Erledigt-Spalte */
  ladeschritt: number;
  /** erledigte Karten mit älterem Abschluss stehen nur im Archiv */
  archivTage: number;
  /** eine Karte mit Priorität Hoch oder Dringend hängt ab so vielen Tagen in ihrer Spalte (Übersicht), 0: nie */
  haengtTage: number;
  /** Zeiten auf Karten dieses Boards zählen als Freizeit, nicht als Arbeit (HELF-339): im Stundenzettel ja, im Ist des
   *  Zeitkontos nein */
  freizeit: boolean;
}

export interface Board {
  id: Kennung;
  name: string;
  /** Kürzel der Kartenschlüssel, bleibt beim Umbenennen fest */
  kuerzel: string;
  farbe: Farbe;
  /** Art neuer Karten, wenn beim Anlegen keine gewählt ist */
  kartenart: "arbeit" | "idee";
  spalten: Spalte[];
  labels: Label[];
  felder: Feld[];
  rollen: Rolle[];
  mitglieder: Mitglied[];
  module: Record<ModulKennung, boolean>;
  einstellungen: BoardEinstellungen;
}

export type Prioritaet = "keine" | "niedrig" | "mittel" | "hoch" | "dringend";

export interface Punkt {
  text: string;
  erledigt: boolean;
}

/** Inhalt einer neuen Karte, etwa aus einem Vorschlag der KI: Titel, Beschreibung (Markdown), offene Punkte */
export interface Kartenentwurf {
  titel: string;
  beschreibung?: string | null;
  checkliste: string[];
}

export interface Kommentar {
  /** feste Kennung (HELF-94): Bearbeiten und Löschen treffen den Kommentar über sie */
  id: Kennung;
  von: Kennung;
  zeit: string;
  text: string;
  /** Bilder zum Kommentar (HELF-56): Namen hochgeladener Bild-Anhänge der Karte (die Dateien liegen in der Kellerwolke) */
  bilder?: string[];
  /** wann die Person ihren Kommentar zuletzt bearbeitet hat (HELF-94); die alte Fassung steht im Verlauf */
  bearbeitet?: string | null;
  /** ausdrückliche Frage (HELF-578): bis ein neuerer Kommentar folgt, steht die Karte unter Am Zug */
  frage?: boolean;
}

/** Eine Datei an einer Karte: hochgeladen in den Ordner des Boards in der Ablage der Pinnwand, oder aus der eigenen
 *  Kellerwolke verknüpft (die Datei bleibt, wo sie ist). Der Name ist an der Karte eindeutig */
export interface Anhang {
  name: string;
  groesse: string;
  art: "pdf" | "bild" | "tabelle" | "text" | "ton";
  /** aus der eigenen Kellerwolke verknüpft statt hochgeladen */
  verknuepft?: boolean;
  /** Kennung der Datei in der Kellerwolke */
  datei?: string;
  /** Weg der Datei in der Kellerwolke vom Konto aus, mit Namen ("Apps/Pinnwand/Haushalt/Skizze.png") */
  pfad?: string;
  /** wer sie angehängt hat; bei einer verknüpften: in wessen Kellerwolke sie liegt */
  von?: Kennung;
}

/** Ein Commit, wie der Commitsammler ihn einspielt (HELF-35); Kennung "repo@hash" */
export interface Commit {
  id: Kennung;
  /** Kennung des Repos beim Sammler (Besitzer/Name oder lokal/Name) */
  repo: string;
  reponame: string;
  /** Name der Git-Verwaltung, auf die der Verweis zeigt ("lokal": keine) */
  quelle: string;
  hash: string;
  autor: string;
  zeit: string;
  nachricht: string;
  dateien: string[];
  /** Adresse des Commits in seiner Git-Verwaltung; ohne zeigt die Pinnwand ihn selbst */
  verweis?: string;
}

/** Ein Commit an einer Karte, nur der Bezug (HELF-339): je Hash und Karte einmal, über den Schlüssel in der Nachricht
 *  ("kennung"), von Hand oder als Vorschlag zum Bestätigen; gelöst bleibt ein Bezug aus der Nachricht oder ein verworfener
 *  Vorschlag stehen, damit er nicht wiederkommt. Nachricht, Dateien und Fundorte bringt `CommitAnKarte`. */
export interface CommitBezug {
  id: Kennung;
  hash: string;
  karte: Kennung;
  board: Kennung;
  art: "kennung" | "hand" | "vorschlag";
  /** warum ein Vorschlag */
  grund?: string;
  geloest?: boolean;
  von: Kennung;
  am: string;
}

/** Ein Repo, in dem ein Commit steht; mit Verweis in seine Git-Verwaltung, ohne: nur lokal */
export interface CommitOrt {
  repo: string;
  name: string;
  quelle: string;
  verweis?: string | null;
}

/** Ein Commit, wie die geöffnete Karte ihn vom Server holt: der Bezug mit Nachricht, Dateien und allen Fundorten (der
 *  erste mit Verweis vorn, sonst das Repo vor seinen Arbeitskopien) */
export interface CommitAnKarte {
  id: Kennung;
  hash: string;
  art: CommitBezug["art"];
  grund?: string | null;
  autor: string;
  zeit: string;
  nachricht: string;
  dateien: string[];
  orte: CommitOrt[];
}

/** Eine Stelle der Transkription an einer Karte (ohne Sekunde: das ganze Transkript); Name, Sprecher und Text kommen
 *  beim Verknüpfen aus dem Transkript */
export interface TranskriptMarke {
  id: string;
  transkript: string;
  name: string;
  sekunde?: number | null;
  sprecher?: string | null;
  text?: string | null;
  notiz?: string | null;
  von: string;
  am: string;
}

export interface Ereignis {
  zeit: string;
  von: Kennung;
  text: string;
  /** die vorige Fassung, wenn das Ereignis einen Text ersetzt (bearbeiteter Kommentar, HELF-94) */
  vorher?: string | null;
}

export type Entscheidung = "offen" | "spaeter" | "verworfen" | "angenommen";
export type Aufwand = "klein" | "mittel" | "gross";

/** Vorschlag (HELF-582): was eine Karte bringt, damit man ohne Öffnen entscheiden kann; angenommen ist sie Arbeit, die
 *  Angaben bleiben an ihr */
export interface Kartenvorschlag {
  entscheidung: Entscheidung;
  /** was es bringt, in einem Satz */
  nutzen?: string;
  aufwand?: Aufwand;
  /** wie es heute ist, wie es danach wäre */
  heute?: string;
  danach?: string;
  /** Schlüssel der Karte, bei der es auffiel */
  aus?: string;
}

/** Stand einer Arbeit (HELF-582): was fertig ist und was fehlt, wer ihn wann schrieb */
export interface Kartenstand {
  fertig?: string;
  fehlt?: string;
  von: Kennung;
  zeit: string;
}

export interface Karte {
  id: Kennung;
  board: Kennung;
  schluessel: string;
  /** Gesamtnummer über alle Boards, vom Server fortlaufend vergeben; angezeigt als "# 101" (gesamtnummer()) */
  nummer: number;
  spalte: Kennung;
  titel: string;
  /** ein Vorschlag steht nicht im Board und zählt nicht als offene Karte, bis ihn jemand annimmt */
  art: "arbeit" | "idee" | "vorschlag";
  vorschlag?: Kartenvorschlag;
  stand?: Kartenstand;
  beschreibung?: string;
  notizen?: string;
  zustaendig: Kennung[];
  prioritaet: Prioritaet;
  start?: string;
  faellig?: string;
  labels: Kennung[];
  checkliste: Punkt[];
  /** Zahl der Kommentare; die Kommentare selbst trägt `KarteGanz` (HELF-339) */
  kommentarzahl: number;
  /** wer zuletzt kommentierte, wann und ob als Frage (Am Zug) */
  letzterKommentar?: { von: Kennung; zeit: string; frage?: boolean };
  cover?: Farbe;
  blockiert?: string;
  schaetzungMin?: number;
  /** letzter Spaltenwechsel (Alter im Status) */
  bewegtAm: string;
  erstelltAm: string;
  /** Abschlussdatum bei Karten in Erledigt-Spalten */
  abgeschlossen?: string;
  /** Verknüpfte Aufgaben: ziehen zusammen, Zeit geteilt */
  gruppe?: Kennung;
  serie?: Kennung;
  felder: Record<Kennung, string>;
  anhaenge: Anhang[];
  transkripte: TranskriptMarke[];
  /** Zahl der Verlaufszeilen und die letzte; den Verlauf selbst trägt `KarteGanz` (HELF-339) */
  verlaufzahl: number;
  zuletzt?: Ereignis;
  /** wer die Karte angelegt hat */
  angelegtVon?: Kennung;
  /** Platz in der Spalte (Gleitkomma mit Raum dazwischen); offene Spalten ordnen danach */
  reihe: number;
  /** Schlüssel aus Boards, in denen die Karte vorher lag; ein alter Verweis führt weiter zu ihr */
  frueher?: string[];
  /** Fassung der Zeile beim Server; jede Änderung zählt sie hoch (die geöffnete Karte lädt dann neu) */
  fassung?: number;
}

/** Eine Karte mit Kommentaren und Verlauf: einzeln vom Server (GET /karten/{schluessel}) für die geöffnete Karte, und so
 *  liegt sie im Papierkorb. Stand und Ereignisse tragen sie ohne beide, nur mit Zahl und letztem Eintrag (HELF-339). */
export interface KarteGanz extends Karte {
  kommentare: Kommentar[];
  verlauf: Ereignis[];
}

/** Verknüpfte Karten eines Boards: ziehen zusammen und teilen auf Wunsch ihre Zeit */
export interface Gruppe {
  id: Kennung;
  board: Kennung;
  zeitTeilen: boolean;
}

/** Zuletzt vergebene Kartennummer eines Boards (Kennung: die des Boards); Nummern werden nie wiederverwendet */
export interface Laufnummer {
  id: Kennung;
  board: Kennung;
  zahl: number;
}

/** Woher ein Zeiteintrag kommt: Timer, von Hand, Korrektur beim Setzen der Zeit, Nachtrag einer Serie oder die
 *  bestätigte Zeit eines Termins */
export type Herkunft = "timer" | "hand" | "korrektur" | "serie" | "termin";

/** Vermerk an den Einträgen einer Timer-Sitzung, die länger als 12 Stunden lief: die echte Sitzung als Zeitpunkte
 *  (Ortszeit wie die Uhr) und ihre ganze Dauer; gebucht sind die ersten 12 Stunden, bis die Person das echte Ende nennt
 *  oder die 12 bestätigt. Die Spanne für Menschen rechnet die Ansicht aus seit und bis. */
export interface Deckel {
  seit: string;
  bis: string;
  sekunden: number;
}

/** Gebuchte Zeit einer Person an einem Tag, auf einer Karte oder für einen Termin (genau eins von beiden); die Zeit einer
 *  Karte ist die Summe ihrer Einträge, die bestätigte Zeit eines Termins ein Eintrag mit Herkunft "termin" */
export interface Zeiteintrag {
  id: Kennung;
  /** Karte, auf der die Zeit gebucht ist; leer bei einem Termin */
  karte?: Kennung;
  /** Termin, dessen bestätigte Zeit das ist; leer bei einer Karte */
  termin?: Kennung;
  /** Board der Karte oder des Termins; danach richtet sich, wer den Eintrag sieht */
  board: Kennung;
  konto: Kennung;
  datum: string;
  von?: string;
  bis?: string;
  sekunden: number;
  herkunft: Herkunft;
  notiz?: string;
  /** Timer-Sitzungen, die je Karte und Tag zu diesem einen Eintrag zusammengefasst sind */
  sitzungen?: { von: string; bis: string }[];
  /** an Mitternacht zerlegt: der andere Teil derselben Sitzung liegt an diesem Tag */
  zerlegt?: string;
  /** der Timer lief länger als 12 Stunden; gebucht sind die ersten 12, die Rückfrage ist offen */
  gedeckelt?: Deckel;
}

/** Der eine Timer einer Person: läuft (seit) oder ist angehalten und lässt sich fortsetzen */
export interface Timer {
  /** gleich dem Konto: je Person einer */
  id: Kennung;
  konto: Kennung;
  karte: Kennung;
  /** Board der Karte; danach richtet sich, wer den Timer sieht */
  board: Kennung;
  /** läuft seit (ISO); leer: angehalten, die bisherigen Sitzungen sind gebucht */
  seit?: string;
  /** Sitzung eines App-Zugangs, in der die Uhr läuft (HELF-339) */
  sitzung?: Arbeitssitzung;
  /** die Sitzung ist beendet: bis dahin arbeitete sie (ISO); die Uhr lässt sich bis dahin buchen */
  verwaist?: string;
}

/** Eine Sitzung eines App-Zugangs (etwa des Helfers am Mac): Kennung und Titel */
export interface Arbeitssitzung {
  id: string;
  name: string;
}

export type Rhythmus = "taeglich" | "werktags" | "woechentlich" | "monatlich";

/** Welcher Tag im Monat bei monatlichem Rhythmus */
export type Monatsregel = "tag" | "erster-werktag" | "letzter-werktag";

/** Wiederkehrende Karte: legt im Vorlauf Karten in die Zielspalte, fällig am Termintag, Schätzung ist die Dauer. Ob ein
 *  Tag angefasst ist (Ändern, Pause und Urlaub lassen ihn dann stehen), steht nicht hier, sondern an der Karte des Tags
 *  (daten/abfragen.ts, angefasstWeil) */
export interface Serie {
  id: Kennung;
  board: Kennung;
  titel: string;
  beschreibung?: string;
  labels: Kennung[];
  rhythmus: Rhythmus;
  /** Wochentage bei wöchentlichem Rhythmus (0 Sonntag bis 6 Samstag) */
  tage?: number[];
  monatsregel?: Monatsregel;
  /** Tag im Monat bei Monatsregel "tag" (größer als der Monat: dessen letzter Tag) */
  monatstag?: number;
  uhrzeit?: string;
  dauerMin: number;
  zielspalte: Kennung;
  teilnehmer: Kennung[];
  /** Anker des Rhythmus: erster möglicher Tag */
  ab: string;
  /** letzter möglicher Tag, leer: ohne Ende */
  bis?: string;
  /** so viele Tage im Voraus legt die Serie ihre Karten an (0: nur heute) */
  vorlaufTage: number;
  /** nur bei täglichem Rhythmus: Samstag und Sonntag auslassen */
  wochenendenUeberspringen: boolean;
  /** Feiertage im Bundesland eines Teilnehmers: er fehlt an dem Tag, fehlen alle, entfällt der Tag */
  feiertageUeberspringen: boolean;
  /** pausiert ab diesem Tag: keine neuen Vorbuchungen, unberührte Zukunftskarten sind entfernt */
  pausiertSeit?: string;
  /** fortgesetzt an diesem Tag: die Tage der Pause davor bleiben ohne Karte, vorgebucht wird ab hier */
  fortgesetzt?: string;
  /** bewusst gelöschte Tage (Auslass): kommen nie wieder, auch nicht nach Ändern oder Fortsetzen */
  auslass: { tag: string; von: Kennung; am: string }[];
  /** vergangene Tage, die im Nachtrag verworfen wurden (fand nicht statt) */
  verworfen: string[];
}

/** Einmaliger Termin ohne Karte: vorher sagen Teilnehmer zu, danach bestätigt jeder seine Zeit (zählt erst dann) */
export interface Termin {
  id: Kennung;
  board: Kennung;
  titel: string;
  datum: string;
  von: string;
  bis: string;
  teilnehmer: Kennung[];
  ort?: string;
  /** vorab zugesagt */
  zugesagt: Kennung[];
  /** nach dem Termin die Zeit bestätigt */
  bestaetigt: Kennung[];
}

export type HinweisArt = "zugewiesen" | "faellig" | "erwaehnt" | "termin" | "kommentar" | "verschoben";
export type HinweisWeg = "pinnwand" | "push" | "assistent";

/** Ein Hinweis an die angemeldete Person; gelesen gilt am Konto, auf allen Geräten */
export interface Hinweis {
  id: Kennung;
  art: HinweisArt;
  zeit: string;
  von?: Kennung;
  board: Kennung;
  karte?: Kennung;
  /** Schlüssel der Karte beim Hinweis: führt auch zu einer archivierten oder umgezogenen Karte */
  schluessel?: string;
  text: string;
  gelesen: boolean;
  /** wann gelesen; sieben Tage danach entfernt der Server den Hinweis (HELF-339) */
  gelesenAm?: string;
}

/** Ein Termin, auf den deine Zeiteinträge zeigen, der selbst nicht im Stand ist (Board verlassen) */
export interface Terminname {
  termin: Kennung;
  board: Kennung;
  titel: string;
  datum: string;
}

/** Welche Wege diese Fassung für Hinweise anbietet und was je Art gilt, solange die Person nichts schaltet (vom Server) */
export interface Hinweiswege {
  da: HinweisWeg[];
  vorgabe: Partial<Record<HinweisArt, Partial<Record<HinweisWeg, boolean>>>>;
}

/** Persönliche Einstellungen am Konto: auf welchem Weg welche Hinweise kommen */
export interface PersonEinstellungen {
  hinweise: Record<HinweisArt, Record<HinweisWeg, boolean>>;
}

export interface VorlageSpalte {
  name: string;
  farbe: Farbe;
  erledigt: boolean;
  grenze?: number;
  sortierung?: Spaltensortierung;
  symbol?: string;
}

/** Vorlage eines neuen Boards: Spalten, eigene Felder, Labels und Module; eigene Vorlagen entstehen aus einem Board */
export interface Vorlage {
  id: Kennung;
  name: string;
  beschreibung: string;
  symbol: string;
  spalten: VorlageSpalte[];
  kartenart: "arbeit" | "idee";
  felder: Omit<Feld, "id">[];
  labels: Omit<Label, "id">[];
  module: ModulKennung[];
  eigen?: boolean;
}

/** Halber Arbeitstag an einem festen Tag im Jahr (etwa Heiligabend) */
export interface Halbtagsregel {
  monat: number;
  tag: number;
  name: string;
}

/** Zeitkonto einer Person (Arbeitszeit und Urlaub, je Person); eine neue Fassung gilt ab einem Tag, frühere Tage
 *  behalten ihr Soll. Genommene und geplante Urlaubstage ergeben sich aus den Abwesenheiten. */
/** Arbeitszeitmodell einer Fassung (HELF-339): ohne Soll (erfasst nur, ohne Über- und Minusstunden und ohne Urlaub),
 *  feste Wochenstunden gleich verteilt auf die Arbeitstage, oder ein Wochenplan mit eigenen Stunden je Tag */
export type Arbeitszeitmodell = "ohne-soll" | "wochenstunden" | "wochenplan";

export interface Zeitkonto {
  id: Kennung;
  konto: Kennung;
  /** gilt ab diesem Tag (bis zur nächsten Fassung) */
  ab: string;
  modell: Arbeitszeitmodell;
  /** beim Wochenplan die Summe des Plans, ohne Soll 0 */
  wochenstunden: number;
  /** Arbeitstage (0 Sonntag bis 6 Samstag): beim Wochenplan die Tage mit Stunden, ohne Soll keine */
  tage: number[];
  /** Wochenplan: Minuten je Wochentag ab Sonntag, sieben Werte; sonst leer */
  plan: number[];
  bundesland: string;
  urlaubsanspruch: number;
  resturlaubVorjahr: number;
  halbtage: Halbtagsregel[];
}

export type AbwesenheitArt = "urlaub" | "krank" | "frei" | "feiertag" | "fortbildung";

export interface Abwesenheit {
  id: Kennung;
  konto: Kennung;
  von: string;
  bis: string;
  art: AbwesenheitArt;
  /** halber Tag: 0,5; leer: ganze Tage */
  anteil?: number;
  notiz?: string;
}

/** Was eine Löschung im Papierkorb festhält, damit Wiederherstellen alles an seine alte Stelle bringt. Karten und Spalten
 *  liegen im Papierkorb ihres Boards, ganze Boards im Papierkorb der App (Einstellungen). */
export interface Geloescht {
  id: Kennung;
  board: Kennung;
  art: "karte" | "spalte" | "board";
  /** die gelöschte Spalte (nur bei art "spalte") */
  spalte?: Spalte;
  /** die Karten des Eintrags: eine bei einer Karte, alle der Spalte bei einer Spalte; ihre Zeiteinträge bleiben gebucht */
  karten: Karte[];
  /** alte Stelle (ab 0): bei einer Karte Spalte und Platz darin, bei einer Spalte ihr Platz in der Spaltenfolge */
  stelle: { spalte?: Kennung; platz: number };
  /** bei einem Board: alles, was daran hängt (ohne die Karten, die stehen in karten): seine Gruppen und die Ordner, in
   *  denen es lag */
  inhalt?: { board: Board; gruppen: Gruppe[]; ordner: Kennung[] };
  von: Kennung;
  am: string;
}

/** Name einer Karte, auf die sichtbare Zeiteinträge zeigen, die selbst nicht im Stand ist: da (archiviert, Board
 *  verlassen), im Papierkorb oder entfernt (endgültig gelöscht, auch mit ihrem Board) */
export interface Kartenname {
  karte: Kennung;
  board: Kennung;
  schluessel: string;
  titel: string;
  zustand: "da" | "papierkorb" | "entfernt";
}

/** Eine endgültig entfernte Karte: ihr Name bleibt für die Zeiteinträge, die weiter gebucht sind */
export interface Entfernt {
  karte: Kennung;
  board: Kennung;
  schluessel: string;
  titel: string;
  am: string;
}

export type BerichtArt = "stundennachweis" | "board" | "erledigt";
export type BerichtFormat = "pdf" | "tabelle" | "markdown";

/** Ein erstellter Bericht, abgelegt in der Kellerwolke im Ordner Berichte der Pinnwand; er gehört der Person, die ihn
 *  erstellt hat */
export interface Bericht {
  id: Kennung;
  konto: Kennung;
  art: BerichtArt;
  titel: string;
  zeitraum: string;
  format: BerichtFormat;
  /** Name der Datei */
  datei: string;
  /** Kennung der Datei in der Kellerwolke */
  dateiId: string;
  erstellt: string;
  groesse: string;
}

/** Was für einen Bericht gewählt ist */
export interface BerichtAuswahl {
  art: BerichtArt;
  von: string;
  bis: string;
  boards: Kennung[];
  personen: Kennung[];
  format: BerichtFormat;
}

/** Inhalt eines Berichts unabhängig vom Format, gerechnet vom Server: Abschnitte mit Spalten, Zeilen und Summe */
export interface BerichtInhalt {
  titel: string;
  zeitraum: string;
  abschnitte: { titel: string; spalten: string[]; zeilen: string[][]; summe?: string[]; fuss?: string }[];
}

/** Vorschau genau dessen, was die Datei enthält: Name, Titel, Inhalt, bei Markdown der Text der Datei */
export interface BerichtVorschau {
  datei: string;
  titel: string;
  inhalt: BerichtInhalt;
  text?: string;
}

export type Verbindung = "verbunden" | "getrennt";

// ═══ Personen über alle Boards (HELF-339) ═════════════════════════════════════════════════════════════════

/** Ein Board einer Person mit ihrer Rolle dort */
export interface Boardrolle {
  board: Kennung;
  name: string;
  kuerzel: string;
  farbe: Farbe;
  rolle: Kennung;
  rollenname: string;
  /** darfst du hier Mitglieder verwalten (Rolle ändern, austragen)? */
  verwalten: boolean;
}

/** angemeldet: hat ein Konto; wartet: eingeladen, noch nie angemeldet; zugang: darf die App nutzen, ohne Board */
export type Personzustand = "angemeldet" | "wartet" | "zugang";
/** wie eine Person in die App kommt (nur für den Besitzer der App) */
export type Zugangsart = "besitzer" | "freigeschaltet" | "app" | "keiner";

/** Eine Person, wie du sie sehen darfst; Schlüssel ist der Kontoname der Kellerwolke */
export interface Person {
  kellerwolke: string;
  konto?: Kennung;
  name: string;
  kuerzel?: string;
  farbe?: Farbe;
  app?: string;
  inhaber?: Kennung;
  zustand: Personzustand;
  zugang?: Zugangsart;
  boards: Boardrolle[];
}

export interface Personen {
  personen: Person[];
  /** siehst du alle (Besitzer der App) oder nur die Personen deiner Boards? */
  alle: boolean;
}

/** Ein Board, das Zurücksetzen oder Löschen eines Kontos berührt */
export interface Boardfolge {
  id: Kennung;
  name: string;
  kuerzel: string;
  /** Karten, die mit dem Board gehen (Boards, in denen das Konto allein ist) */
  karten: number;
  /** Schlüssel offener Karten, an denen die Zuständigkeit wegfällt */
  frei: string[];
  /** wer den Besitz übernimmt */
  besitzAn?: string;
}

/** Vorschau auf Zurücksetzen oder Löschen eines Kontos, aus derselben Rechnung wie die Tat */
export interface Kontofolgen {
  konto: Kennung;
  name: string;
  kellerwolke: string;
  app?: string;
  loeschen: boolean;
  boardsWeg: Boardfolge[];
  boardsRaus: Boardfolge[];
  eigenes: { was: string; anzahl: number }[];
  sekunden: number;
  zugangEntzogen?: string;
}
