---
titel: Einstellungen des Boards
untertitel: Aufbau, Module, Rollen und Mitglieder eines Boards
bereich: Boards
symbol: fa-sliders
---
Jedes Board hat eigene Einstellungen. Sie gelten für alle Mitglieder des Boards.

## Einstellungen öffnen {#aufruf}
- Im Kopf des Boards der Knopf **Einstellungen**.
- In der Seitenleiste unter **Einstellungen**, **Boards**: das Zahnrad hinter dem Board.
- **Einladen** im Kopf des Boards führt direkt zu **Personen**.

Links stehen fünf Themen, jedes mit eigener Adresse: **Allgemein**, **Spalten**, **Labels & Felder**, **Module** und **Personen**. **Zum Board** oben rechts führt zurück. Zeigst du auf den Namen einer Einstellung, steht dort kurz, was sie bewirkt.

## Wer was ändern darf {#wer-darf}
Jede Änderung speichert von selbst, gilt sofort für alle Mitglieder und kommt mit **Rückgängig** in der Meldung.

- **Personen** ändert, wer das Recht Mitglieder und Rollen verwalten hat.
- Alles andere ändert, wer das Recht Board verwalten hat.

Fehlt dir das Recht, siehst du das Thema nur an; oben steht dann zum Beispiel **nur ansehen: dir fehlt das Recht Board verwalten**.

## Allgemein {#allgemein}
- **Name**: steht in der Seitenleiste und im Kopf. Umbenennen ändert das Kürzel nicht.
- **Kürzel**: fest seit dem Anlegen und über alle Boards eindeutig, damit Kartenschlüssel und Adressen nie brechen. Zeigst du darauf, steht dort die nächste Karte. Nummern werden nie wiederverwendet, auch nicht nach dem Löschen.
- **Farbe**: der Punkt in der Seitenleiste und im Kopf; er unterscheidet die Boards.
- **Neue Karten sind**: **Arbeit** oder **Idee**, die Vorgabe beim Anlegen. Bestehende Karten bleiben, wie sie sind; jede lässt sich im Kartendetail umschalten.
- **Zeiten zählen als**: **Arbeit** oder **Freizeit**. Zeit auf einem Board für Freizeit zählt bei niemandem ins Ist, in Überstunden oder in die Auslastung, sondern steht für sich (siehe [Freizeit](hilfe:arbeitszeit/freizeit)). Der Wechsel gilt für alle gebuchten Zeiten des Boards, auch die früheren.

## Liegende und erledigte Karten {#alterung}
Unter **Liegende Karten**; 0 schaltet jeweils aus, erlaubt sind 0 bis 365 Tage:

- **Sanduhr gelb ab** und **Sanduhr rot ab**: nach so vielen Tagen seit dem letzten Wechsel der Spalte wird die Sanduhr auf der Karte gelb oder rot. Neue Boards beginnen mit 4 und 8 Tagen. Kommt Rot vor Gelb, steht es daneben; die Karte zeigt dann gleich Rot.
- **Hängt ab**: nach so vielen Tagen ohne Wechsel der Spalte steht eine Karte mit Priorität Hoch oder Dringend in der [Übersicht](hilfe:alleboards/still) unter **Hängt**. Neue Boards beginnen mit 14 Tagen.

Die Sanduhr gilt auch für **Im Status** im Kartendetail und für **Liegengeblieben** in [Heute](hilfe:heute). Mehr unter [Alterung](hilfe:board/alterung).

Unter **Erledigte Karten**:

- **Ins Archiv nach**: erledigte Karten mit älterem Abschluss stehen nur noch im Archiv; 1 bis 100.000 Tage, neue Boards beginnen mit 365. Das ist eine reine Ladegrenze: eine größere Zahl holt die Karten zurück ins Board.
- **Auf einmal laden**: so viele Karten laden die Erledigt-Spalte und das Archiv auf einmal; 1 bis 500, neue Boards beginnen mit 50.

