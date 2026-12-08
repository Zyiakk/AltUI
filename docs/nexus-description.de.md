# AltUI – Garderobe- und Aussehen-Panel

Deutsche Fassung der Beschreibung der [AltUI-Seite auf Nexus Mods](https://www.nexusmods.com/thekillingantidote/mods/988). Maßgeblich ist das englische Original auf der Nexus-Seite.

Die Garderobe des Spiels gibt jedem Mod-Autor einen eigenen Reiter. Mit ein paar Kleidungs-Mods ist dieselbe Art von Teil über ein Dutzend Reiter verstreut, und suchen kann man nicht. AltUI sortiert jedes Teil aus dem Spiel und aus allen installierten Mods in **eine Liste pro Slot** (Oberteile, Röcke, Schuhe, …), mit Suche, Filtern, Favoriten und Ausblenden – und holt Frisur, Makeup, Körper und Outfits in dasselbe Panel. Es öffnet sich überall im Level mit **B**; kein Weg mehr zur Garderobe oder zum Spiegel.

Auch im [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3802875867) erhältlich. Derselbe Mod, dieselben Dateien – eine Quelle wählen, nicht beide.

> ⚠ **Gemacht für Spielversion 0.6.x.** Ein Spiel-Update, das die Kleidungs-/Makeup-Tabellen oder den Kamera-Manager ändert, kann den Mod kaputt machen. AltUI prüft beim Start die Tabellen des Spiels und warnt, bevor es etwas anfasst, wenn sie sich geändert haben.

## Installation

**AltUI.pak** ist der ganze Mod; eine zweite Datei muss ihn starten. Dafür gibt es zwei Wege – einer genügt, beide zusammen gehen auch. Pfade sind relativ zur Spielinstallation, z. B. *Steam\steamapps\common\TheKillingAntidote\*; der Spielordner-Name kommt darin zweimal vor, das ist richtig so.

**1. Mit dem Blueprint Loader (AltUI ersetzt nichts vom Spiel)**

1. **TKA_BlueprintLoader.pak** von [Blueprint Loader](https://www.nexusmods.com/thekillingantidote/mods/994) holen und nach *TheKillingAntidote\Content\Paks\~mods\* legen – den Ordner **~mods** anlegen, falls er nicht existiert (der Name beginnt mit einer Tilde).
2. **AltUI.pak** aus dem Archiv hier → *TheKillingAntidote\Mods\*
3. Spiel starten, in einem Level B drücken.

AltUI.pak bringt eine Tabelle mit, die der Loader liest, und der Loader startet daraus das Panel. Derselbe Loader startet jeden anderen Mod, der so eine Tabelle mitbringt – deshalb ist das der Weg, wenn du mehrere davon benutzt.

**Beim Umstieg von einer älteren AltUI-Version: Liegt noch eine AltUI_Hook_P.pak in ~mods, diese löschen. Der Hook beansprucht die Kameraklasse für sich, und einer von vor 1.5.0 startet den Loader nicht – das Panel öffnet dann zwar, die Ansicht rückt aber nicht zur Seite, und Mods, die für den Loader gebaut sind, bleiben tot.**

**2. Mit dem Hook-Pak (kein zweiter Mod nötig)**

1. **AltUI.pak** → *TheKillingAntidote\Mods\*
2. **AltUI_Hook_P.pak** → *TheKillingAntidote\Content\Paks\~mods\* – dieselbe Ordnerregel wie oben.
3. Spiel starten, in einem Level B drücken.

Der Hook ersetzt eines der Blueprints des Spiels (den Player-Kamera-Manager) und startet von dort das Panel; das geht nur aus *~mods*. Jeder Mod, der dasselbe Blueprint ersetzt, kollidiert mit ihm – der Blueprint Loader ist so einer, und genau dieses Paar ist die Ausnahme: sind beide installiert, gewinnt der Hook die Klasse und startet die Mods für den Loader selbst, mit einem eigenen Loader, der dieselben Tabellen liest, aber im Hintergrund lädt. Das Spiel steht nicht mehr still, während jeder installierte Mod durchsucht wird; dafür erscheinen diese Mods einen Moment nach dem Laden eines Levels oder des Hauptmenüs statt sofort. Den Blueprint Loader installiert lassen – diese Mods bauen auf ihm auf. Wer sie sofort geladen haben will, nimmt den Blueprint Loader ohne den Hook.

**„B tut nichts“** → nichts hat das Panel gestartet: entweder fehlt die zweite Datei, oder sie liegt in *Mods* statt in *Content\Paks\~mods*.

Die Kameraführung neben dem offenen Panel hängt nicht mehr am Hook – sie hängt sich an den Kamera-Manager, den das Level ohnehin hat, auch an den des Spiels.

Deinstallation: die kopierten Dateien löschen. AltUI legt eigene Daten im Spielstand-Ordner des Spiels ab, unter Windows `%LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames\`; um alles zu entfernen, dort auch diese löschen:

* `AltUI.sav` – Einstellungen und Auswahl
* `AltUI_Looks.sav` – gespeicherte Looks
* `AltUI_Faces.sav` – gespeicherte Gesichter
* `AltUI_Names.sav` – eigene Namen
* `AltUI_Ragdolls.sav` – Ragdoll-Szenen und -Posen
* `AltUI_Followers.sav` – Follower und NPCs
* `AltUI\` – Fotos von Looks, Gesichtern und Aussehen-Vorlagen
* `WeaponIcons\` – Waffenbilder der Kacheln

Sonst wird nichts angefasst – Kleidung, Outfits, Makeup und Frisur laufen über die Speicherdateien des Spiels. AltUIs Slot-Farben stehen im Spielstand als zusätzliche Einträge, die mit AltUI# beginnen; das Spiel übergeht sie.

## Was es kann

* **Schnellmenü** – **4** halten (änderbar) öffnet ein Rad mit dem, was du oft brauchst: freie Kamera, Foto-Modus, ein gespeichertes Outfit, ein Look, Gesicht oder Preset, eine Lieblingspose, ein Reiter und Aktionen anderer Mods. Bis zu 32 Einträge, ausgewählt und sortiert im Reiter Aktionen; über einem Eintrag loslassen führt ihn aus. Ein Rechtsklick auf eine Kachel, einen Reiter oder den Eintrag eines Mods legt ihn ins Rad oder nimmt ihn heraus. Dazu Zeitlupe, Zeit anhalten, Jodi ausblenden und Befehle an Follower. Jeder Eintrag kann auch eine eigene Taste bekommen (Eigene Tasten).
* **Kleidung** – jedes Teil, das Spiel und Mods kennen, nach Slot gruppiert, Unterreiter pro Mod (einklappbar), Suche, Filter „nur Besessene“ / „nur Favoriten“ / „nur Vanilla“, Favoriten, Farbe über die Palette des Spiels, Farb-Reset, in den Rucksack und zurück, Teile ausblenden. Schadensregler im Kontextmenü; eine Farbe je Material-Slot, auch für Schmuck, gespeichert je Spielstand. Schubladen: eigene Sammlungen von Teilen, als Reiter über der Liste. „Behalten“ lässt ein selbst angezogenes Teil über Looks und Outfits hinweg an. Material-Tausch: Rechtsklick auf ein getragenes Teil › „Material…“ legt das Material eines beliebigen anderen Teils (auch aus Mods) auf einen seiner Slots – gespeichert je Spielstand, und es wandert mit Looks, Outfits und geteilten Dateien mit. Durchsichtig: Rechtsklick auf ein getragenes Teil › „Durchsichtig“ lässt die Haut durch den Stoff scheinen, das Muster bleibt (Regler bis 95 %); „Muster deckend“ hält Aufdrucke und Aufnäher deckend; für das ganze Teil oder je Material-Slot, und es wandert mit Looks, Outfits und geteilten Dateien mit. „Slot ›“ hängt ein Teil in einen anderen Slot um – etwa eine Jacke, die ein Mod als Shirt einsortiert hat –, mit „Auch in diesem Slot tragen“ wird es dort auch getragen; solche Umhängungen lassen sich als Skript teilen. Auf Wunsch bleibt der Schaden an Kleidung zwischen Levels erhalten. Schubladen und Gruppen-Chips lassen sich ausschalten (Optionen › Gruppen).
* **Outfits** – die Outfit-Vorlagen des Spiels, mit Namen (Rechtsklick → umbenennen). Ein in AltUI gespeichertes Outfit behält die Farben jedes Farbkanals.
* **Looks** – ein kompletter Look (Kleidung mit Farben, Frisur und Haarfarbe, Makeup, Augen, Haut, Körper-Regler, Body-Mod, Gesicht), gespeichert mit einem Ganzkörperfoto aus dem Spiel, frontal oder mit der freien Kamera, von wo auch immer du sie hinfliegst. Anwenden, aktualisieren, umbenennen, löschen. Ein Look lässt sich als Follower, als NPC, als Gegner oder als Ragdoll erzeugen. „Bereinigte Kopie“ lässt weg, was nicht mehr installiert ist. Looks, Outfits, Gesichter und Presets lassen sich als Text zum Kopieren und Einfügen teilen. Auf Wunsch speichert ein Look den Schaden seiner Teile mit und legt ihn wieder an.
* **Rucksack** – was Jodi trägt und dabeihat: anziehen, ausziehen, reparieren, zurück in die Garderobe, aufräumen.
* **Inventar** – Jodis Gegenstände und die Hyper Item-Box untereinander: ein Klick verschiebt einen Gegenstand, Rechtsklick benutzt, untersucht, wirft weg oder entlädt; alles läuft über die Funktionen des Spiels. Wahlweise ein Katalog „Alle Items“. Ein Regler wählt eine beliebige Anzahl aus einem Stapel; bevor sehr viele Objekte auf dem Boden landen würden, fragt eine Warnung nach. Die Unsichtbare Hand des Spiels steht im Katalog: im Rucksack holt sie Gegenstände in Jodis Nähe zu ihr; unter Optionen bekommt sie auf Wunsch eine eigene Reichweite und nimmt mehr Gegenstände pro Runde. „Immer automatisch ausrüsten“ an einem Gegenstand legt ihn nach jedem Laden eines Levels wieder in den Rucksack, bis zur markierten Anzahl. Eine markierte Waffe kommt mit den Aufsätzen wieder, die sie beim Markieren trug.
* **Frisur** – alle Frisuren, Haarfarbe, 14 natürliche Haarfarben, Werkseinstellung. Lieblingsfrisuren stehen oben. Frisuren-Suche nach Name, Mod oder Pak-Datei.
* **Aussehen** – Haut, jeder Makeup-Typ, Augen, Aussehen-Vorlagen mit Symbolen (speichern, aktualisieren, umbenennen, löschen). Mutation: Jodis mutierter Look aus der Story in Teilen – Hautfarbe, glühende Adern, Adern, Augen – oder der Story-Look komplett. „Jodi säubern“ nimmt ihr das Blut ab, „Jodi trocknen“ trocknet Haut und Haar – auch aus dem Schnellmenü oder mit eigener Taste.
* **Körperform** – Regler für Brust / Taille, ein Umschalter für installierte Body-Mods und – bei konvertierten Bodies – Bone-Regler: Skalierung, Busen, Taille extra, Po/Hüfte, Oberschenkel, Waden, Arme, Hände, Füße, je Body gespeichert. Für Brust und Po: Wackeln, Winkel und Hüftbreite. Presets je Körper, mit Foto.
* **Gesicht** – Jodis Gesichtsausdruck: die Ausdrücke des Spiels, Blickrichtung und Mundformen als Regler; ein angehakter Eintrag behält seinen Wert, auch in Posen und beim Tanzen, ein nicht angehakter bleibt dem Spiel überlassen. Gespeicherte Gesichter mit Foto. „Inhalt anzeigen“ listet ihre Werte auf. „Augen geschlossen“ bei konvertierten Bodies.
* **Waffen** – je Waffe Modell, Skin und Schussgeräusch, Nahkampfwaffen eingeschlossen, nebeneinander aus allen Waffen-Mods, mit gerendertem Bild auf jeder Kachel; ein Klick auf einen Sound spielt ihn ab. Aufsätze je Slot (Visier, Lauf, Griff, Magazin) aus dem Rucksack oder der Item-Box. Bringt ein Modell-Mod eigene Fassungen der Spiel-Lackierungen mit, gibt es die dazu.
* **Posen** – jede Aktionsanimation des Spiels und der Pose-Mods, sortiert nach stehend, sitzend und liegend. „Posen wiederholen“ für Posen, die von selbst enden. Eigene Posen: Eine Pose, die du einer Jodi-Kopie im Reiter Ragdolls gibst, spielt Jodi selbst (Haltung › Custom; braucht einen umgewandelten Körper), teilbar wie Looks. Playlists spielen Posen nacheinander im Kreis ab, jede so lange, wie du einstellst. Den Ton einer Pose kannst du stummschalten.
* **Mods** – die Einstellungen anderer Mods, die sich dort eintragen (nur sichtbar, wenn so ein Mod installiert ist); Zahlen lassen sich eintippen. Presets je Seite: die Einstellungen mit Foto gespeichert, mit einem Klick angewendet, und je Wert wählst du, was ein Preset anwendet; ins Schnellmenü oder auf eine eigene Taste. Mods können eigene Presets mitbringen; diese lassen sich ausblenden. Mods können ihre Seite in Tabs und einklappbare Abschnitte teilen. Eine Seite kann ein Suchfeld über alle ihre Reiter haben und einen festen Kopf, der stehen bleibt, während der Rest scrollt.
* **Optionen** – in Kategorien mit einer Liste links; Reiter, die du nicht brauchst, lassen sich abschalten; Taste für das Panel, Sprache, Scroll-Geschwindigkeit, Kachelgröße, Länge der Gruppennamen und Höhe der Gruppenzeile, freier Bildschirmanteil für Jodi, Kamera-FOV / -Abstand / -Schwenk, Farbschema und Deckkraft, „Unterwäsche darf ausgezogen werden“, „Nicht im Besitz“ gesperrt / ausgegraut / wie im Besitz, Slot-Konflikte des Spiels (BH vs. Shirt …) freigeben, mehrere Teile im selben Slot (Kniestrümpfe über Strumpfhose), gleichnamige Gruppen / Mods zusammenlegen, Tooltip-Optionen; Reiterleiste mit Icons, Text oder beidem, das Icon links oder rechts vom Text; Farbschemata unter einem Namen speichern; eigene Größen für Outfit- und Look-Kacheln und wie viele Teile eine Outfit-Kachel zeigt. Eine freie Kamera ohne Kollision und beliebig weit; „Keine Hinweise“ blendet die Hinweise von AltUI und vom Spiel aus. Ein Kameralicht (runder Knopf neben dem Panel) hellt auf, was die Kamera sieht – mit Farbe und Helligkeit.
* **Theme** – Farben mit ihrer Deckkraft, ein Hintergrundbild hinter dem Panel (füllen, einpassen, strecken oder kacheln, ausgerichtet, mit Farbton, Sepia und Invertieren, eigener Deckkraft) und ein Bild für Kacheln und Reiter mit runden Ecken; Bilder von AltUI – darunter gebrochen weiße Kartonpapiere – oder eigene; Themes unter einem Namen gespeichert behalten alles. Auf Wunsch Vorschauen auf den Bild-Chips.
* **Aktionen** – die Einstellungen des Schnellmenüs, raus aus den Optionen: Taste und Deckkraft, die Einträge im Rad, eigene Tasten und jeder Eintrag nach Gruppe, mit Suche.
* **Verwaltung** – eigene Anzeigenamen für Mods, Gruppen, Teile, Frisuren, Haut und Makeup – überall im Panel und in der Suche; „Umbenennen…“ im Kontextmenü jeder Kachel; als JSON exportier-/importierbar mit `altui_names.pyz`; wie in Kleidung filtern Chips die Liste nach Mod oder Gruppe, ein Suchfeld grenzt die Chips ein; auch Posen und Aussehen-Vorlagen lassen sich umbenennen. Nutzung: welche Mods wo in Gebrauch sind (Outfits, Looks, Follower, Favoriten …) und welche nicht – um zu sehen, was weg kann. Teilen: alles Gespeicherte auf einer Seite, das Angehakte als ein Text exportiert; beim Import nennt AltUI zuerst die fehlenden Mods.
* **Ragdolls** – Kopien von Jodi, Zombies und Menschen als Figuren mit Physik: aufstellen, Gelenk für Gelenk posieren, einfrieren oder fallen lassen; Posen je Figurart und ganze Szenen je Level werden gespeichert. Beim Ziehen hält ein Rechtsklick ein Teil in der Luft fest, wie die Physik-Waffe; Gelenkkugeln zeigen, wo man eine Figur greifen kann. Ein Ragdoll-Modus bewegt sie ohne Panel. Auch der Söldner, Gewehr in der Hand. Ein Glied unter einem beweglichen Gelenk dreht sich mit Rechts-Ziehen. Finger und Augen: Fingergelenke posieren, die Augen ausrichten, die Lider öffnen und schließen, Handposen je Hand. Ragdolls lassen sich für Zombies angreifbar machen. Dreh-Ringe: Ziehen mit links an einem von drei farbigen Ringen dreht ein Glied nur um diese eine Achse.
* **Follower** – Looks werden zu Followern, die mit Jodi gehen und kämpfen, oder zu NPCs, die an ihrem Platz bleiben: Befehle, Gegenstände und Waffen zum Übergeben, Kleidung, die Schaden nimmt wie bei den NPCs des Spiels. In einer eigenen Speicherdatei, nie im Spielstand. Jede Figur trägt das Make-up ihres Looks und hat eine Stimme. „Alle Follower: zu mir“ aus dem Schnellmenü. Endlosmunition je Figur; Jason aus der Story kommt als Follower mit seiner Glock dazu. Ein Schalter „Angreifbar“ entscheidet, ob Zombies auf eine Figur losgehen. Das Schnellmenü bringt die Figur, die du ansiehst, in eine deiner Lieblingsposen. „Outfit wiederherstellen (ohne Nähset)“ zieht einer Figur wieder das Outfit ihres Looks an, jedes Teil wie neu, auch abgerissene. Fahrzeuge anderer Mods: je Follower im Zahnrad-Menü gewählt („Fahrzeug ›“); steigt Jodi in ein Fahrzeug, rufen ihre Follower ihres, folgen ihr und landen, wenn sie aussteigt.
* **Gegner** – feindliche Zombies jeder Art, vor Jodi erzeugt: Anzahl, Abstand und Verhalten (jagen, lauern oder passiv); entfernen, töten, alle passiv / aktiv, eine Zeile je lebendem Gegner mit eigenen Links. Ein Look lässt sich auch als Gegner erzeugen: Er trägt den Look und jagt Jodi und ihre Follower mit einer Pistole. Andere Mods können eigene Gegner als Kacheln hinzufügen.
* **Kodex** – das AltUI-Handbuch in allen sieben Sprachen, die Enzyklopädie des Spiels und die Code-Schlösser des aktuellen Levels; jeder Code bleibt verdeckt, bis du ihn anklickst.
* **TV** – in Jodis Büro die Videos des Fernsehers als Liste: „Abspielen“ startet ein Video, das laufende ist hervorgehoben, Ein- und Ausschalten inklusive; eigene .mp4-Dateien in `Videos/TV/` erscheinen mit. Video-Playlists in einer Seitenleiste, durch die der Fernseher von selbst läuft; zurück- und vorspulen, „Titel wiederholen“ und ein Lautstärke-Regler bis 200 %.
* **Navigation** – die Betten des Levels, an denen Jodi speichern kann, die nächsten zuerst: neben eines teleportieren, und Follower kommen mit. Fliegen / Landen mit Tempo-Regler; auch im Schnellmenü. Eine Karte des Levels, aus Bildern von oben, die entstehen, während Jodi läuft, je Stockwerk: zoomen, ziehen, eine Stelle anklicken und dorthin teleportieren; Markierungen für Betten, Automaten, Follower, Personen und Zombies mit Legende; drei Stile, Vollbild und eine Minimap in einer Bildschirmecke (eckig oder rund). Die Karte ist aus, bis du sie einschaltest („Karte einschalten“ im Reiter Navigation oder Optionen › Karte), denn sie braucht zusätzlichen Grafikspeicher. Die Minimap blendet sich in der freien Kamera, im Fotomodus und im Ragdoll-Modus aus (abschaltbar).
* **Objekte** – Modelle des Spiels, Waffen und Requisiten aus Mods in die Welt stellen, mit Bildern, die AltUI selbst aufnimmt: schieben, drehen, heben, skalieren, mit oder ohne Physik; Positionen je Modell und ganze Szenen je Level werden gespeichert. Dreh-Ringe drehen ein Objekt um jeweils eine Achse.
* **Bewegung** – Jodis eigenes Geh- und Renntempo (50–200 %), unter Optionen. Zeitlupe mit eigenem Tempo. Wie Jodi steht: sechs weitere Idle-Animationen des Spiels, Idle-Mods oder eine Pose als Idle. Geh- und Renn-Mods (mit walkpak.pyz konvertiert) als Chips neben den eingebauten Geh- und Rennstilen.
* Rückgängig / Wiederholen (5 Schritte), Tooltips zeigen, aus welchem Mod ein Teil stammt.

Sprachen: Englisch, Deutsch, Chinesisch, Russisch, Spanisch, Polnisch, Französisch (automatisch erkannt, in den Optionen umschaltbar).

## Steuerung

* **B** – öffnen / schließen (in den Optionen änderbar). **Esc** schließt.
* **4** – halten für das Schnellmenü (in den Optionen änderbar); über einem Eintrag loslassen führt ihn aus, in der Mitte loslassen tut nichts.
* **B im Hauptmenü** – ein kleines Menü für die Menü-Szenen, die Lade-Szene, die nächste Kamera und das Ausblenden des Spielmenüs.
* Linksklick – auswählen / anziehen / anwenden. Rechtsklick – Kontextmenü. Mausrad – scrollen.
* **Mausrad beim Spielen** (Panel zu) – die Kamera näher oder weiter weg; „Kamerahöhe (Mausrad)“ im Schnellmenü bewegt sie stattdessen hoch oder runter.
* Solange das Panel offen ist, kann Jodi nicht laufen; Ziehen auf dem Hintergrund dreht die Kamera, +/− holt die Kamera näher / weiter weg. Die zwei Rundknöpfe darüber öffnen eine freie Kamera (Maus dreht, W A S D / Q E bewegen, Shift schneller, Rad = Tempo, bis 6 m um Jodi, stoppt an Wänden; Esc zurück) und den Foto-Modus des Spiels (Esc zurück).

## Body-Mods

Body-Replacer-Paks überschreiben alle dieselbe Spieldatei, deshalb kann nur einer aktiv sein. **bodypak.pyz** (im Archiv; Python 3.8+, keine Pakete) macht aus einem Replacer ein normales Mod-Pak, das das Mesh unter einem eigenen Pfad behält; beliebig viele konvertierte Bodys können nebeneinander installiert sein und erscheinen als Chips im Reiter Körperform.

```
python bodypak.pyz SomeBodyReplacer.pak --name BodyAltUI_Some --title SomeBody
```

Das erzeugte *BodyAltUI_Some.pak* nach *TheKillingAntidote\Mods\* kopieren und den ursprünglichen Replacer entfernen (oder in *~mods* lassen – er wird dann zum Chip „Standard“).

Schritt-für-Schritt-Anleitung mit je einem Beispiel für Windows und Linux (englisch): [BODY_MODS.md](https://github.com/Zyiakk/AltUI/blob/main/BODY_MODS.md)

## Waffen-Mods

Waffen-Mods ersetzen je Waffe dieselben Spieldateien, deshalb schließen sich zwei für dieselbe Waffe gegenseitig aus, und im Spiel lässt sich nicht zwischen ihnen wechseln. **weaponpak.pyz** (im Archiv; Python 3.8+, keine Pakete) macht aus so einem Replacer ein eigenes Mod-Pak; beliebig viele davon können nebeneinander installiert sein, und Modell und Skin werden im Reiter Waffen je Waffe gewählt und gemerkt.

```
python weaponpak.pyz SomeWeaponReplacer.pak --name SomeGun --title "Some gun"
```

*--name* wird Teil des Dateinamens (Buchstaben, Ziffern und _), *--title* ist der Text auf dem Chip, und *--weapon* braucht es nur, wenn der Ordnername der Mod nicht verrät, für welche Waffe sie ist. Ein Pak kann einen Skin, ein Modell oder beides mitbringen. Das erzeugte *WeaponAltUI_SomeGun.pak* nach *TheKillingAntidote\Mods\* kopieren und den ursprünglichen Replacer entfernen – sonst überschreibt er die Waffe weiter, egal was im Panel gewählt ist.

Schritt-für-Schritt-Anleitung mit je einem Beispiel für Windows und Linux (englisch): [WEAPON_MODS.md](https://github.com/Zyiakk/AltUI/blob/main/WEAPON_MODS.md)

## Idle-Mods

Idle-Mods ersetzen Jodis Steh-Animation, deshalb kann nur einer aktiv sein. **idlepak.pyz** (im Release; Python 3.8+, keine Pakete) macht aus einem solchen Replacer ein eigenes Mod-Pak: das Idle des Spiels bleibt, und der Mod wird eine weitere Wahl unter Optionen › Bewegung › Stehen. AltUI muss installiert sein – der Konverter baut das neue Pak zum Teil aus AltUI.pak.

```
python idlepak.pyz SomeIdleReplacer.pak --name SomeIdle --title "Some idle"
```

Das entstandene IdleAltUI_SomeIdle.pak nach TheKillingAntidote\Mods\ kopieren und den ursprünglichen Replacer entfernen.

idlepak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/idlepak.pyz · Details: [README](https://github.com/Zyiakk/AltUI#idle-mods)

## Geh- und Renn-Mods

Geh-Mods ersetzen Jodis Geh- oder Renn-Animation, deshalb kann nur einer aktiv sein. **walkpak.pyz** (im Release; Python 3.8+, keine Pakete) macht aus einem solchen Replacer ein eigenes Mod-Pak: das Gehen des Spiels bleibt, und der Mod wird ein Chip unter Optionen › Bewegung › Gehstil (und Rennstil, wenn er ein Rennen mitbringt). Wie bei idlepak muss AltUI installiert sein.

```
python walkpak.pyz SomeWalkReplacer.pak --name Strut --title "Strut"
```

Das entstandene WalkAltUI_Strut.pak nach TheKillingAntidote\Mods\ kopieren.

walkpak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/walkpak.pyz · Details: [README](https://github.com/Zyiakk/AltUI#walk--run-mods)

## Einstellungen anderer Mods

Mods, die man im Spiel bedient – etwa eine Lampe – können ihre Einstellungen in AltUI unterbringen, statt eigene Tasten zu belegen. Ein Reiter **Mods** listet sie dann auf, mit Schaltern, Schiebereglern, Zahlen, Auswahlen, Farben, Textfeldern, Info-Zeilen, Tasten und Buttons im Stil von AltUI. Der Reiter erscheint nur, wenn so ein Mod installiert ist. Ihre Buttons und Schalter lassen sich auch ins Schnellmenü legen, und ein Mod kann eigene Aktionen mit Bild mitbringen.

Für Mod-Autoren (englisch): [MOD_UI.md](https://github.com/Zyiakk/AltUI/blob/main/MOD_UI.md) beschreibt die zwei Datentabellen und das Interface, die ein Mod braucht; ein fertiger Beispiel-Mod zum Installieren und Nachbauen liegt in [examples/AltUIMod_Example](https://github.com/Zyiakk/AltUI/tree/main/examples/AltUIMod_Example). Dazu eigene Gegner, Fahrzeuge für Follower, ein Suchfeld und ein fester Kopf für eine Seite, Jodis Knochen drehen und „Füße folgen dem Boden“ pausieren.

## Kompatibilität

Gemacht für Spielversion 0.6.x. Funktioniert mit Kleidungs-, Frisur-, Makeup- und Karten-Mods von Nexus und aus dem Workshop – sie erscheinen einfach in den Listen.

## Updates

Eine neue Version ist ein neues Archiv; AltUI.pak einfach über die alte Datei kopieren. Der Blueprint Loader selbst braucht nichts – er ist ein eigener Mod und wird auf seiner eigenen Seite aktualisiert. Eine alte AltUI_Hook_P.pak darf aber nicht in ~mods liegen bleiben. Sie ist die Datei, die die Kameraklasse beansprucht, und eine von vor 1.5.0 startet den Loader nicht – dann öffnet das Panel, ohne dass die Ansicht zur Seite rückt, und jeder Mod, der für den Loader gebaut ist, bleibt tot. Also löschen oder durch die aktuelle ersetzen. Mit dem Hook-Pak: es ändert sich selten, denn es startet nur das Panel, alles andere steckt in AltUI.pak. Jeder Changelog-Eintrag nennt, ob sich der Hook geändert hat; steht dort „unchanged“, kann deine vorhandene bleiben. Ein neuer Hook ist nur nötig, wenn der Changelog es sagt oder wenn ein Spiel-Update den Player-Kamera-Manager ersetzt.

**Hook ohne Blueprint Loader:** Seit 1.8.0 legt AltUI deinen Look auch im Hauptmenü und in der Lade-Szene auf Jodi. Mit dem Hook allein braucht das die aktuelle AltUI_Hook_P.pak – eine ältere dafür ersetzen; in Levels funktioniert die ältere weiter. Mit dem Blueprint Loader erledigt das AltUI.pak selbst.

Es sind keine Spiel-Assets enthalten; alles im Pak ist generiert.

## Was die Kombinationen bewirken

AltUI.pak ist die Mod; eine zweite Datei muss sie starten. Was dabei herauskommt:

* **AltUI.pak allein** – nichts startet das Panel – B tut nichts.
* **AltUI.pak + Blueprint Loader** – der Loader liest AltUIs Tabelle und startet das Panel. AltUI selbst ersetzt nichts am Spiel; der Loader ersetzt die Kameraklasse des Spiels, so arbeitet er.
* **AltUI.pak + AltUI_Hook_P.pak** – der Hook ersetzt den Kamera-Manager des Spiels und startet das Panel.
* **AltUI.pak + beides** – geht, und nichts geht verloren. Beide ersetzen dieselbe Spielklasse, nur eine der zwei Paks gewinnt sie – und welche auch immer: AltUI startet, über die Tabelle des Loaders oder über den Hook, der dann zusätzlich die Mods für den Loader startet – im Hintergrund, sodass sie einen Moment nach dem Laden erscheinen.
* **Hook oder Loader ohne AltUI.pak** – nichts – die Mod selbst fehlt.

## Was es nicht kann

Zwei Grenzen, die man kennen sollte:

* **Make-up wird getönt, nicht umgefärbt.** Die Farbe wird mit der vorhandenen Zeichnung multipliziert: Blasses oder Neutrales nimmt sie fast voll an, Dunkles lässt sich nur abdunkeln oder verschieben. Weiß heißt „unverändert“, nicht weißes Make-up.
* **Ein umgewandelter Körper kann unter enger Kleidung durchscheinen.** Das Spiel drückt solche Stellen mit Morph-Targets flach, die am Körper-Mesh hängen; bringt ein Mesh keine mit, ist nichts zum Drücken da. Das liegt am Körper, nicht an der Umwandlung: der Konverter behält, was das Original hat – und hat das Original keine, kann sie niemand nachträglich hinzufügen.

## Quellcode & Fehlermeldungen

[github.com/Zyiakk/AltUI](https://github.com/Zyiakk/AltUI) – Quellcode (MIT), alle Downloads, Fehlermeldungen.
