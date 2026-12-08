# AltUI – panel szafy i wyglądu

Polska wersja opisu [wpisu w Warsztacie Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3802875867). Wiążąca jest [wersja angielska](description.en.md); sama strona Warsztatu pokazuje wersję skróconą.

Szafa w grze daje każdemu autorowi moda własną zakładkę. Przy kilku modach z ubraniami ten sam rodzaj rzeczy jest rozrzucony po kilkunastu zakładkach i nie da się niczego wyszukać. AltUI porządkuje każdą rzecz z gry i ze wszystkich zainstalowanych modów w **jedną listę na slot** (góra, spódnice, obuwie, …), z wyszukiwaniem, filtrami, ulubionymi i ukrywaniem – a fryzurę, makijaż, ciało i stroje wciąga do tego samego panelu. Otwiera się wszędzie w poziomie klawiszem **B**; koniec z chodzeniem do szafy i do lustra.

Dostępny też na [Nexus Mods](https://www.nexusmods.com/thekillingantidote/mods/988) (oba pliki w jednym archiwum). Ten sam mod – wybierz jedno źródło, nie oba naraz.

> ⚠️ **Uwaga:** Zrobione pod wersję gry 0.6.x. Aktualizacja gry, która zmieni tabele ubrań / makijażu albo menedżera kamery, może zepsuć moda. Przy starcie AltUI sprawdza tabele gry i, jeśli się zmieniły, ostrzega, zanim czegokolwiek dotknie.

## ⚠ Instalacja – przeczytaj najpierw

Subskrypcja instaluje samego moda, **AltUI.pak**. Uruchomić go musi drugi plik, a tego Warsztat nie może za ciebie umieścić, bo należy on do folderu gry, którego Warsztat nie rusza. Bez niego **po naciśnięciu B nic się nie dzieje**. Są na to dwa sposoby – wystarczy jeden, oba naraz też działają.

**1. Z Blueprint Loaderem (AltUI niczego w grze nie podmienia)**

1. Zasubskrybuj ten wpis (to instaluje **AltUI.pak**).
2. Pobierz **TKA_BlueprintLoader.pak**: https://www.nexusmods.com/thekillingantidote/mods/994
3. Skopiuj do
   `Steam\steamapps\common\TheKillingAntidote\TheKillingAntidote\Content\Paks\~mods\`
   Utwórz folder **~mods**, jeśli go nie ma (nazwa zaczyna się tyldą). Nazwa folderu gry występuje w ścieżce dwa razy – tak ma być.
4. Uruchom grę, w poziomie naciśnij B.

AltUI niesie tabelę, którą loader czyta, i uruchamia z niej panel. Ten sam loader uruchamia każdy inny mod z taką tabelą – dlatego to jest droga dla kogoś, kto używa kilku takich modów.

**Przy przejściu ze starszej wersji AltUI: jeśli w ~mods nadal leży AltUI_Hook_P.pak, usuń go. Hook przejmuje klasę menedżera kamery, a ten sprzed 1.5.0 nie uruchamia loadera – panel wprawdzie się otworzy, ale widok nie odsunie się na bok, a mody zrobione pod loader nie wystartują.**

**2. Z pakiem hooka (jeden plik, z wydania AltUI)**

1. Zasubskrybuj ten wpis.
2. Pobierz **AltUI_Hook_P.pak**: https://github.com/Zyiakk/AltUI/releases/latest/download/AltUI_Hook_P.pak
3. Skopiuj do tego samego folderu *~mods* co wyżej.
4. Uruchom grę, w poziomie naciśnij B.

Hook podmienia *TKA_PlayerCameraManager* i stamtąd uruchamia panel. Każdy mod, który podmienia ten sam blueprint, jest z nim w konflikcie – Blueprint Loader jest właśnie takim modem i akurat ta para jest wyjątkiem: przy obu zainstalowanych hook wygrywa klasę i sam uruchamia mody zrobione pod loader – własnym loaderem, który czyta te same tabele, ale ładuje w tle. Gra nie stoi już w miejscu, gdy przeszukiwany jest każdy zainstalowany mod; w zamian te mody pojawiają się chwilę po wczytaniu poziomu lub menu głównego, a nie od razu. Zostaw Blueprint Loader zainstalowany – te mody są na nim oparte. Jeśli chcesz, żeby ładowały się od razu, używaj Blueprint Loadera bez hooka.

**„Zasubskrybowałem, ale B nic nie robi”** → nic nie uruchomiło panelu: albo brakuje drugiego pliku, albo leży on w *Mods* lub w folderze Warsztatu zamiast w *Content\Paks\~mods*.

## Co potrafi

* **Szybkie menu** – przytrzymaj **4** (klawisz można zmienić), a otworzy się koło z tym, czego używasz najczęściej: wolna kamera, tryb zdjęć, zapisany strój, stylizacja, twarz lub preset, ulubiona poza, karta oraz akcje innych modów. Do 32 pozycji, wybieranych i układanych na karcie Akcje; puść klawisz nad pozycją, aby ją wykonać. Prawy klik na kafelku, karcie lub wpisie moda dodaje go do koła albo go z niego usuwa. Do tego zwolnienie, zatrzymanie czasu, ukrycie Jodi i rozkazy dla towarzyszy. Każda pozycja może też dostać własny klawisz (Własne klawisze).
* **Ubrania** – każda rzecz z gry i z twoich modów, jedna lista na slot, z wyszukiwaniem, filtrami, ulubionymi i ukrywaniem. Suwak uszkodzeń w menu kontekstowym; kolor na każdy slot materiału, także dla biżuterii, osobno dla każdego zapisu gry. Szuflady: własne zestawy rzeczy, jako karty nad listą. „Zostaw założone” zostawia rzecz założoną przez ciebie przy zmianie stylizacji i strojów. Zamiana materiału: prawy przycisk na założonej rzeczy › „Materiał…” nakłada materiał dowolnej innej rzeczy (także z modów) na jeden z jej slotów – zapisywane dla każdego zapisu gry, przechodzi też ze stylizacjami, strojami i udostępnianymi plikami. Prześwitujące: prawy przycisk na założonej rzeczy › „Prześwitujące” pozwala skórze prześwitywać przez materiał, a wzór zostaje (suwak do 95 %); „Wzór nieprzezroczysty” zostawia nadruki i naszywki kryjące; dla całej rzeczy albo dla slotu materiału, przechodzi też ze stylizacjami, strojami i udostępnianymi plikami. „Slot ›” przenosi rzecz do innego slotu – np. kurtkę, którą mod przypisał jako koszulę – a „Noś też w tym slocie” sprawia, że jest noszona także tam; takie przeniesienia można udostępnić jako skrypt. Na życzenie uszkodzenia ubrań zostają między poziomami. Szuflady i grupy można wyłączyć (Opcje › Grupy).
* **Zestawy · Looki** – gotowe zestawy gry z nazwami oraz pełne looki (ubrania z kolorami, fryzura, makijaż, oczy, skóra, ciało, twarz) ze zdjęciem z gry – z przodu albo skądkolwiek, dokąd dolecisz wolną kamerą. Look można przywołać jako towarzysza, NPC, wroga albo ragdolla. „Oczyszczona kopia” pomija to, czego już nie ma. Strój zapisany w AltUI zachowuje kolory każdego kanału koloru. Lookami, zestawami, twarzami i presetami można się dzielić jako tekstem do skopiowania i wklejenia. Na życzenie look zapisuje uszkodzenia swoich rzeczy i nakłada je ponownie.
* **Plecak · Fryzury · Wygląd** – co Jodi nosi i ma przy sobie; fryzury i kolory włosów; skóra, makijaż i oczy, każde do podbarwienia. Ulubione fryzury na górze. Mutacja: zmutowany wygląd Jodi z fabuły w częściach – kolor skóry, świecące żyły, żyły, oczy – albo pełny wygląd z fabuły. Wyszukiwanie fryzur po nazwie, modzie lub pliku pak. „Wyczyść Jodi” zmywa z niej krew, „Osusz Jodi” osusza skórę i włosy – także z szybkiego menu albo własnym klawiszem.
* **Ekwipunek** – przedmioty Jodi i Hiperskrzynia jedna pod drugą: kliknięcie przenosi przedmiot, prawy przycisk – użyj, obejrzyj, wyrzuć lub rozładuj; wszystko przez własne funkcje gry. Opcjonalnie katalog „Wszystkie przedmioty”. Suwak wybiera dowolną ilość ze stosu; zanim na ziemię trafi bardzo wiele obiektów, najpierw pyta ostrzeżenie. Niewidzialna ręka z gry jest w katalogu: w plecaku przynosi Jodi przedmioty z okolicy; w Opcjach może dostać własny zasięg i zbierać więcej przedmiotów na rundę. „Zawsze wyposażaj automatycznie” przy przedmiocie po każdym wczytaniu poziomu odkłada go z powrotem do plecaka, do zaznaczonej ilości. Oznaczona broń wraca z dodatkami, które miała przy oznaczaniu.
* **Sylwetka** – suwaki biustu i talii, przełącznik przekonwertowanych modów ciała, suwaki kości dla każdego ciała. Dla biustu i pośladków: falowanie, kąt i szerokość bioder. Presety dla każdego ciała, ze zdjęciem.
* **Twarz** – mimika, spojrzenie i usta Jodi jako suwaki; twarz trzyma się także w pozach i podczas tańca; zapisane twarze ze zdjęciem, ich wartości w „Pokaż zawartość”. „Zamknięte oczy” na przekonwertowanych ciałach.
* **Bronie** – model, skin i dźwięk strzału na broń, także broń do walki wręcz, obok siebie ze wszystkich modów do broni, z wyrenderowanym obrazkiem na kafelku; kliknięcie dźwięku go odtwarza. Dodatki według slotu (celownik, lufa, chwyt, magazynek) z plecaka lub skrzyni. Własne wersje malowań z gry, które ma mod modelu, też są dostępne.
* **Pozy** – każda animacja akcji z gry i z modów, posortowana na stojące, siedzące i leżące. „Powtarzaj pozy” dla póz, które kończą się same. Własne pozy: pozę nadaną kopii Jodi w karcie Ragdolle może przyjąć sama Jodi (Postawa › Custom; wymaga przekonwertowanego ciała) i można ją udostępniać jak looki. Playlisty odtwarzają pozy jedna po drugiej, w kółko, każdą przez ustawiony czas. Dźwięk pozy można wyciszyć.
* **Mods** – ustawienia innych modów, które się tam rejestrują: przełączniki, suwaki, liczby, wybory, kolory, pola tekstowe, wiersze informacyjne, klawisze i przyciski. Liczby można wpisywać. Presety dla każdej strony: ustawienia zapisane ze zdjęciem, stosowane jednym kliknięciem, a dla każdej wartości wybierasz, czy preset ją stosuje; do szybkiego menu albo na własny klawisz. Mody mogą dostarczać własne presety; można je ukryć. Widoczna tylko, gdy taki mod jest zainstalowany. Mody mogą dzielić swoją stronę na karty i zwijane sekcje. Strona może mieć pole wyszukiwania obejmujące wszystkie jej karty i stały nagłówek, który zostaje na miejscu, gdy reszta się przewija.
* **Opcje** – podzielone na kategorie wybierane z listy po lewej: klawisz panelu, język, kolory (schematy można zapisać pod nazwą), pasek kart z ikonami, tekstem lub jednym i drugim oraz wielkość kafelków, osobno dla zestawów i looków. Kilka rzeczy może dzielić jeden slot (podkolanówki na rajstopy). Niepotrzebne karty można wyłączyć. Wolna kamera bez kolizji i dowolnie daleko; „Bez powiadomień” ukrywa powiadomienia AltUI i gry. Światło kamery (okrągły przycisk obok panelu) rozjaśnia to, co widzi kamera – z kolorem i jasnością.
* **Motyw** – kolory z ich kryciem, obraz tła za panelem (wypełnij, dopasuj, rozciągnij lub kafelki, wyrównany, z odcieniem, sepią i odwróceniem, własnym kryciem) oraz obraz dla kafelków i kart z zaokrąglonymi rogami; obrazy AltUI – wśród nich złamane biele kartonu – lub własne; motywy zapisane pod nazwą zachowują to wszystko. Na życzenie podglądy na chipach obrazów.
* **Akcje** – ustawienia szybkiego menu, przeniesione z Opcji: pozycje w kole, własne klawisze i każda pozycja według grup, z wyszukiwaniem.
* **Zarządzanie** – własne nazwy modów, grup i przedmiotów. Jak w Ubraniach podzakładki filtrują listę według moda lub grupy, a pole wyszukiwania zawęża podzakładki. Użycie: które mody są używane i gdzie (stroje, stylizacje, towarzysze, ulubione…), a które nie – widać, co można usunąć. Udostępnianie: wszystko, co zapisane, na jednej stronie, zaznaczone eksportowane jako jeden tekst; przy imporcie AltUI najpierw wymienia brakujące mody.
* **Ragdolle** – kopie Jodi, zombie i ludzie jako figury z fizyką: ustawianie, pozowanie staw po stawie, zamrażanie albo puszczanie bezwładnie; pozy zapisują się dla każdego rodzaju figury, całe sceny dla każdego poziomu. Podczas przeciągania prawy klik przypina część w powietrzu, jak pistolet fizyczny; kule na stawach pokazują, gdzie można chwycić figurę. Tryb ragdolli porusza nimi bez panelu. Także najemnik, z karabinem w rękach. Kończyna poniżej ruchomego stawu obraca się przeciąganiem prawym przyciskiem. Palce i oczy: pozowanie stawów palców, kierunek spojrzenia, otwieranie i zamykanie powiek, pozy dłoni dla każdej ręki. Ragdolle można ustawić jako atakowalne dla zombie. Pierścienie obrotu: przeciągnięcie lewym przyciskiem jednego z trzech kolorowych pierścieni obraca kończynę tylko wokół tej jednej osi.
* **Towarzysze** – looki stają się towarzyszami, którzy chodzą i walczą razem z Jodi, albo NPC, którzy zostają na miejscu: rozkazy, przedmioty i broń do przekazania, ubrania niszczą się jak u NPC gry. Zapisywani w osobnym pliku, nigdy w zapisie gry. Każda postać nosi makijaż swojej stylizacji i ma głos. „Wszyscy towarzysze: do mnie” z szybkiego menu. Nieskończona amunicja dla każdej figury; Jason z fabuły dołącza jako towarzysz ze swoim Glockiem. Przełącznik „atakowalna” decyduje, czy zombie atakują postać. Szybkie menu ustawia postać, na którą patrzysz, w jednej z twoich ulubionych póz. „Przywróć strój (bez zestawu do szycia)” ubiera postać ponownie w strój jej stylizacji, każdą część jak nową, także zerwane. Pojazdy innych modów: wybierane dla każdego towarzysza w menu zębatki („Pojazd ›”); gdy Jodi wsiada do pojazdu, jej towarzysze wzywają swoje, podążają za nią i lądują, gdy wysiada.
* **Wrogowie** – wrogie zombie każdego rodzaju przywoływane przed Jodi: liczba, odległość i zachowanie (polowanie, czatowanie albo bierny); usuń, zabij, wszyscy bierni / aktywni, jeden wiersz na każdego żywego wroga z własnymi odnośnikami. Look można przywołać także jako wroga: nosi tę stylizację i poluje z pistoletem na Jodi i jej towarzyszy. Inne mody mogą dodać własnych wrogów jako kafelki.
* **Kodeks** – podręcznik AltUI we wszystkich siedmiu językach, encyklopedia gry i zamki szyfrowe bieżącego poziomu; każdy kod pozostaje ukryty, dopóki go nie klikniesz.
* **TV** – w biurze Jodi filmy telewizora jako lista: „Odtwórz” uruchamia film, a odtwarzany jest wyróżniony, telewizor można włączyć i wyłączyć; własne pliki .mp4 w `Videos/TV/` też się pojawiają. Playlisty filmów w pasku bocznym, przez które telewizor przechodzi sam; przewijanie do tyłu i do przodu, „Powtarzaj tytuł” i suwak głośności do 200 %.
* **Nawigacja** – łóżka poziomu, przy których Jodi może zapisać grę, najbliższe najpierw: teleport obok jednego z nich, a towarzysze idą za nią. Leć / Wyląduj, z suwakiem prędkości; także w szybkim menu. Mapa poziomu, złożona ze zdjęć robionych z góry, gdy Jodi chodzi, osobno dla każdego piętra: przybliżanie, przeciąganie, kliknięcie miejsca teleportuje tam; znaczniki łóżek, automatów, towarzyszy, ludzi i zombie z legendą; trzy style, pełny ekran i minimapa w rogu ekranu (kwadratowa lub okrągła). Mapa jest wyłączona, dopóki jej nie włączysz („Włącz mapę” w karcie Nawigacja albo Opcje › Mapa), bo potrzebuje dodatkowej pamięci wideo. Minimapa chowa się w wolnej kamerze, w trybie zdjęć i w trybie ragdolli (można to wyłączyć).
* **Obiekty** – modele z gry, broń i rekwizyty z modów w świecie, z obrazkami robionymi przez AltUI: przesuwanie, obracanie, podnoszenie, skalowanie, z fizyką lub bez; zapisywane są pozycje każdego modelu i całe sceny poziomu. Pierścienie obrotu obracają obiekt wokół jednej osi naraz.
* **Ruch** – własna prędkość chodu i biegu Jodi (50–200 %), w Opcjach. Zwolnienie z własną prędkością. Jak stoi Jodi: sześć kolejnych animacji bezczynności z gry, mody bezczynności albo poza jako bezczynność. Mody chodu i biegu (przerobione przez walkpak.pyz) jako chipy obok wbudowanych stylów chodu i biegu.
* Cofnij / ponów (5 kroków), dymki z nazwą moda, z którego pochodzi dana rzecz.

Języki: angielski, niemiecki, chiński, rosyjski, hiszpański, polski, francuski (wykrywane automatycznie, zmienialne w Opcjach).

## Sterowanie

* **B** – otwiera / zamyka (zmienialne w opcjach). **Esc** zamyka.
* **4** – przytrzymaj, aby otworzyć szybkie menu (zmienialne w opcjach); puść nad pozycją, aby ją wykonać, a puszczenie na środku nic nie robi.
* **B w menu głównym** – małe menu: sceny menu, scena ładowania, następna kamera i ukrycie menu gry.
* Lewy przycisk – wybierz / załóż / zastosuj. Prawy przycisk – menu kontekstowe. Kółko myszy – przewijanie.
* **Kółko myszy w grze** (panel zamknięty) – kamera bliżej lub dalej; „Wysokość kamery (kółko)” w szybkim menu zamiast tego przesuwa ją w górę lub w dół.

## Mody ciała

Paki podmieniające ciało nadpisują wszystkie ten sam plik gry, więc aktywny może być tylko jeden. Mały konwerter robi z takiego paka zwykły mod-pak, który trzyma mesh pod własną ścieżką; dowolnie wiele przekonwertowanych ciał może być zainstalowanych obok siebie i pojawia się jako chipy w zakładce Kształt ciała.

Konwerter (Python 3.8+, bez dodatkowych pakietów): https://github.com/Zyiakk/AltUI/releases/latest/download/bodypak.pyz

Instrukcja krok po kroku z przykładem dla Windowsa i dla Linuksa (po angielsku): [BODY_MODS.md](https://github.com/Zyiakk/AltUI/blob/main/BODY_MODS.md)

## Mody bezczynności

Mody bezczynności podmieniają animację, w której stoi Jodi, więc aktywny może być tylko jeden. **idlepak.pyz** (w wydaniu; Python 3.8+, bez dodatkowych pakietów) robi z takiego paka podmieniającego osobny pak moda: animacja gry zostaje, a mod staje się kolejnym wyborem w Opcje › Ruch › Stanie. AltUI musi być zainstalowany – konwerter buduje nowy pak częściowo z AltUI.pak.

```
python idlepak.pyz SomeIdleReplacer.pak --name SomeIdle --title "Some idle"
```

Skopiuj powstały IdleAltUI_SomeIdle.pak do TheKillingAntidote\Mods\ i usuń pierwotny pak podmieniający.

idlepak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/idlepak.pyz · Szczegóły: [README](https://github.com/Zyiakk/AltUI#idle-mods)

## Mody chodu i biegu

Mody chodu podmieniają animację, w której Jodi chodzi lub biega, więc aktywny może być tylko jeden. **walkpak.pyz** (w wydaniu; Python 3.8+, bez dodatkowych pakietów) robi z takiego paka podmieniającego osobny pak moda: chód z gry zostaje, a mod staje się chipem w Opcje › Ruch › Styl chodu (i Styl biegu, jeśli zawiera bieg). Tak jak przy idlepak, AltUI musi być zainstalowany.

```
python walkpak.pyz SomeWalkReplacer.pak --name Strut --title "Strut"
```

Skopiuj powstały WalkAltUI_Strut.pak do TheKillingAntidote\Mods\.

walkpak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/walkpak.pyz · Szczegóły: [README](https://github.com/Zyiakk/AltUI#walk--run-mods)

## Aktualizacje moda a drugi plik

To, co uruchamia panel, jest celowo oddzielone od samego panelu: wszystko, co mod potrafi, siedzi w paku z Warsztatu. Gdy więc ten wpis zaktualizuje się przez Steam, **plik w *~mods* zwykle działa dalej – nie musisz go ruszać**.

Sam Blueprint Loader niczego nie potrzebuje: jest osobnym modem i aktualizuje się na własnej stronie. AltUI_Hook_P.pak sprzed 1.5.0 nie może zostać w ~mods (zob. uwagę w sekcji Instalacja): usuń go albo zastąp aktualnym.

**Hook bez Blueprint Loadera:** Od wersji 1.8.0 AltUI nakłada twój wygląd na Jodi także w menu głównym i na ekranie ładowania. Z samym hookiem potrzebny jest do tego aktualny AltUI_Hook_P.pak – zastąp nim starszy; na poziomach starszy dalej działa. Z Blueprint Loaderem robi to sam AltUI.pak.

Żadne zasoby gry nie są dołączone; wszystko w paku jest generowane.

## Co daje każda kombinacja

* **Sam AltUI.pak** – nic nie uruchamia panelu – B nic nie robi.
* **AltUI.pak + Blueprint Loader** – loader czyta tabelę AltUI i uruchamia panel. Sam AltUI niczego w grze nie podmienia; loader podmienia klasę menedżera kamery – tak właśnie działa.
* **AltUI.pak + AltUI_Hook_P.pak** – hook podmienia menedżera kamery gry i uruchamia panel.
* **AltUI.pak + oba** – działa i nic nie ginie. Oba podmieniają tę samą klasę gry, więc wygrywa tylko jeden z paków – a niezależnie który, AltUI wystartuje: przez tabelę loadera albo przez hook, który dodatkowo uruchamia mody zrobione pod loader – w tle, więc pojawiają się chwilę po wczytaniu.
* **Hook albo loader bez AltUI.pak** – nic – brakuje samego moda.

## Czego nie potrafi

Dwa ograniczenia, o których warto wiedzieć:

* **Makijaż jest tonowany, nie przebarwiany.** Kolor mnoży się przez istniejący rysunek: jasny lub neutralny przyjmuje go niemal w pełni, ciemny można tylko przyciemnić albo przesunąć. Biel oznacza „bez zmian”, a nie biały makijaż.
* **Przekonwertowane ciało może przebijać przez obcisłe ubrania.** Gra spłaszcza takie miejsca morph targetami osadzonymi w siatce ciała; jeśli siatka żadnych nie ma, nie ma czym spłaszczać. To kwestia ciała, nie konwersji: konwerter zachowuje to, co ma oryginał, a jeśli oryginał nie ma żadnych, nikt ich nie doda.

## Kod źródłowy i zgłaszanie błędów

https://github.com/Zyiakk/AltUI – kod źródłowy (MIT), wszystkie pliki do pobrania, zgłoszenia błędów.
