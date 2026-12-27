## Über AltUI {#about}

AltUI ist eine Alternative zu Kleiderschrank und Aussehen von The Killing Antidote: ein einziges Panel für alles.

### Auf einen Blick
- Die Bildschirme des Spiels bleiben nutzbar.
- Es öffnet sich überall in einem Level mit B – ohne Weg zum Kleiderschrank oder zum Spiegel.
- Das Panel öffnet sich auf dem Reiter, auf dem es geschlossen wurde. Reiter, die du nicht brauchst, lassen sich unter Optionen › Reiter abschalten. Ein abgeschalteter Reiter kostet nichts; was du dort eingestellt hast, wirkt weiter.

### Was drin ist
- Jedes Teil aus dem Spiel und aus allen installierten Mods, in einer Liste pro Slot, mit Suche, Filtern, Favoriten und Ausblenden.
- Frisur, Make-up, Körper, Gesicht, Posen, Waffen sowie gespeicherte Outfits und Looks.
- Ragdolls: Kopien von Jodi, Zombies und Menschen zum Aufstellen und Posieren.
- Jodis Geh- und Renntempo.
- Ein Reiter Inventar verschiebt Gegenstände zwischen Jodis Rucksack und der Hyper Item-Box.
- Aus Looks werden Follower und NPCs, die mit ihr gehen und kämpfen.

## Installation und Updates {#install}

AltUI.pak enthält den ganzen Mod und gehört nach TheKillingAntidote/Mods/.

### Installation
Eine weitere Datei startet ihn:
- der Blueprint Loader (ein eigener kleiner Mod): TKA_BlueprintLoader.pak in TheKillingAntidote/Content/Paks/~mods/, oder
- AltUIs eigener Hook: AltUI_Hook_P.pak im selben Ordner ~mods/.
- Eines von beiden genügt; beide zusammen gehen auch.
- Mit AltUI.pak allein tut B nichts.

### Updates
- Ein Update ersetzt normalerweise nur AltUI.pak.
- Das Changelog sagt, wann sich auch der Hook ändert; ein alter Hook darf nicht in ~mods/ bleiben.

### Warnung bei anderer Spielversion
- Nach einem Spiel-Update oder mit einer Mod, die Tabellen des Spiels ersetzt, kann AltUI auf ein Spiel treffen, für das es nicht gemacht ist. Dann zeigt es eine Warnung, bevor es irgendetwas tut.
- „Trotzdem weiter (eigenes Risiko)“ wird für diese Spielversion gemerkt.
- „AltUI vorerst aus“ fragt im nächsten Level wieder.

### AltUI entfernen
Die kopierten Dateien löschen:
- TheKillingAntidote/Mods/AltUI.pak
- TheKillingAntidote/Content/Paks/~mods/AltUI_Hook_P.pak – wenn du den Hook benutzt
- TheKillingAntidote/Content/Paks/~mods/TKA_BlueprintLoader.pak – nur, wenn kein anderer Mod ihn braucht

AltUI legt eigene Daten im Spielstand-Ordner des Spiels ab, unter Windows %LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames. Um alles zu entfernen, dort auch diese löschen:
- AltUI.sav – Einstellungen und Auswahl
- AltUI_Looks.sav – gespeicherte Looks
- AltUI_Faces.sav – gespeicherte Gesichter
- AltUI_Names.sav – eigene Namen
- AltUI_Ragdolls.sav – Ragdoll-Szenen und -Posen
- AltUI_Followers.sav – Follower und NPCs
- AltUI_Drawers.sav – Kleidungs-Schubladen
- AltUI_SlotOverrides.sav – Teile, die in einen anderen Slot gehängt wurden
- AltUI_BodyPresets.sav – Körper-Presets
- AltUI_ModPresets_<Mod>.sav – Presets der Einstellungen einer Mod (Reiter Mods), eine Datei pro Mod
- AltUI_Props.sav – platzierte Objekte und Objekt-Szenen
- AltUI_ObjCache.sav – die Objekte, die die Mod-Suche gefunden hat
- AltUI_ModScan.sav – aus welcher Mod jedes Teil stammt; entsteht von selbst neu
- AltUI_Log.sav, BPLoader_Log.sav – nur von Test-Builds
- der Ordner AltUI – Fotos von Looks, Gesichtern, Aussehen-, Körper- und Mod-Presets, eigene Hintergrund- und Knopfbilder
- der Ordner WeaponIcons – Waffenbilder
- der Ordner ObjectIcons – Objektbilder

Kleidung, Outfits, Make-up und Frisur stehen in den Spielständen des Spiels und bleiben erhalten.

## Bedienung {#controls}

Tasten und Maus im Panel, rund um Jodi und beim Spielen.

### Panel
- B öffnet und schließt das Panel (andere Taste unter Optionen › Steuerung); Esc schließt es.
- Linksklick wählt, zieht an oder wendet an; Rechtsklick öffnet das Kontextmenü einer Kachel, Zeile oder eines Reiters.
- Das Mausrad scrollt; die Geschwindigkeit steht unter Optionen › Steuerung.
- Rückgängig und Wiederherstellen (fünf Schritte) stehen in der Statusleiste unten.
- 4 gedrückt halten öffnet das Schnellmenü (siehe „Schnellmenü“).

### Kamera und Jodi
- Solange das Panel offen ist, kann Jodi nicht laufen.
- Ziehen auf dem Hintergrund dreht die Kamera.
- Klick auf Jodi und Ziehen dreht sie – beim Schließen dreht sie sich zurück.
- + und − ändern den Kameraabstand in 5-%-Schritten, das Mausrad über Jodi in 4-%-Schritten.

### Beim Spielen
- Bei geschlossenem Panel holt das Mausrad die Kamera näher an Jodi heran oder weiter weg.
- Mit dem Schnellmenü-Eintrag „Kamerahöhe (Mausrad)“ hebt oder senkt es sie stattdessen (Linksklick oder Esc beendet das).
- Beim Zielen bleibt die Ansicht des Spiels. Abstand und Höhe bleiben gespeichert.

### Runde Knöpfe
Die runden Knöpfe über + und −:
- Eine freie Kamera: Die Maus dreht, W A S D und Q E bewegen, Shift ist schneller, das Mausrad stellt die Geschwindigkeit, Esc zurück.
- Der Fotomodus des Spiels (Esc zurück).
- Der Ragdoll-Modus (siehe „Ragdoll-Modus“).
- Der oberste (die Glühbirne) ist das Kameralicht: Es hellt auf, was die Kamera sieht – neben dem Panel, in der freien Kamera und im Fotomodus.
- Ein Klick auf die Glühbirne öffnet ein kleines Menü: an / aus, die Lichtfarbe (Palette) und ein Helligkeitsregler.
- Das Licht hellt nur auf (keine Glanzpunkte, kein Lichtkegel im Nebel). Es ist beim Spielen aus und kommt wieder, wie du es verlassen hast, wenn das Panel aufgeht.
- Der Ring oben im Menü (mit Haken, wenn an) lässt das Licht auch beim Spielen mit geschlossenem Panel an – dasselbe Licht, es folgt der Spielkamera.

### Hauptmenü
- Im Hauptmenü öffnet B ein kleines Menü: die drei Menü-Szenen und die Lade-Szene, die nächste Kamera, Menü und Texte des Spiels ausblenden (Esc holt sie zurück).

## Kleidung {#clothes}

Links die Slots, rechts die Teile des gewählten Slots.

### Anziehen und Finden
- Klick auf ein Teil zieht es an, Klick auf ein getragenes zieht es aus.
- Die Chips über der Liste filtern nach Mod oder Gruppe; „...“ klappt die Chip-Zeilen ein.
- Ein Suchfeld engt die Chips ein; die Suche über der Liste findet Teile nach Name, Mod oder Gruppe.
- Die Suche findet eine Mod auch über den Namen ihres Paks, hier und in jedem anderen Reiter.
- Filter: nur Besitz, nur Favoriten, nur Vanilla, nur getragen.
- Der Tooltip zeigt, aus welchem Mod ein Teil stammt.

### Kontextmenü
- Rechtsklick auf ein Teil: Favorit, Behalten, Ausblenden, Farbe über die Palette des Spiels, Farbe zurücksetzen, in den Rucksack, als besessen markieren, umbenennen, nur diese Gruppe, Mod-Inhalt anzeigen, im Reiter anzeigen.
- „Als besessen markieren“ (nur an Teilen und Frisuren, die Jodi noch nicht hat) legt sie für immer in den Kleiderschrank bzw. die Frisuren des Spiels – auch am Spiegel; das Spiel kann das nicht rückgängig machen.
- Schaden: 0 bis 100 %, an einem getragenen Teil sofort; bei jedem anderen Teil wird er gemerkt, bis es getragen wird. Getragene Teile ohne Schadens-Texturen haben keinen Regler.

### Behalten
- Ein markiertes Teil, das du selbst angezogen hast, bleibt an, wenn du einen Look oder ein Outfit anziehst.
- Teile im selben Slot (oder in einem Slot, der nicht dazu passt) lässt der Look dann weg und nennt sie im Hinweis.
- Ein Teil, das ein Look oder Outfit angezogen hat, bleibt beim nächsten Wechsel nicht an – auch wenn es markiert ist; so sammeln sich beim Durchprobieren keine Teile an.
- Die Kachel zeigt „behalten“. Rückgängig stellt den Stand davor genau her.

### Farbcodes
- Unter der Farbpalette des Spiels zeigt ein Feld die Farbe als #RRGGBB; einen Code eintippen und mit Enter bestätigen setzt ihn.
- „Merken“ behält die Farbe in AltUI, „Einsetzen“ legt sie auf ein anderes Teil oder einen anderen Slot.

### Schubladen
Eigene Sammlungen von Kleidung, in einer Leiste über der Liste.
- „Standard“ zeigt alles; „+“ legt eine neue Schublade an („Schublade 1“, „Schublade 2“ …).
- Eine Schublade zeigt dieselbe Seite – Slots, Chips, Suche, Filter, Favoriten – nur mit ihren Teilen, und die Slots zählen nur diese.
- Rechtsklick auf ein Teil › „Schublade ›“ öffnet neben dem Menü die Liste der Schubladen: Ein Haken heißt, das Teil liegt darin; ein Klick legt es hinein oder nimmt es heraus, „+ Neue Schublade“ legt eine mit dem Teil darin an.
- Ein Teil kann in beliebig vielen Schubladen liegen; in einer Schublade hat das Menü zusätzlich „Aus dieser Schublade entfernen“.
- Rechtsklick auf eine Schublade: umbenennen (Enter übernimmt, Esc bricht ab), nach links / rechts, löschen (fragt nach – die Teile bleiben).
- Die gezeigte Schublade bleibt nach einem Neustart.

