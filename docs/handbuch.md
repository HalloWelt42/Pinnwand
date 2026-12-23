---
zweck: "Plant Arbeit auf Boards: Karten in Spalten mit der Mechanik der alten Pinnwand, mehrere Boards mit eigenen Mitgliedern, Rollen und Rechten, angemeldet mit dem Konto der Kellerwolke, live für alle Beteiligten."
geraet: [pi]
abhaengigkeiten: [kellerwolke, leitstelle, transkription, vertonung, appkern]
daten:
  - "Pi: {{wurzel}}/daten/pinnwand.sqlite, alle Boards, Karten, Ordner, Hinweise, Vorlagen, Zeiteinträge, Timer, Zeitkonten, Abwesenheiten, Serien und Termine, das Journal für Rückgängig und die Einstellungen"
  - "Kellerwolke: Anhänge der Karten in der Ablage der Pinnwand, ein Ordner je Board; erstellte Berichte im Ordner Berichte"
sicherung:
  - "Datenbank: nach der Regel des Appkerns eine Kopie nach {{wurzel}}/sicherungen, wöchentlich und vor dem Ausrollen (nur, wenn die jüngste älter als 24 Stunden ist), nie ohne Änderung, höchstens drei Stände (Einstellungen, Sicherung); das Werkzeug Sicherungen holt sie auf den Mac"
  - "Anhänge: liegen in der Kellerwolke und sind mit ihr gesichert"
schluessel_orte:
  - "Pi: Einstellungen in {{wurzel}}/daten/pinnwand.sqlite: App-Schlüssel der Kellerwolke und Schlüssel der Leitstelle (in der Oberfläche unter Einstellungen, App und Verbindungen, verdeckt)"
  - "Pi: {{wurzel}}/daten/pinnwand.sqlite, Tabelle appkern_push_schluessel: privater Schlüssel für Mitteilungen aufs Telefon (entsteht von selbst; geht er verloren, richtet jedes Telefon Mitteilungen neu ein)"
  - "Pi: {{wurzel}}/zertifikate/, Blattzertifikat mit Schlüssel aus der Hausstelle"
  - "Mac: backend/.env.test im Klon, Modus 0600, Testzugang zur Kellerwolke der Entwicklung (nur für den Verbundtest)"
einrichten: einrichten.sh
stand: 33ab55b
---

# Pinnwand

## Zweck

Die Pinnwand plant Arbeit auf Boards: Karten wandern durch Spalten, verknüpfte Karten ziehen mit, eine Erledigt-Spalte
hält das Abschlussdatum, Erledigtes geht nach einer Frist ins Archiv. Jedes Board hat eigene Mitglieder mit Rollen und
Rechten, eigene Felder und Labels; jede Person ordnet ihre Boards in eigenen Ordnern. Änderungen erscheinen sofort bei
allen, die das Board sehen, und lassen sich in der Meldung rückgängig machen.

Angemeldet wird mit dem Konto der [[Kellerwolke]]; wer zu einem Board eingeladen wird, darf die App ab dann nutzen.
Anhänge liegen in der Kellerwolke. Die Oberfläche läuft am Rechner und als eigene Ansicht am Telefon unter {{adresse}};
am Telefon lassen sich Karten erfassen, verschieben und Titel, Beschreibung, Fällig und Zuständig bearbeiten.
Die Hilfe öffnet sich über "Hilfe" in der Seitenleiste oder das Fragezeichen im Kopf als schwebendes, durchsuchbares
Fenster; die kleinen i-Knöpfe an Bedienelementen springen zum passenden Abschnitt. Die Seitenleiste klappt unten ein und
aus (je Gerät gemerkt); Ordner werden dort angelegt, umbenannt und gelöscht, Boards per Ziehen einsortiert.

