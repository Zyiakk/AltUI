# AltUI – wardrobe & appearance panel

Full description of the [Steam Workshop item](https://steamcommunity.com/sharedfiles/filedetails/?id=3802875867) – the workshop page itself shows a short version.

This description in other languages: [DE](https://github.com/Zyiakk/AltUI/blob/main/docs/description.de.md) · [ZH](https://github.com/Zyiakk/AltUI/blob/main/docs/description.zh.md) · [RU](https://github.com/Zyiakk/AltUI/blob/main/docs/description.ru.md) · [ES](https://github.com/Zyiakk/AltUI/blob/main/docs/description.es.md) · [PL](https://github.com/Zyiakk/AltUI/blob/main/docs/description.pl.md) · [FR](https://github.com/Zyiakk/AltUI/blob/main/docs/description.fr.md)

The vanilla wardrobe gives every mod author their own tab, so with a few clothing mods installed the same kind of item is scattered across a dozen tabs and there is no way to search. AltUI sorts every item from the game and from all installed mods into **one list per slot** (tops, skirts, shoes, …), with search, filters, favourites and hiding – and puts hair, makeup, body and outfits into the same panel. It opens anywhere in a level with **B**; no trips to the wardrobe or the mirror.

Also on [Nexus Mods](https://www.nexusmods.com/thekillingantidote/mods/988) (both files in one archive). Same mod – pick one source, not both.

> ⚠️ **Warning:** Made for game version 0.6.x. A game update that changes the clothes / makeup tables or the camera manager may break the mod. AltUI checks the game's tables at start and warns before it touches anything if they have changed.

## ⚠ Installation – read this first

Subscribing installs the mod itself, **AltUI.pak**. One more file has to start it, and the workshop cannot place that one for you, because it goes into a folder of the game the workshop does not touch. Without it, **B does nothing**. Two ways to do it – pick one, both together work as well.

**1. With the Blueprint Loader (AltUI replaces nothing of the game)**

1. Subscribe to this item.
2. Get **TKA_BlueprintLoader.pak** from https://www.nexusmods.com/thekillingantidote/mods/994
3. Copy it to
   `Steam\steamapps\common\TheKillingAntidote\TheKillingAntidote\Content\Paks\~mods\`
   Create the folder **~mods** if it does not exist (the name starts with a tilde). The game folder name appears twice in the path – that is correct.
4. Start the game, press B in a level.

AltUI carries a table the loader reads, and the loader starts the panel from it. The same loader starts every other mod that ships such a table, so this is the way to go if you use more than one of them.

**Upgrading from an older AltUI: if an AltUI_Hook_P.pak is still in ~mods, delete it. The hook claims the camera manager class for itself, and one from before 1.5.0 does not start the loader - the panel would open without the view moving aside, and mods built for the loader would stay dead.**

**2. With the hook pak (one file, from the AltUI release)**

1. Subscribe to this item.
2. Download **AltUI_Hook_P.pak**: https://github.com/Zyiakk/AltUI/releases/latest/download/AltUI_Hook_P.pak
3. Copy it into the same *~mods* folder as above.
4. Start the game, press B in a level.

The hook replaces *TKA_PlayerCameraManager* and starts the panel from there. Any mod that replaces the same blueprint conflicts with it – the Blueprint Loader is one of them, and that pair is the exception: with both installed the hook wins the class and starts the mods built for the loader itself, with a loader of its own that reads the same tables but loads in the background. The game no longer stands still while every installed mod is searched; in return these mods appear a moment after a level or the main menu has loaded instead of at once. Keep the Blueprint Loader installed – those mods are built on it. If you want them to load at once, use the Blueprint Loader without the hook.

**“I subscribed but B does nothing”** → nothing has started the panel: either the second file is missing, or it sits in *Mods* or in the workshop folder instead of *Content\Paks\~mods*.

## What it does

* **Quick menu** – hold **4** (changeable) and a wheel opens with what you use most: free camera, photo mode, a saved outfit, look, face or preset, a favourite pose, a tab, and actions of other mods. Up to 32 items, picked and sorted in the Actions tab; let go on one to run it. A right click on a tile, a tab or a mod's entry puts it into the wheel or takes it out. It also has slow motion, stop time, hide Jodi and orders for followers. Any item can also get a key of its own (Own keys).
* **Clothes** – every item of the game and of your mods, one list per slot, with search, filters, favourites and hiding. Damage slider in the context menu; a colour per material slot, jewellery included, kept per save game. Drawers: your own collections of pieces, as tabs above the list. “Keep on” keeps a piece you put on through looks and outfits. Material swap: right click a worn piece › “Material…” puts the material of any other piece (also from mods) on one of its slots – kept per save, and it goes along with looks, outfits and shared files. See-through: right click a worn piece › “See-through” lets the skin show through the fabric while the pattern stays (a slider up to 95 %), “Keep pattern opaque” keeps prints and patches solid; for the whole piece or per material slot, and it goes along with looks, outfits and shared files. “Slot ›” moves a piece to another slot – say a jacket a mod sorted in as a shirt – and “Also wear it in this slot” makes it worn there too; such moves can be shared as a script. On request clothing damage persists between levels. Drawers and group chips can be switched off (Options › Groups).
* **Outfits · Looks** – the game's presets with names, and complete looks (clothes with colours, hair, makeup, eyes, skin, body, face) saved with an in-game photo – from the front, or from wherever you fly the free camera. A look can be spawned as a follower, an NPC, an enemy or a ragdoll. "Clean copy" leaves out what is no longer installed. An outfit saved in AltUI keeps the colours of every colour slot. Looks, outfits, faces and presets can be shared as a text to copy and paste. On request a look keeps the damage of its pieces and puts it back on.
* **Backpack · Coiffure · Appearance** – what Jodi wears and carries; hairstyles and hair colours; skin, makeup and eyes, each tintable. Favourite hairstyles at the top. Mutation: Jodi's mutated look from the story in parts – skin colour, glowing veins, veins, eyes – or the story's look in full. Hairstyle search by name, mod or pak file. “Clean Jodi” takes the blood off her, “Dry Jodi” dries her skin and hair – also from the quick menu or an own key.
* **Inventory** – Jodi's items and the Hyper Storage Box one under the other: a click moves an item, right click uses, inspects, discards or unloads it; everything goes through the game's own functions. Optional: an “All items” catalogue. A slider picks any amount of a stack; before very many objects would land on the ground, a warning asks first. The game's Invisible Hand is in the catalogue: in the backpack it brings items near Jodi to her; under Options it can get its own range and take more items per round. “Always auto-equip” on an item puts it back into the backpack, up to the marked amount, after every level load. A marked gun comes back with the attachments it had when marked.
* **Body Shape** – breast / waist sliders, a switcher for converted body mods, bone-scale sliders per body. For breast and glutes: jiggle, angle and hip width. Presets per body, with a photo.
* **Face** – Jodi's expression, gaze and mouth as sliders; the face holds in poses and while dancing; saved faces with a photo, their values under “View content”. “Eyes closed” on converted bodies.
* **Weapons** – model, skin and shot sound per weapon, melee weapons included, side by side from every weapon mod, with a rendered picture on each tile; a click on a sound plays it. Accessories per slot (sights, barrel, grip, magazine) from the backpack or the storage box. A model mod's own versions of the game's paints come along with it.
* **Poses** – every action animation of the game and of pose mods, sorted into standing, sitting and lying. "Repeat poses" for poses that end by themselves. Custom poses: a pose you give a Jodi copy in the Ragdolls tab can be played on Jodi herself (Posture › Custom; needs a converted body) and shared like looks. Playlists play poses one after another, round and round, each for a time you set. A pose's sound can be muted.
* **Mods** – the settings of other mods that register there: toggles, sliders, numbers, choices, colours, text fields, info lines, keys and buttons; numbers can be typed in. Presets per page: the settings saved with a photo, applied with a click, and per value you choose what a preset applies; into the quick menu or onto an own key. Mods can ship presets of their own; those can be hidden. Only shown when such a mod is installed. Mods can split their page into tabs and foldable sections. A page can have a search box over all its tabs and a fixed head that stays while the rest scrolls.
* **Options** – sorted into categories you pick from a list on the left: panel key, language, colours (schemes can be saved under a name), a tab bar with icons, text or both, and tile sizes, set separately for outfits and looks. Several pieces can share a slot (knee socks over tights). Tabs you do not need can be switched off. A free camera without collision and at any distance; "No notices" hides AltUI's and the game's notices. A camera light (round button beside the panel) brightens what the camera sees, with colour and brightness.
* **Theme** – colours with their opacity, a background picture behind the panel (fill, fit, stretch or tile, aligned, with hue, sepia and invert, its own opacity) and a picture for tiles and tabs with rounded corners; AltUI's own pictures – off-white card stocks among them – or your own; themes saved under a name keep it all. Previews on the picture chips if you like.
* **Actions** – the quick menu's settings, out of Options: the items in the wheel, own keys, and every item by group, with a search.
* **Manage** – your own display names for mods, groups and items. As in Clothes, chips filter the list by mod or group, and a search field narrows down the chips. Usage: which mods are in use and where (outfits, looks, followers, favourites …) and which are not – to see what can go. Share: everything you saved on one page, the ticked entries exported as one text; on import AltUI first lists the mods that are missing.
* **Ragdolls** – copies of Jodi, zombies and people as figures with physics: place them, pose them joint by joint, freeze them or let them fall; poses per kind of figure and whole scenes per level are saved. While you drag, a right click pins a part in the air, like the physics gun; joint spheres show where a figure can be grabbed. A ragdolls mode moves them without the panel. The mercenary too, rifle in hand. A limb below a movable joint turns with a right drag. Fingers and eyes: pose the finger joints, aim the eyes, open and close the lids, hand poses per hand. Ragdolls can be made attackable for zombies. Rotation rings: a left drag on one of three coloured rings turns a limb about that one axis.
* **Followers** – looks become followers that walk and fight with Jodi, or NPCs that stay where they are: orders, items and guns to hand over, clothes that take damage like those of the game's own NPCs. Kept in a save file of their own, never in the game's save. Each figure wears the make-up of its look and has a voice. "All followers: come to me" from the quick menu. Infinite ammo per figure; Jason from the story joins as a follower with his Glock. An “Attackable” switch decides whether zombies go for a figure. The quick menu puts the figure you look at into one of your favourite poses. “Restore outfit (no sewing kit)” dresses a figure in its look's outfit again, every piece as new, torn-off ones included. Vehicles of other mods: chosen per follower in the gear menu (“Vehicle ›”); when Jodi gets into a vehicle her followers call theirs, follow her and land when she gets out.
* **Enemies** – hostile zombies of every kind spawned in front of Jodi: count, distance and behaviour (hunt, lurk or passive); remove, kill, all passive / active, one row per living enemy with its own links. A look can be spawned as an enemy too: it wears the look and hunts Jodi and her followers with a pistol. Other mods can add their own enemies as tiles.
* **Codex** – the AltUI manual in all seven languages, the game's encyclopedia and the code locks of the current level, each code hidden until you click it.
* **TV** – in Jodi's office the TV's videos as a list: “Play” starts a video, the one playing is highlighted, switch the TV on or off; your own .mp4 files in `Videos/TV/` show up too. Video playlists in a sidebar, through which the TV runs by itself; skip back and on, “Repeat title” and a volume slider up to 200 %.
* **Navigation** – the beds of the level where Jodi can save, nearest first: teleport next to one, and followers come along. Fly / Land, with a speed slider; also in the quick menu. A map of the level, made from pictures taken from above while Jodi walks, per floor: zoom, drag, click a spot to teleport there; markers for beds, vending machines, followers, people and zombies with a legend; three styles, fullscreen, and a minimap in a corner of the screen (square or round). The map is off until you switch it on (“Turn on the map” in the Navigation tab, or Options › Map), because it needs extra video memory. The minimap hides itself in the free camera, photo mode and ragdolls mode (can be switched off).
* **Objects** – models of the game, weapons and props from mods into the world, with pictures AltUI takes itself: slide, turn, lift and scale them, with or without physics; positions per model and whole scenes per level are saved. Rotation rings turn an object about one axis at a time.
* **Movement** – Jodi's own walk and run speed (50–200 %), under Options. Slow motion with its own speed. How Jodi stands: six more idle animations of the game, idle mods, or a pose as idle. Walk and run mods (converted with walkpak.pyz) as chips next to the built-in walk and run styles.
* Undo / redo (5 steps), tooltips showing which mod an item comes from.

Languages: English, German, Chinese, Russian, Spanish, Polish, French (auto-detected, switchable in Options).

## Controls

* **B** – open / close (changeable in Options). **Esc** closes.
* **4** – hold for the quick menu (changeable in Options); let go on an item to run it, or in the middle to do nothing.
* **B in the main menu** – a small menu for the menu scenes, the loading scene, the next camera and hiding the game's menu.
* Left click – select / wear / apply. Right click – context menu. Mouse wheel – scroll.
* **Mouse wheel while playing** (panel closed) – the camera closer or further away; “Camera height (wheel)” in the quick menu moves it up or down instead.

## Body mods

Body replacer paks all overwrite the same game file, so only one can be active. A small converter turns a replacer into a regular mod pak that keeps the mesh under its own path; any number of converted bodies can be installed side by side and appear as chips in the Body Shape tab.

Guide (Windows, Linux): [BODY_MODS.md](https://github.com/Zyiakk/AltUI/blob/main/BODY_MODS.md) · bodypak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/bodypak.pyz

## Idle mods

Idle mods replace Jodi's standing animation, so only one can be active. **idlepak.pyz** (in the release; Python 3.8+, no packages) turns such a replacer into its own mod pak: the game's idle stays, and the mod becomes one more choice under Options › Movement › Standing. AltUI must be installed – the converter builds the new pak partly from AltUI.pak.

```
python idlepak.pyz SomeIdleReplacer.pak --name SomeIdle --title "Some idle"
```

Copy the resulting IdleAltUI_SomeIdle.pak to TheKillingAntidote\Mods\ and remove the original replacer.

idlepak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/idlepak.pyz · Details: [README](https://github.com/Zyiakk/AltUI#idle-mods)

## Walk / run mods

Walk mods replace Jodi's walk or run animation, so only one can be active. **walkpak.pyz** (in the release; Python 3.8+, no packages) turns such a replacer into its own mod pak: the game's walk stays, and the mod becomes a chip under Options › Movement › Walk style (and Run style, if it brings a run). Like idlepak it needs AltUI installed.

```
python walkpak.pyz SomeWalkReplacer.pak --name Strut --title "Strut"
```

Copy the resulting WalkAltUI_Strut.pak to TheKillingAntidote\Mods\.

walkpak.pyz: https://github.com/Zyiakk/AltUI/releases/latest/download/walkpak.pyz · Details: [README](https://github.com/Zyiakk/AltUI#walk--run-mods)

## Mod updates and the second file

Whatever starts the panel is deliberately kept apart from the panel itself: everything the mod does lives in the workshop pak. So when this item updates through Steam, the file you put into *~mods* **normally keeps working – no need to touch it**.

The Blueprint Loader itself needs nothing: it is its own mod and updates on its own page. An AltUI_Hook_P.pak from before 1.5.0 must not stay in ~mods (see the note under Installation): delete it or replace it with the current one.

**Using the hook without the Blueprint Loader:** Since 1.8.0 AltUI also puts your look on Jodi in the main menu and on the loading screen. With the hook alone that needs the current AltUI_Hook_P.pak – replace an older one to get it; in levels the older one keeps working. With the Blueprint Loader, AltUI.pak does it by itself.

No game assets are included; everything in the pak is generated.

## What each combination does

* **AltUI.pak alone** – nothing starts the panel – B does nothing.
* **AltUI.pak + Blueprint Loader** – the loader reads AltUI’s table and starts the panel. AltUI itself replaces nothing of the game; the loader replaces the game’s camera manager class, which is how it works.
* **AltUI.pak + AltUI_Hook_P.pak** – the hook replaces the game’s camera manager and starts the panel.
* **AltUI.pak + both** – fine, and nothing is lost. Both replace the same game class, so only one of the two paks wins it – and whichever it is, AltUI starts: through the loader’s table, or through the hook, which then also starts the mods built for the loader – in the background, so they appear a moment after loading.
* **The hook or the loader without AltUI.pak** – nothing – the mod itself is missing.

## What it cannot do

Two limits worth knowing:

* **Make-up takes a tint, not a new colour.** The colour is multiplied onto the drawing that is already there, so a pale or neutral one takes it almost fully while a dark one can only be darkened or shifted. White means “unchanged”, not white make-up.
* **A converted body can show parts of itself through tight clothes.** The game presses those flat with morph targets that sit on the body mesh, and a body whose mesh brings none has nothing to press with. That is the body, not the conversion: the converter keeps whatever the original has, and where the original has none, nothing can add them.

## Source & issues

https://github.com/Zyiakk/AltUI – source code (MIT), all downloads, bug reports.