### Slot ändern
- Rechtsklick auf ein Teil › „Slot ›“ hängt es in einen anderen Slot – zum Beispiel, wenn eine Mod eine Jacke als Hemd einsortiert hat. Das Teil steht dann in der Liste dieses Slots.
- „Auch in diesem Slot tragen“ (pro Teil, anfangs aus): Das Teil wird dann auch dort getragen und verdrängt, was in diesem Slot sitzt, statt das im ursprünglichen. Ohne den Haken steht es nur in der Liste und wird getragen wie bisher.
- „Ursprünglicher Slot“ stellt es zurück; der Tooltip nennt den ursprünglichen Slot.
- Gilt für Jodi, Looks und Follower. Der Spiegel-Kleiderschrank des Spiels ordnet weiter nach dem ursprünglichen Slot.

## Outfits {#outfits}

Die gespeicherten Outfits des Spiels – dieselben, die Kleiderschrank und Spiegel benutzen.

### Speichern und Anziehen
- Die „+“-Kachel speichert, was Jodi gerade trägt, als neues Outfit.
- Klick auf ein Outfit zieht es an.
- Ein Outfit ohne eigenen Namen heißt „Outfit“ mit seinem Platz in der Liste.
- Kachelgröße und wie viele Teile eine Kachel zeigt, stehen unter Optionen › Kacheln.

### Kontextmenü
- Rechtsklick: Anziehen, Inhalt anzeigen, ins Schnellmenü oder heraus, Umbenennen, nach links / nach rechts / an den Anfang / ans Ende, Löschen.
- „Aktualisieren mit dem, was sie trägt“: Das Outfit übernimmt, was Jodi gerade trägt, in den aktuellen Farben; Name, Platz, Schnellmenü-Eintrag und eigene Taste bleiben.

### Farben
- Ein hier gespeichertes Outfit behält jeden Farbkanal seiner Teile, so wie AltUI sie gefärbt hat.
- Das Spiel selbst kennt nur eine Farbe pro Teil; ein am Spiegel gespeichertes Outfit hat nur diese eine.

### Teilen
- Rechtsklick → „Exportieren (teilen)…“ zeigt es als Text – Strg+A, Strg+C und verschicken.
- „Importieren…“ unten rechts: mit Strg+V einfügen; „Prüfen“ zeigt, was drin ist und welche Mods fehlen (was schon genau so gespeichert ist, bleibt draußen).
- Dann alles importieren oder ohne die fehlenden Teile.
- Fotos werden nicht geteilt – mit „Aktualisieren“ ein neues machen.

## Looks {#looks}

Ein Look ist alles auf einmal: Kleidung mit ihren Farben, Frisur und Haarfarbe, Make-up, Augen, Haut, Mutation, Körperregler, Body-Mod und Gesicht.

### Speichern und Anwenden
- Die „+“-Kachel speichert den aktuellen Look mit einem Ganzkörperfoto: frontal oder mit der freien Kamera – flieg sie, wohin du willst, und klick, um das Foto zu machen (Esc: stattdessen frontal).
- Klick auf einen Look wendet ihn an.
- Optionen › Allgemein, „Looks speichern den Schaden mit“ (Standard: aus): Ein Look, der damit gespeichert oder aktualisiert wird, merkt sich auch, wie beschädigt jedes getragene Teil ist. Beim Anziehen setzt er diesen Schaden wieder – das Spiel führt Schaden je Teil, das Teil hat ihn also auch außerhalb des Looks; Undo stellt den vorigen Schaden wieder her. Im Tooltip steht „mit Schaden“. Ein Look ohne gespeicherten Schaden (ohne den Haken oder von früher) zieht seine Teile heil an.
- Optionen › Allgemein, „Schaden an Kleidung bleibt zwischen Levels erhalten“ (Standard: aus): Das Spiel beginnt ein neues Level mit heiler Kleidung; mit dieser Einstellung kommt der Schaden zurück, den Jodis Teile zuletzt hatten, und die Figur im Hauptmenü und in der Ladeszene zeigt den Schaden dessen, was sie trägt. Ein geladener Spielstand behält seinen eigenen Schaden.

### Sortieren
- „Sortierung: …“ unten rechts im Looks-Reiter (Links- oder Rechtsklick) öffnet ein Menü mit sieben Reihenfolgen: Eigene, Name A–Z, Name Z–A, Neueste zuerst, Älteste zuerst, Zuletzt geändert, Am längsten unverändert. Die aktive ist mit „>“ markiert.
- „Eigene“ behält deine eigene Reihenfolge – die, die du mit „Verschieben“ einstellst. Verschieben gibt es nur bei „Eigene“; in den anderen Reihenfolgen bestimmt die Sortierung die Position.
- Die Daten werden erst ab dieser Version gespeichert. Früher gespeicherte Looks haben keins: Sie gelten bei den Datums-Reihenfolgen als die ältesten und zeigen im Tooltip kein Datum.
- Mit der Maus über einem Look steht, wann er erstellt und zuletzt geändert wurde („Erstellt … · Geändert …“). Umbenennen ändert das Datum nicht, „Aktualisieren“ schon. Ein importierter Look gilt als neu.
- Das Schnellmenü listet die Looks in derselben Reihenfolge.

### Kontextmenü
- Rechtsklick: Inhalt anzeigen, Umbenennen, Aktualisieren (Foto frontal, mit freier Kamera oder Foto behalten), Verschieben, Löschen, ins Schnellmenü oder heraus.
- „Inhalt anzeigen“ listet die Körperwerte in der Reihenfolge der Seite Körperform, mit deren Überschriften „Brust“ und „Po & Hüfte“ über Winkel und Wackeln.
- Außerdem: „Als Ragdoll spawnen“, „Als Follower spawnen“, „Als NPC spawnen“, „Als Gegner spawnen“ (siehe „Ragdolls“ und „Follower“).

### Bereinigte Kopie
- „Bereinigte Kopie (ohne fehlende Teile)“ steht nur da, wenn der Look Teile einer nicht mehr installierten Mod oder Make-up-/Augen-Zeilen enthält, die keine Tabelle mehr kennt.
- Sie legt direkt dahinter einen neuen Look ohne diese Einträge an, mit demselben Foto.
- Das Original bleibt, wie es ist; Neuspeichern entfernt sie nie von selbst.

### Teilen
- Rechtsklick → „Exportieren (teilen)…“ zeigt es als Text – Strg+A, Strg+C und verschicken.
- „Importieren…“ unten rechts: mit Strg+V einfügen; „Prüfen“ zeigt, was drin ist und welche Mods fehlen (was schon genau so gespeichert ist, bleibt draußen).
- Dann alles importieren oder ohne die fehlenden Teile.
- Fotos werden nicht geteilt – mit „Aktualisieren“ ein neues machen.

## Rucksack {#bag}

Was Jodi trägt und was sie dabeihat.

### Einzelne Teile
- Klick auf ein getragenes Teil zieht es aus, Klick auf ein mitgeführtes zieht es an.
- Rechtsklick: Anziehen oder Ausziehen, Reparieren (braucht ein Nähset), aus dem Rucksack entfernen, zurück in den Kleiderschrank.
- Im Kontextmenü gibt es auch den Schadensregler (siehe „Kleidung“).

### Ganzer Rucksack
- „Rucksack aufräumen“ entfernt die Teile, die nicht getragen werden und auch im Kleiderschrank sind.
- „Alles in den Rucksack“ zieht jedes getragene Teil aus und legt es in den Rucksack.

## Inventar {#inventory}

Jodis Gegenstände und die Hyper Item-Box, eine Liste unter der anderen.

### Listen
- Die Chips filtern nach den Gruppen des Spiels (Waffen, Munition, Waffenzubehör, Werkzeug …).
- Das Gewicht zeigt, was Jodi trägt, was sie tragen kann und wie weit sie überladen ist.
- „...“ über einer Liste klappt sie ein, ↑↓ gibt ihr die ganze Höhe (noch einmal: zurück).
- Die Kachelgröße dieses Reiters steht unter Optionen › Kacheln.
- Auf Karten, auf denen das Spiel den Rucksack nie speichert (zum Beispiel der Schießstand), sagt der Reiter das: Was du behalten willst, gehört in die Box.

### Gegenstände verschieben
- Ein Klick legt einen Gegenstand in die Box oder nimmt einen heraus.
- Rechtsklick: die Hälfte oder alle, verwenden, untersuchen, wegwerfen, Schnellwahl 1 oder 2, Munition entnehmen, „Zubehör …“ (öffnet die Waffe im Reiter Waffen).
- Das Kontextmenü eines Stapels endet mit „Anzahl“: Regler und Zahlenfeld, darunter je Ziel ein Eintrag mit dieser Zahl („5 in die Box“, „5 nehmen“). Enter im Feld führt den ersten Eintrag aus.
- Im Katalog zählt die Zahl Stück, das Feld nimmt mehr, als der Regler erreicht. Waffen und Einzelstücke haben keine Anzahl.
- „Waffen automatisch ausrüsten“ (Optionen › Allgemein, standardmäßig an): Eine Waffe aus der Box oder dem Katalog kommt wie im Spiel in Jodis Hand; aus, behält sie, was sie hält.
- Alles läuft über die Funktionen des Spiels, die Regeln des Spiels bleiben also – Überladen eingeschlossen.

### Alle wegwerfen
- „Alle wegwerfen“ legt je Packung ein Objekt auf den Boden.
- Ab 100 Objekten fragt ein Fenster zuerst: „Abbrechen“, „Stattdessen vernichten“ (die Gegenstände sind weg, nichts fällt) oder „Trotzdem ablegen“ – so viele Objekte mit Physik auf einmal können das Spiel abstürzen lassen. Esc bricht ab.

### Immer automatisch ausrüsten
- „Immer automatisch ausrüsten“ (Rechtsklick, auch bei Katalog-Items): Nach jedem Laden eines Levels legt AltUI das Item neu in Jodis Rucksack, bis zur Menge, die die Kachel beim Markieren hatte (mindestens eine Packung). Weggenommen wird nie etwas.
- Solche Kacheln zeigen einen goldenen Kreispfeil und einen goldenen Rahmen. „Nicht mehr automatisch ausrüsten“ beendet es.
- „Markierte Items auch in der Story auffüllen“ (Optionen › Allgemein, standardmäßig an): Ist die Option aus, füllt AltUI in Story-Leveln nichts auf; die Markierungen bleiben, Büro und Challenges laufen weiter wie bisher.
- Eine markierte Waffe kommt so wieder, wie sie beim Markieren war (die getragene oder die aus der Box, vom Katalog ohne Aufsätze), mit vollem Magazin; ein Ersatzteil im Rucksack bleibt.
- Trägt Jodi sie beim Laden eines Levels mit anderen Aufsätzen, werden sie zurückgestellt, abgebaute Teile kommen in den Rucksack.
- Für einen neuen Stand die Markierung aus- und wieder einschalten.

