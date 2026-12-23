# `AltUIMod_Example` - settings in AltUI's Mods tab

A complete, working mod that puts its settings into AltUI's **Mods** tab. It is a
lamp in front of Jodi, and the Mods tab shows one entry, **"Example lamp"**, with a header and one field of every other kind:

| Field | Type | What it does |
|---|---|---|
| Now | info | shows the lamp's state and the note, updated live |
| Light | toggle | switches the lamp on and off |
| Key for on/off | key, L at first | the key that switches the lamp in the game (with the panel closed); right click: none |
| Brightness | slider, 0 to 20000 in steps of 500 | its intensity; greyed out while the light is off (`Get AltUI Greyed`) |
| Height (cm) | number, -100 to 200 in steps of 10 | how high it hangs in front of her |
| Colour | choice: Warm, Cold, Red, Custom | its colour |
| Custom colour | colour, AltUI's palette | the colour for "Custom" - picking one switches the choice to it |
| Note | text | any text; the info line shows it |
| UMP45 skin | weapon skin | the skins of the UMP45 as a row of pictures ("Original" and each skin row's icon); AltUI keeps the choice itself, the same one as in the Weapons tab, so the lamp does nothing with it |
| Back to the defaults | button | everything back as it was |

The page also has a **search box** at its top (a `Search` row) and a **fixed head** (a `Pin` row right before the first
tab): the lamp's heading, "Now", "Light" and the tab row stay in place while the rest of the page scrolls. Both are rows
of `AltUI_Fields` without a value; `MOD_UI.md` describes them under "A fixed head and a search box".

It also brings one action for AltUI's **quick menu** (`AltUI_Actions`): **"Lamp: next colour"**, with an icon of its
own, steps through the colours. Tick it under *Options › Quick menu*, next to "Example lamp › Light" and "Example
lamp › Back to the defaults", which the quick menu offers by itself because they are a toggle and a button.

A second entry, **"Example prints"**, shows two newer kinds of page in one: **settings per figure** and a **picture
field**. Above its fields the row "Settings for" offers Jodi and each of AltUI's followers (it appears once there is at least
one follower); each figure has her own picture and tint:

| Field | Type | What it does |
|---|---|---|
| Now | info | whose page it is and which picture she has |
| Print | picture | the built-in picture (the quick menu icon) or one of your own: `Print_1.png` … `Print_30.png` (or `.jpg` / `.jpeg`) in `Saved/SaveGames/AltUIMod_Example/Prints/` |
| Tint | colour | a colour per figure |

The actor implements `BPI_AltUIModFigure` besides `BPI_AltUIMod`: AltUI tells it the chosen figure (`On AltUI Figure`) before
it reads the values, and the actor keeps picture and tint per figure id in two maps, saved with the lamp. The example only
shows the values; a real mod would load the picture (`Import File as Texture 2D`) and use it.

And it ships two **presets** (`AltUI_Presets`): **"Warm"** (light on, brightness 6000, warm colour) and **"Cold"**
(light on, brightness 12000, cold colour). They show as tiles above the fields, before the player's own presets - "+"
saves the lamp's current settings as one more. Keys, buttons and the info line are never part of a preset.

## Try it

1. Install the [Blueprint Loader](https://www.nexusmods.com/thekillingantidote/mods/994) - it starts the lamp's actor.
2. Copy `AltUIMod_Example.pak` into `TheKillingAntidote/Mods/`.
3. Start a level, open AltUI: a tab **Mods** appears. Pick "Example lamp" and use the fields.

The lamp keeps its settings across level loads in a save file of its own (`AltUIMod_Example.sav`): AltUI only shows
the values and reports changes, the mod holds and saves them. Remove the pak to get rid of it; it changes no game file.
Without AltUI the lamp still shines, it just has no settings.

## Build your own from it

The nine files under `editor/` are the uncooked assets; [MOD_UI.md](../../MOD_UI.md) explains each of them and the
rules. They refer to each other by their full path - the actor to its save game, the tables and the loader row to the
actor - and that path is `/Game/Mod/AltUIMod_Example/`. Copied into a folder with any other name, those references
point at nothing: the blueprint shows broken nodes, does not compile, and the project does not cook. So:

1. Copy the nine files into your project at exactly `Content/Mod/AltUIMod_Example/` - that folder name, no other.
2. Copy `S_AltUIModEntry.uasset`, `S_AltUIModField.uasset`, `S_AltUIModAction.uasset`, `S_AltUIModPreset.uasset`,
   `BPI_AltUIMod.uasset` and `BPI_AltUIModFigure.uasset` from [`uassets/`](../../uassets/) into `Content/Mod/AltUI/`, again
   at exactly that path. Do not ship those in your pak.
3. The loader row needs the Blueprint Loader's `BlueprintToLoad_Struct` at `Content/Mod/TKA_BlueprintLoader/`, and
   `TKA_Mod_Table` needs the game's `DLC_Struct` at `Content/Project/Tables/` - both are in any project that already
   builds mods for the Blueprint Loader.
4. Start the editor. Everything opens and compiles; you can cook the example as it is.
5. To make it yours, rename in the editor's **Content Browser**, never in the file manager: rename the folder
   `AltUIMod_Example` to your mod's name (the pak's name without `.pak`), and the assets as you like. The editor
   rewrites every reference. Then right-click the folder and choose *Fix Up Redirectors in Folder*, so no redirector
   pointing to the old name is left behind.