Minus und Plus ändern eine Zahl um eins, tippen geht auch. Eine Zahl außerhalb der Grenzen wird nicht übernommen; darunter steht dann, welche gehen.

## Als Vorlage speichern {#vorlage}
**Als Vorlage speichern** speichert den Aufbau des Boards ohne Karten und Mitglieder: Spalten, Felder, Labels, die Art neuer Karten und die Module. Du gibst einen Namen ein (vorgeschlagen ist der Name des Boards), dann legt **Vorlage speichern** oder Enter sie an. Sie steht danach beim [Anlegen eines Boards](hilfe:board/anlegen) unter deinen eigenen Vorlagen, nur für dich.

## Board löschen {#entfernen}
**Board löschen** legt das ganze Board mit allen Karten, Kommentaren und Anhängen in den Papierkorb der App. Erst kommt eine Rückfrage, die nennt, was dabei geschieht:

- Alle Karten gehen mit, samt Kommentaren und Anhängen.
- Die anderen Mitglieder sehen das Board nicht mehr.
- Laufende Timer halten an und buchen.
- Serien des Boards ruhen.

Nach dem Bestätigen landest du in Heute. Wiederherstellen geht in den Einstellungen unter Boards, [Papierkorb](hilfe:einstellungen/papierkorb); bis dahin bleibt das Kürzel vergeben. Das braucht das Recht Board verwalten.

**Ohne Papierkorb endgültig löschen** in der Rückfrage nimmt das Board sofort und ohne Rückweg weg: mit allen Karten, Kommentaren, Anhängen, Serien und Terminen, auch für alle anderen Mitglieder. Gebuchte Zeiten bleiben unter dem Namen ihrer Karte stehen, das Kürzel wird frei. War das Board nur ein Versuch, löschst du deine Zeit danach unter **Zeiten** (siehe [Zeit gelöschter Karten und Boards](hilfe:zeiterfassung/entfernt)). Zur Sicherheit tippst du das Kürzel des Boards ein; erst dann wirkt der Knopf. Das braucht zusätzlich das Recht Papierkorb leeren.

## Spalten {#spalten}
Je Spalte eine Zeile mit Symbol, Name, Zahl ihrer Karten, Aufgabe und Sortierung. Am Griff links ziehen ordnet sie um, wie im Board. Ein Klick auf die Zeile öffnet sie:

- **Name** und **Farbe**.
- **Symbol**: das Zeichen der Spalte im Status des Kartendetails. Neue Boards bringen die Symbole ihrer Vorlage mit.
- **Aufgabe**: was in der Spalte geschieht, siehe unten.
- **Sortierung**: wonach die Karten zuerst sortiert sind; im Board stellt jede Person es für sich um.
- **Zuerst zeigen** (nur die Erledigt-Spalte): welche erledigten Karten das Board zuerst zeigt.
- **Warnen ab** (alle anderen): warnt, sobald mehr offene Karten in der Spalte liegen, 1 bis 999; hält nichts auf.
- **Anfangs eingeklappt**: wie die Spalte im Board zuerst steht; jede Person klappt sie danach für sich um.
- **Nur abgehakt**: ohne vollständiges Abarbeiten nie fertig. Eine Karte mit offenem Punkt der Checkliste kommt nicht in diese Spalte, auf keinem Weg (Ziehen, Status, Telefon, Liste, Sammelaktion, Abhaken, Anlegen, Umzug); die Meldung nennt die Karte und ihren ersten offenen Punkt. Kommt an einer Karte dort ein Punkt dazu oder entfernst du einen Haken, geht sie von selbst zurück in die erste Spalte ohne diesen Schalter, und ihr Verlauf nennt den Grund. Eine Kopie aus so einer Spalte beginnt dort, weil ihre Punkte offen sind. In Vorlagen sind Prüfung und Erledigt so eingestellt. Schaltest du ihn ein, bleiben Karten, die schon mit offenen Punkten darin stehen, stehen; die Meldung nennt ihre Zahl.
- **Spalte löschen**, mit derselben Rückfrage wie im Board: Karten verschieben oder mit der Spalte in den Papierkorb. Hier nennt sie zusätzlich, welche verknüpften Karten aus anderen Spalten mitziehen, ob die Zielspalte danach über ihrer Grenze liegt, wie viel gebuchte Zeit mit in den Papierkorb geht und in welche Spalte eine Serie künftig ihre Karten legt. Die Erledigt-Spalte und die letzte Spalte bleiben.