### Alle Items
- „Alle Items“ ist standardmäßig aus (Optionen › Allgemein): jeder Gegenstand des Spiels als dritte Liste mit eigener Suche.
- Ein Klick legt eine Packung in den Rucksack; Rechtsklick: fünf, oder in die Box.
- Unter „Sammeln“ steht auch die Unsichtbare Hand des Spiels: Solange sie im Rucksack ist, holt sie Items in Jodis Nähe zu ihr, eins nach dem anderen, mit mehr Händen schneller (eine alle 2,5 s, ab sechs alle 0,1 s).
- Wie viele Jodi hat, zeigt „Sammeln“ im Rucksack.

## Frisur {#hair}

Alle Frisuren aus dem Spiel und aus Mods.

### Auswählen
- Klick auf eine Frisur setzt sie auf.
- Favoriten stehen oben, über allen Frisuren.
- Das Suchfeld über den Kacheln findet Frisuren nach angezeigtem Namen, Kennung, Mod-Namen und Pak-Datei; × leert es.

### Haarfarbe
- „Haarfarbe...“ öffnet die Palette des Spiels.
- „Natürliche Haarfarben“ zeigt 14 fertige Farben.

### Kontextmenü
- Rechtsklick: Favorit hinzufügen / entfernen, Haarfarbe zurücksetzen, als besessen markieren, umbenennen, Mod-Inhalt anzeigen.
- Bei einer Frisur aus einer Mod außerdem: „Mod umbenennen…“.

## Posen {#poses}

Jede Aktionsanimation, die das Spiel und deine Posen-Mods kennen – die Liste hinter der „Rhythmus“-App des Handys.

### Abspielen
- Klick auf eine Pose spielt sie ab; erneuter Klick oder „Pose beenden“ stoppt sie.
- „Posen wiederholen: an“ in der Statusleiste startet eine Pose, die von selbst endet, wieder neu – bis Jodi sich bewegt, die Benutzen-Taste oder „Pose beenden“ sie beendet oder eine andere Pose gewählt wird. Viele Posen-Mods wiederholen ihre Posen ohnehin.
- Ein Lautsprecher in der Ecke einer Kachel zeigt eine Pose mit Ton.

### Sortieren und Finden
- Posen sind nach Haltung (stehend, sitzend, liegend) und nach Kapitel sortiert.
- Chips filtern nach Mod, die Suche findet Titel.
- „Alle einmessen“ spielt jede Pose ohne Einordnung einmal ab und ordnet sie ein; es zeigt den Namen der Pose, die gerade gemessen wird. Es steht im Menüknopf (drei Striche) unten rechts in der Statusleiste.

### Kontextmenü
- Rechtsklick: Favorit, Ausblenden, als stehend / sitzend / liegend / in Bewegung einordnen, umbenennen, ins Schnellmenü.
- „Als Idle verwenden“: Die Pose beginnt nach 1,5 s Stillstand und endet, wenn Jodi losgeht, eine Waffe zieht oder sich duckt. „Nicht mehr als Idle“ schaltet das ab.
- „Ton stummschalten“ (nur bei einer Pose mit Ton): Die Pose läuft ohne ihren Ton, egal wie sie gestartet wird; der Lautsprecher auf der Kachel ist dann durchgestrichen. Das Spiel blendet beim Start einer solchen Pose die Level-Musik aus – eine stumme Pose hinterlässt Stille, nicht die Level-Musik.

### Playlists
- Die Seitenleiste listet deine Playlists unter „Playlists“; „+ Neu“ legt eine an. Ein Klick zeigt ihre Posen in ihrer Reihenfolge.
- Rechtsklick auf eine Pose › „Playlist ›“ legt sie in eine Playlist oder nimmt sie heraus (ein Haken zeigt, in welchen sie liegt); „+ Neue Playlist“ legt eine mit der Pose an. Eine Pose kann in mehreren Playlists liegen.
- In einer Playlist hat das Posen-Menü zusätzlich „Aus dieser Playlist entfernen“, „Früher“ und „Später“.
- Rechtsklick auf eine Playlist: umbenennen, nach oben / unten, löschen (mit Rückfrage; die Posen bleiben).
- „Playlist abspielen“ spielt die Posen nacheinander ab, reihum ohne Ende, auch bei geschlossenem Panel. „Wechsel nach“ legt fest, wie lange jede Pose bleibt (10–600 s). Endet eine Pose vorher von selbst, kommt sofort die nächste – mit „Posen wiederholen: an“ wiederholt sie sich, bis ihre Zeit um ist.
- Ein Klick auf eine Kachel einer Playlist spielt die Playlist ab dieser Pose ab; läuft sie schon, springt ein Klick auf eine andere ihrer Kacheln dorthin. Die Playlist endet mit „Playlist stoppen“, „Pose beenden“ oder wenn Jodi losläuft.
- Posen einer Mod, die nicht installiert ist, bleiben in der Playlist und werden übersprungen.

### Custom-Posen
- Eine Pose, die du einer Jodi-Kopie im Reiter Ragdolls gegeben hast, lässt sich auf Jodi selbst spielen: in der aufgeklappten Zeile der Kopie einen Namen eingeben (ohne Namen heißt sie „Pose“, „Pose 2“ …) und „Für Jodi übernehmen“ klicken, oder Rechtsklick auf einen gespeicherten Posen-Chip › „Für Jodi übernehmen“. Die Pose wird kopiert; danach steht sie für sich in der Seitenleiste des Posen-Reiters unter Haltung › Custom (und unter Alle).
- Klick auf ihre Kachel: Jodi geht weich in die Pose und bleibt darin, mit Fingern, Lidern und Blick. Eine Waffe wird weggesteckt, die Taschenlampe geht aus. Haare, Kleidung und die Körperregler wirken weiter.
- Die Pose endet mit der Benutzen-Taste, der Sprungtaste, der Waffentaste, der Taschenlampentaste, „Pose beenden“, einem zweiten Klick auf die Kachel oder einer anderen Pose.
- Rechtsklick: Favorit, Ausblenden, Umbenennen, Löschen, „Exportieren (teilen)…“. „Importieren…“ in der Statusleiste liest eine geteilte Pose.
- Animierte Custom-Posen (von Pose-Mods oder als Text importiert) laufen in der Schleife und in Spielzeit: Zeitlupe und Zeitstopp bremsen sie. Ihre Kacheln tragen ein kleines Bewegtbild-Zeichen, der Tooltip sagt „animiert“. Manche bringen Requisiten mit, die in Jodis Hand erscheinen und mit der Pose verschwinden.
- Manche animierten Posen bringen einen Partner mit: einen Zombie, der seinen Teil der Aufnahme neben Jodi spielt, im Takt mit ihr, und mit dem Ende der Pose verschwindet. Er ist kein Gegner – er greift nicht an, ist nicht zu treffen und zählt nicht im Reiter Gegner. Rechtsklick auf die Kachel: „Partner: an“ / „Partner: aus“. Lässt sich der Partner nicht aufstellen, läuft die Pose ohne ihn.
- Selbst aufnehmen: Menüknopf (drei Striche) unten rechts in der Statusleiste › „Aufnahme starten“ nimmt auf, was Jodi tut, so lange wie dort eingestellt („Aufnahmelänge“, 1–60 s; auch bei geschlossenem Panel), und legt es als animierte Custom-Pose „Rec 1“, „Rec 2“ … ab. „Aufnahme mit Zombie starten“ nimmt den nächsten lebenden Zombie im Umkreis von 3 m als Partner mit. „Aufnahme beenden“ beendet sie vorzeitig und behält, was aufgenommen ist. Alle drei gibt es auch im Schnellmenü.
- Custom-Posen brauchen einen für AltUI konvertierten Body; auf einem anderen sind ihre Kacheln abgedunkelt.

## Waffen {#weapons}

Links ein Eintrag pro Waffe, Nahkampfwaffen eingeschlossen. Für jede Waffe werden Modell, Skin und Schussgeräusch getrennt gewählt. Die Wahl bleibt erhalten und wird wieder aufgelegt, wenn die Waffe aufgehoben oder aus der Lagerkiste geholt wird.

### Modelle und Skins
- Oben die Modelle – das des Spiels und jeder installierte Modell-Mod.
- Unten die Skins – die Lackierungen des Spiels (ohne Sprühdose) und jeder installierte Skin-Mod.
- Bringt ein Modell-Mod eigene Fassungen der Spiel-Lackierungen mit (für sein Modell gemacht), stehen sie als weitere Skins neben denen des Spiels, solange dieses Modell gewählt ist.
- Die Modell-Kacheln zeigen jedes Modell mit dem gewählten Skin.
- Die eigene Lackierung eines Modells wirkt nur auf diesem Modell – auf jedem anderen bleibt die Waffe, wie sie ist, und ihre Kachel auch.
- Die Kachel eines Skin-Mods ist abgeblendet, wenn der Skin auf dem gewählten Modell nichts bewirkt; das steht fest, sobald die Waffe mit diesem Modell einmal in Jodis Hand war.
- Eine Lackierung, die im Spiel mit einer Sprühdose aufgetragen wurde, bleibt: Sie wird zum gewählten Skin.

### Sound
- Das eigene Schussgeräusch der Waffe („Original“) und jedes installierte Schussgeräusch für sie.
- Ein Klick wählt den Sound und spielt ihn ab; jede andere Waffe behält ihren.
- Ein montierter Schalldämpfer mit eigenem Sound hat weiter Vorrang.

### Filter und Kontextmenü
- Die Chips darüber filtern alle drei Abschnitte zugleich.
- Rechtsklick auf eine Kachel: Favorit, Ausblenden, nur dieser Mod.
- Rechtsklick auf ein Mod-Modell: Skins darauf erzwingen, Magazin, Optik, Schalldämpfer oder Griff ausnehmen, eigenes Bild des Mods zeigen.
- Rechtsklick auf ein Modell, einen Skin oder einen Sound aus einer Mod: „Mod umbenennen…“.

### Bilder
- „Bilder neu aufnehmen“ in der Statusleiste nimmt alle Kacheln der Waffe neu auf.
- „Item-Bilder zeigen“ in der Statusleiste zeigt auf jeder Kachel das eigene Bild des Items oder der Mod statt des gerenderten.

### Waffenzubehör
- Eine Zeile je Slot, den die Waffe hat (Zielfernrohr, Lauf, Griff, Magazin), „Keins“ zuerst.
- Teile kommen aus dem Rucksack oder aus der Box und werden dann in den Rucksack genommen.
- Zubehör kommt nur an Waffen, die Jodi dabeihat; die Waffe behält das hier gewählte Modell, den Skin und den Sound.

### Waffen-Mods
- Waffen-Mods und Schussgeräusch-Mods müssen erst mit weaponpak.pyz umgewandelt werden; siehe die Anleitung WEAPON_MODS auf der Seite des Mods.

## Aussehen {#look}

Haut, jede Make-up-Art, Augen und die Aussehen-Presets des Spiels.

### Make-up und Augen
- Klick auf einen Eintrag legt ihn auf.
- Rechtsklick auf Make-up: mit der Palette des Spiels tönen, Tönung zurücksetzen.
- Augen: Iris- und Wimpernfarbe im Kontextmenü.

