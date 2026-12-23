# Putting your mod's settings into AltUI

A mod that the player controls in the game usually binds keys of its own - one to switch a lamp on, one for the next
colour, one for a menu. With a few such mods installed, keys run out and nobody remembers which does what. AltUI
offers such mods a place in its panel instead: a **Mods** tab that lists every mod that registered there and shows
its settings - toggles, sliders, numbers, choices, colours, text fields, pictures, info lines and buttons - drawn in AltUI's own
style and colours.

The tab only appears when at least one installed mod registers something. A mod does not need AltUI to run: without
it, the two tables described below are simply never read.

## What the player sees

The Mods tab sits before Options. On its left is a list of entries - one mod can bring several, for example "Desk
lamp" and "Ceiling lamp". Choosing an entry shows its fields on the right. Every change goes to the mod at once (a slider
while it is being dragged), and a value the mod changes itself - through a key of its own, say - shows in the panel
as well. When the mod is not running in the current level, its fields are greyed out with a note saying so.

## What a mod needs

1. **An actor in the level** that holds the values - typically started by the
   [Blueprint Loader](https://www.nexusmods.com/thekillingantidote/mods/994) through a `TKA_BlueprintLoader` row in
   the mod's folder. AltUI finds it by its class, so there should be one instance of it.
2. **The interface `BPI_AltUIMod`** implemented on that actor - AltUI reads and writes the values through it.
3. **Two data tables** in the mod's own folder, `Content/Mod/<ModName>/`:
   `AltUI_Entries` (the list entries) and `AltUI_Fields` (their fields).

`<ModName>` is the pak's name without `.pak` - the same folder the game's mod loader uses for `TKA_Mod_Table`.

### The editor assets

The two tables use AltUI's row structures, and the actor implements AltUI's interface. Copy these three files from
[`uassets/`](uassets/) into your Unreal project at exactly `Content/Mod/AltUI/`:

| File | What it is |
|---|---|
| `S_AltUIModEntry.uasset` | row structure of `AltUI_Entries` |
| `S_AltUIModField.uasset` | row structure of `AltUI_Fields` |
| `BPI_AltUIMod.uasset` | the interface your actor implements |
| `BPI_AltUIModFigure.uasset` | the second interface of a page with [settings per figure](#settings-per-figure-perfigure-bpi_altuimodfigure), only for those |
| `S_AltUIModPreset.uasset` | row structure of `AltUI_Presets`, only for [presets your mod ships](#presets) |
| `S_AltUIModEnemy.uasset` | row structure of `AltUI_Enemies`, only for [enemies your mod adds](#your-own-enemies-in-the-enemies-tab) |
| `S_AltUIModVehicle.uasset` | row structure of `AltUI_Vehicles`, only for [a vehicle for followers](#your-vehicle-for-followers) |
| `BPI_AltUIVehicle.uasset` | the interface a follower's vehicle implements, only for the same |
| `BPI_AltUIPoses.uasset`, `S_JodiPose.uasset`, `S_PoseProp.uasset`, `S_PosePartner.uasset` | the interface and structures for [animated poses your mod hands to the Poses tab](#animated-poses-for-jodi-bpi_altuiposes) |
| `BPI_AltUIMapView.uasset` | the interface for [AltUI's map in a map selection screen](#map-view-for-map-selection-mods-bpi_altuimapview) |

Your assets store these by their path, and in the game they are loaded from `AltUI.pak` at that path. **Do not ship
them in your pak**: a pak that brings its own copy replaces AltUI's for everyone who installs it. A table built on a
structure at any other path is not read at all.

### Row names: start them with your mod's name

Give every row of your AltUI tables (`AltUI_Entries`, `AltUI_Fields`, `AltUI_Actions`, `AltUI_Presets`, `AltUI_Enemies`, `AltUI_Vehicles`) a name no other
mod uses: a short prefix from your mod's name in front, `VP_Size` instead of `Size`.

The reason is the texts. Every text cell of a table carries an ID the engine uses for translations, and the engine
keeps one text per ID. When rows are imported from a JSON or CSV file - the Unreal editor's import as well - the ID is
built from the table's name and the row and column: `AltUI_Fields` / `Size_Label`. Every mod names its tables the
same, so two mods with a row `Size` share one ID, and both show the label of whichever mod the game loaded last. Rows
you add by hand in the editor's table editor get a random ID and are not affected.

In a JSON or CSV file you can also give a single text its own ID: `NSLOCTEXT("<your mod>", "<key>", "Size")`, or
`INVTEXT("Size")` for a text that is never translated.

A mod that is already out can rename its `AltUI_Fields` rows freely: AltUI keeps values, presets and quick menu
entries by the field's `Key`. The row names of `AltUI_Entries`, `AltUI_Actions` and `AltUI_Presets` are where the
player's own presets, remembered tabs and folds, quick menu choices and unticked preset values hang; renaming those
loses them. For those rows, give the texts their own IDs instead.

## `AltUI_Entries`

One row per entry in the list. The row name is yours to choose; the fields refer to it.

| Column | Type | Meaning |
|---|---|---|
| `Caption` | Text | the entry's name in the list |
| `Actor` | Soft class reference (Actor) | the class of the actor that holds the values. May stay empty when the page has only fields AltUI keeps itself (`WeaponSkin`, `Header`, `Tab`, `Pin`, `Search`) |
| `Order` | Integer | position in the list; lower first. Entries with the same order stay in the order they were found |
| `PerFigure` | Boolean | the page has [settings per figure](#settings-per-figure-perfigure-bpi_altuimodfigure): Jodi and each follower their own. New after AltUI 3.2; tables built with an older struct copy leave it unticked |

## `AltUI_Fields`

One row per field. The row name is not shown anywhere, but it must be [your own](#row-names-start-them-with-your-mods-name); what counts are the columns.

| Column | Type | Meaning |
|---|---|---|
| `Entry` | Name | row name in your `AltUI_Entries` this field belongs to |
| `Key` | Name | what your actor receives to tell the fields apart. `WeaponSkin`: the weapon's item row (`UMP45`, `PD_PaleDragon`) |
| `Type` | Name | `Header`, `Info`, `Toggle`, `Slider`, `Number`, `Choice`, `Color`, `Text`, `Picture`, `WeaponSkin`, `Key`, `Button`, `Tab`, `Pin` or `Search` |
| `Label` | Text | the text beside the field (a header's text, a button's caption, a tab's name, a search box's hint) |
| `Min`, `Max` | Float | slider and number: the range; header: `Min` 1 starts its section folded; key: `Min` 1 lets the player bind mouse buttons too |
| `Step` | Float | slider: the value snaps to multiples of it from `Min`, 0 means continuous; number: what - and + change, 0 means 1 (a typed value is not snapped) |
| `Options` | Array of Text | choice only: the options, shown one at a time with arrows |
| `Order` | Integer | position within the entry; lower first |
| `NoQuickMenu` | Boolean | `Button` and `Toggle` only: true keeps the field out of the [quick menu](#the-quick-menu); it stays in the panel. Unticked (the default) offers it there as before. New after AltUI 2.12; tables built with an older struct copy leave it unticked |
| `PicFolder`, `PicPrefix`, `PicCount`, `PicDefault` | String, String, Integer, Soft object reference (Texture2D) | `Picture` and `WeaponSkin`: where the player's pictures are and the built-in one (for `WeaponSkin` only `PicDefault`, the "Original" chip) - see [Pictures from a folder](#pictures-from-a-folder-picture). New after AltUI 3.2; tables built with an older struct copy leave them empty |

What each type shows and which value it carries:

| Type | Shows | Value |
|---|---|---|
| `Header` | a heading above the fields that follow; with an arrow it folds them, up to the next header or tab | none |
| `Info` | a line of text your mod supplies, updated live - a state, a counter | text, read only |
| `Toggle` | a checkbox | 0 or 1 |
| `Slider` | a slider with the value beside it | a number from `Min` to `Max` |
| `Number` | the value between − and +; the player can also type it in | a number from `Min` to `Max` |
| `Choice` | one option at a time, with arrows | the index of the option, starting at 0 |
| `Color` | a colour swatch; a click opens AltUI's colour palette | a colour |
| `Text` | a text field | text, reported when the player leaves the field or presses Enter |
| `Picture` | a row of pictures with previews: your built-in one first, then the player's own from a folder | text: the chosen file's name (`Deck_3.jpg`), empty for your built-in picture |
| `WeaponSkin` | the weapon's skins as a picture row: "Original" (`PicDefault`), then each skin row's `Icon` - nothing is rendered | text: the chosen skin row, empty for the original; AltUI keeps it (the Weapons tab's choice) |
| `Key` | the bound key's name on a button; a click waits for the next key, a right click clears it | a key of the keyboard, reported when the player presses one; Esc or a click cancels. With `Min` 1 also a mouse button (then only Esc cancels). An empty key means none |
| `Button` | a button carrying the label | always 1, when it is clicked |
| `Tab` | a tab in the tab row above the fields (drawn like the panel's own tabs); the fields after it, up to the next tab, are on that tab | none |
| `Pin` | nothing itself: the fields before it [stay fixed](#a-fixed-head-and-a-search-box) above the scrolling part of the page | none |
| `Search` | a [search box](#a-fixed-head-and-a-search-box) at the top of the page that filters the page's fields by their labels | none |

A field AltUI cannot draw is left out without a message: an unknown `Type`, a `Choice` without options, a `Slider`
or `Number` whose `Min` is not below its `Max`, a `Tab` without a label, or an `Entry` that is not a row of your
`AltUI_Entries`.

### Tabs and sections

A page with many fields can be split into **tabs** and folding **sections**, both with rows of `AltUI_Fields` alone:

* A `Tab` row starts a tab: its `Label` is the tab's name, and every field with a higher `Order` belongs to it, up to
  the next `Tab`. The tabs look like the panel's own tabs at the top; the player clicks one to see its fields, which lie
  on a light surface right below the tab row.
* Fields before the first `Tab` are the page's **lead**: they stand above the tab row and stay visible on every tab - a
  main switch, a status line. They scroll with the page unless a [`Pin` row](#a-fixed-head-and-a-search-box) fixes them.
* A tab without fields is not shown. With only one tab left, there is no tab row: the fields stand one below the other.
* Every `Header` folds: an arrow (▾ open, ▸ folded) in front of it, a click folds or opens the fields after it, up to
  the next `Header` or `Tab`. A header with no field after it shows no arrow. Set `Min` to 1 for a section that starts
  folded; 0 (the default) starts it open.
  A header with fields and its fields lie on a light surface of their own (inside the tab's surface on a page with
  tabs), so the player sees which fields belong to it.
* AltUI remembers the chosen tab of every page and the player's folds, by the row's `Key` - so give tabs and headers a
  key of their own. Without one, AltUI goes by their position on the page (`#0`, `#1`, ...), and a tab or header you
  add later in front of it moves that.
* Tabs and folds are only about what is shown. Presets still hold every field of the page, the quick menu still offers
  every button and toggle, and your actor is asked and told exactly as before.

The example mod's lamp has a lead (its state and the on/off switch), the tabs "Light" and "Position", and a section
"More" that starts folded:

| Row | Key | Type | Label | Min | Order |
|---|---|---|---|---|---|
| `Lamp_Light` | `Light` | Toggle | Light | | 2 |
| `Lamp_TabLight` | `TabLight` | Tab | Light | | 10 |
| `Lamp_Brightness` | `Brightness` | Slider | Brightness | 0 | 11 |
| `Lamp_TabPlace` | `TabPlace` | Tab | Position | | 20 |
| `Lamp_Height` | `Height` | Number | Height (cm) | -100 | 21 |
| `Lamp_More` | `More` | Header | More | 1 | 22 |
| `Lamp_Note` | `Note` | Text | Note | | 24 |

### A fixed head and a search box

On a long page the player scrolls, and what stands at the top scrolls away - the main switch, the tabs. Two more row
types of `AltUI_Fields` keep things in reach. Neither has a value: your actor is never asked or told about them, and
they are not part of presets or the quick menu.

**`Pin` - a fixed head.** Every field with a lower `Order` than the `Pin` row stays where it is, above the part of
the page that scrolls. That is the page's one fixed head; there is no second one.

* The `Pin` row belongs before the first `Tab` row (on a page without tabs: anywhere). A `Pin` on a tab does nothing,
  and of several only the first counts. It needs no `Label` and no `Key`.
* **Keeping the tabs in view:** put the `Pin` row right before your first `Tab` row, with no field between them - then
  the tab row is part of the fixed head and stays put while the player scrolls through a tab. With a field between the
  `Pin` and the first `Tab`, that field and the tab row scroll as before. A page may have nothing before its `Pin`:
  then the tab row alone is fixed.
* A `Header` works in the fixed head as everywhere; its section ends at the `Pin`.
* Keep the head short. It gets about half the height of the page at most; a longer one scrolls in itself, so the rest
  of the page can always be reached.

**`Search` - a search box.** One `Search` row gives the page a search box. It always stands at the very top of the
page, above the fixed head, whatever its `Order` - it would be of little use once scrolled away - and it works with or
without a `Pin`. Its `Label` is the hint shown in the empty box; leave it empty for AltUI's own "Search..." in the
player's language.

* While the box holds a text, the page shows the matching fields **of all tabs**, one below the other under their
  tab's name - the player need not know on which tab a field is. Clearing the box (there is an × for it) brings back
  the tab and the folds as they were; a click on a tab ends the search and shows that tab.
* A field matches when its `Label` contains what was typed - upper and lower case alike; of several words each must be
  in the label. A `Header` that matches shows its whole section, a tab whose name matches all its fields. Sections with
  a match are shown open. Nothing else is searched: not the values, not a choice's options.
* The fixed head is not filtered: it stays as it is.
* The text is not kept: it is gone when the player picks another entry or page or closes the panel.
* Of several `Search` rows only the first counts.

Fields that are filtered out are not on screen, so their Get functions are not asked - as with the fields of another tab.

Both row types are new after AltUI 3.1. An older AltUI does not know them and leaves the rows out: the page then
looks as it would without them.

The example mod's lamp has both: the search box, and a fixed head with its state, the on/off switch and the tab row.

| Row | Key | Type | Label | Order |
|---|---|---|---|---|
| `Lamp_Search` | `Search` | Search | | -1 |
| `Lamp_Light` | `Light` | Toggle | Light | 2 |
| `Lamp_Pin` | `Pin` | Pin | | 5 |
| `Lamp_TabLight` | `TabLight` | Tab | Light | 10 |

## Pictures from a folder (`Picture`)

A `Picture` field lets the player choose a picture for your mod - a print on a board, a poster, a flag: your own built-in
one, or one of their own files from a folder you name. It shows as a row of chips with previews, like the background
pictures in AltUI's Options › Theme. Four columns of `AltUI_Fields` describe it:

| Column | Example | Meaning |
|---|---|---|
| `PicFolder` | `MyMod/Prints` | the folder under `Saved/SaveGames/` (in the game's own `Saved` folder), parts separated by `/`, no `/` at the start or end |
| `PicPrefix` | `Print_` | how the file names start |
| `PicCount` | `30` | the highest number; AltUI looks for `Print_1` up to `Print_30` (at most 100) |
| `PicDefault` | `/Game/Mod/MyMod/T_Print` | your built-in picture (a Texture2D in your pak); the first chip. Empty: that chip has no picture |

* **What is shown:** first the chip "Default" with `PicDefault` as its preview, then one chip for every file that exists:
  `<PicPrefix><n>` with `.png`, `.jpg` or `.jpeg`, for n from 1 to `PicCount`, in that order. A Blueprint cannot list a
  folder, so AltUI asks for each of these names - other names in the folder are not shown. A missing folder only gives the
  default chip. Below the chips a line tells the player where their pictures go and how to name them.
* **The value** is a text and goes through the text pair of `BPI_AltUIMod`: `Get AltUI Text (Key)` returns the chosen
  file's name (`Print_3.jpg`), or an empty text for your built-in picture; a click on a chip arrives in
  `On AltUI Text Changed (Key, Text)` with that name. AltUI marks the chip whose name your actor returns; a name without a
  chip (the player deleted the file) marks none.
* **Loading the picture is your mod's job.** Build the path from the same parts - `Project Saved Directory` + `SaveGames/`
  + `PicFolder` + `/` + the name - and load it with `Import File as Texture 2D`. That node reads the format from the file's
  content, so `.png` and `.jpg` both work. An empty value or a file that does not load: use your built-in picture.
* **Previews** have the aspect of your `PicDefault` (its short side a little wider than the theme's square previews, the
  long side at most four times the short one; square without a `PicDefault`). Each of the player's pictures shows its
  middle cut to that aspect, so ship a built-in picture in the shape your mod uses (a deck: portrait, 512 × 2048). They
  are drawn once: AltUI keeps them in `Saved/SaveGames/AltUI/ModThumbs/` and loads them from there afterwards. A file
  the player adds shows up the next time the page is drawn (opening it, another entry, a tab). A file the player
  *replaces* keeps its old preview until they right-click its chip, which draws it again; if that chip is the chosen
  one, AltUI then sends its name once more through `On AltUI Text Changed`. Do not keep a loaded picture only by its
  name: load the file anew whenever a name arrives there, or the player keeps seeing the replaced picture.
* `Get AltUI Greyed` works for it as for every field with a value. It is not part of a preset.

The test mod of AltUI's editor tests has one:

| Row | Key | Type | Label | PicFolder | PicPrefix | PicCount | PicDefault |
|---|---|---|---|---|---|---|---|
| `Q_Pic` | `Deck` | Picture | Deck | `AltUITest/Pics` | `Pic_` | 3 | `/Engine/EngineResources/DefaultTexture` |

## A weapon's skins on your page (`WeaponSkin`)

A `WeaponSkin` field puts a weapon's skins on your mod's page as a row of pictures: the chip "Original" first (your
`PicDefault`, or a plain chip without one), then one chip per skin row of that weapon, showing the row's `Icon`
(a plain chip with its caption when the row has none). Nothing is rendered or photographed. Set `Key` to the weapon's
item row.

* **The choice is the Weapons tab's own.** AltUI keeps it, the same one the Weapons tab shows: pick a skin on your page
  and the tab marks it, and the other way round. It works with the Weapons tab hidden, and followers carrying that
  weapon change at once. A weapon lying on the ground keeps the original.
* **No actor is needed.** `Actor` in your `AltUI_Entries` row may stay empty when the page has only fields AltUI keeps
  itself (`WeaponSkin`, `Header`, `Tab`, `Pin`, `Search`); such a page is not shown as inactive. The value is text, the
  chosen skin row (empty for the original), and is not part of a preset.
* **Your `PicDefault` is also the weapon's "Original" tile** in the Weapons tab (skin and model section), so that tile
  is never a rendered photo either.
* **Where the skins come from:** `Mod_WeaponSkin` tables, see [the weapon docs](docs/modding/altui-integration.md#weapons).
  Prefix the row names of your own skins (they are keys across all mods).

Example, for the skins of a weapon your mod adds:

| Row | Entry | Key | Type | Label | Order |
|---|---|---|---|---|---|
| `PD_Skin` | `PD_Page` | `PD_PaleDragon` | WeaponSkin | Skin | 1 |

## Settings per figure (`PerFigure`, `BPI_AltUIModFigure`)

Some settings belong to a figure rather than to the mod: the print on each skateboard, the colour of each follower's
lamp. A page can offer them per figure - Jodi and each of AltUI's followers - with no second set of rows:

1. Tick `PerFigure` on the row of `AltUI_Entries`.
2. Let the entry's actor implement a second interface, **`BPI_AltUIModFigure`** (copy it from [`uassets/`](uassets/) to
   `Content/Mod/AltUI/` like the others, and do not ship it in your pak). It has one event:

| Function | In | What it means |
|---|---|---|
| `On AltUI Figure` | `Figure` (String) | from now on, the page's Get and On functions are about this figure: empty = Jodi, otherwise a follower's id |

**What the player sees.** Above the preset tiles the page shows "Settings for" and a chip per figure: Jodi, then every
follower (a figure in the Follower mode, active, not fallen) with her name, in the order of the Followers tab. A click
chooses the figure; the page is drawn again with that figure's values. Without any follower the row is not shown (and the
page is Jodi's). The choice is not kept: another entry, or a figure that is no longer a follower, brings the page back to
Jodi.

**What your actor does.** AltUI calls `On AltUI Figure` every time it draws a `PerFigure` page, right before it reads the
values - also when nothing changed, so make it cheap and safe to repeat: store the id in a variable, nothing else. Then
answer the Get functions with that figure's values and apply the On functions to it. Until the first call, assume Jodi. Your
mod keeps the values per figure (a map from id to value, say) and saves them, as it saves everything else.

* Presets of the page and the quick menu act on the figure announced last, through the same functions.
* A follower who should look like Jodi until the player says otherwise is your mod's business: a toggle "Like Jodi" on the
  page, say, that you grey out for Jodi herself (`Get AltUI Greyed` with the id you stored).
* A page with `PerFigure` but an actor without `BPI_AltUIModFigure` still works: the row is there, the actor is never told,
  every figure shows the same values. An AltUI from before this change never calls `BPI_AltUIModFigure` and ignores `PerFigure`: the page is Jodi's.

**Finding a follower's settings in the world.** Every figure AltUI places in a level carries the actor tag
`AltUI.Figure.<id>` - the same id `On AltUI Figure` hands you. To know whose board a follower rides, look through her
actor's `Tags` for a tag starting with `AltUI.Figure.`; what follows is the id. Jodi has no such tag; her id is empty. The
ids stay the same for a figure across levels and game starts.

## `BPI_AltUIMod`

In your actor's Class Settings, add `BPI_AltUIMod` under *Implemented Interfaces*. It brings four pairs - one per kind
of value - and one question for [greying out a field](#greying-out-a-field). Fill in the ones your fields use; the
others can stay empty.

| Fields | Read | Changed |
|---|---|---|
| `Toggle`, `Slider`, `Number`, `Choice`, `Button` | `Get AltUI Value (Key) -> Value` (float) | `On AltUI Changed (Key, Value)` |
| `Color` | `Get AltUI Color (Key) -> Color` (linear colour) | `On AltUI Color Changed (Key, Color)` |
| `Text`, `Info`, `Picture` | `Get AltUI Text (Key) -> Text` (string) | `On AltUI Text Changed (Key, Text)` |
| `Key` | `Get AltUI Key (Key) -> Pressed` (Key) | `On AltUI Key Changed (Key, Pressed)` |
| every field but `Header`, `Info`, `Tab`, `Pin` and `Search` | `Get AltUI Greyed (Key) -> Greyed` (boolean) | - |

* The **Get** functions return the current value of the field with this key. AltUI calls them for every field on screen
  while its entry is shown (the shown tab, open sections; a preset asks for all of them), so keep them cheap: return a
  variable, do not compute anything heavy. For headers, tabs and buttons nothing is read. A text field the player is typing in is not overwritten.
* The **On … Changed** events tell you the player changed a field: apply the value. A button arrives in
  `On AltUI Changed` with the value 1; the key tells which button. A colour arrives while the player is still picking
  it in the palette, so your mod can show it live.
* A `Key` field takes any key of the keyboard, Shift, Ctrl and Alt on their own included; a mouse click cancels the wait.
  Give its row `Min` 1 and it takes mouse buttons as well: the left, right and middle button and the two thumb buttons
  (`LeftMouseButton`, `RightMouseButton`, `MiddleMouseButton`, `ThumbMouseButton`, `ThumbMouseButton2`), never the wheel.
  The click that starts the wait does not count - the next press after it does - and only Esc cancels. A right click on
  the field clears it only while it is not waiting. Tables without `Min` work as before.
  Test for an empty key with `Is Valid Key`.

The `Key` pair came later than the other three, and `Get AltUI Greyed` later still. A mod built with an older copy of
`BPI_AltUIMod.uasset` keeps working as it is - none of its fields is greyed; to use a `Key` field or grey out fields,
replace your copy with the one in [`uassets/`](uassets/).

### Greying out a field

Sometimes a field means nothing while another one is set a certain way: a "Second colour" does nothing while the
pattern is "Solid", a brightness nothing while the light is off. Fill in `Get AltUI Greyed`: return true for the key of
such a field while it means nothing, false otherwise. AltUI then shows that row greyed out - the same look as a page
whose actor is missing - and the player cannot change it.

* AltUI asks it together with the Get functions, for every field on screen that has a value (`Toggle`, `Slider`,
  `Number`, `Choice`, `Color`, `Text`, `Key`, `Button`) - not for headers, info lines and tabs. So the moment the player
  sets the pattern to "Solid", the colour field goes grey, without reopening the page. Keep it as cheap as the other
  Get functions: compare a variable, nothing heavy.
* Left empty, it returns false: nothing is greyed.
* Presets are not affected: a preset still holds and applies every field, greyed or not (it may set the pattern and the
  colour together).
* In the [quick menu](#the-quick-menu), a button or toggle your mod greys out shows greyed out there too and does
  nothing.

The example lamp greys its "Brightness" slider while the light is off:

1. Open `Get AltUI Greyed` under *Interfaces* in *My Blueprint*.
2. `Key == Brightness` (`Equal (Name)`) `AND` `NOT LightOn`, into `Greyed`.

Because AltUI asks for the values instead of remembering them, your actor stays the only place they live. Changing
one from somewhere else - a key of your own, another UI - needs nothing extra; the panel picks it up.

### The Get functions are yours to fill, not to call

`Get AltUI Value`, `Get AltUI Color`, `Get AltUI Text`, `Get AltUI Key` and `Get AltUI Greyed` are asked by AltUI, not by your mod. Open them under
*Interfaces* in your actor's *My Blueprint* panel and make each return your variable for the key it is given. Your
own graphs have no reason to call them: calling one on `self` only runs your own function again and hands back what
your variable already holds; wiring anything into `Target` changes nothing about that. When your mod needs a field's
value, read the variable you keep it in.

### Reacting to a field

Fields reach your actor one by one, each in its own call of an `On … Changed` event. The usual pattern:

1. In `On AltUI Changed`, add a **Switch on Name** on `Key`, with one case per key of your toggles, sliders, numbers,
   choices and buttons.
2. For a toggle, slider, number or choice: set its variable from `Value`, then apply it - switch the light, move the
   actor, whatever the field is for. (A toggle's 0 or 1 becomes a boolean with `Value > 0.5`, a choice's index an
   integer with `Round`.)
3. For a button: ignore `Value` and do what the button stands for. The other fields' values are already in their
   variables, because each change arrived in its own call before the click.
4. Do the same for colours in `On AltUI Color Changed`, for text in `On AltUI Text Changed` and for keys in
   `On AltUI Key Changed`.

Every change arrives at once, so most mods need no "Apply" button: the field applies itself. A button suits actions
that are not a value - reset, spawn, teleport, reload - or a step you want to happen only when the player asks for it.

## The quick menu

Besides the Mods tab, AltUI has a quick menu: a wheel the player opens by holding a key (4 unless they changed it) and
closes on the item under the mouse. In the *Actions* tab the player ticks what goes into the wheel. Your mod
can be part of it in two ways, and neither needs a change to your actor or to `BPI_AltUIMod`.

**Your buttons and toggles, automatically.** Every `Button` and `Toggle` field of your `AltUI_Fields` is offered,
named "<entry caption> › <field label>" - unless you tick its `NoQuickMenu` column: such a field stays in the panel only,
and one the player had put into the wheel before shows there as missing. From the wheel, a button arrives exactly as from the panel:
`On AltUI Changed` with its key and the value 1. A toggle is flipped: AltUI reads it with `Get AltUI Value` and sends
`On AltUI Changed` with the opposite value (0 or 1).

**Actions of your own, with an icon.** For something that should be in the wheel but not in the panel - or that
deserves its own picture - add a third table to your mod's folder: `AltUI_Actions`, on the row structure
`S_AltUIModAction` (copy it from [`uassets/`](uassets/) to `Content/Mod/AltUI/` like the other three, and do not ship
it in your pak).

| Column | Type | Meaning |
|---|---|---|
| `Caption` | Text | the name in the wheel and in the options list |
| `Icon` | Soft object reference (Texture2D) | the picture in the wheel; empty shows the name only. 128 × 128 with a transparent background reads well |
| `Actor` | Soft class reference (Actor) | the class of the actor that receives the action |
| `Key` | Name | what your actor receives |
| `Order` | Integer | position in the options list; lower first |

Running an action calls `On AltUI Changed` on that actor with the action's `Key` and the value 1 - the same event
your buttons use, so a `Switch on Name` over the key handles both. An action needs no entry in `AltUI_Entries`: a mod
can bring actions only.

While your actor is not in the level, its items stay in the wheel greyed out and do nothing - and so does a button or
toggle your mod [greys out](#greying-out-a-field) at the moment. The example below has
one action, "Lamp: next colour", with an icon.

## Presets

Every page of the Mods tab gets a row of preset tiles above its fields, like the saved looks and faces. The player
saves the page's current settings with the "+" tile (with a photo, from the front or with the free camera), clicks a tile to apply
it, and renames, updates, moves or deletes it from its right-click menu, where it can also go into the quick menu or
onto a key of its own. **Your mod does not need to do anything for this.**

* **What a preset holds:** the value of every `Toggle`, `Slider`, `Number`, `Choice`, `Color` and `Text` field of the
  page, read with the Get functions, by the field's `Key`. `Key` fields (a key binding is not a mood), `Picture` fields, buttons, info
  lines, headers and tabs are not part of a preset. A page without such a field gets no preset tiles.
* **Applying a preset** goes field by field, one `On AltUI … Changed` each - exactly as if the player had changed the
  fields in the panel, so your mod applies and saves them as it already does. First every `Color` and `Text` field, then
  the toggles, sliders, numbers and choices, each group in the fields' `Order`: a mod that switches a choice to "Custom"
  when its colour field changes (as the example does) gets the choice the preset holds. A toggle arrives as 0
  or 1, a slider or number clamped to `Min`…`Max`, a choice only when its index is one of the options. A field the
  preset has no value for - one you added in a later version, say - stays as it is; a key the page no longer has is
  left out.
* **The player decides what belongs to a preset:** "View content" in a preset's menu lists the page's fields with the
  stored values and a check box each. An unticked value is kept but not applied, so a preset can, say, change the
  weather and leave the lamp's height alone. This works for shipped presets too (kept in the player's file).
* **Where they are kept:** one file per mod, `Saved/SaveGames/AltUI_ModPresets_<ModName>.sav`, the photos in
  `Saved/SaveGames/AltUI/ModPresets/<ModName>/`. Removing your mod leaves them; deleting that file removes them.

### Shipping presets with your mod

A mod can bring ready-made presets in a third, optional table in its folder: `AltUI_Presets`, with the row structure
`S_AltUIModPreset` from [`uassets/`](uassets/) (at `Content/Mod/AltUI/` like the others - not in your pak). They are
shown before the player's own; the player can apply and rename them, give them a photo of their own, untick some of
their values and put them into the quick menu, but not change their values or delete them - to change one, the player
applies it, adjusts the fields and saves an own preset with "+". The values stay yours, so an update of your mod
reaches them.

| Column | Type | Meaning |
|---|---|---|
| `Entry` | Name | row name in your `AltUI_Entries` this preset belongs to |
| `Caption` | Text | the name on the tile |
| `Icon` | Soft object reference (Texture2D) | the tile's picture; empty shows the name only |
| `Order` | Integer | position among your shipped presets; lower first |
| `Values` | Map of Name to String | field `Key` -> value as text |

The values are read by the type of the field with that key: a toggle `1` or `true` (anything else is off), a slider,
number or choice a number with a point (`40`, `0.25`; a choice is the option's index from 0), a colour `#RRGGBB` or
`#RRGGBBAA`, a text as it is. A value that cannot be read and a key the entry does not have are left out without a
message. A preset may set only some fields - a "Thunderstorm" can change the weather and leave the room lamps alone.

The example mod below ships two, "Warm" and "Cold":

| Row | Entry | Caption | Order | Values |
|---|---|---|---|---|
| `Warm` | `Lamp` | Warm | 0 | `Light` → `1`, `Brightness` → `6000`, `Colour` → `0` |
| `Cold` | `Lamp` | Cold | 1 | `Light` → `1`, `Brightness` → `12000`, `Colour` → `1` |

## Keeping the values

AltUI does not save your values; your mod does, the same way it would without AltUI. A `SaveGame` of your own is
enough: load it in `BeginPlay`, save it in `On AltUI Changed`. The example below does exactly that.

## Your own enemies in the Enemies tab

AltUI's Enemies tab spawns living, hostile zombies in front of Jodi: a tile per kind, a click spawns as many as the player
set, at the distance and with the behaviour chosen there (*Hunt*, *Lurk* or *Passive*). A mod that brings enemies of its
own can put them on that page as tiles next to the game's kinds - no actor, no interface, no entry in the Mods tab needed.

Add a table to your mod's folder: `AltUI_Enemies`, on the row structure `S_AltUIModEnemy` (copy it from
[`uassets/`](uassets/) to `Content/Mod/AltUI/` like the others, and do not ship it in your pak). One row per tile:

| Column | Type | Meaning |
|---|---|---|
| `Enemy` | Soft class reference (Actor) | the enemy's class; it has to derive from the game's `Zombie_Base` (`/Game/Project/Zombie/Zombie_Base`) |
| `Caption` | Text | the name on the tile and in the *Alive* list; empty shows the row name |
| `Icon` | Soft object reference (Texture2D) | the tile's picture; empty shows the Enemies tab's icon. A portrait about 88 × 132 fills the tile |
| `Order` | Integer | position among the enemies of all mods; lower first, the same order sorted by name |

The tiles of all mods stand after the game's kinds. A click spawns your class exactly the way AltUI spawns the game's
zombies, so your enemy gets what theirs get:

1. spawned in front of Jodi (on the navigation mesh where the level has one), facing her, with "adjust if possible but
   always spawn";
2. `on Spawn in Runtime` (the game's path for a zombie spawned while the level runs), then `Set Loot Item with Name`
   with `None` - an enemy spawned this way drops nothing;
3. the behaviour the player chose: the AI mode on its controller (`Change Ai Mode`: *Hunt* 4 = ChasePlayer, *Lurk* 2 =
   Inactive, *Passive* 1 = NoSoul, with the target cleared and the path stopped).

From then on it is one of AltUI's enemies: counted in *Alive*, listed there with its caption, switched by the behaviour
chips, removed by *Remove all* / *Remove nearest* (`Remove Me`) and killed by *Kill all* (`Got Hurt` without a
murderer) - all of it through `Zombie_Base` and `Character_Base`, which your class inherits.

**What a mode means is up to your enemy.** AltUI only sets the game's AI mode. If your enemy has a behaviour of its own
for a mode - a resting animation of its own while it lurks, say - read the mode in your class or controller
(`Get Ai Mode`) and play it there; AltUI does not know or touch it.

**Seeing the order itself.** AltUI calls `Change Ai Mode` on the enemy's controller by name - when it spawns and whenever
the player switches a living one (the behaviour links of its row, *All passive / active*). A controller of your own can
override `Change Ai Mode` (call the parent first) to learn what the player asked for. That matters when your enemy uses one of
the game's modes for a behaviour of its own: an enemy that rests in NoSoul between its own triggers cannot tell AltUI's
*Passive* from its own rest by `Get Ai Mode`; in the override it can (mark the calls your own code makes, so they do not count
as an order). Players expect *Passive* to mean that nothing wakes the enemy, not even a hit. A loaded save does not call
`Change Ai Mode`; keep what you need in a SaveGame variable on the figure.

**A row that cannot be spawned** - the class is missing (another version of your mod, a typo in the path) or is not a
`Zombie_Base` - still shows its tile, greyed out, with a tooltip saying so. A click does nothing; there is no error
message. Check the class path if your tile is grey.

AltUI reads the tables once per level, the first time the Enemies tab is drawn, and loads each enemy's class then to
check it; *Manage › Read mods again* reads them anew. Your enemies are not offered in the quick menu.

The game keeps living enemies in a story save, and the tab says so; that holds for yours too. Players are told to remove
or kill them before saving.

## Your vehicle for followers

In the Followers tab a follower can ride a vehicle of her own and follow Jodi with it. AltUI keeps no list of vehicles: a mod
that brings one says so in a table, and AltUI starts it, tells it where to go and asks it to land. The vehicle flies or drives
itself; AltUI only gives the orders. Nothing here is needed for a vehicle that only Jodi uses.

Add a table to your mod's folder: `AltUI_Vehicles`, on the row structure `S_AltUIModVehicle`, and let the vehicle's actor
implement the interface `BPI_AltUIVehicle`. Copy both from [`uassets/`](uassets/) to `Content/Mod/AltUI/` like the others
and do not ship them in your pak. One row per vehicle:

| Column | Type | Meaning |
|---|---|---|
| `Vehicle` | Soft class reference (Actor) | the vehicle's class; it has to implement `BPI_AltUIVehicle` |
| `Caption` | Text | the name in the vehicle menu of the Followers tab; empty shows the row name |
| `Icon` | Soft object reference (Texture2D) | reserved for a picture; the menu is text only for now |
| `Order` | Integer | position among the vehicles of all mods; lower first, the same order sorted by name |
| `Spacing` | Float, metres | the distance this vehicle keeps in a formation, to Jodi and to the others; 0 or less means 15 |

**The interface.** AltUI calls these seven functions, and only on vehicles it spawned itself for a follower, never on Jodi's:

| Function | When AltUI calls it | What your vehicle does |
|---|---|---|
| `AltUI Vehicle Summon (Pilot: Character) -> Accepted` | right after spawning it at the follower's place | finds its own place, arrives its own way (a fly-in or at once) and puts the pilot in. Return `false` if it cannot work here: AltUI destroys the vehicle and the follower stays on foot |
| `AltUI Vehicle Follow (Target: Actor, Offset: Vector)` | once the vehicle reports state 1, and whenever the target or the place changes | an autopilot that holds the place `Offset` behind or beside the target (centimetres: x ahead, y right, z up), turned by the target's heading only (see *Following well*). The target is Jodi's vehicle, or Jodi on foot |
| `AltUI Vehicle Disembark` | Jodi gets out, or the player sends the follower out | lands near, sets the pilot down on a free spot beside it and stays parked (state 3) |
| `AltUI Vehicle Board` | Jodi gets into a vehicle again (or the player calls the follower's vehicle) and the parked vehicle is within 200 m of its follower | the pilot gets back in (state 0, then 1) |
| `AltUI Vehicle Dismiss` | the follower waits, becomes inactive or an NPC, is removed or falls; the vehicle is further than 200 m away when it is needed again | the pilot out first, if still inside, then fly off or vanish and destroy itself |
| `AltUI Vehicle State -> State (Integer)` | every half second, while any vehicle is in play | the number below |
| `AltUI Vehicle Fight (Fight: Boolean)` | `true` once the follower would fight (an enemy in sight within 12 m, or her target still standing that near), `false` once there has been none for 3 seconds | optional. A vehicle whose pilot fights on foot lands, sets her down, leaves itself parked beside her and reports state 3; AltUI then gives her her AI back and she fights as always. A vehicle that ignores it (a ship far above) keeps going |

In Blueprint, `Summon` and `State` have a return value and are implemented as functions (*My Blueprint › Interfaces*);
`Follow`, `Disembark`, `Board`, `Dismiss` and `Fight` have none and appear as events in the Event Graph (*Add Event*). Let `Summon`
return at once and do the arriving afterwards (a timer or Tick): AltUI waits for state 1 by asking `State`, not for
`Summon` to finish.

The state is a plain integer, so there is no enum asset to share:

| State | Meaning |
|---|---|
| 0 | arriving, or the pilot is getting in |
| 1 | the pilot is aboard and the vehicle follows |
| 2 | landing |
| 3 | parked, the pilot is out |
| 4 | failed or destroyed, the pilot is out |

While a follower fights, AltUI does not put her back into her vehicle by itself, not even when Jodi gets into hers; only the
player's *Call vehicle* does. After `Fight(false)` she boards again as usual (`Board` on her parked vehicle, if Jodi rides).
The fight is decided by AltUI with the game's own enemy search, because a riding follower's AI is held.

AltUI takes state 1 as the moment to send `Follow`, state 3 as the follower being back on foot, and state 4 as "forget this
vehicle". A vehicle that still says 0 thirty seconds after `Summon` is dismissed.

**Where the follower sits is your vehicle's business**: attach, pose and collision. Followers have Jodi's skeleton, so the
driving pose you made for Jodi fits them. A vehicle with a follower as pilot reads **no keys and no mouse**, and does not
react to the keys of your mod (call, send away); its inputs come from the autopilot alone. And if the vehicle destroys itself
- a crash, a timer - it sets the pilot down first, or the follower hangs on nothing. Doing that in the vehicle's `EndPlay`
covers every way it can go, also a `Destroy` from elsewhere.

A follower's vehicle is not Jodi's: switch off whatever lets Jodi use it (her use prompt, a boarding box) and, unless you
want her to, whatever lets her damage it. Otherwise she can climb into a vehicle whose seat already has a pilot, or shoot
down her own escort.

**Following well.** AltUI gives the place and the target, nothing more; the flying is yours. Three things it leaves to you:

- *Turn the offset by the target's yaw only.* Use the target's heading (rotation with pitch and roll set to 0), not its full
  rotation; otherwise the whole wedge tilts each time Jodi's vehicle banks or climbs.
- *Height.* AltUI always sends `z = 0`: the followers fly at the target's height. When the target is Jodi on foot (a
  Character attached to nothing), a flying vehicle picks a sensible height above her itself (an earlier vehicle mod: 15 m) and keeps
  clear of the ground under it.
- *Speed.* AltUI sends no velocity of the target. Work it out from the target's position each frame (change of location
  over delta time, smoothed a little), and lead the place by it, or the vehicle trails behind a fast target.

**How AltUI notices that Jodi got into your vehicle.** AltUI does not poll. It listens to Jodi's movement mode, so boarding
has to do two things: set the driver's movement mode to `MOVE_None` and attach her to the vehicle (to the actor or one of its
components); leaving gives her another mode (Walking or Falling) and detaches her. The order of the two does not matter:
AltUI looks a moment after each change of her movement mode and asks what she is attached to then. Both steps are needed,
though: a vehicle that skips either goes unnoticed, and getting out means detaching her *and* giving her another mode. If
the actor she hangs on is of the class of one of your rows (or a child of it), she is "in your vehicle": her followers call
their own vehicles - those set to "Like Jodi" call yours, those set to a fixed row call that one, whatever Jodi drives. The
same happens in reverse when she gets out: the followers' vehicles land.

**Your own "find my vehicle" logic.** AltUI spawns further instances of your vehicle class for the followers. If your mod
looks for its vehicle by class (`GetActorOfClass`, `GetAllActorsOfClass`) or on its call key, skip the instances whose
pilot is a follower (the one you got in `AltUI Vehicle Summon`), or your key may call or steer a follower's vehicle.

**What the player sees.** In the Followers tab the gear menu of each follower in the Follower mode has *Vehicle ›*, a submenu: *Like Jodi* (the
default: the vehicle Jodi sits in), *None* (never gets in by herself) or one of the vehicles of the installed mods. The quick
menu has *Call vehicle* and *Get out*, for the follower looked at and for all of them (*All: …*). Several followers fly in a
wedge behind the target, the distance being the largest `Spacing` of the vehicles involved. Only followers that follow get in
by themselves; *Call vehicle* on a waiting follower orders it to follow first. A row whose class does not load is marked
" (–)" in the menu and does nothing when clicked; a follower that has it chosen rides like Jodi. A chosen row whose mod is
gone stays in the submenu as its saved key, marked and with " (–)". A row whose class loads but lacks the interface is only marked so after the
first time AltUI spawned it and found no interface (Blueprint cannot ask a class).

AltUI reads the tables once per level, the first time the Followers tab is drawn or Jodi gets into a vehicle, and loads each
class then; the interface is checked on a spawned instance, because Blueprint cannot ask a class. *Manage › Read mods again*
reads them anew. Vehicles are not kept in a save and go with the level (AltUI makes no `Dismiss` call for that): after loading, the followers stand on foot beside Jodi, as before.

## Animated poses for Jodi (`BPI_AltUIPoses`)

The Poses tab lists poses the player made, under *Custom*. A mod can hand AltUI a pose of its own there: a single posture, or a
recorded **animation** that Jodi plays in a loop - a grab, a dance step, a way of sitting down. AltUI does the playing (it
blends the pose in and out, ends it like any pose of the game, keeps her weapon holstered and the move input quiet). AltUI can also
**record** it for you: play your animation on Jodi and tell AltUI to record (see [Recording](#recording-a-pose-record-pose)); or record
the bones yourself and hand them over with `Save Pose`. The pose then belongs to the player like any other: a tile, a favourite
mark, renaming, deleting, sharing.

This works on a body converted for AltUI (one with `ABP_BodyScale`), like every pose of the Poses tab.

### What you need

Copy these four files from [`uassets/`](uassets/) to `Content/Mod/AltUI/` in your project, like the others, and **do not ship
them in your pak**:

| File | What it is |
|---|---|
| `BPI_AltUIPoses.uasset` | the interface; AltUI's manager implements it |
| `S_JodiPose.uasset` | the pose |
| `S_PoseProp.uasset` | a prop the pose holds (a field of the pose) |
| `S_PosePartner.uasset` | the partner of a pose (a field of the pose; see below) |

AltUI's manager is an actor in the level. Find it with **`Get All Actors With Interface`** and `BPI_AltUIPoses`: the first
element is the manager, and you call the functions below on it (as interface messages). Ask when you need it, not once on Begin Play:
it starts a moment after the level. An empty result means AltUI is not installed (or not running yet): do nothing, your mod works
without it.

### The functions

| Function | In | Out | What it does |
|---|---|---|---|
| `Save Pose` | `Pose` (`S_JodiPose`), `Replace` (bool) | `Name` (string), `Result` (integer) | puts the pose on the Poses page under *Custom* |
| `Play Pose` | `Name` (string) | `Ok` (bool) | plays a saved custom pose on Jodi, like a click on its tile |
| `Stop Pose` | - | - | ends the running pose, like the *Stop pose* button |
| `Pose Version` | - | `Version` (integer) | the state of this interface: 3 |
| `Record Pose` | `Name` (string), `Seconds` (float), `Loop` (bool), `Partner` (Actor), `SaveWhenDone` (bool) | `Ok` (bool) | starts recording what Jodi does (version 2) |
| `Stop Recording` | `Save` (bool) | `Name` (string), `Result` (integer) | ends the recording now, saves or drops it (version 2) |
| `Recording State` | - | `Recording` (bool), `Seconds` (float), `Name` (string), `Result` (integer) | is one running, and how did the last one end (version 2) |
| `Take Recording` | - | `Pose` (`S_JodiPose`), `Ok` (bool) | the finished recording, unsaved, when `SaveWhenDone` was false (version 2) |

**`Save Pose`.** `Result` is 0 for a new pose, 1 when `Replace` was true and a pose of that name (case does not matter) was
overwritten, and 2 when AltUI **rejected** the pose and stored nothing (`Name` is then empty). Without `Replace`, a name that is taken
becomes "Name 2", "Name 3" ...; `Name` tells you which one it got - give that to `Play Pose`. The name is trimmed. A pose is
rejected when:

* the name is empty;
* `Rot` does not hold exactly `Frames` x `Bones` rotators (a still pose, `Frames` 0 or 1, one per bone);
* `Frames` is more than 1 and `Rate` is 0 or less;
* it is longer than 60 seconds (`Frames` more than `Rate` x 60 + 1);
* `RootRots`, `RootHeights` or `RootShift` is neither empty nor `Frames` long (1 for a still pose).

**`Play Pose`.** `Ok` is true when the named pose runs afterwards. It is false for an unknown name, and when Jodi cannot take a
pose right now (dead, hidden, in ragdoll mode, a body without `ABP_BodyScale`). The pose ends when the player uses, jumps or presses
*Stop pose*, and in the other cases the game ends a pose; it also ends when you call `Stop Pose`. With `Loop` false it holds its
last frame until then.

**`Stop Pose`** has no outputs; call it on the manager as an interface message.

**`Pose Version`**: when AltUI gets new fields or functions, a mod asks the version first and uses them only when it is high enough.
1 has `Save Pose`, `Play Pose` and `Stop Pose`; 2 adds the recorder (`Record Pose`, `Stop Recording`, `Recording State`, `Take Recording`); 3 says that `ABP_BodyScale` has the
hold block for other mods (see [Holding Jodi's legs and upper body](#holding-jodis-legs-and-upper-body-from-your-mod)). An AltUI
older than that answers nothing (the call returns 0).

### Recording a pose (`Record Pose`)

AltUI records what Jodi's body **shows**: 30 times a second of game time it reads the 62 pose bones of her mesh (below), her pelvis
(`RootRots`, `RootHeights`, `RootShift`) and, with a partner, the zombie's bones and its place beside her. Everything that moves her
is in it - your montage, your corrections through `Ext_*` or the hand targets, a pose that runs. The recording is saved through
`Save Pose` (without `Replace`), so it gets a tile under *Custom* like any other - or, with `SaveWhenDone` false, handed back to you
first (`Take Recording`), so you can change it and save it yourself. **Props are not recorded** (`Props` stays empty, for Jodi and the
partner): add yours that way.

A typical grab:

1. Start your animation on Jodi (and on the zombie).
2. `Record Pose` with the name, the length in seconds, `Loop`, and the zombie as `Partner` (or nothing for Jodi alone).
3. When the time is up the pose is saved by itself. When your animation ends sooner, call `Stop Recording` with `Save` true.
4. `Recording State` (or the outputs of `Stop Recording`) tells you the name it got and whether it was saved.

To change the pose before it is saved (your props, the partner's body): `SaveWhenDone` false in step 2; when `Recording State`
says `Result` 4, `Take Recording`, change the struct (`Props`, `Partner.Props`, `Partner.Meshes[0]` ...) and `Save Pose` it.

**`Record Pose`.** `Seconds` is the most it records (more than 0, at most 60): exactly `Seconds` x 30 frames (rounded), frame *k*
taken at *k*/30 s after the call, counted in game time (slow motion slows the recording down with the game, a time stop holds it).
For one loop of an animation that is *L* seconds long, start at its first frame and pass `Seconds` = *L*: the frames are 0 to
*L* x 30 - 1, and playback blends the last one into the first (a frame at *L* would repeat frame 0). `Loop` is stored in the pose as you
give it. `Partner` empty = Jodi alone; otherwise a zombie (a child class of `Zombie_Base`, on `Zombie_Skeleton`; see
[Skeletons](#s_posepartner)) recorded along as the pose's partner: its class, its body and clothing meshes, its bones and its
place relative to her. Pass the zombie of your grab yourself; AltUI never picks one. `SaveWhenDone` true: AltUI saves the pose when
it ends; false: it keeps it for `Take Recording` and saves nothing. `Ok` is false, and nothing starts, when a recording runs already,
Jodi is not there, `Name` is empty, `Seconds` is outside that range, or `Partner` is no zombie. AltUI shows no notice; tell the player
what you want them to know.

What AltUI takes out, so nothing plays twice: its gaze (*Jodi looks at the camera*) is off while a recording runs (it turns her spine,
neck and head, and a pose plays with the gaze on top), and the face shape's turn of the lids (`Eye_L`, `Eye_R`; *Face shape* in the
Face tab) is taken out of each frame (playback adds it again). The `Ext_*` hooks and the hand targets stay on - they are your
corrections, and they are back at 0 when the pose plays. Everything else of AltUI that moves bones is either not on the pose bones (body
sliders) or off while a pose plays (Foot IK).

**`Stop Recording`.** `Save` true ends it like the end of its time (with as many frames as were taken): saved, or kept for
`Take Recording` with `SaveWhenDone` false; false throws it away. `Name` is the name the pose got and `Result` that of `Save Pose` (0
saved, 2 rejected), 4 when it waits for `Take Recording`, or 3 when it was thrown away. With no recording running
it returns an empty `Name` and 3 and changes nothing.

**`Recording State`.** `Recording` is true while one runs, `Seconds` how long it has been running (game time). `Name` and `Result`
describe the last recording that ended: -1 none yet, 0 saved under `Name`, 2 rejected by `Save Pose`, 3 thrown away (by
`Stop Recording`, or because Jodi was gone - a level change ends a recording too), 4 finished and waiting for `Take Recording`
(`Name` is the one you asked for, not yet made unique: `Save Pose` does that).

**`Take Recording`.** With `Ok` true, `Pose` is the finished recording of a `Record Pose` with `SaveWhenDone` false - nothing saved yet.
It stays there until the next `Record Pose`; `Ok` is false when none waits.

### The pose, `S_JodiPose`

All fields **have no defaults**: a pose you make in Blueprint starts with `Frames` 0, `Rate` 0 and `Loop` false. Set what you need.

| Field | Type | Meaning |
|---|---|---|
| `Name` | String | the name on the tile; trimmed; must not be empty |
| `Bones` | Name[] | the bones the recording has, in the order of the columns of `Rot` |
| `Rot` | Rotator[] | the local rotation of each bone (relative to its parent bone), **frame by frame**: all bones of frame 0, then all of frame 1 ... `Frames` x `Bones` entries (a still pose: one per bone). An animated pose takes the pelvis from `RootRots` / `RootHeights` / `RootShift`, not from `Rot`: leave it out of `Bones`, or it is ignored there |
| `RootRot` | Rotator | the pelvis rotation, relative to the yaw of Jodi's mesh (a still pose; for an animated one the pelvis comes from `RootRots`, and this is the fallback when that is empty) |
| `RootHeight` | Float | the pelvis height in cm above the floor (the underside of Jodi's capsule); like `RootRot`, the fallback of `RootHeights` |
| `GazeSide`, `GazeUp`, `HasGaze` | Float, Float, Bool | where she looks, -1 to 1 each; only when `HasGaze` is true |
| `Frames` | Integer | the number of frames; 0 or 1 is a still pose, more than 1 an animation |
| `Rate` | Float | frames per second of the recording (30 is the beat of the game's animations); needed when `Frames` is more than 1 |
| `Loop` | Bool | **set it yourself**: true plays in a loop (after the last frame it blends softly to the first); false stops on the last frame and holds it. A struct you make has it false |
| `RootRots` | Rotator[] | the pelvis rotation per frame, in place of `RootRot`; empty = `RootRot` for all frames |
| `RootHeights` | Float[] | the pelvis height per frame (cm), in place of `RootHeight`; empty = `RootHeight` |
| `RootShift` | Vector[] | how far the pelvis moves per frame against its place at the start, in cm, in the **yaw frame of Jodi's mesh at the start** - the same yaw-only transform as `RootRots` and the partner's anchor (record it with *Inverse Transform Direction* by that transform). The game's character meshes are turned -90°, so in this frame **+Y is ahead and +X is her left**. Z is ignored: the height comes from `RootHeights`. Empty = none. Her capsule and her place in the world do not move |
| `Props` | `S_PoseProp`[] | things she holds or carries, see below; empty = none |
| `Partner` | `S_PosePartner` | a second figure that plays its own track beside her, see below; empty (`Kind` empty) = none |

The bones: an animated pose may name **any bone**, but only the 62 bones of Jodi's body that AltUI's pose nodes drive are played; any
other bone in `Bones` (breasts, hair, helpers, physics bones) is skipped and keeps following the game. A pose bone you leave out holds the
rotation it had when the pose started. The 62 bones, parents before their
children:

`pelvis`, `spine_01`, `spine_02`, `spine_03`, `clavicle_l`, `upperarm_l`, `upperarm_twist_01_l`, `lowerarm_l`, `lowerarm_twist_01_l`, `hand_l`, `thumb_01_l`, `thumb_02_l`, `thumb_03_l`, `index_01_l`, `index_02_l`, `index_03_l`, `middle_01_l`, `middle_02_l`, `middle_03_l`, `ring_01_l`, `ring_02_l`, `ring_03_l`, `pinky_01_l`, `pinky_02_l`, `pinky_03_l`, `clavicle_r`, `upperarm_r`, `upperarm_twist_01_r`, `lowerarm_r`, `lowerarm_twist_01_r`, `hand_r`, `thumb_01_r`, `thumb_02_r`, `thumb_03_r`, `index_01_r`, `index_02_r`, `index_03_r`, `middle_01_r`, `middle_02_r`, `middle_03_r`, `ring_01_r`, `ring_02_r`, `ring_03_r`, `pinky_01_r`, `pinky_02_r`, `pinky_03_r`, `neck_01`, `head`, `Eye_L`, `Eye_R`, `thigh_l`, `thigh_twist_01_l`, `calf_l`, `calf_twist_01_l`, `foot_l`, `ball_l`, `thigh_r`, `thigh_twist_01_r`, `calf_r`, `calf_twist_01_r`, `foot_r`, `ball_r`.

For animated poses the pelvis comes from `RootRots` / `RootHeights` / `RootShift`, not from its `Rot` column.

Time follows **game time**: AltUI's slow motion and time stop slow the pose down or hold it, like any animation. Between two frames AltUI blends
every bone on the shortest way round, so a recording at 30 frames per second plays smoothly at any frame rate of the game.

### `S_PoseProp`

A thing Jodi holds or carries, attached to a bone for as long as the pose lasts; it appears with the pose and is gone when the pose ends.
It has no animation of its own: it follows its bone.

| Field | Type | Meaning |
|---|---|---|
| `Mesh` | String | the Static Mesh, as a package path (`/Game/Mod/MyMod/Cup`) **or** a full object path (`/Game/Mod/MyMod/Cup.Cup`); both work. A mesh that does not load is left out and the rest plays |
| `Bone` | Name | the bone it hangs on, for example `hand_r` |
| `Rel` | Transform | its place relative to the bone |

Props have no collision. A pose can carry several.

### `S_PosePartner`

An animated pose can bring a **partner**: a second figure - for now a zombie - that AltUI places beside Jodi for as long as the pose
runs and that plays its own recorded track in step with hers, frame for frame (slow motion and time stop hold both). It is made for
grabs: the pair keeps the contact it had in the recording. The partner is no enemy: it has no AI, does not attack, cannot be hit, has
no collision (it never blocks Jodi), is not counted in the Enemies tab and is left alone by *Kill all* / *Remove all bodies*. It
appears with the pose and is gone when the pose ends, on every way it ends; it is never saved. The player can switch it off per pose
(right click on the tile: *Partner: on / off*); the pose then plays without it.

| Field | Type | Meaning |
|---|---|---|
| `Kind` | String | the class of the figure, as a class path with its variant (`/Game/Project/Zombie/Zombie_01.Zombie_01_C`); empty = no partner. A class that does not load (a mod not installed) gives the regular zombie |
| `Meshes` | String[] | its body mesh (entry 0) and its clothing meshes, as in the recording; empty = the look of its class. An entry is the mesh's soft path, optionally followed by `\|` and the soft path of the material of each slot in order (`<mesh>\|<slot 0>\|<slot 1>`; the recorder writes them, so a zombie's clothes keep their colours). A plain path keeps the mesh's own materials; a path or material that does not load keeps that part of the class's look |
| `Props` | `S_PoseProp`[] | things it holds or carries, on its bones, like Jodi's `Props` |
| `Bones` | Name[] | the bones of its track, in the order of the columns of `Rot` |
| `Rot` | Rotator[] | the local rotation of each bone **relative to its parent in the real skeleton**, frame by frame like Jodi's `Rot`: `Frames` x `Bones` entries (the same `Frames` and `Rate` as Jodi's track). The pelvis comes from `RootRots` / `RootHeights`, not from here |
| `RootRots` | Rotator[] | its pelvis rotation per frame, relative to **its frame** (see below); empty = the pelvis of the reference pose |
| `RootHeights` | Float[] | its pelvis height per frame above its frame, in **world cm**; empty = the height of the reference pose |
| `Offset` | Transform[] | **its frame relative to Jodi's anchor, per frame** - this keeps the pair together; one entry = the same for every frame, empty = at Jodi's anchor |

A track that is shorter than `Frames` holds its last entry. The check behind `Save Pose` (`CPose Check`) accepts a partner's `RootRots` / `RootHeights` /
`Offset` of any length (playback clamps to the last entry and fills the missing ones), while Jodi's own `RootRots` / `RootHeights` / `RootShift`
must have 0 or `Frames` entries. `Save Pose` rejects the pose (`Result` 2) when a partner with a `Kind` has a
`Rot` that is not `Frames` x its `Bones` long. A partner only plays with an animated pose (`Frames` more than 1). When the partner
cannot be placed (no class at all, a body without a partner skeleton AltUI knows), Jodi's pose runs alone and the player gets a notice
once.

**Skeletons.** AltUI drives the partner with a generated animation blueprint per skeleton. The first one is `Zombie_Skeleton`, which
the regular zombie (`Zombie_01` and its look variants), the Maniac (male and female) and the Crawler all use; a zombie of your own
(an `AltUI_Enemies` kind, for example) works when its mesh runs on that skeleton. Its partner bones are the skeleton's bones without
`root`, the IK bones, the physics bones (`Breast*`, `Hip_*`) and the helpers (props, sockets, morph bones); twist bones stay. Name any
bone you like in `Bones`: bones of that list are played, others are skipped, and a partner bone you leave out stays in the
reference pose. Further skeletons (Glutton, GrimReaper, Devourer, Bloodworm) come later.

**Placement.** All partner places are measured against two **frames**, each a location plus a yaw (no pitch, no roll, scale 1):

* **Jodi's anchor**, taken once when the pose starts: her pelvis' world X and Y, the floor under her (Z), and the yaw of her mesh.
* **The partner's frame**, per frame: its pelvis' world X and Y, the Z of its mesh component (the floor under its capsule), and the
  yaw of its mesh component (a zombie's mesh faces 90 degrees off its capsule; take the mesh, not the actor).

When you record, per frame: `Offset` = the partner's frame relative to Jodi's anchor from the start of the recording (`Make Relative
Transform` with the anchor as *Relative To*); `RootRots` = its pelvis' world rotation relative to its frame (`Inverse Transform
Rotation`); `RootHeights` = pelvis Z minus frame Z. AltUI plays it back the same way round: it takes Jodi's anchor where the pose
starts, puts the partner's frame at `Compose Transforms(Offset, anchor)` and its pelvis right above that, so the pair meets as recorded
even if the pose is played somewhere else, or on a Jodi whose pelvis sits a little differently. Between two frames the place is blended
in a straight line and the rotation on the shortest way, like Jodi's bones.

### Recording one

AltUI has no recorder for players, because only your mod knows its corrections. A recording is a loop on your side:

1. Choose the rate, 30 per second is natural. Every 1/30 s of game time for the length of the move, take a **snapshot** of the bones: for each
   bone you want, its local rotation. Append the rotators to one array in the same bone order each time - this is `Rot`. Take the bones once
   into `Bones`, in that order.
2. The pelvis is not read from `Rot`: take its rotation (relative to the yaw of Jodi's mesh at the start) and its height above the floor into `RootRots` /
   `RootHeights` per snapshot, and its shift against the starting point into `RootShift` - turned into that same yaw frame with
   *Inverse Transform Direction* (+Y ahead, +X her left on the game's meshes; Z is not used). Without the tracks the pelvis keeps one place (`RootRot`, `RootHeight`).
3. Make the `S_JodiPose`: `Name`, `Bones`, `Rot`, `Frames` (the number of snapshots), `Rate` (30), `Loop` (true or false), and the tracks.
   A move of 1.5 seconds at 30 per second is 45 frames and 45 x the number of bones rotators.
4. `Save Pose` with `Replace` true (so recording again does not pile up copies) and keep the `Name` it returns. Check `Result`: 2 means a
   length did not fit.
5. `Play Pose` with that `Name`.

With a partner, take its track in the same loop and the same snapshots: its bones into `Partner.Rot`, its pelvis into
`Partner.RootRots` / `RootHeights`, and its frame against Jodi's anchor into `Partner.Offset` (see [Placement](#s_posepartner)).
Take Jodi's anchor once, at the first snapshot.

Keep the record short: 62 bones x 30 frames per second x 10 seconds are 18,600 rotators, and the limit is 60 seconds. A pose that the
player shares as text grows with it.

## Turning Jodi's bones from your mod

This one is not about the Mods tab: on a body converted for AltUI, a mod can turn Jodi's main bones on top of whatever
animation plays - for a pose correction in a scene of its own, say, with sliders on its Mods page. AltUI's post-process
AnimBlueprint `ABP_BodyScale` (`/Game/Mod/AltUI/ABP_BodyScale`) carries a block of rotate nodes that AltUI itself never
writes:

| Variable | Type | |
|---|---|---|
| `AExt` | Float | Weight of all of them, 0 to 1. 0 by default: the nodes do nothing. |
| `Ext_<bone>` | Rotator | Added to the bone's animated rotation, in component space; the bone's children follow. |

The bones: `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head`, and for both sides (`_l`, `_r`) `clavicle`, `upperarm`,
`lowerarm`, `hand`, `thigh`, `calf`, `foot` - `Ext_spine_01`, `Ext_upperarm_l` and so on.

How to use them:

* Get Jodi's mesh, `Get Post Process Instance`, cast to `ABP_BodyScale_C`. The cast fails on a body that is not converted.
  The variables came after AltUI 3.1.0; an older AltUI does not have them, so name the version your mod needs.
* Write the rotators, then raise `AExt`; blend it up and down yourself (a few tenths of a second look right).
* Set `AExt` back to 0 when you are done, also when your scene is cut short. The rotators may stay as they are.
* The nodes sit in front of AltUI's body sliders, leg spacing and "Feet follow the ground", which then act on the turned
  body. A custom pose (Poses › Custom) replaces the animation underneath; your rotations are added to the pose.
* One mod at a time: there is one set of variables, the last writer wins.
* AltUI itself writes this block while Jodi flies with the flying look (Options › Fly): `AExt` and the `Ext_<bone>` rotators are
  its, from take-off to landing. It writes only while `AExt` is still the value it wrote last: if your mod raises or changes
  `AExt` meanwhile, AltUI's flight look stops writing and starts again when you have let go (`AExt` back to 0). AltUI's flight gives way: as soon as `AExt` or the rotators differ from what it wrote, it stops writing and leaves your values; it starts again after `AExt` is back to 0. Write the block every frame while you need it (a one-off write before take-off is overwritten).

**Hands.** To put a hand at a place of your choosing - on a partner, on a prop - there is one target per hand, each
with a weight of its own:

| Variable | Type | |
|---|---|---|
| `Ext_HandL`, `Ext_HandR` | Vector | Where the hand goes, in the component space of Jodi's mesh (a world position: `Inverse Transform Location` with the mesh's world transform). |
| `AExt_HandL`, `AExt_HandR` | Float | Weight of that hand, 0 to 1. 0 by default. |

These two nodes come last, behind "Feet follow the ground" and its hand contact, so they have the final say. Only the
place is set: the hand keeps its animated rotation, the elbow bends in the plane it had in the animation, and the arm
does not stretch - a place out of reach leaves the arm pointing at it. Write the target every frame while the weight is
up, and bring the weight back to 0 when you are done.

The names are an interface and stay as they are.

### Holding Jodi's legs and upper body from your mod

The `Ext_*` block adds to the animation. When a game animation must not move part of her at all - Jodi seated on a vehicle
while the game's aim, shoot and reload animations would stand her up, say - `ABP_BodyScale` has a second block that
**replaces** the bones with your rotations (by BenenG47, for Jodi's Scoot). AltUI itself never writes it:

| Weight (Float, 0 = off, the default) | Replaces | Your values |
|---|---|---|
| `AHoldLegs` | pelvis (position and rotation) and both legs | `HoldLegsPelvis` (Vector, component space), `HoldLegs_<bone>` (Rotator) |
| `AHoldUpper` | `spine_01` to `spine_03`, `neck_01`, `head`, the left arm | `HoldUpper_<bone>` (Rotator) |
| `AHoldArmR` | the right arm | `HoldUpper_<bone>` (Rotator) of the right arm |

The bones: legs `thigh`, `thigh_twist_01`, `calf`, `calf_twist_01`, `foot`, `ball` (`_l`, `_r`) and `HoldLegs_pelvis` (component
space); arms `clavicle`, `upperarm`, `upperarm_twist_01`, `lowerarm`, `lowerarm_twist_01`, `hand` (`_l` on `AHoldUpper`, `_r` on
`AHoldArmR`). All rotators except the pelvis are in parent space, like the custom pose's.

* Same access as above: `Get Post Process Instance`, cast to `ABP_BodyScale_C`.
* Ask `Pose Version` (above) first: **3 or more** means the block is there. With less, leave the variables alone.
* The block sits right after the custom pose and in front of the `Ext_*` rotations, the gaze, the body sliders and "Feet follow
  the ground", which all still act on top. While it is up it replaces what a custom pose does to those bones.
* Set all three weights back to 0 when you are done, also when your scene is cut short. One mod at a time: the last writer
  wins.

The names are an interface and stay as they are.

## Pausing "Feet follow the ground" from your mod

A mod that places Jodi itself for a while - a scene with a partner, a seat of its own - can ask AltUI's Foot IK to step
back. The driver is the actor `BP_AltUIFootIK` (`/Game/Mod/AltUI/BP_AltUIFootIK`, one per level; find it with `Get Actor
Of Class`). It has two functions for other mods:

| Function | |
|---|---|
| `SetExternalOwner(Owner, Feet, Contact)` → `ok` | `Owner`: an object of your mod, usually your actor. `Feet` pauses "Feet follow the ground" (feet, hips, a foot set forward), `Contact` pauses "Knees and hands follow the ground". |
| `ClearExternalOwner(Owner)` | Ends your pause. |

* A paused part fades out over the driver's usual blend time, exactly as if the player had switched the option off, and
  fades back in afterwards. The player's options are not changed.
* `ok` is false, and nothing changes, when `Owner` is not valid or another mod holds a pause. Call again with the same
  owner to change what you pause.
* The pause lasts only while `Owner` exists. If your actor is destroyed - the level changes, your mod stops - the driver
  takes over again by itself.
* To see whether somebody holds a pause, read `ExternalOwner`, `ExtPauseFeet` and `ExtPauseContact`. Read only: set them
  through the functions.
* AltUI's own flying look pauses Foot IK the same way, through `SetExternalOwner` with the flight driver as the owner, while
  Jodi flies, so a mod that holds the pause at that moment keeps it (`ok` is false for the second one).
* While it is paused the driver keeps writing its (now zero-weighted) values into `ABP_BodyScale` every frame. Those Foot
  IK variables are AltUI's own and may change with any version; for a pose of your own use the bone rotations above.

## Making Jodi look at a point

AltUI's "Jodi looks at the camera" (Reactions tab) can look at something else for a while: a prop your mod places, a
character she talks to, a spot in your map. The driver is the actor `BP_AltUILookAt` (`/Game/Mod/AltUI/BP_AltUILookAt`,
one per level, spawned by AltUI; find it with `Get Actor Of Class`). It has two functions for other mods:

| Function | |
|---|---|
| `SetExternalTarget(Owner, Location, Target, Socket, Weight)` → `ok` | `Owner`: an object of your mod, usually your actor. `Target`: an actor she follows while it moves; with a `Socket` name she looks at that socket of its skeletal mesh (for a character: `head`), with `None` at the actor's location. Leave `Target` empty to give a fixed world `Location` instead. `Weight` (0 to 1) scales how far her head turns with it: 1 = as the player set "Follow strength", 0 = her eyes only. |
| `ClearExternalTarget(Owner)` → `ok` | Ends your target; she goes back to the camera. |

* While your target holds, she looks at it instead of the camera. The camera rules do not apply to it: the situation
  switches (play, panel, free camera, photo, close-up, poses, moving, Scoot, flying), the cone and the distance. Her smile, head
  tilt, glances and small eye movements stay off for it; the player's values are not changed.
* **The player's switch always wins.** With "Jodi looks at the camera" switched off she does not look at your target
  either. She also stops for a cutscene, while she aims, when she is dead, while AltUI hides her, and in first person.
  When that ends and your target still holds, she looks at it again.
* `ok` is false, and nothing changes, when `Owner` is not valid or another mod holds a target. Call again with the same
  owner to move the target; her head and eyes ease over to the new one.
* The target lasts only while `Owner` exists. If your actor is destroyed - the level changes, your mod stops - she goes
  back to the camera by herself, as after `ClearExternalTarget`. If the camera is not in view then, she looks away
  over the player's "Fade time".
* If `Target` is destroyed while your target holds, she looks at `Location`. To see whether somebody holds a target,
  test `Is Valid(ExtOwner)` (it keeps a destroyed owner until her next look). Read only: set it through the functions.
* Her body must be converted for AltUI, as for every look-at; on another body nothing happens and `ok` is still true.

Example - a music box she watches while it lies near her. In your actor's `Tick` (or a timer), with `LookAt` the
driver found once in `BeginPlay`:

1. Distance from Jodi (`Get Player Character`) to your actor below 300 cm: `SetExternalTarget(self, (0, 0, 0), self,
   None, 0.6)`. Calling it again each tick is fine; `ok` false means another mod holds a target, and she stays with it.
2. Farther away: `ClearExternalTarget(self)`.

Your actor being destroyed ends the target on its own; no cleanup in `EndPlay` is needed.

## Map view for map selection mods (`BPI_AltUIMapView`)

A mod that lists maps in the main menu (a map selection screen) can show AltUI's map of any level there: the tiles AltUI
recorded while the player walked it, with zoom, drag, floors and styles. The interface is
`/Game/Mod/AltUI/BPI_AltUIMapView`. AltUI's manager implements it at all times, also in the main menu; find it with
`Get All Actors With Interface` (one result, or none when AltUI is not installed).

| Function | |
|---|---|
| `Map Has(Level: Name)` → `Has: bool` | Whether AltUI has a map of this level. `Level` is the map's level name as `Get Current Level Name` returns it, which is also its row name in the game's `LevelTable`. |
| `Map Show(Level: Name, Back: UserWidget)` | Opens the map of that level over the main menu. It only works in the main menu, and only for a level where `Map Has` is true. Esc or *Close* closes it; then the keyboard focus goes to `Back` - pass your own screen, so Esc reaches it again. |
| `Map View Version()` → `Version: int` | The state of this interface; 1 for now. Anything added later comes with a higher number, so test it before calling something newer. |

**In your kit:** copy `BPI_AltUIMapView` from [`uassets/`](uassets/) to `Content/Mod/AltUI/` and build your reference to
AltUI's asset; never ship it in your pak. Without AltUI installed the interface is simply missing: `Get All Actors With
Interface` finds nothing, and your screen works without the map.

**Map pictures.** In the Navigation tab, *Map picture* starts the free camera with a 4:1 frame; a left click takes a
picture of the view (Esc cancels). AltUI saves it as `Saved/SaveGames/AltUI/Thumbs/<Level>/<n>.png`, 1200 × 300 pixels,
`n` from 1 - always the first free number. `<Level>` is the same level name as above. Read them in that order, `1.png`,
`2.png`, ... up to the first missing number.

**Only maps played with this AltUI version.** A level's map and its pictures are found through a list AltUI keeps of the
levels it recorded and where the player was last (`MapHome`, in AltUI's settings); tile files cannot be listed from a
blueprint. A level gets into that list when it is played with the map switched on, from this version on. Maps whose
tiles were recorded with an older AltUI answer `Map Has` with false until they are visited once more.

## An example to start from

[`examples/AltUIMod_Example/`](examples/AltUIMod_Example/) is a complete mod: a lamp in front of Jodi with one field
of every type, started by the Blueprint Loader, keeping its values in a save of its own. Install the pak to see it in
the Mods tab; its `editor/` folder holds the uncooked assets. Its "Back to the defaults" button is the button pattern
above, wired up, and its key field switches the lamp in the game - the pattern of the next section's key question.

The assets refer to each other by their path, `/Game/Mod/AltUIMod_Example/`. Copy them into your project at exactly
`Content/Mod/AltUIMod_Example/` - in any other folder the references break, the blueprint shows broken nodes and the
project does not cook - and rename them afterwards in the editor's Content Browser, which rewrites the references.
The example's README lists the steps.

## Questions that come up

**Can the player choose a picture of their own for my mod?** Yes: a `Picture` field, see [Pictures from a
folder](#pictures-from-a-folder-picture). The value is the file's name; your mod loads the file.

**Can each follower have her own settings on my page?** Yes: `PerFigure` on the entry and `BPI_AltUIModFigure` on the actor, see
[Settings per figure](#settings-per-figure-perfigure-bpi_altuimodfigure). The follower's actor carries the tag `AltUI.Figure.<id>`.

**My page is long - can it have tabs?** Yes: `Tab` rows in `AltUI_Fields`, and every `Header` folds. See [Tabs and
sections](#tabs-and-sections); your actor needs no change.

**How do I trigger something with a button?** In `On AltUI Changed`: the button's key arrives with the value 1.
Switch on the key and run what the button does - see [Reacting to a field](#reacting-to-a-field).

**What does "always 1, when it is clicked" mean?** A button has no state to show, so nothing is read for it. Each
click is one call of `On AltUI Changed` with its key and the value 1; the value tells you nothing, the key everything.

**Do I plug something into `Target` on `Get AltUI Value`?** No - you do not call it at all. AltUI calls it on your
actor to learn what to show; you only fill in what it returns. In your own graph, read your variable instead. See
[The Get functions are yours to fill, not to call](#the-get-functions-are-yours-to-fill-not-to-call).

**Can a button's caption (or any field's label) change while the game runs?** No. Labels come from `AltUI_Fields`
and stay as they are. What your mod supplies live is values, and for text the `Info` field: put one next to the
button to show what the button would change or what it did last. If the button would only step through a list of
options, a `Choice` field does that already - its arrows cycle, the current option is shown, and each step arrives at
once.

**Can the player pick a key for my mod - "press the key you want"?** Yes: a `Key` field. The player clicks it, presses
the key, and `On AltUI Key Changed` brings it; store it and save it like any other value. To react to the key in the
game, your actor needs input of its own (with `Min` 1 on the row the player can pick a mouse button too, which the same
`Any Key` event receives):

* In `BeginPlay`, call `Enable Input` with the player controller (`Get Player Controller`, index 0).
* Add an `Any Key` event; compare its key with the stored one (`Equal (Key)`, and `Is Valid Key` so an empty key does
  nothing) and do what the key is for.
* In the `Any Key` node's details, untick **Consume Input**. An actor with input enabled stands before the player's
  controls, and an `Any Key` that consumes takes every key away from the game.

While the panel is open it keeps the keyboard to itself, so the key works once the panel is closed. The example's
"Key for on/off" field is exactly this.

**I copied the example's assets into my project and the blueprint is full of broken nodes.** They were copied into a
folder with another name. Put them at `Content/Mod/AltUIMod_Example/` first, open the editor, then rename in the
Content Browser.

**My tables are not read / my entry does not show.** Check that the row structures sit at exactly
`Content/Mod/AltUI/` in your project, that the tables are named `AltUI_Entries` and `AltUI_Fields` and lie in
`Content/Mod/<ModName>/` where `<ModName>` is your pak's name without `.pak`, and that your pak does not ship its own
copy of AltUI's assets.

**Can my mod ship ready-made presets?** Yes: an `AltUI_Presets` table, see [Shipping presets with your
mod](#shipping-presets-with-your-mod). Without one, players still save presets of their own.

**Can my mod add enemies of its own to the Enemies tab?** Yes: an `AltUI_Enemies` table, see [Your own enemies in the
Enemies tab](#your-own-enemies-in-the-enemies-tab). The class has to derive from the game's `Zombie_Base`; a tile that
stays grey names a class that does not load or is not a zombie.

**Can a vehicle of my mod carry a follower?** Yes: an `AltUI_Vehicles` table and the interface `BPI_AltUIVehicle`, see [Your
vehicle for followers](#your-vehicle-for-followers). Your vehicle has to set Jodi's movement mode to `MOVE_None` and attach her
when she boards, or AltUI does not notice that she got in; a vehicle that has a follower as pilot must read no keys or mouse.

**Can my mod give Jodi a pose or an animation of its own?** Yes: `BPI_AltUIPoses`, see [Animated poses for Jodi](#animated-poses-for-jodi-bpi_altuiposes). `Save Pose` puts it on the Poses page, `Play Pose` plays it.

**Does my mod have to do anything for presets?** No. AltUI reads the values with your Get functions and applies a
preset through your `On AltUI … Changed` events - the same calls the panel makes.

**A label shows the text of another mod** (or another mod shows yours). Both mods have a row of the same name in
the same AltUI table, imported from JSON or CSV, so the two texts share one ID and the one loaded last wins. Rename
your rows with a prefix of your own - see [Row names](#row-names-start-them-with-your-mods-name). Mods built with
AltUI's own generator (BPGen) since 2026-11-15 give every table its own IDs and are not affected.

**My entry is shown, but greyed out.** The actor of the entry's `Actor` class is not in the level - check that the
Blueprint Loader is installed and your loader row names that class.