**+ Spalte** legt eine Spalte am Ende an und öffnet sie gleich. Wie Spalten im Board wirken, steht unter [Board und Spalten](hilfe:board/spalten).

### Aufgabe einer Spalte {#aufgabe}
| Aufgabe | was sie bewirkt |
| - | - |
| **Keine** | die Karten liegen einfach da |
| **Zeit läuft** | ist ein Helfer-Zugang für eine Karte dieser Spalte zuständig, läuft auf ihr seine Zeit, auf jeder Karte ein eigener Timer; sie bucht, sobald die Karte die Spalte verlässt oder der Helfer nicht mehr zuständig ist. Deine eigene Zeit startest du weiter selbst. Nur mit dem Modul Zeiterfassung |
| **Prüfung** | wer zuständig ist, ist am Zug: die Karte steht in **Heute** oben unter **Am Zug** zum Abnehmen, bis sie die Spalte verlässt |
| **Erledigt** | die Karten gelten als erledigt. Genau eine Spalte je Board hat diese Aufgabe; gibst du sie einer anderen, wird die bisherige offen |

## Labels & Felder {#karten}
Labels und eigene Felder stehen auf einer Seite; ein Klick auf die Zeile öffnet sie zum Ändern.

### Labels {#labels}
Labels sind farbige Schlagworte für Karten, etwa Dringend oder Kunde Meier. In der Zeile steht, an wie vielen Karten es hängt.

- Name und Farbe gelten sofort auf allen Karten und im Filter, denn die Karten tragen das Label selbst.
- **Label löschen** nennt vorher die betroffenen Karten; dort fällt es weg, sonst ändert sich an den Karten nichts.
- **+ Label** legt eines an; die Farbe wählst du danach. Jeden Namen gibt es nur einmal; Groß- und Kleinschreibung zählt dabei nicht.

### Eigene Felder {#felder}
Eigene Felder ergänzen die Grundfelder jeder Karte um Angaben, die dein Board braucht, etwa Kunde, Stückzahl oder Maschine. Sie stehen im Kartendetail unter den Angaben.

| Art | wofür |
| - | - |
| **Text** | eine Zeile Text, etwa ein Kunde oder eine Auftragsnummer |
| **Zahl** | eine Zahl, etwa eine Stückzahl; die Liste sortiert sie der Größe nach |
| **Datum** | ein Tag im deutschen Format, etwa ein Liefertermin |
| **Auswahl** | eine aus festen Optionen, etwa eine Maschine; im Filter wählbar |
| **Verweis** | ein Verweis auf eine andere Karte, etwa ihr Schlüssel |

- **+ Feld** legt eines an; die Art wählst du danach.
- Die **Art** lässt sich ändern, solange keine Karte einen Wert trägt; danach ist sie fest.
- **Auf der Karte**: das Feld steht dann auch auf der Karte im Board, nicht nur im Kartendetail.
- Bei einer Auswahl die **Optionen**: im Feld **Option, Enter** hinzufügen, mit dem X entfernen. Karten mit einer entfernten Option verlieren diesen Wert.
- Am Symbol der Art ziehen ordnet die Felder; in dieser Reihenfolge stehen sie im Kartendetail und auf der Karte.
- **Feld löschen** fragt nach; die Werte an den Karten fallen mit weg.