### Geölte Haut
- „Geölte Haut“ über den Häuten lässt die Haut glänzen, wie nasse Haut im Spiel (nasse Haut des Spiels = 50 %).
- Haken an = dein Wert, auch gegen die Story; Haken aus = das Spiel entscheidet wieder.
- Nur bei Jodi. Looks und Aussehens-Presets merken sich die Einstellung; ältere bringen „Spiel entscheidet“.

### Mutation
Jodis Mutations-Look aus der Story in Teilen.
- Hautfarbe und Glühen als Regler (Haken an = wirkt), Adern und Augen als Schalter; „Zurücksetzen“ schaltet alles ab.
- Make-up bleibt über der verfärbten Haut sichtbar; eine eigene Irisfarbe tönt das Mutations-Auge.
- „Story-Look“ stellt den Look der Cutscene her: Hautmaterial der Story, alle Zeilen auf voll; einzelne Zeilen lassen sich danach zurücknehmen. Dabei sind Make-up und Narben nicht zu sehen.
- Während die Story Jodi selbst mutieren lässt, gilt deren Aussehen.

### Presets
- Die „+“-Kachel speichert das aktuelle Aussehen mit Foto.
- Rechtsklick: Anwenden, Inhalt anzeigen, Umbenennen, Aktualisieren, Verschieben, Löschen, Schnellmenü.

### Teilen
- Rechtsklick auf ein Preset → „Exportieren (teilen)…“, „Importieren…“ unten rechts – wie bei Looks.
- Ohne fehlende Teile fallen eine fehlende Frisur, Haut oder Make-up-Zeile weg.
- Ein Text darf Looks, Outfits, Gesichter und alle Presets mischen; jede Seite mit „Importieren…“ nimmt alles darin.

## Körperform {#body}

Die Brust- und Taillenregler des Spiels, bei umgewandelten Body-Mods noch mehr.

### Bodys
- Chips wechseln zwischen dem Körper des Spiels und jedem umgewandelten Body-Mod.
- Body-Ersatz-Mods müssen erst mit bodypak.pyz umgewandelt werden; siehe die Anleitung BODY_MODS auf der Seite des Mods.

### Regler
- Brust- und Taillenregler des Spiels.
- Umgewandelte Bodys haben zusätzlich Knochen-Regler: Größe, Kopfgröße, Halslänge, Halsdicke, Brust, Taille, Gesäß und Hüfte, Oberschenkel, Waden, Arme, Hände, Füße.
- Sie gelten je Body; „Form zurücksetzen“ stellt sie zurück.
- Der Nippel-Regler wirkt nur, solange die Brust frei ist.

### Wackeln
- Brust und Po & Hüfte: Wackeln (0 % = nur Animation) stellt die Physik des Spiels ein und wirkt bei jedem Body.
- Ein BH dämpft weiter wie im Spiel.
- Winkel (nur bei umgewandelten Bodys): Der Winkel wirkt umso stärker, je weniger es wackelt (bei 100 % gar nicht).

### Hüfte und Beine
- Hüftbreite und Beinabstand gibt es nur bei umgewandelten Bodys.
- Der Beinabstand schiebt das ganze Bein seitlich, in cm je Seite.
- Auch die Hüftbreite drückt die Beine auseinander (bei 1,3× holen etwa -2 cm sie zurück), das kostet aber etwas Hüftbreite.

### Kopf und Hals
- Kopfgröße, Halslänge und Halsdicke stehen unter der eigenen Überschrift „Kopf & Hals“ direkt unter „Skalierung“.
- Es gibt sie nur bei umgewandelten Bodys.
- Der Kopf behält seine Größe, wenn der Hals länger oder dicker wird.
- 1,0 ist neutral.

### Presets
- Über den Reglern speichert „+“ alle Regler der Seite – die des Bodys und Brust und Taille des Spiels – mit Foto als Preset des gewählten Body-Chips.
- Obere Hälfte des „+“: Foto frontal; untere Hälfte: freie Kamera.
- Jeder Body-Chip zeigt nur seine eigenen Presets. „...“ klappt die Presets weg.
- Ein Klick lädt eines; Rechtsklick: Anwenden, Umbenennen, Aktualisieren, Verschieben, Löschen, Schnellmenü.
- Aus dem Schnellmenü wechselt ein Preset erst auf seinen Body.

### Teilen
- Rechtsklick auf ein Preset → „Exportieren (teilen)…“, „Importieren…“ unten rechts – wie bei Looks.
- Ein Preset landet bei seinem Body, auch wenn dieser Body hier fehlt; es erscheint, sobald er umgewandelt ist.

## Gesicht {#face}

Jodis Gesichtsausdruck.

### Ausdrücke
- Regler für die Ausdrücke des Spiels (entspannt, konzentriert, Lächeln, Schmerz, Schreck, müde, leidend), Blick und Mundformen.
- Ausdrücke werden überblendet (zusammen höchstens 100 %) oder addiert.
- Ein angehaktes Feld behält seinen Wert, auch in Posen; ein nicht angehaktes bestimmt die Animation des Spiels.
- „Alle festlegen“ und „Alle ans Spiel“ schalten alle auf einmal.

### Augen geschlossen
- „Augen geschlossen“ (unter Blick) schließt die Augen, von offen bis ganz zu; das Blinzeln des Spiels läuft wie gewohnt weiter.
- Nur mit konvertierten Bodies, wie die Körper-Regler. Bei jedem anderen Body sind diese Zeilen ausgegraut; der Tooltip sagt, warum.
- „Linkes Auge zu“ und „Rechtes Auge zu“ schließen ein Auge (Jodis links/rechts), etwa zum Zwinkern.
- Jedes Auge geht so weit zu wie der größere Wert aus seiner Zeile und „Augen geschlossen“.

### Gesichtsform
- 40 Regler in 9 Bereichen: Augen, Brauen, Stirn, Nase, Wangen, Lippen, Kinn, Kiefer, Ohren. Jeder reicht von −125 bis +125; 0 lässt das Gesicht, wie es ist.
- „Bereich zurücksetzen“ und „Gesichtsform zurücksetzen“ stellen sie auf 0; „Alle ans Spiel“ lässt die Gesichtsform, wie sie ist.
- Nur mit Bodies, die mit dieser Version für AltUI konvertiert sind. Beim Standard-Körper sind die Zeilen ausgegraut; bei einem früher konvertierten Body bittet der Tooltip, ihn neu zu konvertieren.
- Die Gesichtsform steckt in Looks, gespeicherten Gesichtern und geteiltem Text und wirkt auch bei Begleitern.

### Gespeicherte Gesichter
- Die „+“-Kachel speichert das aktuelle Gesicht mit Foto.
- Rechtsklick: Anwenden, Inhalt anzeigen, Umbenennen, Aktualisieren, Verschieben, Löschen.
- Teilen: Rechtsklick auf ein Gesicht → „Exportieren (teilen)…“, „Importieren…“ unten rechts – wie bei Looks.

## Reaktionen {#reactions}

Wie Jodi auf das reagiert, was um sie herum geschieht: links die Einträge, rechts die Einstellungen des gewählten. Der erste Eintrag ist „Blick“, von BenenG47.

### Blick
- „Jodi schaut in die Kamera“ schaltet ihn ein; ab Werk ist er aus.
- Steht die Kamera vor ihr, bemerkt sie sie und schaut hinein, mit Augen, Kopf, Hals und ein wenig oberem Rücken; die Lider folgen den Augen. Ab und zu schaut sie weg, sie blinzelt und lächelt, wenn sie dich bemerkt, und neigt nach einer Weile den Kopf.
- Nur mit Bodies, die für AltUI konvertiert sind; einen Body neu konvertieren, damit er seine genauen Blickwinkel bekommt. Bei jedem anderen Body sind die Zeilen ausgegraut; der Tooltip sagt, warum.
- Andere Mods können sie auf einen eigenen Punkt schauen lassen (MOD_UI.md).

### Wann sie schaut
- Ein Schalter je Situation: „Im Spiel (Kamera von vorn auf sie gedreht)“, „Beim Gehen oder Laufen“, „Beim Fahren mit ihrem Scoot“, „Beim Fliegen“ (ab Werk aus), „AltUI-Kameras (Panel, freie Kamera, Kamera im Ragdoll-Modus)“, „Fotomodus“, „Bei Posen“, „Nahaufnahme-Kamera (Grabs)“.
- Darunter die wichtigsten Einstellungen: „Bemerk-Winkel (°)“, „Abstand, höchstens (cm)“, „Folgestärke (%)“, „Schaut ab und zu weg“, „Stärke des Lächelns (%)“, „Kopfneigung (°)“, „Schüchtern (0) oder forsch (100)“.

### Erweitert
- Die Feineinstellungen liegen in sechs Abschnitten, anfangs zugeklappt: „Erweitert: Situationen“, „Erweitert: Augen“, „Erweitert: Kopf“, „Erweitert: Lider“, „Erweitert: Lebendigkeit“, „Erweitert: Reaktionen“.
- Wirken die Augen beim Blick nach unten fast geschlossen, weil die Lider des Bodys schon halb zu sind: unter „Erweitert: Lider“ den Wert „Lider folgen den Augen nach unten (Anteil vom vollen Schließen)“ senken.
- „Zurück zu den Standardwerten“ ganz unten stellt alle Werte der Seite zurück; der Hauptschalter bleibt, wie er ist.

### Presets und Suche
- Wie im Mods-Tab: Presets über den Feldern, oben ein Suchfeld, das Einstellungen in allen Abschnitten findet.
- Der Tab lässt sich wie jeder andere verschieben und ausblenden.

## Mods {#mods}

Einstellungen anderer Mods, die sich bei AltUI anmelden: links ihre Einträge, rechts Schalter, Regler, Zahlen, Auswahlen, Farben, Textfelder, Tasten und Knöpfe des gewählten. Der Reiter erscheint nur, wenn ein solcher Mod installiert ist.

### Tabs und Abschnitte
- Eine Mod kann ihre Seite in Tabs teilen: Sie sehen aus wie die Tabs ganz oben und stehen über den Feldern.
- Was vor dem ersten Tab steht, bleibt auf jedem Tab sichtbar.
- Die Felder eines Tabs und jedes Abschnitts liegen auf einer eigenen hellen Fläche, so sieht man, was zusammengehört.
- Eine Überschrift mit Pfeil klappt die Felder darunter per Klick ein und aus.
- AltUI merkt sich den gewählten Tab jeder Seite und welche Abschnitte zugeklappt sind.
- Eine Mod kann den Kopf ihrer Seite festhalten: Diese Felder und mit ihnen die Tabs bleiben stehen, während der Rest scrollt.
- Eine Mod kann ihrer Seite oben ein Suchfeld geben: Einen Teil des Namens einer Einstellung eintippen, und die Seite zeigt die passenden Einstellungen aller Tabs. × oder ein Klick auf einen Tab beendet die Suche.