Vorschläge sind eine eigene Kartenart: sie stehen auf der Seite "Vorschläge" (und je Board in einem Reiter) mit Nutzen
und Aufwand, zählen nicht als offene Karten und werden mit "Annehmen" zu Arbeit in der ersten offenen Spalte; "Später" und
"Verwerfen" legen sie zur Seite, gelöscht wird nichts. Die Seite "Übersicht" zeigt alle Boards: was in Arbeit ist, was
hängt (Priorität Hoch oder Dringend und 14 Tage nicht bewegt, je Board einstellbar) und was in sieben Tagen fertig wurde.
Jede Karte trägt ihren Stand in zwei Sätzen, Fertig und Fehlt; im Board steht er unter dem Titel. Für Apps:
POST /boards/{id}/vorschlaege, POST /karten/{id}/vorschlag und POST /karten/{id}/stand.

Zeiterfassung (Timer je Person; ein Helfer-Zugang je Karte, der in Spalten mit "Zeit läuft hier" von selbst läuft; Stundenzettel), Arbeitszeit (Zeitkonto, Urlaub, Team), Serien und Termine, Berichte
(PDF, Tabelle, Markdown in der Kellerwolke) und KI an der Karte sind Module, die man je Board in seinen Einstellungen
unter Module einschaltet (Knopf "Einstellungen" im Kopf des Boards; unter Einstellungen in der Seitenleiste steht je
Board ein Weg dorthin); die Karten der Serien legt die Pinnwand jeden Tag selbst an. KI an der Karte schlägt über die
[[Leitstelle]] vor: eine Zusammenfassung (Knopf mit dem Zauberstab im Kopf des Kartendetails), neue Punkte der
Checkliste, Labels und, in der Schnelleingabe einer Spalte unter "Aus Text", mehrere Karten aus einem Text. Übernommen
wird nur, was man in der Vorschau bestätigt, mit Rückgängig. Das Modul Transkripte hängt Stellen aus der
[[Transkription]] an eine Karte (suchen, abspielen ab der Stelle, Notiz) und bringt am Telefon unter Erfassen
"Sprechen": der Text wächst beim Sprechen an jeder Pause, nach dem Stopp stehen Titel und Beschreibung zum Prüfen da. Suchen, hören und sprechen kann nur, wer die
Transkription selbst nutzen darf. Vorlesen spricht über die [[Vertonung]] die Beschreibung, die ganze Karte, einen
Kommentar, den Tagesplan in Heute und Berichte (Lautsprecher-Knopf; ein zweites Tippen hält an). Die Pinnwand entsteht
in Stufen: Boards, Zeit und Planung sind da, vom Verbund die Berichte, Mitteilungen aufs Telefon, KI an der Karte,
Transkripte und Vorlesen; die Anbindung an den Assistenten folgt.
Was eine Stufe noch nicht hat, zeigt die Oberfläche nicht.

## Was sie braucht

- Pi nach [[Grundlage Pi]] mit Docker; die Pinnwand läuft dort als Compose-Projekt aus `compose.pi.yml` (die App und ihr
  Vorschaltdienst `vorne` mit dem Zertifikat der Hausstelle), ausgerollt vom Mac. Abbild und Container heißen wie der
  Ordner, der Port kommt aus `PINNWAND_PORT` in der `.env` (sonst 8420); so läuft der Neubau in einem eigenen Ordner
  mit eigenem Port neben der laufenden Pinnwand.
- Mac nach [[Grundlage Mac]] mit Python und Node.js für die Entwicklungsumgebung (`./einrichten.sh`); das Ausrollen prüft
  mit ihr (Tests, Bau der Oberfläche).
- [[Kellerwolke]]: Anmeldung mit dem eigenen Konto und ein App-Schlüssel für die Pinnwand (Kellerwolke, Einstellungen,
  Zugänge).
- [[Leitstelle]] für KI an der Karte: dort unter Anwendungen einen Schlüssel für die Pinnwand erzeugen, in der Pinnwand
  unter Einstellungen, App und Verbindungen in der Gruppe Verbindungen Adresse und Schlüssel eintragen; das Modell steht
  dort in der Gruppe KI an der Karte (leer: die Leitstelle wählt). Ohne Leitstelle läuft alles andere wie gewohnt, nur ohne Vorschläge.
- [[Transkription]] für das Modul Transkripte: in der Pinnwand unter Einstellungen, App und Verbindungen ihre Adresse eintragen
  (die Auswahl bietet gefundene an). Angemeldet wird mit dem App-Schlüssel der Pinnwand im Auftrag der Person; die
  Transkription muss die Konten zulassen, die sie über die Pinnwand nutzen sollen. Ohne Adresse läuft alles andere wie
  gewohnt.