Immer da sind die Grundfelder jeder Karte: Titel, Beschreibung, Notizen, Arbeit oder Idee, Zuständige, Priorität, Start, Fällig, Labels, Checkliste, Kommentare, Cover und Blockiert. Dazu kommen die Felder eingeschalteter Module (siehe [Module und Verbindungen](hilfe:module)).

## Module {#module}
Module schalten Zusatzteile des Boards ein und aus, etwa Zeiterfassung, Serien und Termine oder KI an der Karte. Abschalten blendet ein Modul in Board, Karten und Rollen aus; seine Daten bleiben und sind beim Einschalten wieder da. Was jedes Modul mitbringt, steht unter [Module und Verbindungen](hilfe:module).

## Personen {#personen}
Oben die Mitglieder des Boards mit ihrer Rolle, darunter, was die Rollen dürfen.

### Einladen {#mitglieder}
1. Oben **Einladen** klicken und bei **Person** den Namen oder Kontonamen tippen. Bekannte Personen erscheinen ab zwei Buchstaben als Vorschlag; jeder andere gültige Kontoname geht auch.
   Bekannt ist, wer mit dir in einem Board ist oder in deinen Boards mitgearbeitet hat. Andere Personen der Pinnwand
   siehst du nicht; nur der Besitzer der App sieht alle, weil er sie verwaltet.
2. Die **Rolle** wählen.
3. **Einladen** klicken.

Wer schon einmal in der Pinnwand angemeldet war, sieht das Board sofort in seiner Seitenleiste. Wer noch nie da war, steht mit dem Vermerk **wartet** im Board und sieht es, sobald er sich mit diesem Kellerwolke-Konto zum ersten Mal anmeldet. Ein Kontoname besteht nur aus Buchstaben, Ziffern, Punkt, Bindestrich, Unterstrich und @, ohne Leerzeichen.

In mehrere Boards auf einmal lädst du unter **Einstellungen**, [Personen](hilfe:einstellungen/personen-einladen) ein; dort siehst du auch jede Person mit allen ihren Boards.

Ein App-Zugang deiner Kellerwolke, etwa der Helfer, ist in der Pinnwand eine eigene Person mit eigenem Namen, Kürzel und eigener Farbe; sein Kürzel trägt einen gestrichelten Ring, und beim Überfahren steht, wem er gehört. Eingeladen wird er als Kontoname und Zugang mit Schrägstrich, etwa **admin/Helfer**. Was er tut (Kommentare, Verlauf, Zeiten, Timer), läuft unter ihm, nicht unter deinem Konto; sein Timer läuft neben deinem. Beim ersten Anmelden übernimmt er seine Zeiten, deren Notiz mit seinem Namen und Doppelpunkt beginnt (etwa "Helfer: ..."), und wird Mitglied im Board, das wie er heißt.

### Rolle und Entfernen
- Je Person wählst du ihre Rolle; daneben steht, seit wann sie dabei ist.
- Das X nimmt eine Person nach einer Rückfrage aus dem Board. Das Board verschwindet aus ihrer Seitenleiste, an offenen Karten fällt ihre Zuständigkeit weg, ihr laufender Timer in diesem Board hält an und bucht, und aus den Serien des Boards fällt sie heraus. Gebuchte Zeiten bleiben an den Karten und im Zeitkonto.
- Bei einer wartenden Einladung nimmt es die Einladung zurück.

### Besitz übertragen
Ein Board hat immer mindestens einen Besitzer. Weitere Besitzer bekommst du, indem du Personen die Rolle Besitzer gibst. Der einzige Besitzer kann nicht entfernt werden; er gibt den Besitz so ab:

1. In der eigenen Zeile eine andere Rolle wählen, die du danach haben willst.
2. In der Rückfrage den neuen Besitzer wählen; das kann nur jemand sein, der sich schon einmal angemeldet hat.
3. **Übertragen** klicken.

Den Besitz überträgt nur der Besitzer selbst. Ab dann verwaltet der neue Besitzer Board, Rollen und Mitglieder.