### Presets
- Über den Feldern: Presets der Seite. Die Kachel „+“ speichert die aktuellen Einstellungen mit Foto (frontal oder mit freier Kamera); ein Klick wendet ein Preset an.
- Presets enthalten immer die ganze Seite, egal welcher Tab gezeigt wird.
- Rechtsklick: anwenden, Inhalt anzeigen, umbenennen, aktualisieren, verschieben, löschen, Schnellmenü.
- „Inhalt anzeigen“ listet die Werte mit je einem Häkchen: Nur angehakte Werte werden angewendet, nicht angehakte bleiben gespeichert.
- Die Reiter und Überschriften der Seite stehen dort ebenfalls über ihren Werten, so bleiben gleichnamige Felder unterscheidbar.
- Gespeichert pro Mod in AltUI_ModPresets_<Mod>.sav.
- „...“ in der Leiste über den Kacheln klappt den Preset-Bereich aller Mod-Seiten zu und wieder auf.

### Mitgelieferte Presets
- Presets, die eine Mod selbst mitbringt, stehen vorn.
- Sie lassen sich anwenden, umbenennen, mit einem eigenen Foto versehen („Neues Foto“) und ihre Werte an- oder abhaken – nicht ändern oder löschen.
- Sie lassen sich ausblenden (Rechtsklick „Ausblenden“); „Ausgeblendete Presets zeigen“ in der Leiste über den Kacheln holt die dieser Seite zurück.

### Teilen
- Rechtsklick auf ein eigenes Preset → „Exportieren (teilen)…“, „Importieren…“ unten rechts – wie bei Looks.
- Mitgelieferte bringt die Mod selbst mit.
- Ein importiertes Preset landet bei seiner Mod-Seite, auch wenn die Mod fehlt; es erscheint, sobald sie installiert ist.

## Optionen {#options}

Links die Kategorien. Was in jeder steht:

### Allgemein
- Sprache und wie viel vom Bildschirm für Jodi frei bleibt.
- Unterwäsche darf ausgezogen werden; wie Teile ohne Besitz erscheinen.
- Der Kodex-Schalter für die Enzyklopädie.
- Der Katalog „Alle Items“ und „Waffen automatisch ausrüsten“ für den Reiter Inventar.
- „Keine Hinweise“ blendet alle Hinweise unten aus, die von AltUI und die des Spiels.
- „Kleidung folgt der Körperform“ (aus, nur bei konvertierten Körpern): Schwingender Stoff wie Röcke und Mäntel bleibt bei größeren Reglern für Busen, Hüfte, Po, Oberschenkel und Taille näher am Körper, statt in ihn zu fallen; je größer die Form, desto weniger schwingt er.

### Kacheln
- Kachelgröße, eigene Größen für Outfit-, Look- und Ragdoll-Kacheln.
- Teile pro Outfit-Kachel, keine Grenze bei langen Listen.
- Tooltip-Angaben.
- Die Kachelgröße des Reiters Inventar.

### Gruppen
- Gruppen oder Mods gleichen Namens zusammenfassen.
- Länge der Gruppennamen, Höhe des Chip-Bereichs, Chip-Suche.
- „Schubladen anzeigen“ (Standard: an): aus blendet die Schubladen-Leiste im Reiter Kleidung aus, die Liste zeigt dann alles. Die Schubladen bleiben erhalten und lassen sich über Rechtsklick › „Schublade ›“ weiter füllen.
- „Gruppen-Chips anzeigen“ (Standard: an): aus blendet Chips, Chip-Suche und „...“ in Kleidung, Looks und Verwaltung aus und löst einen gesetzten Chip-Filter. Die Suche über der Liste findet Teile weiter nach Gruppe und Mod.

### Kamera
- Blickwinkel, Abstand, Höhe, Kamera folgt dem gewählten Slot.
- Zwei Schalter für die freie Kamera (auch im Ragdolls-Modus): keine Kollision – sie fliegt durch Wände und Jodi – und beliebig weit von Jodi weg.

### Steuerung
- Panel-Taste, Scrollgeschwindigkeit, Kamerahöhe mit der rechten Maustaste.
- Wie weit das Mausrad ein Ragdoll pro Raste hebt.

### Bewegung
Jodis eigenes Geh- und Renntempo (50 bis 200 %); Ducken und Springen bleiben, wie sie sind. „Auf Standard zurücksetzen“ stellt Geh-, Renn- und Zeitlupentempo zurück.

- „Springen im Büro“ (Standard: aus) lässt Jodi in ihrem Büro springen und klettern, wo das Spiel beides sperrt; das Esc-Menü pausiert dann auch dort, wie in den Levels.
- „Zeitlupe an“ schaltet die Zeitlupe, „Tempo der Zeitlupe“ (5 bis 90 %, Standard 25 %) stellt ein, wie langsam sie läuft. Der Schnellmenü-Eintrag „Zeitlupe an / aus“ tut dasselbe wie der Schalter.

Füße am Boden (Standard: aus, nur bei konvertierten Körpern):
- „Füße folgen dem Boden“: Die Füße stehen auf Stufen und Hängen, solange Jodi still steht.
- „Knie und Hände folgen dem Boden“: Knie und Hände liegen in Bodenposen auf dem Boden.
- Tipp: den ersten an lassen, den zweiten für Posen einschalten. Fuß-IK von BenenG47.

Stehen, Geh- und Rennstil:
- „Stehen“ wählt Jodis Steh-Animation: die des Spiels (Umsehen, Nägel ansehen, Bein ansehen, Vorsichtig, Verletzt, Posieren) und die installierter Idle-Mods (IdleAltUI_…).
- Geh-/Renn-Mods (WalkAltUI_…) bringen Chips bei „Gehstil“ und „Rennstil“; diese Zeilen erscheinen nur, wenn es eine Wahl gibt.
- Eine Geh-Mod gewinnt gegen eine gleichzeitig gewählte Renn- oder Idle-Mod: diese Seite läuft normal, ein Hinweis unter ihrer Zeile sagt das.

### Fliegen
- Flugbild: Ihr ganzer Körper fliegt (ab Werk an). Aus: Fliegen wie bisher.
- Doppeltipp auf die Leertaste startet und beendet das Fliegen (ab Werk aus: die Leertaste springt auch, ein schneller Doppelsprung würde sie sonst abheben lassen).
- Maus steuert sie (ab Werk an): Die Maus dreht und neigt ihren Flug. Aus: frei um sie herumschauen.
- Lockerheit, von ernst bis Nudel (0 bis 100, ab Werk 75): wie locker Arme und Beine nachwehen.
- Neigung (0 bis 150 %, ab Werk 150): 0 hält sie aufrecht, 100 ist die normale Neigung.
- Haare schweben, Kleidung schwebt (ab Werk an).
- Jede Änderung wirkt sofort, auch im Flug. Dank an BenenG47.

### Karte
- Die Minikarte: Drei Häkchen blenden sie in der freien Kamera, im Fotomodus und im Ragdoll-Modus aus (Standard: alle an). „Spiel-UI aus- / einblenden“ blendet auch die Minikarte aus.

### Theme
- Jede Farbe des Panels mit ihrer Deckkraft.
- Ein Hintergrundbild (Füllung, Ausrichtung, Farbton, Sepia, Invertieren, eigene Deckkraft) und ein Bild für Kacheln und Reiter.
- Farbschemata unter einem Namen gespeichert; ein gespeichertes Theme behält auch die Bilder und ihre Einstellungen. Zurücksetzen steht in der Statusleiste.
- Eigene Bilder: Background_1 … Background_30 und Button_1 … Button_30 (.png, .jpg oder .jpeg) in dem Ordner, den die Seite nennt.
- „Vorschauen einblenden“ zeigt die Bilder selbst auf ihren Chips. Rechtsklick auf die Vorschau eines eigenen Bildes: „Vorschau neu erstellen“.

### Slot-Konflikte
- Die Slot-Paare des Spiels lösen (zum Beispiel BH und Hemd), damit beide getragen werden können.
- „Mehrere Teile im selben Slot“: Ein eingeschalteter Slot behält seine Teile, wenn ein weiteres angezogen wird (zum Beispiel Kniestrümpfe über einer Strumpfhose), für Jodi, Follower und Looks.

### Reiter
- Text, Symbole oder beides in der Reiterleiste; Reiter abschalten.
- Rechtsklick auf einen Reiter in der Leiste verschiebt ihn; „Reiter-Reihenfolge“ stellt den Standard wieder her.
- „Möglichst in eine Zeile“: Die Beschriftungen werden kleiner und dann kürzer, damit die Leiste wo möglich in eine Zeile passt.

## Verwaltung {#manage}

Anzeigenamen, die genutzten Mods und viele Dinge auf einmal teilen.

### Namen
Eigene Anzeigenamen für Mods, Gruppen, Kleidung, Frisuren, Haut, Make-up, Posen und Aussehen-Presets.
- Die Namen gelten überall im Panel und werden von der Suche gefunden; der ursprüngliche Bezeichner bleibt suchbar und steht im Tooltip.
- Chips und eine Suche filtern die Liste; „nur Mods“ blendet die Einträge des Spiels aus; ↺ kehrt zum Standardnamen zurück.
- Waffen-Mods stehen bei den anderen Mods.
- Mit altui_names.pyz lassen sich die Namen in eine Textdatei exportieren und wieder importieren.
- „Mods neu einlesen“ (neben der Suche) liest neu ein, welches Teil aus welcher Mod stammt. AltUI merkt sich das zwischen Spielstarts und erkennt geänderte Mods selbst; der Link ist für den Fall, dass es das nicht tut.

### Nutzung
„Nutzung“ zeigt, welche Mods gerade in Gebrauch sind.
- Je Mod die genutzten Teile und wo sie stecken (Jodi jetzt, Outfits, Looks, Presets, Favoriten, Follower, Ragdoll-Szenen, Stehen, Waffen, Objekt-Szenen und -Positionen, Kleidungs-Schubladen).
- Auch Objekt-Szenen und gespeicherte Objekt-Positionen zählen als Nutzung (Modelle aus Mods).
- Was nur im Kleiderschrank liegt, zählt nicht als Nutzung.
- Ungenutzte Mods stehen grau darunter, ebenso Mods, deren Nutzung AltUI nicht erkennen kann (Maps, Script-Mods). „Inhalt anzeigen“ öffnet jede Mod.
- Jede Mod ist eine Kachel mit Anzeigename und Pak-Datei; die Fundorte eines Teils stehen zusammengefasst je Art (z. B. „Outfits 4–6, 8“).
- Die Liste wird gesammelt, wenn du „Nutzung“ öffnest; sonst steht links die Zahl vom letzten Mal (vor dem ersten Mal keine).