- [[Vertonung]] für das Modul Vorlesen: die Adresse kommt über die Umgebung (`PINNWAND_VERTONUNG_ADRESSE` in
  {{wurzel}}/.env, Wert aus der privaten Wahrheit), änderbar unter Einstellungen, App und Verbindungen. Dort steht auch
  die Vorlesestimme (Auswahl aus der Vertonung: Katalog und private Stimmen, die sie der Pinnwand freigibt; die Freigabe
  setzt man in der Vertonung). Angemeldet wird mit dem App-Schlüssel der Pinnwand im Auftrag der Person. Ohne Adresse
  läuft alles andere wie gewohnt, nur ohne Vorlesen.
- [[Appkern]]: Gerüst, Anmeldung und Oberfläche; Oberfläche und Backend sind auf denselben Commit festgelegt.

## Neu einrichten

Zwei Wege. Aus der Sicherung: die jüngste Kopie der Datenbank zurück auf den Pi; dann ist alles wie vorher, auch
Besitzer, App-Schlüssel, Mitglieder und Boards. Frisch: leere Datenbank, neuer App-Schlüssel, erste Einrichtung im
Browser, Boards neu anlegen.

Die Schritte laufen am Mac, wenn nichts anderes dasteht.

### 1. Repo und Entwicklungsumgebung am Mac

```
git clone {{repo}} {{ordner}}
cd {{ordner}} && ./einrichten.sh
```

`./einrichten.sh` legt die Python-Umgebung an, holt die Pakete der Oberfläche und baut sie, legt den Appkern auf einen
Commit fest und setzt die Git-Haken.

Probe: `test -f frontend/dist/index.html && backend/.venv/bin/python -m pytest -q` ist grün (der Verbundtest ist ohne
`backend/.env.test` übersprungen).

### 2. Betrieb auf dem Pi

Auf dem Pi den Ordner vorbereiten, bevor Docker ihn anlegt (sonst gehört er root):

```
mkdir -p {{wurzel}}/daten {{wurzel}}/sicherungen
```

Aus der Sicherung zusätzlich die jüngste Kopie als `{{wurzel}}/daten/pinnwand.sqlite` ablegen (Besitzer `pi`, Benutzer
1000 im Container). Dann am Mac `tools/ausrollen.sh`: es prüft (Tests, Bau), holt den Stand auf den Pi, stellt das
Zertifikat aus, baut das Abbild, startet die Pinnwand mit ihrem Vorschaltdienst und prüft Fassung und Antwort.

Probe: `curl -s --cacert zertifikate/rootCA.pem {{adresse}}/api/v1/app` meldet `"fassung": "{{fassung}}"`.

### 3. Erste Einrichtung

Aus der Sicherung entfällt sie: die Datenbank bringt Besitzer und App-Schlüssel mit. Frisch: in der [[Kellerwolke]]
einen App-Schlüssel für die Pinnwand anlegen, dann {{adresse}} im Browser öffnen und mit dem Einrichtungscode aus
`{{wurzel}}/daten/einrichtungscode` (auf dem Pi) die Adresse der Kellerwolke und den Schlüssel eintragen; danach mit
dem eigenen Kellerwolke-Konto anmelden. Wem der App-Schlüssel gehört, ist Besitzer der App.

Probe: `curl -s --cacert zertifikate/rootCA.pem {{adresse}}/api/v1/app` meldet `"einrichtung_noetig": false` und den
Besitzer; nach der Anmeldung zeigt die Pinnwand Heute und "Live verbunden" im Fuß.

### 4. Weitere Personen

Andere Personen kommen über ein Board dazu: in den Einstellungen des Boards unter Mitglieder per Kontoname der
Kellerwolke einladen. Die Einladung trägt den Namen unter Einstellungen, App und Verbindungen, Weitere Konten ein; ab dann darf die Person
sich anmelden und sieht das Board. Entzogen wird der Zugang, wenn ihr Konto in der Pinnwand gelöscht wird, sonst von Hand.

Probe: die eingeladene Person meldet sich an und sieht das Board in der Seitenleiste.