### Rollen {#rollen}
Jede Person im Board hat genau eine Rolle, und die Rolle bestimmt ihre Rechte. Jedes Board hat drei Start-Rollen; sie lassen sich umbenennen, aber nicht löschen:

| Rolle | Rechte zu Beginn |
| - | - |
| **Besitzer** | alle |
| **Mitglied** | Karten anlegen, bearbeiten, verschieben und löschen, Kommentieren, Eigene Zeit buchen, Zeiten anderer sehen, Abwesenheiten sehen, Serien und Termine verwalten, Berichte erstellen |
| **Leser** | Kommentieren |

- Je Recht steht eine Zeile da, je Rolle eine Spalte. Ein Klick auf Haken oder Strich wirkt sofort für alle mit dieser Rolle, auch auf Seiten, die gerade offen sind.
- Ein Klick auf den Namen einer Rolle öffnet sie zum Umbenennen; eigene Rollen lassen sich dort auch löschen. Wer eine solche Rolle hat, bekommt eine Ersatzrolle, die du in der Rückfrage wählst; Besitzer geht als Ersatz nicht.
- **+ Rolle** legt eine an; unter **Rechte wie** wählst du eine bestehende als Muster.
- Rechte eines abgeschalteten Moduls stehen nicht da. Sie bleiben gespeichert und gelten wieder, sobald das Modul an ist.
- Besitzer behalten immer Board verwalten und Mitglieder und Rollen verwalten, damit immer jemand das Board führen kann.

Die Pinnwand prüft jedes Recht bei jeder Änderung, am Rechner wie am Telefon; was dir fehlt, blendet die Oberfläche aus oder sperrt es.

### Die Rechte im Einzelnen {#rechte}
| Recht | erlaubt |
| - | - |
| **Board verwalten** | Name, Spalten, Labels, Felder, Module und Einstellungen ändern; Spalten im Board ordnen, anlegen und löschen; gelöschte Spalten wiederherstellen; das Board als Vorlage speichern, in den Papierkorb legen und wiederherstellen |
| **Mitglieder und Rollen verwalten** | Personen einladen und entfernen, Rollen vergeben, Rollen anlegen und ihre Rechte einstellen |
| **Karten anlegen** | neue Karten in jeder Spalte anlegen, auch über Aus Text, und Karten duplizieren; Ziel sein, wenn eine Karte aus einem anderen Board umzieht |
| **Karten bearbeiten** | Titel, Beschreibung, Notizen, Felder, Checklisten und Labels ändern, dazu Zuständige, Priorität, Start und Fällig, Blockade, Cover, Arbeit oder Idee, Anhänge und Verknüpfungen |
| **Karten verschieben** | Karten zwischen Spalten ziehen und erledigen, auch über den Status und in der Liste |
| **Karten löschen** | Karten in den Papierkorb legen und von dort wiederherstellen; Karten in ein anderes Board umziehen |
| **Kommentieren** | Kommentare schreiben und Personen erwähnen |
| **Papierkorb leeren** | Karten und Spalten aus dem Papierkorb endgültig entfernen |
| **Eigene Zeit buchen** | Timer starten und eigene Zeit nachtragen (Modul Zeiterfassung) |
| **Zeiten anderer sehen** | gebuchte Zeiten aller Mitglieder auf Karten dieses Boards sehen (Modul Zeiterfassung) |
| **Zeiten anderer bearbeiten** | Zeiteinträge anderer Mitglieder ändern oder löschen (Modul Zeiterfassung) |
| **Abwesenheiten sehen** | Urlaub und Abwesenheit der Mitglieder in Kalender und Auslastung sehen (Modul Arbeitszeit und Urlaub) |
| **Serien und Termine verwalten** | wiederkehrende Karten und Termine anlegen, pausieren und ändern (Modul Serien und Termine) |
| **Berichte erstellen** | Auswertungen dieses Boards erstellen und herunterladen (Modul Berichte) |