### Teilen
„Teilen“ zeigt alle Looks, Outfits, Gesichter, Aussehen-, Body- und eigenen Mod-Presets auf einer Seite.
- Nach Art gruppiert („alle“ / „keine“ je Art), mit dem Body bzw. der Mod daneben.
- Anhaken, dann gibt „Exportieren (n)…“ unten rechts alle angehakten als einen Text; „Importieren…“ daneben liest so einen Text.
- Die Häkchen gelten nur, solange die Seite offen ist.
- Mod-Presets von Mods, die gerade nicht installiert sind, stehen nicht in der Liste.
- Custom-Posen (Posen › Custom) stehen ebenfalls in der Liste.
- Skripte: Ein Text, der mit „altui script 1“ beginnt, ist ein kleines Skript – ein Befehl pro Zeile –, das AltUI einmal ausführt. Füge es wie einen Export unter „Importieren…“ ein: „Prüfen“ zeigt, was es ändern würde, welche Mods fehlen und welche Zeilen fehlerhaft sind; danach „Alles ausführen“ oder „Ohne fehlende Teile“.
- clothSlotMove <Teil> <Slot> [worn] hängt ein Kleidungsteil in einen anderen Slot (mit „worn“ wird es dort auch getragen), clothSlotReset <Teil> stellt es zurück – was „Slot ›“ im Menü eines Teils tut, für viele Teile auf einmal.
- „Slot-Zuordnungen“ unten auf dieser Seite listet die Teile, die du umgehängt hast, je Mod. „Als Skript exportieren…“ gibt sie als solches Skript zum Teilen aus – etwa dein Aufräumen eines Kleidungspakets –, „Gegenskript…“ das Skript, das es zurücknimmt. Nichts angehakt heißt alle.
- Alle Befehle: SCRIPTS.md auf der GitHub-Seite von AltUI.

## Ragdolls {#ragdolls}

Figuren mit Physik zum Aufstellen und Posieren im Level: Kopien von Jodi, Zombies und Menschen.

### Spawnen
- „+ Kopie von Jodi spawnen“ stellt eine Kopie vor sie, stehend und eingefroren in ihrer aktuellen Pose, mit allem, was sie trägt.
- Ein Look wird mit „Als Ragdoll spawnen“ in seinem Kontextmenü zur Figur.
- „Zombies und Menschen“: eine Bildkachel je Zombie-Art, dazu die Krankenschwester und eine Überlebende. Ein Klick spawnt sie; die Links unter einer Kachel spawnen ihre Varianten.
- Auch der Söldner ist eine Figurenart; er behält sein Gewehr in den Händen.

### Figurzeilen
- Jede Figur hat eine Zeile: aktiv (Physik, sie fällt und lässt sich werfen) oder eingefroren (sie hält ihre Pose), „Gelenke ›“, alle sperren, alle lösen, entfernen.
- Unten rechts in der Statusleiste: „Alle entfernen“ (entfernt jede Figur) und „Gelenkkugeln: an/aus“.

### Gelenke
- „Gelenke ›“ klappt die 17 Gelenke der Figur auf, jedes mit zwei Schaltern: gesperrt/frei und beweglich/fest.
- Ein gesperrtes Gelenk bleibt steif, solange die Figur aktiv ist; ein bewegliches lässt sich an der eingefrorenen Figur posieren.
- Gelenkkugeln zeigen, wo man greifen kann: grau, rot = gesperrt, grün = beweglich, blau = festgehalten.
- Verdeckte schimmern blass durch den Körper; ein Klick auf eine Kugel greift genau dieses Gelenk.
- Sie erscheinen nur auf diesem Reiter und im Ragdoll-Modus.

### Posen und Szenen
- Posen (in der aufgeklappten Zeile): ein Name und „Pose speichern“ halten fest, wie die Körperteile stehen und welche Gelenke gesperrt oder beweglich sind.
- „Für Jodi übernehmen“ daneben (nur bei Jodi-Kopien) legt die Pose der Figur unter Posen › Custom ab, um sie auf Jodi selbst zu spielen; ein gespeicherter Posen-Chip hat den Eintrag im Rechtsklick-Menü.
- Eine Pose lässt sich auf jede Figur derselben Art laden, in jedem Level – Klick lädt, Rechtsklick: Laden / Löschen. Die Figur friert dabei ein und steht auf dem Boden.
- Szenen: „Szene speichern als“ hält jede Figur des Levels mit Aussehen, Ort, Pose und Gelenken fest; gleicher Name im selben Level überschreibt.
- Gezeigt werden nur die Szenen des aktuellen Levels. Ein Klick lädt eine Szene und ersetzt die vorhandenen Figuren; Rechtsklick: Laden / Löschen.

### Angreifbar
- „Angreifbar machen“ (Jodi-Kopien, NPC- und Söldner-Kopien): Zombies greifen den Ragdoll an wie eine Figur; die Kopfzeile zeigt dann „· angreifbar“.
- Jeder Treffer stößt den Körperteil an, der dem Zombie am nächsten ist; ein eingefrorener Ragdoll federt etwa eine Sekunde nach dem letzten Treffer in seine Pose zurück.
- Ragdolls sterben nicht. Der Zustand wird mit der Szene gespeichert.

### Maus auf einer Figur
Neben dem Panel und im Ragdoll-Modus:
- Links-Ziehen an einer eingefrorenen Figur verschiebt sie über den Boden; das Mausrad hebt oder senkt sie beim Ziehen.
- Links-Ziehen an einer aktiven Figur greift das Körperteil unter der Maus; loslassen, und sie fällt. Das Mausrad hebt oder senkt dabei den gehaltenen Punkt.
- Rechtsklick beim Ziehen hält das Teil an dieser Stelle fest; der Rest der Figur hängt daran. Greifst du es wieder, ist es gelöst. „alle loslassen“ in der Figurzeile löst alle.
- Rechts-Ziehen dreht die Figur um ihre Hüfte.

### Posieren mit der Maus
- Shift + Linksklick sperrt oder löst das angeklickte Gelenk.
- Shift + Rechtsklick auf eine eingefrorene Figur macht das Gelenk beweglich.
- Links-Ziehen an einem Körperteil unter einem beweglichen Gelenk bewegt dann nur diesen Teil; er bleibt, wo du loslässt – so wird eine Figur posiert.
- Rechts-Ziehen an einem Körperteil unter einem beweglichen Gelenk einer eingefrorenen Figur dreht dieses Glied um das Gelenk: Der gegriffene Punkt folgt der Maus, Hand und Finger drehen mit.
- Das Mausrad verdreht das Glied dabei um seine eigene Achse.
- Dreh-Ringe: Am zuletzt angefassten Glied einer eingefrorenen Figur stehen drei farbige Ringe am Gelenk. Links-Ziehen an einem Ring dreht das Glied nur um dessen Achse; dafür muss kein Gelenk gelöst sein; die Ringe an der Hüfte drehen die ganze Figur. „Dreh-Ringe: an/aus“ steht unten rechts in der Statusleiste.
- Die Drehung bleibt in der Pose und wird mit Posen und Szenen gespeichert; Gelenkgrenzen gelten erst, wenn die Figur aktiv wird.

### Finger und Augen
Eingefrorene Figuren mit Jodis Körper:
- Aus der Nähe (unter etwa 1 m) erscheinen kleine Kugeln an den Fingergliedern und an den Lidern.
- Rechts-Ziehen an einer Fingerkugel dreht das Glied, das Mausrad verdreht es; Links-Ziehen krümmt den ganzen Finger (Spitze zur Handwurzel hin ziehen).
- Links-Ziehen an einer Lidkugel lenkt den Blick beider Augen, das Mausrad öffnet und schließt dabei die Lider (mit Shift beim Greifen nur dieses Lid).
- In der aufgeklappten Figur setzen „Linke Hand“ und „Rechte Hand“ fertige Handposen (offen, entspannt, Faust, Daumen hoch, Peace, zeigen, halten, Grundpose).
- „Augen: zurücksetzen“ öffnet die Lider und richtet den Blick gerade aus.
- Posen und Szenen speichern Finger, Lider und Blick mit.

### Schnellmenü
Ohne Panel aktiviert oder friert das Schnellmenü Figuren ein:
- „Ragdoll: anvisierte aktivieren / einfrieren“ nimmt die Figur in der Bildmitte.
- „Ragdolls: aktiv / eingefroren“ schaltet alle um.

## Ragdoll-Modus {#ragmode}

Figuren ohne Panel bewegen und posieren, die Kamera frei im Raum.

### Start und Ende
- Start mit dem dritten runden Knopf über + und − oder aus dem Schnellmenü.
- Esc oder B beendet den Modus.

### Kamera
- W A S D und Q E bewegen die Kamera, Shift ist schneller; Shift + Mausrad stellt die Geschwindigkeit.
- Ziehen im Leeren dreht die Kamera.
- Mittlere Maustaste halten dreht die Kamera, ohne dass der Bildschirmrand bremst; der Zeiger kommt danach an seine Stelle zurück.

### Figuren
- Der Mauszeiger bleibt sichtbar; auf einer Figur geht alles wie neben dem Panel (siehe „Ragdolls“).

## Gegner {#enemies}

Lebende, feindliche Zombies jeder Art.

### Spawnen
- Eine Kachel spawnt ihre Art, die Links darunter ihre Varianten.
- Sie erscheinen in Blickrichtung der Kamera im eingestellten Abstand, so viele wie „Anzahl“ sagt, verteilt um diesen Punkt.

### Verhalten
- *Jagen* – sie kommen sofort auf Jodi zu.
- *Lauern* – sie warten, bis sie jemanden sehen oder hören (auch Follower).
- *Passiv* – sie stehen still, nichts weckt sie.
- Eine Änderung gilt für alle Gegner, die AltUI gespawnt hat.

### Entfernen
- *Alle entfernen* / *Nächsten entfernen* nehmen sie weg (keine Beute, keine EXP).
- *Alle töten* lässt sie sterben wie im Spiel – die Leichen bleiben bis *Alle entfernen*.

### Ansichten Spawnen und Lebend
- Zwei Ansichten: „Spawnen“ (oben) und „Lebend (n)“.
- „Lebend: n“ zählt die lebenden Gegner, die AltUI gespawnt hat; die Zombies des Spiels werden nie angefasst.
- „Lebend (n)“: eine Zeile je Gegner – Figuren aus einem Look (mit allem, was der Follower-Reiter kann) und darunter jeder von AltUI gespawnte Zombie mit Art, Abstand und Verhalten.
- Links je Zombie: jagen, lauern, passiv, entfernen, töten.

### Gut zu wissen
- Das Spiel speichert lebende Gegner mit dem Spielstand: Nach dem Laden sind sie Zombies des Spiels. Vor dem Speichern entfernen oder töten.
- In einer Challenge verhindern lebende Gegner den Sieg (das Spiel zählt jeden lebenden Zombie). Zwischensequenzen entfernen sie.
- Wo es keine Laufwege gibt (Jodis Büro, Level 3, der Schießstand), gehen sie nur geradeaus auf ein Ziel zu, das sie sehen.

### Schnellmenü
- „Spawnen: <Art>“ je Art und Variante (mit der aktuellen Anzahl, Abstand und Verhalten).
- „Gegner: alle entfernen / alle töten / passiv / aktiv“.
- Beides im Aktionen-Reiter, auch auf eigenen Tasten.