## Sicherung und Rückspielen

Datenbank: nach der Regel der Sicherung aus dem [[Appkern]] legt die App einmal je Woche, das Ausrollen vor dem
Neustart (nur, wenn die jüngste älter als 24 Stunden ist) eine stimmige Kopie von `pinnwand.sqlite` nach
`{{wurzel}}/sicherungen/pinnwand-<Zeit>.sqlite`; hat sich seit der jüngsten nichts geändert, entsteht keine, und
höchstens drei bleiben. Die Werte stehen unter Einstellungen, Sicherung (Regelmäßige Sicherung, Sicherung vor dem
Ausrollen, Aufbewahrte Sicherungen). Das Werkzeug
`~/Entwicklung/Werkzeuge/Sicherungen` holt sie jeden Morgen auf den Mac nach `~/Sicherungen/pinnwand`. Zurückspielen: auf dem Pi im Ordner
{{wurzel}} `docker compose -f compose.pi.yml stop pinnwand`, die Kopie als `daten/pinnwand.sqlite` ablegen (die Dateien
`pinnwand.sqlite-wal` und `pinnwand.sqlite-shm` daneben entfernen), `docker compose -f compose.pi.yml start pinnwand`.

Probe: `/api/v1/app` antwortet, nach der Anmeldung stehen die Boards mit ihren Karten in der Oberfläche.

Anhänge liegen in der Kellerwolke und werden mit ihr gesichert; die Pinnwand merkt sich nur, welche Datei an welcher
Karte hängt.

## Wenn etwas klemmt

- Die Anmeldung meldet "Das Konto darf diese App nicht nutzen": die Person ist zu keinem Board eingeladen und steht
  nicht unter Einstellungen, App und Verbindungen, Weitere Konten. Einladen oder den Namen dort eintragen.
- Im Fuß steht "Getrennt, verbinde neu": der Ereignisstrom ist abgerissen (Neustart, Netz). Die Pinnwand verbindet sich
  von selbst neu und holt den ganzen Stand; Änderungen sind solange gesperrt, damit nichts scheinbar gespeichert wird.
- Eine Änderung wird mit "inzwischen geändert" abgelehnt: jemand anders hat dasselbe Feld kurz vorher geändert. Das
  Kartendetail fragt, ob der jetzige Stand bleiben oder die eigene Änderung gelten soll.
- Mitteilungen kommen nicht aufs Telefon: die Pinnwand vom Home-Bildschirm öffnen, unter Hinweise "Mitteilungen
  erlauben", dann am Rechner unter Einstellungen, Hinweise eine Testmitteilung senden. Steht das Telefon dort nicht, hat
  es keine Erlaubnis; ist Push für eine Art aus, kommt diese Art nur in der Pinnwand.
- Keine Vorschläge der KI an der Karte: das Modul ist im Board aus, oder die Leitstelle ist nicht eingerichtet (die Seite
  Module des Boards sagt es). "Die Leitstelle kann gerade nicht" nennt den Grund aus der Leitstelle (etwa ein schlafender
  Rechner); später "Noch einmal". Gewartet wird nicht still, die Karte bleibt unverändert.
- Transkripte: "Die Transkription lässt dich nicht zu" heißt, das Konto darf die Transkription nicht nutzen (dort unter
  Einstellungen, Weitere Konten eintragen). Meldet die Suche in Transkripten, die Transkription sei nicht erreichbar,
  stimmt die Adresse nicht oder sie läuft nicht. Spracheingabe braucht die Pinnwand vom Home-Bildschirm über HTTPS und die
  Erlaubnis fürs Mikrofon.
- Vorlesen bleibt stumm: am iPhone die Pinnwand vom Home-Bildschirm öffnen und den Knopf selbst antippen (Ton startet
  nur aus einer Berührung). "Die Vertonung lässt das nicht zu" heißt, das Konto oder die gewählte Stimme ist dort nicht
  freigegeben; eine Katalogstimme wählen oder die Freigabe in der Vertonung setzen.
- Docker legt `daten/` oder `sicherungen/` für root an: die Ordner vor dem ersten Start als `pi` anlegen (Schritt 2).