## Navigation {#navigation}

Fliegen, und die Betten des aktuellen Levels als Ziel für einen Teleport.

### Fliegen / Landen
- Fliegen: Jodi fliegt. Bewegen wie gewohnt, Leertaste steigt, Strg sinkt, Shift ist dreimal so schnell; der Regler stellt das Tempo ein. Wände halten sie auf.
- Landen lässt sie zu Boden fallen – ein tiefer Fall schadet wie im Spiel.
- Auch im Schnellmenü, damit auch auf eigener Taste (Aktionen › Eigene Tasten).
- Flugbild (Optionen › Fliegen, ab Werk an): Ihr ganzer Körper fliegt – sie lehnt sich in den Flug, neigt sich in Kurven, taucht mit dem Kopf voraus, Arme und Beine wehen nach, Haare und Kleidung schweben, und sie landet mit Gewicht. Das Verhalten ist „Jodi's Flight“ von BenenG47. Arme und Beine bewegen sich auf für AltUI umgewandelten Körpern; auf anderen Körpern neigt sie sich trotzdem, hängt in ihrer Flugpose, und Haare und Kleidung schweben.
- Rechtsklick auf „Fliegen / Landen“: Flugbild, „Maus steuert sie“, Doppeltipp auf die Leertaste und „Haare und Kleidung schweben“ ein- oder ausschalten (das Menü zeigt den Zustand), den Eintrag ins Schnellmenü legen oder daraus nehmen, oder „Weitere Optionen...“ (öffnet Optionen › Fliegen).
- Schnellmenü-Eintrag „Maus steuert sie (Flug)“, damit er eine eigene Taste haben kann.

### Betten und Teleport
- Listet die Betten des aktuellen Levels, an denen Jodi speichern kann, das nächste zuerst, mit dem Namen des Raums und der Entfernung.
- „Teleportieren“ stellt Jodi neben dieses Bett, zum Bett gewandt; gespeichert wird wie gewohnt, indem man das Bett benutzt.
- Folgende Follower kommen mit, wartende bleiben.
- Ein Teleport überspringt alles auf dem Weg: Story-Schritte, die das Spiel beim Durchqueren eines Bereichs auslöst, geschehen unterwegs nicht, erst wenn Jodi später hineinläuft.
- Jodis Büro, Level 3 und der Schießstand haben keine solchen Betten.

## Objekte {#objects}

Modelle aus dem Spiel, Waffen und Modelle aus Mods (z. B. Requisiten aus Posen-Mods) in die Welt stellen, bewegen und als Szene speichern.

### Katalog
- Links KATALOG: Alle, ★ Favoriten, die Ordner des Spiels, „Aus Level: …“, Waffen und Mods (+ klappt die einzelnen Mods auf).
- Rechts eine Suche und die Modelle als Kacheln, nach Namen sortiert; „Mehr zeigen“ lädt weitere. Bilder nur mit Häkchen „Laden“ (anfangs aus): dann nimmt AltUI sie selbst auf und merkt sie sich; ohne Häkchen wird kein Bild geladen oder aufgenommen.
- Klick auf eine Kachel stellt das Modell vor Jodi auf den Boden, fest. Rechtsklick: Favorit, „Mit Physik spawnen“.

### Mod-Modelle
- Mod-Modelle findet AltUI, indem es die Mods einmal Ordner für Ordner durchsucht (der Zähler steht oben) und sich das Ergebnis merkt; danach werden nur neue Mods durchsucht.
- „Mods neu durchsuchen“ fängt von vorn an.
- Manche Mods legen Modelle in Ordner, die anders heißen als ihr Pak; die findet „Alle Mod-Ordner durchsuchen“ (das Spiel hält dabei etwa eine halbe Minute an).

### Gewähltes Objekt
- Unten der Block „Gewählt“: Bild, Name, fest oder mit Physik, abwählen, Physik an/aus, auf den Boden, kopieren, entfernen.
- Zahlenfelder für Position, Drehung (Gier, Nick, Roll) und Größe – Enter übernimmt.
- Das gewählte Objekt hat einen gelben Kantenrahmen.
- Licht: „Licht“ im Block „Gewählt“ öffnet die Lichtzeilen des Objekts: „Licht an“, „Punkt“ oder „Spot“ (der Spot leuchtet nach unten und dreht sich mit dem Objekt), „Farbe“, „Helligkeit“, „Reichweite“ und „Kegel“ (Regler oder getippte Zahl), „Versatz“ (das Licht beginnt hoch im Modell, wo die Birne einer Lampe sitzt; „Versatz zurücksetzen“ holt es zurück) und „Schatten“ (das Objekt selbst wirft dann keinen, damit ein Lampenschirm sein eigenes Licht nicht verdeckt). Kopien, Szenen und Positionen behalten das Licht.

### In der Welt
- WELT › In der Welt: eine Zeile je Objekt mit Wählen (beim gewählten: Abwählen), Physik an/aus, Kopieren, Entfernen.
- „Positionen“ klappt einen Block auf: ein Name und „Position speichern“ halten Ort, Drehung, Größe und Physik fest.
- Die Position erscheint bei jedem Objekt desselben Modells im selben Level – Klick setzt es dorthin, Rechtsklick: Anwenden / Löschen.

### Szenen
- WELT › Szenen: ein Name und „Szene speichern“ halten alle Objekte des Levels fest; gleicher Name im selben Level überschreibt.
- Gezeigt werden nur die Szenen des aktuellen Levels. Ein Klick lädt eine Szene und ersetzt die vorhandenen Objekte; Rechtsklick: Laden / Löschen.
- Fehlt ein Modell (Mod nicht installiert), wird es übersprungen und gemeldet.
- Objekte verschwinden mit dem Level; zurück kommen sie über eine Szene.

### Maus auf einem Objekt
Neben dem Panel und im Ragdoll-Modus:
- Klick wählt es.
- Links-Ziehen verschiebt ein festes Objekt über seiner Höhe; ein Objekt mit Physik wird gegriffen, loslassen wirft es.
- Rechts-Ziehen dreht es um seine Hochachse, Shift + Rechts-Ziehen dreht es frei. Ein Objekt mit Physik hält dabei still und fällt danach wieder.
- Dreh-Ringe: Am zuletzt angefassten Objekt stehen drei farbige Ringe; Links-Ziehen an einem Ring dreht es nur um diese Achse. „Dreh-Ringe: an/aus“ steht unten rechts in der Statusleiste.
- Mausrad beim Ziehen hebt oder senkt es (auch gegriffen mit Physik); Strg + Mausrad ändert seine Größe.

## Follower {#followers}

Looks als Personen im Spiel: Ein Follower geht mit Jodi, kämpft und nimmt Befehle an; ein NPC bleibt, wo er ist, und verteidigt sich.

### Spawnen
- Im Looks-Reiter Rechtsklick auf einen Look: „Als Follower spawnen“, „Als NPC spawnen“ oder „Als Gegner spawnen“. Die Figur erscheint vor Jodi und trägt diesen Look.
- Jede Figur trägt das Make-up ihres Looks und hat eine der NPC-Stimmen des Spiels.
- Eine Figur, die mit AltUI vor 2.2.0 entstanden ist, zeigt Jodis Make-up, bis „Look ändern…“ ihr ein eigenes gibt.

### Gegner aus Looks
- Ein Gegner jagt Jodi mit einer Pistole (Endlosmunition) und verletzt sie. Deine Follower bekämpfen ihn.
- Seine Zeile steht im Reiter „Gegner“ unter „Lebend“, mit allem, was der Follower-Reiter kann (nur in seinem Level) – dort löschen oder zum Follower machen.

### Jason
- „+ Jason“ (unten rechts im Reiter) holt Jason aus der Story als Follower dazu, mit seiner Glock. Er nimmt Befehle, kommt mit und wird gespeichert.
- Er kämpft nur mit seiner eigenen Glock: Eine Glock, die man ihm gibt, wird seine, andere Waffen nimmt er nicht.
- Look, Kleidung und Make-up hat er nicht; liegt er am Boden, kann man ihn nicht heilen – „Wiederbeleben“ holt ihn zurück.

### Die Liste
- Der Reiter „Follower“ listet alle Figuren mit Status (folgt, wartet, NPC, inaktiv, gefallen) und Chips.
- Follower stehen über den NPCs, eine Linie trennt die beiden Gruppen. Die Chips über den Zeilen zeigen alle, nur Follower oder nur NPCs (bleibt nach einem Neustart).
- „...“ klappt die Kacheln der Figur (Kleidung und Rucksack) weg und wieder auf; das bleibt je Figur, auch nach einem Neustart.
- Ein Klick auf eine Zeile wählt die Figur aus.

### Chips
- „Folge mir“, „Warte hier“, „Herholen“, → NPC / → Follower.
- „Aktiv“ aus nimmt eine Figur mit allem, was sie trägt, aus der Welt; wieder an, kommt sie vor Jodi zurück.
- ∞ mit Herz, „Unverwundbar“: Die Figur kann nicht sterben, ihre Lebensenergie füllt sich nach jedem Treffer wieder auf. Treffer-Reaktionen und Kleidungsschaden gibt es trotzdem.
- ∞ mit Patronen, „Endlosmunition“: Die Figur lädt ihre Schusswaffen immer wieder nach, ohne Munition in ihrer Tasche zu brauchen. Magazinwaffen lassen ihre Munition unberührt; Schrotflinte und Granatwerfer verbrauchen zuerst, was sie dabei hat.

### Zahnrad-Menü
- Das Zahnrad: angreifbar / nicht angreifbar, umbenennen, Look ändern, wiederbeleben, entfernen.
- „Angreifbar“: Zombies nehmen nur angreifbare Figuren als Ziel, unabhängig von „Unverwundbar“. Nach „Nicht angreifbar machen“ nehmen Zombies und Söldner die Figur nicht mehr als Ziel; Schaden nimmt sie trotzdem (unverletzt bleibt sie mit „Unverwundbar“). Der Schalter wird gespeichert; neue Figuren sind angreifbar.
- „Look ändern“ wechselt in den Looks-Reiter: den Look anklicken, den die Figur tragen soll.
- Eine Figur, die nicht unverwundbar ist, kann fallen. Sie bleibt in der Liste, „Wiederbeleben“ holt sie mit ihren Sachen zurück. Figuren werden nie zu Zombies.
- „Entfernen“ fragt nach; Items und Schusswaffen der Figur kommen in die Box, ihre Kleidung in Jodis Rucksack.

### Items
- Oben stehen Rucksack (links) und Hyper Item-Box (rechts): Ein Klick gibt ein Item an die ausgewählte Figur, eine Schusswaffe samt Lackierung und Zubehör.
- Ein Klick auf eine Kachel der Figur gibt das Item zurück in den Rucksack; Rechtsklick: alles, oder in die Box.
- „...“ über einer Liste klappt sie ein.
- Das Kontextmenü eines Stapels – bei Jodi oder der Figur – hat die Anzahl-Zeile wie im Reiter Inventar: „5 geben“, „5 nehmen“, in die Box.

### Kleidung
- Die Kleidung besteht aus echten Stücken der Figur wie bei den NPCs des Spiels: Sie bekommt Schaden, kann abreißen und steht im Inventar-Dialog des Spiels, wo man sie auch tauschen kann.
- Unter einer Figur stehen ihre Stücke als Kacheln (beschädigte mit Markierung): Ein Klick zieht eines aus und legt es in Jodis Rucksack.
- Rechtsklick: mit einem Nähset aus Jodis Rucksack reparieren oder alle reparieren.
- In der Rucksack-Spalte listet „Kleidung“ Jodis Stücke: Ein Klick gibt eines an die ausgewählte Figur, die es anzieht (Schaden und Farben gehen mit).
- Zahnrad-Menü „Outfit wiederherstellen (ohne Nähset)“: die Figur trägt wieder genau das Outfit ihres Looks, jedes Stück wie neu, kostenlos – verlorene Teile (abgerissen, weggenommen) kommen zurück, andere Teile wandern in ihre Tasche (Follower, NPCs und Gegner).
- „Alle Outfits wiederherstellen“ unten rechts im Follower-Reiter macht das für jede Figur dieses Reiters.

### Speichern und Level
- AltUI speichert die Figuren in einem eigenen Spielstand (AltUI_Followers.sav); der Spielstand des Spiels enthält sie nie.
- Folgende Follower kommen in jedes Level mit und sind nach dem Laden da.
- Wartende Follower und NPCs bleiben in ihrem Level an ihrem Platz.

### Schnellmenü
- „Follower: Folge mir / Warte hier“ gilt für den Follower im Blick, „Alle Follower: folgen / warten“ für alle.
- „Alle Follower: zu mir“ holt jeden aktiven Follower auf die Plätze vor Jodi – auch einen, der in einem anderen Level wartet.

### Figur in Pose
- Die Schnellmenü-Gruppe „Figur: Lieblingsposen“ enthält jede deiner Lieblingsposen als „Figur: <Pose>“.
- Der Eintrag setzt die Follower- oder NPC-Figur im Blick in diese Pose (Jason nicht).
- Sie läuft und kämpft dann nicht, hält die Pose auch nach Treffern und dreht sich nicht weg.
- Ist sie angreifbar, greifen Zombies sie an, und eine verwundbare Figur kann dabei sterben – so lassen sich Szenen stellen.
- „Figur: Pose beenden“ lässt sie aufstehen, danach folgt oder wartet sie wie vorher. Nach einem Levelwechsel ist die Pose vorbei.

## Kodex {#kodex}

Drei Seiten:

- Enzyklopädie: die Einträge des Archivs auf Jodis Bürocomputer, mit Bild und Text. Gezeigt werden nur die, die das Spiel freigeschaltet hat – oder alle mit dem Schalter unter Optionen › Allgemein.
- Passwörter: die Code-Schlösser des aktuellen Levels, das nächste zuerst, mit Entfernung und ob sie gesperrt sind. Jeder Code bleibt verdeckt, bis du ihn anklickst.
- AltUI-Handbuch: dieser Text.

## TV {#tv}

Der Fernseher des aktuellen Levels, vom Panel aus.

### Wann der Reiter erscheint
- Nur sichtbar, wenn im aktuellen Level ein Fernseher steht (Jodis Büro), oder immer mit dem Schalter unter Optionen › Allgemein.
- Bei mehreren Fernsehern gilt der, der Jodi am nächsten ist.

### Abspielen
- Einschalten / Ausschalten wirken wie die Taste E am Fernseher.
- Seine Videoliste liest der Fernseher beim ersten Einschalten – bis dahin bittet der Reiter, ihn einmal einzuschalten.
- „Abspielen“ neben einem Video spielt es ab; das laufende ist hervorgehoben.
- Ein schon begonnenes Video läuft dort weiter, wo es aufgehört hat, wie am Fernseher selbst.

### Playlists
- Links: „Alle Videos“ und deine Video-Playlists; „+ Neu“ legt eine an. Ein Klick zeigt ihre Videos in ihrer Reihenfolge.
- Rechtsklick auf ein Video › „Playlist ›“ legt es in eine Playlist oder nimmt es heraus; in einer Playlist hat das Menü zusätzlich „Aus dieser Playlist entfernen“, „Früher“ und „Später“. Rechtsklick auf eine Playlist: umbenennen, nach oben / unten, löschen.
- „Abspielen“ bei einem Video einer Playlist lässt den Fernseher von selbst durch diese Playlist laufen: Am Ende eines Videos und mit der E-Taste geht er zum nächsten Video der Playlist. „Abspielen“ unter „Alle Videos“ gibt ihm wieder alle Videos. „Abspielen“ beginnt das Video immer von vorn; Aus- und Einschalten setzt an der alten Stelle fort.
- Die Zustandszeile nennt die Playlist. Nach dem erneuten Laden des Levels läuft der Fernseher wieder durch alle Videos.

### Spulen, Wiederholen, Lautstärke
- „-60 s“, „-20 s“, „+20 s“ und „+60 s“ spulen im laufenden Video zurück und vor.
- „Titel wiederholen: an“ spielt das laufende Video immer wieder ab, statt zum nächsten zu gehen.
- Der Lautstärke-Regler stellt den Ton des Fernsehers ein. 100 % ist die Lautstärke des Spiels, er reicht bis 200 %. Er bleibt gespeichert und gilt auch, wenn du den Fernseher mit der E-Taste bedienst.

### Eigene Videos
- .mp4-Dateien in den Spielordner TheKillingAntidote/Videos/TV/ legen.
- Sie erscheinen, nachdem das Level neu geladen wurde.

## Schnellmenü {#quick}

4 gedrückt halten (andere Taste unter Aktionen), und um die Maus öffnet sich ein Rad. Über einem Eintrag loslassen führt ihn aus; in der Mitte loslassen tut nichts.

### Einträge
- Outfits, Looks, Gesichter, Aussehen-Presets, Posen, Reiter und Einstellungen anderer Mods.
- Aktionen: freie Kamera, Fotomodus, Ragdoll-Modus, Kopie von Jodi als Ragdoll, alle Ragdolls zwischen aktiv und eingefroren umschalten, anvisierte aktivieren / einfrieren, alle Ragdolls entfernen, eigenes Tempo an / aus.
- „Zeitlupe an / aus“.
- „Zeit anhalten / weiter“: Alles steht still; Panel und Kameras arbeiten weiter, auch die Kamera des Fotomodus.
- „Jodi aus- / einblenden“ (mit Kleidung, Haaren und Waffe; im nächsten Level ist sie wieder da).
- „Spiel-UI aus- / einblenden“ schaltet das HUD des Spiels aus und ein, wie es sein Fotomodus tut.
- „Jodi säubern“ nimmt das Blut von Jodi, „Jodi trocknen“ macht Haut und Haar trocken. Dieselben zwei stehen als Links unten links im Reiter Aussehen.
- „+1 Unsichtbare Hand“ legt eine Unsichtbare Hand in den Rucksack (siehe Inventar › Alle Items).
- Die Befehle an Follower (siehe „Follower“).

### Kamerahöhe
- „Kamerahöhe (Mausrad)“: In der Bildschirmmitte erscheinen zwei Pfeile, und das Mausrad hebt oder senkt die Kamera, statt sie näher oder weiter weg zu holen.
- Ein Linksklick oder Esc beendet das. Die Höhe bleibt gespeichert.

### Der Reiter Aktionen
- Hinzufügen unter Aktionen oder per Rechtsklick auf eine Kachel, einen Reiter oder den Eintrag eines Mods („Ins Schnellmenü“).
- Links: „Im Rad“ (Taste, Deckkraft, Reihenfolge mit ↑ ↓ ✕), „Eigene Tasten“, dann „Alle“ und jede Gruppe mit Einträgen – Outfits, Looks, Gesichter, Presets, Posen, Reiter, Mod-Einträge – und eine Zeile pro Mod mit Aktionen.
- Rechts: die Einträge dieser Gruppe mit Haken (im Rad oder nicht) und darüber eine Suche. Jede Gruppe merkt sich ihre Scroll-Position.
- Die Reihenfolge im Rad ist die Reihenfolge der Liste unter Aktionen › Im Rad.

### Eigene Tasten
- Unter Aktionen Rechtsklick auf einen Eintrag unter „Verfügbar“ und eine Taste drücken – der Eintrag läuft dann auf dieser Taste, bei geschlossenem Panel, auch in der freien Kamera und im Fotomodus des Spiels.
- Klick auf die Taste einer Zeile legt eine andere fest, ✕ entfernt sie.
- Panel-Taste, Schnellmenü-Taste und schon vergebene Tasten werden abgelehnt; eine Taste, die das Spiel selbst nutzt, löst beides aus.

## Für Mod-Autoren {#modding}

Wie andere Mods mit AltUI zusammenarbeiten.

### Kleidungs-, Body- und Waffen-Mods
- Kleidungs-Mods brauchen nichts Besonderes: AltUI liest die Tabellen des Spiels und ordnet jedes Teil seinem Slot zu.
- Body- und Waffen-Ersatz-Mods lassen sich mit bodypak.pyz und weaponpak.pyz umwandeln, damit mehrere nebeneinander installiert sein können.
- Sie lassen sich auch direkt im Unreal Editor für AltUI bauen.

### Idle-Mods
- Ein Pak, das Jodis Idle-Animation ersetzt, lässt sich mit idlepak.pyz umwandeln: python3 idlepak.pyz <mod>.pak.
- Das neue IdleAltUI_….pak gehört nach Mods/ und erscheint unter Optionen › Bewegung › „Stehen“; das Idle des Spiels bleibt.
- AltUI muss installiert sein: Der Konverter baut das neue Pak zum Teil aus AltUI.pak und sucht es in den üblichen Steam-Ordnern. Liegt es woanders, gibt man den Pfad mit --altui <Pfad zu AltUI.pak> an.

### Geh- und Renn-Mods
- Ein Pak, das Jodis Geh- oder Rennanimation ersetzt, lässt sich mit walkpak.pyz umwandeln: python3 walkpak.pyz <mod>.pak.
- Das neue WalkAltUI_….pak kommt nach Mods/ und erscheint unter Optionen › Bewegung › „Gehstil“ (und „Rennstil“, wenn es ein Rennen mitbringt); Jodis eigener Gang bleibt.
- walkpak lehnt eine Animation ohne die Bewegungskurven des Spiels (MoveData_Speed, Rotation Speed) ab und nennt die fehlende.
- Wie idlepak braucht es AltUI.pak (--altui <Pfad>, wenn es nicht in den üblichen Steam-Ordnern liegt).

### Einstellungen im Reiter Mods
- Mods können ihre Einstellungen über zwei Datentabellen und eine Schnittstelle im Reiter Mods zeigen; MOD_UI.md im Quell-Repository beschreibt, wie.
