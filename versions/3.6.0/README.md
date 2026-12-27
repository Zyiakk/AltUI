# AltUI

An alternative wardrobe and appearance UI for *The Killing Antidote* (game version 0.6.x), usable next to the game's own wardrobe and mirror. The vanilla wardrobe gives every mod author their own tab, so with a few clothing mods installed the same kind of item is scattered across a dozen tabs and there is no way to search. AltUI sorts every item from the game and from all installed mods into **one list per slot** (tops, skirts, shoes, …), with search, filters, favourites and hiding – and puts hair, makeup, body and outfits into the same panel. It opens anywhere in a level with **B**; no trips to the wardrobe or the mirror. Next to that: an Inventory tab for Jodi's backpack and the Hyper Storage Box, followers and NPCs made from your looks, ragdolls to place and pose (copies of Jodi, zombies, people), a teleport to the save beds of the level, an Objects tab that puts models of the game and of mods into the world, a Codex with the manual, the game's encyclopedia and the code locks of the level, a TV tab that plays the videos of the TV in Jodi's office with a click, Jodi's own walk and run speed, slow motion, and per weapon a model, a skin, a shot sound and its accessories. Hold **4** for the quick menu: a wheel of what you use most – poses, outfits, looks, slow motion, orders for followers – one flick away without opening the panel.

![Quick menu – hold 4 for a wheel of what you use most](versions/2.0.0/screenshots/01-quick-menu.jpg)

## Installation

`AltUI.pak` holds the whole mod, and one more file has to start it: either the **Blueprint Loader**, a small separate mod that starts any mod built for it, or AltUI's own **hook pak**. Pick one; both together work as well. Files come from the [latest release](../../releases) (also on [Nexus Mods](https://www.nexusmods.com/thekillingantidote/mods/988) and the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3802875867)); paths are relative to the game installation, e.g. `Steam/steamapps/common/TheKillingAntidote/`.

**With the Blueprint Loader** – AltUI replaces nothing of the game:

| File | Where it comes from | Copy to |
|---|---|---|
| `TKA_BlueprintLoader.pak` | [Blueprint Loader](https://www.nexusmods.com/thekillingantidote/mods/994) | `TheKillingAntidote/Content/Paks/~mods/` (create the folder; the name starts with a tilde) |
| `AltUI.pak` | AltUI release | `TheKillingAntidote/Mods/` |

`AltUI.pak` carries a table the loader reads, so the loader starts the panel. The same loader starts every other mod that ships such a table, which is why this is the way to go if you use more than one mod of that kind.

**Upgrading from an older AltUI: if an `AltUI_Hook_P.pak` is still in `~mods/`, delete it.** The hook claims the camera
manager class for itself, and one from before 1.5.0 does not start the loader – the panel would open without the view moving
aside, and mods built for the loader would stay dead.

**With the hook pak** – no second mod to install:

| File | Copy to |
|---|---|
| `AltUI.pak` | `TheKillingAntidote/Mods/` |
| `AltUI_Hook_P.pak` | `TheKillingAntidote/Content/Paks/~mods/` (create the folder; the name starts with a tilde) |

The hook replaces the game's `TKA_PlayerCameraManager` blueprint and starts the panel from there. Any mod that replaces the same blueprint conflicts with it – the Blueprint Loader is one of them, and that pair is the exception: with both installed the hook wins the class and starts the mods built for the loader itself, with a loader of its own that reads the same tables but loads in the background. The game no longer stands still while every installed mod is searched; in return these mods appear a moment after a level or the main menu has loaded instead of at once. Keep the Blueprint Loader installed – those mods are built on it. If you want them to load at once, use the Blueprint Loader without the hook.

**What each combination does**

| Installed | What happens |
|---|---|
| `AltUI.pak` alone | nothing starts the panel – **B does nothing** |
| `AltUI.pak` + Blueprint Loader | the loader reads AltUI's table and starts the panel; AltUI replaces nothing of the game (the loader replaces the camera manager class, which is how it works) |
| `AltUI.pak` + `AltUI_Hook_P.pak` | the hook replaces the game's camera manager and starts the panel |
| `AltUI.pak` + both | fine, and nothing is lost. Both replace the same game class, so only one of the two paks wins it – and whichever it is, AltUI starts: through the loader's table, or through the hook, which then also starts the mods built for the loader – in the background, so they appear a moment after loading |
| the hook or the loader without `AltUI.pak` | nothing – the mod itself is missing |

Either way: start the game, press **B** in a level.

The camera framing beside the open panel does not depend on the hook any more. It attaches to whichever camera manager the level has, the game's included.

If you use the hook, it rarely changes: it only starts the panel, everything else is in `AltUI.pak`. A mod update therefore normally does not need a new hook file – each changelog entry says whether it does. A new hook is only needed when the changelog says so or when a game update replaces the player camera manager. An old hook file must not simply stay behind: it is the one that claims the camera manager class, so it decides what happens – with an outdated one the panel may open without the view moving aside, and a hook from before 1.5.0 does not start the Blueprint Loader, so every mod built for the loader stays dead. Switching to the loader therefore means deleting `AltUI_Hook_P.pak` from `~mods/` or replacing it with the current one.

**After a game update.** AltUI uses functions and tables of the game. When the game changes them, AltUI can stop working or, in the worst case, make the game crash – and so can the file that starts it: the hook and the Blueprint Loader both replace the game's `TKA_PlayerCameraManager` class, so after an update that changes this class, an old file puts the previous version of it back. Two things help:

* When AltUI starts in the main menu, it compares a few tables of the game with the version it was built for. If they differ, it shows a warning before it touches anything of the game: *Go on anyway* starts AltUI (and does not ask again for this game version), *AltUI off for now* leaves the game alone; the next level asks again. An old-style mod that replaces one of the game's own tables (clothes, items, weapon parts) can trigger the warning as well; then going on is fine.
* If the game behaves oddly after an update, remove `AltUI.pak` and the hook first and check whether a newer AltUI is out.

**Uninstall:** delete the files you copied – `TheKillingAntidote/Mods/AltUI.pak`, and `TheKillingAntidote/Content/Paks/~mods/AltUI_Hook_P.pak` if you use the hook (the Blueprint Loader only if no other mod needs it). AltUI keeps its own data in the game's save folder, on Windows `%LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames\`. To remove everything, delete these there too:

| File or folder | Content |
|---|---|
| `AltUI.sav` | settings and choices |
| `AltUI_Looks.sav` | saved looks |
| `AltUI_Faces.sav` | saved faces |
| `AltUI_Names.sav` | your own names |
| `AltUI_Ragdolls.sav` | ragdoll scenes and poses |
| `AltUI_Poses.sav` | custom poses (ragdoll poses taken over for Jodi) |
| `AltUI_Followers.sav` | followers and NPCs made from looks |
| `AltUI/` | photos of looks, faces and appearance presets |
| `WeaponIcons/` | weapon tile pictures |

Nothing else is touched – clothes, outfits, makeup and hair are written through the game's own save files. AltUI's slot colours belong to the save game as well: they are kept among the game's clothing colours as extra entries starting with `AltUI#`, which the game itself ignores.

## What it does

The panel has one tab per topic. Tabs you do not use can be switched off under *Options › Tabs*.

### Clothes

* Every piece the game and your mods know, in one list per slot.
* Chips per mod and group; the chip row folds.
* Search, also by mod and group name.
* Filters: only owned, only favourites, only vanilla and only worn.
* Favourites, and hiding pieces you never want to see.
* "Keep on": pieces you put on yourself stay on through looks and outfits.
* Colour through the game's palette, with a `#RRGGBB` field below it; colour reset per piece.
* Every piece that can take a colour gets one, jewellery included – and one colour per material slot, so a dress can
  wear one colour on the fabric and another on the trim.
* Slot colours are kept per save game.
* **Material swap:** right click a worn piece › "Material…" puts the material of any other piece (also from mods, also
  pieces Jodi does not own) on one of its slots – pick the slot at the top, click a piece to unfold its materials, click one
  to put it on at once. "✕" on a slot or "Reset material" brings the original back, Undo works. Swaps are kept per save
  and go along with looks, outfits, shared files, followers and "look as enemy"; a swapped material can still be coloured.
  Prints and logos sit where the other piece had them, so plain fabrics, leather or metal work best.
* **See-through:** right click a worn piece › "See-through" lets the skin show through the fabric while the pattern stays;
  a slider sets how much (up to 95 %). "Keep pattern opaque" keeps prints and patches solid and makes only the fabric
  see-through (pieces with a colour mask). "Material…" has the same row per slot. Works with pieces on the game's
  clothing shader; see-through parts show no damage. Kept per save, in looks, outfits, shared files and for followers.
* Into the backpack and out of it.
* Right click: only this group, view the mod's content and a damage slider (0–100 %).
* **Mark as owned:** right click on a piece Jodi does not own yet › "Mark as owned" puts it into the game's wardrobe for good
  (also at the mirror); the game cannot take it out again. The same on a hairstyle in Coiffure.
* **Random outfit** (bottom right): one random piece per slot out of what the slot shows (drawer, hidden pieces and "not
  owned items" respected), AltUI's colours kept; Undo brings back what she wore. Right click opens a table with "Undress"
  and "Dress" per slot – keep the shoes, never add a coat; the choice is saved.
* **Drawers:** your own collections of clothes in a bar above the list ("Default" = everything, "+" = a new one). A drawer shows
  the same page with only its pieces; right click on a piece › "Drawer ›" puts it in or takes it out, a piece can be in any
  number of drawers. Drawers can be renamed, moved and deleted (`AltUI_Drawers.sav`).
* **Another slot for a piece:** right click on a piece › "Slot ›" moves it to another slot (a jacket a mod sorted in as a
  shirt, say); "Also wear it in this slot" makes it worn there too, "Original slot" brings it back (`AltUI_SlotOverrides.sav`).
* **Scripts:** a text that starts with `altui script 1` is a small script, one command per line, that AltUI runs once –
  `clothSlotMove <piece> <slot> [worn]` moves a piece to another slot, `clothSlotReset <piece>` brings it back. Paste it
  into "Import…": "Check" shows what it would change, which mods are missing and which lines are faulty. Manage › Share
  exports the pieces you moved as such a script ("Export as script…") and as its reverse – so the tidying of a clothes
  pack can be shared. All commands: [SCRIPTS.md](SCRIPTS.md).

### Outfits

* The game's outfit presets, with names; right click renames.
* Right click → "Update with what she wears": name, place, quick menu entry and own key stay, the colours are the ones she
  wears now.
* Your own order: right click moves an outfit left, right, to the start or to the end.
* An outfit saved in AltUI keeps the colour of every colour slot of its pieces; the game itself keeps one colour per
  piece, so an outfit saved at the mirror has only that one.
* Share: right click → "Export (share)…" gives the outfit as text to copy; "Import…" reads such a text back (see Looks).

### Looks

* A complete look: clothes with their colours, hairstyle and hair colour, make-up, eyes, skin, body sliders, body mod and
  face.
* Saved with a full-body photo from the game, taken from the front or with the free camera, from wherever you fly it.
* Apply, update, rename and delete; "View content" lists what a look holds. Putting a look on changes only the colours of
  the pieces it puts on and of its make-up; colours you gave other pieces stay.
* Your own order: right click moves a look left, right, to the start or to the end.
* "Sort: …" (bottom right): own order, name, created or changed, each way round; a look's tooltip shows when it was created
  and last changed. "Update (keep photo)" saves the current state and keeps the photo – also for make-up presets, mod
  presets, faces and body presets.
* Options › General, "Looks keep the damage of their pieces": looks saved with it also keep how damaged each worn piece
  is and set that damage again when worn (the game keeps damage per piece).
* Options › General, "Clothing damage persists between levels": a new level starts with the damage the pieces had last,
  and the main menu's figure shows the damage of what she wears.
* Spawn a look as a ragdoll, a follower, an NPC or an enemy.
* "Clean copy (without missing parts)": for a look that holds pieces of a mod no longer installed, a new look without
  them, right after the original, with the same photo. The original and later saves keep such entries.
* Share looks as text: right click → "Export (share)…", copy it and send it; "Import…" (bottom right) pastes one, "Check" shows
  which mods it needs that you do not have, then import everything or without the missing pieces. Photos are not shared.

### Backpack

* What Jodi wears and carries: wear, take off, repair, back to the wardrobe and tidy up.

### Inventory

* Jodi's items and the **Hyper Storage Box**, one list under the other.
* The game's item groups as chips; the weight with a bar.
* A click moves one item into the box or out of it.
* Right click: half or all, use, inspect, discard, quick slot, unload ammo and accessories.
* "Always auto-equip" (right click, also in the catalogue): after every level load the item is put into the backpack,
  made anew, up to the amount the tile had when marked; nothing is taken away. Marked tiles have a gold loop arrow and frame.
  A marked gun comes back as it was when marked, with its attachments and a full magazine; carried with other attachments at a
  level load, it is set back to them. Everything comes new, nothing is used from the backpack or the box. For a new setup, unmark
  and mark it again. "Refill marked items in story mode too" (Options › General, on by default) switches it off on story levels.
* A stack's menu ends with an amount: a slider and a number field, then one entry per target with that number.
* "Discard all" asks first when it would put 100 or more objects on the ground – that many objects with physics at once
  can crash the game: cancel, destroy instead, or drop anyway.
* Everything runs through the game's own functions, so the game's rules stay.
* Each list can be folded or given the full height.
* On maps where the game never saves the backpack, the tab says so.
* Optional, off by default (*Options › General*): an "All items" catalogue with every item of the game, into the backpack
  or the box.
* "Collectibles" in the catalogue holds the game's **Invisible Hand**: while it is in the backpack it brings items near
  Jodi to her, one after another – faster with more hands. Backpack and box list collectibles too, so you see how many
  hands she carries; "+1 Invisible Hand" is also a quick menu entry.

### Coiffure

* All hairstyles and the hair colour.
* 14 natural hair colours as presets; factory reset.
* Favourite hairstyles at the top (right click, "Add to favourites").
* A hairstyle not owned yet: right click › "Mark as owned" unlocks it in the game for good.
* Search for hairstyles (name, identifier, mod, pak file).

### Poses

* Every action animation the game and your pose mods know – the list behind the "rhythm" app on Jodi's phone.
* One tile per pose with its title; a speaker marks poses with a sound.
* Chips per mod, search, favourites and hiding.
* A click plays the pose; a second click or "Stop pose" stops it.
* "Use as idle" in a pose's menu: the pose starts after 1.5 s of standing still and ends when Jodi moves.
* "Repeat poses" in the status bar: a pose that ends by itself starts again – many pose mods repeat theirs anyway.
* Playlists: the sidebar lists your playlists ("+ New" makes one); right click a pose › "Playlist ›" puts it in or takes
  it out. "Play playlist" plays the poses of a playlist one after another, round and round; "Change after" sets how long
  each one stays.
* "Mute sound" in the menu of a pose with a sound: it plays without its sound, the speaker on the tile is crossed out.
* Custom poses: a pose you gave a Jodi copy in the Ragdolls tab ("use for Jodi" in its row, or in the menu of a saved pose
  chip) plays on Jodi herself from the sidebar entry Posture › Custom of the Poses tab – with fingers, lids and gaze. It ends with the use key, the jump key,
  the weapon or flashlight key, "Stop pose" or another pose. Needs a body converted for AltUI. Custom poses can be shared as text like looks.
* Animated custom poses (frames, loop, props in Jodi's hand) play in game time, so slow motion and time stop slow them; the tile shows a
  small mark and the length. They are shared as text like still ones.
* An animated pose can bring a partner: a zombie that plays its own part of the recording beside Jodi, in step with her, and
  is gone with the pose. It is no enemy (no attack, no hits, not counted in the Enemies tab); right click on the tile switches it
  on or off.
* Record your own: the menu button (three lines) at the bottom right of the status bar › "Start recording" records what Jodi
  does for the length set there (1–60 s, also with the panel closed) and saves it as an animated custom pose; "Start recording
  with zombie" takes the nearest living zombie along as the partner; "Stop recording" ends it early. Also in the quick menu.
* "Measure all" (in the same menu) sorts every pose by stance and shows which one it is measuring.

### Weapons

* One entry per weapon, melee weapons included; it counts the models and skins available for it.
* For each weapon a model, a skin and a shot sound, chosen separately:
  * models: the game's own and those from mods;
  * skins: the game's gun paints (no spray can needed) and every installed skin mod; a model mod's own versions of the
    gun paints too, next to the game's, while that model is chosen;
  * shot sounds: the weapon's own and every installed sound made for it. A click plays it; a mounted suppressor with a
    sound of its own still wins.
* Chips filter by mod.
* The choice is remembered and applied again when the weapon is picked up or taken out of the storage box.
* *Weapon accessories*: one row per slot the weapon takes (sights, barrel, grip, magazine), with parts from the backpack
  or the storage box.
* "Show item pictures" shows the item's or the mod's own picture on the tiles instead of the rendered one. A skin that
  brings its own picture always shows it, and so does a weapon added by a mod on its "Original" tiles – no photo for them.
* A changed skin also reaches the weapons your followers carry at once.
* Weapon mods are converted with `weaponpak.pyz` – see [Weapon mods](#weapon-mods).

### Appearance

* Skin, every kind of make-up and eyes.
* "Oiled skin" (above the skins): Jodi's skin glossy through the game's own wet-skin effect; ticked, the value holds,
  also against the story. Looks and appearance presets keep it.
* Make-up and eyes can be tinted, each entry on its own (right click, "Tint…"); "Reset tint" brings back the game's
  look.
* Appearance presets with a photo: save, update, rename and delete.
* Your own order: right click moves a preset left, right, to the start or to the end.
* Share: right click → "Export (share)…" gives a preset as text, "Import…" reads one back (see Looks); without missing
  pieces, a missing hairstyle, skin or make-up row is left out.
* **Mutation** (under "Skin"): Jodi's mutated look from the story, in parts – skin colour and glow as sliders, veins and
  eyes as switches. Make-up stays visible on the discoloured skin; your own iris colour tints the mutated eye. "Story look"
  sets the cutscene's look in full (the story's own skin material) – without make-up and scars. Looks, presets, followers
  and ragdolls keep it.
* "Clean Jodi" and "Dry Jodi" (links at the bottom left, also as actions for the quick menu or a key): the first takes the
  blood off her, the second dries skin and hair.

### Body Shape

* The game's breast and waist sliders.
* Switch between installed body mods – see [Body mods](#body-mods).
* For converted bodies, bone-scale sliders saved per body: scale, head size, neck length, neck thickness, bust, waist extra,
  glutes / hips, thighs, calves, arms, hands and feet.
* For breast and for glutes & hips:
  * jiggle – the game's physics, works on every body;
  * angle, hip width and leg spacing – converted bodies;
  * nipples – only while the chest is uncovered.
* Presets per body chip: "+" saves every slider of the page (the body's and the game's breast and waist) with a
  photo; a click loads it, right click renames, updates, moves, deletes or puts it into the quick menu.
* Share presets as text (see Looks); an imported one goes to its body, also one not installed here.
* **Survivor** chip: a built-in chip next to the converted bodies puts the game's survivor body on Jodi and on any look.
  With it come the survivors' three skins (Erika, Camdyn, Juniper) and their two head shapes (Face tab, group Survivor).
  Skins and head shapes only work on this chip; elsewhere they are greyed out.

### Face

* Jodi's facial expression as sliders: the game's expressions (relaxed, focused, smile, pain, fright, tired, suffering),
  gaze and mouth shapes.
* A ticked entry keeps its value, also during poses; an unticked one is left to the game's animation.
* Expressions blended (at most 100 % together) or added up; "Close mouth".
* "Eyes closed": from open to fully shut, on converted bodies (like the body sliders); "Left eye closed" and "Right eye
  closed" for one eye, e.g. a wink in a pose.
* Face shape: 40 sliders in 9 areas (eyes, brows, forehead, nose, cheeks, lips, chin, jaw, ears), −125 to +125, reset per
  area or all at once. On bodies converted for AltUI with this version (bodypak adds the face morphs); greyed out on the
  standard body and on bodies converted earlier. Kept in looks, saved faces and shared text, also for followers.
* Saved faces with a photo; "View content" lists their values.
* Your own order: right click moves a saved face left, right, to the start or to the end.
* Share saved faces as text (see Looks).

### Reactions

* **Gaze** (by BenenG47, off by default, converted bodies): Jodi notices the camera when it is in front of her and looks at it
  with her eyes, head, neck and a little upper back; her lids follow, she glances away now and then, blinks and smiles when
  she notices you. A switch per situation (play, walking, scooter, flying, AltUI's cameras, photo mode, poses, close-up),
  the rest under "Advanced". Other mods can make her look at a point.

### Mods

* The settings of other mods that register with AltUI: the mods on the left, the chosen one's settings on the right –
  toggles, sliders, numbers, choices, colours, text fields, info lines, keys and buttons. A number can be typed in
  (Enter or a click elsewhere applies it, kept within its range).
* Presets per page: "+" saves the page's settings with a photo, a click applies them; rename, update, move, delete and
  quick menu from the right-click menu. "View content" lists a preset's values with a check box each – only ticked ones
  are applied, so a preset can leave some settings alone. A mod can ship presets of its own; they can get a photo of
  yours. Kept per mod in `AltUI_ModPresets_<mod>.sav`.
* A mod can split its page into tabs (drawn like the panel's tabs) and foldable sections; the fields of a tab and of each
  section lie on a light surface of their own. AltUI remembers the tab and the folds of every page.
* Long field names wrap instead of running over the slider; a mod can grey out fields that do nothing at the moment (a
  "Second colour" while the pattern is "Solid").
* Shipped presets can be hidden (right click "Hide"); "Show hidden presets" brings them back. "..." in the bar above the
  tiles folds the preset area on every mod page.
* Share your own presets as text (see Looks); an imported one goes to its mod's page, also when that mod is not installed.
* A mod page can have a search box (it shows the matching settings of all its tabs) and a fixed head that stays in place
  while the rest of the page scrolls.
* Picture fields: the mod's own picture and your own files from a folder the mod names, as chips with previews. A page can be
  set per figure – "Settings for" picks Jodi or a follower.
* A weapon mod's page can show the weapon's skins as pictures; the choice is the same as in the Weapons tab, also while that
  tab is hidden.
* Only shown when such a mod is installed – see [Settings of other mods](#settings-of-other-mods).

### Options

In categories, chosen in a list on the left:

* **General:** language, the share of the screen kept free for Jodi, "underwear may be taken off", pieces you do not own
  locked / greyed / like owned, all encyclopedia entries in the Codex, the "All items" catalogue and auto-equip for the
  Inventory tab, "No notices" – neither AltUI's notices nor the game's own – and "Always show the TV tab".
  "Clothes follow the body shape" (off by default, converted bodies): swinging cloth stays closer to bigger thighs and
  breasts and swings less; it works only where the cloth hangs on a bone a slider makes bigger, almost never on the glutes
  (skirts hang on the pelvis) – the tooltip says where.
* **Tiles:** tile size, and an own size for outfit, look, ragdoll and inventory tiles; how many pieces an outfit tile
  shows; tooltip options; "Show favourites on top of everything" (on by default) – off, the lists have no favourites block
  at the top. With "only favourites" the block is the whole list.
* **Groups:** merge groups / mods with the same name, length of group names, height of the chip area and chip search;
  "Show drawers" and "Show group chips" switch the drawer bar of the Clothes tab and the group chips (Clothes, Looks,
  Manage) off.
* **Camera:** field of view, distance and height of the view beside the panel; the camera follows the slot; a free camera
  without collision (through walls and Jodi) and at any distance from her.
* **Controls:** panel key, scroll speed and how far the mouse wheel lifts a ragdoll.
* **Map:** the map on / off (off: nothing is recorded or drawn), the legend, the minimap with its corner, shape, size,
  distance from the edge and view, three checks that hide the minimap in the free camera, the photo mode and the ragdolls
  mode (on by default; hiding the game's UI hides it too), and "Only take pictures for the active map style" for lighter recording.
* **Fly:** the flying look on / off, double-tap Space, the mouse steers her, looseness, lean, hair and clothes float.
* **Movement:** Jodi's own walk and run speed (50–200 %; crouching and jumping stay as they are), slow motion and its
  speed, "Jumping in the office" (off by default; she can jump and climb there, and the Esc menu pauses), and how she stands: the game's usual idle, six other idle animations of the game, or an idle mod converted with
  `idlepak.pyz` – see [Idle mods](#idle-mods).
  "Feet follow the ground" (by BenenG47, off by default, converted bodies): each foot on its own surface while Jodi stands
  still; "Knees and hands follow the ground" settles them on the floor in floor poses.
  "Followers run straight to you without a path" (on by default): where a map's navigation ends or is missing, followers far
  behind run straight towards Jodi instead of walking. "Widen the map's navigation for followers" (off by default, it changes
  the game: zombies can follow there too): once per level the map's navigation grows 150 m beyond the play area, so followers
  find their way around obstacles there as well.
* **Theme:** in sections –
  * colours and their opacity;
  * a background picture behind the panel: fill, fit, stretch or tile, aligned left / centre / right and top / middle /
    bottom, with hue, sepia and invert and an opacity of its own – the background colour lies over it;
  * a picture on the tiles, slot tabs and tabs, with rounded corners, its own hue, sepia and invert;
  * AltUI's own pictures (off-white card stocks among them) or your own: `Background_1` … `Background_30` and
    `Button_1` … `Button_30` (`.png`, `.jpg` or `.jpeg`) in `Saved/SaveGames/AltUI/Images`; "Show previews" puts
    the pictures themselves on their chips (right click on an own picture's preview: "Redo preview");
  * themes saved under a name keep colours, opacities and pictures; "Reset colours" sits in the status bar.
* **Slot conflicts:** free the game's slot pairs, such as bra and shirt, and let a slot hold several pieces (knee socks over
  tights) – for Jodi, looks and followers.
* **Tabs:** switch tabs off; right click a tab in the bar to move it, "Tab order" puts the default back; the tab bar shows text, icons or both, icon left or right of the text; "try to fit in one
  row" makes the captions smaller and shorter so the bar fits on one row where it can.

### Actions

The quick menu's settings: the key and opacity, the items in the wheel and their order, own keys, and every item that can
go into the wheel – by group on the left ("All" shows them all), with a search. Right click an item for a key of its own:
it then runs on that key with the panel closed, also in the free camera and the game's photo mode.

### Manage

* **Overview** (the first category, where Manage opens): how many mods there are, their clothing pieces, hairstyles, skins / make-up / eyes,
  poses and weapon skins, models and sounds, when the mods were last read, and "Read mods again" (needed after a mod was
  updated under the same name; added or removed mods are noticed by themselves).
* Your own display names for mods (weapon mods included), groups (mod and vanilla), clothes, hairstyles, skins, make-up,
  poses and appearance presets.
* The names are used everywhere in the panel and by the search.
* Filter "only mods", search; chips filter the list by mod or group, as in Clothes, and a search field narrows down the
  chips.
* Revert per row.
* "(?)" behind a name: other mods or groups show the same name – either chosen twice by their authors, or the mods share a
  text ID and the game shows one name for all of them. The tooltip lists them; the identifier on the right is always exact.
* Export and import as JSON with `altui_names.pyz` – see [Custom names](#custom-names).
* **Usage:** which mods are in use right now – per mod (shown name and pak file) its pieces in use and where they are:
  Jodi now, outfits, looks, presets, favourites, followers, ragdoll scenes, standing idle, weapons, object scenes and
  positions, clothes drawers. Below, the unused
  mods and those whose use AltUI cannot detect (maps, script mods), each with "View content" – to see which mods can go.
* Share: every look, outfit, face and preset on one page with a check box each ("all" / "none" per kind); "Export (n)…"
  gives the ticked ones as one text, "Import…" reads one. Mod presets of mods not installed right now are not listed.

### Ragdolls

* Figures with physics to place and pose in the level:
  * copies of Jodi, standing and frozen in her pose, with everything she wears – or a look via "Spawn as ragdoll";
  * every kind of zombie from the encyclopedia, with its variants;
  * the nurse, a survivor and the mercenary, rifle in hand.
* Each figure is active (falls, can be thrown) or frozen (keeps its pose).
* 17 joints per figure, each locked or free, and movable or fixed.
* Joint spheres show where a figure can be grabbed: grey, red = locked, green = movable, blue = pinned.
* With the mouse beside the panel:
  * drag a frozen figure to move it; the wheel lifts it;
  * drag an active figure by a body part; a right click while dragging pins the part in the air (like the physics gun);
  * right drag turns a figure;
  * Shift + click locks or frees a joint;
  * Shift + right click makes a joint movable – dragging a body part below it then poses only that part.
  * right drag on a body part below a movable joint turns that limb about the joint (the grabbed point follows the mouse);
    the wheel twists it about its own axis.
  * rotation rings: the limb (or the object in the Objects tab) touched last gets three coloured rings; a left drag on one
    turns it about that axis only. Switch in the status bar.
* Fingers and eyes (frozen figures with Jodi's body, camera close): right drag turns a finger joint, left drag curls the
  whole finger; left drag on a lid aims both eyes, the wheel opens and closes the lids (Shift: one lid, to wink). Hand
  poses per hand (open, relaxed, fist, thumbs up, peace, point, hold) in the opened figure; poses and scenes keep them.
* Attackable ragdolls: zombies attack a copy of Jodi, an NPC or the mercenary you made attackable; hits push the body
  part nearest to the zombie, a frozen figure springs back into its pose.
* Poses are saved per kind of figure, scenes per level (`AltUI_Ragdolls.sav`).

### Enemies

* Living, hostile zombies of every kind, spawned in front of Jodi: count (1–20), distance (1–30 m, 2 m by default) and behaviour – hunt, lurk
  or passive – set on the tab, saved with the settings.
* Remove all (also the bodies) / remove nearest (no loot, no EXP), kill all (they die as in the game), all passive / active.
* "Alive (n)": one row per enemy with its kind, distance and behaviour and its own links – hunt, lurk, passive, remove, kill.
* Look enemies: right click a look, "Spawn as enemy" – the figure wears the look and hunts the nearest of Jodi and her
  figures with a pistol and infinite ammo; its shots hurt, your followers fight it. Its row (in "Alive", only in its level)
  has everything the Followers tab offers – delete it there or make it a follower. No swapping with it while it lives.
* Only the enemies AltUI spawned are touched, never the game's own zombies. The game saves living enemies with the save game.
* The same actions in the quick menu and on own keys ("Spawn: <kind>" per kind and variant).
* Enemies of other mods that register with AltUI get tiles after the game's kinds and are spawned and handled like them.

### Followers

* Figures made from a look: right click a look, "Spawn as follower" or "Spawn as NPC". They wear the look's clothes, body
  sliders and weapon looks.
* A follower walks with Jodi, fights and takes orders; an NPC stays where it is and defends itself. Followers run after Jodi
  outside a map's play area too (Options › Movement).
* The tab lists every figure with its status, and chips: follow me, wait here, bring here (also from another level),
  → NPC / → follower, active, invulnerable, and a gear for attackable, restore outfit, vehicle, rename, change look, revive and remove; "..." folds a
  figure's tiles away.
* Followers above NPCs; chips show all, only followers or only NPCs.
* Jodi's backpack and the storage box sit at the top: a click gives an item or a gun to the selected figure; a stack's
  menu has the amount row as in the Inventory tab.
* A figure's clothes are real pieces, as with the game's own NPCs: they take damage, tear off and show up in the game's
  NPC inventory. In the tab they are tiles to take off, give or repair.
* Each figure wears the make-up of its look and has one of the game's NPC voices.
* Quick menu: "Follower: follow me / wait here" for the one in view, "All followers: follow / wait" and "All followers:
  come to me" – every active follower to the places in front of Jodi, also one waiting in another level.
* Infinite ammo (chip per figure, ∞ with cartridges): it keeps reloading without ammo in its bag. Invulnerable is the
  chip with ∞ and a heart; both show their name as a tooltip. An invulnerable figure cannot die – its health fills up
  again after every hit.
* Attackable (gear, saved): zombies and mercenaries only pick attackable figures as a target; an unattackable figure is
  left alone but still takes damage from a stray hit. Unhurt is the "Invulnerable" chip.
* "Restore outfit (no sewing kit)" (gear): the figure wears exactly its look's outfit again, every piece as new – lost
  pieces come back, others go into its bag. "Restore all outfits" (bottom right) does it for every follower and NPC.
* Figures in a pose: the quick menu group "Figure: favourite poses" puts the follower or NPC in view into one of your
  favourite poses. It holds the pose through hits and stays turned the way it was; zombies attack it if it is attackable –
  a way to set up scenes. "Figure: stop pose" gives it its follow / wait order back.
* "+ Jason" (bottom right) adds Jason from the story as a follower with his Glock – orders, bag, saving and level changes
  as for every figure. He fights with his own Glock only, has no look, and his death does not end the game.
* Figures are kept in `AltUI_Followers.sav`, never in the game's save.
* Vehicles of other mods (gear › "Vehicle ›": like Jodi, none or a vehicle of an installed mod): when Jodi gets into a
  vehicle, her followers call theirs, follow her in a wedge and land when she gets out. Quick menu: "Call vehicle" and
  "Get out" for the follower in view and for all. When enemies come near, a vehicle that allows it sets its follower down to
  fight; "All followers: come to me" lets a riding follower get out first.
  **Voice ›** (same menu) picks one of the game's four survivor voices.

### Codex

* The AltUI manual in all eleven languages.
* The encyclopedia from Jodi's office computer: the entries unlocked in the game, or all of them (*Options › General*).
* The code locks of the current level, nearest first; each code stays hidden until clicked.

### TV

* The videos of the TV in Jodi's office as a list: "Play" plays one; switch the TV on and off. A video started earlier
  goes on where it was left, as on the TV itself.
* The tab is there only in a level with a TV (with several: the one nearest to Jodi), or always with *Options › General*.
* The TV reads its list the first time it is switched on – until then the tab asks to switch it on once.
* Playlists: on the left "All videos" and your video playlists; right click a video › "Playlist ›" puts it into one.
  "Play" on a video of a playlist makes the TV run through that playlist by itself, also with the E key.
* Skip 20 or 60 seconds back and on, "Repeat title" for the current video, and a volume slider that is kept.
* Your own videos: put `.mp4` files into `TheKillingAntidote/Videos/TV/` in the game folder; they show up after the level
  is loaded again.

### Navigation

* *Fly* / *Land*: Jodi flies – move as usual, Space rises, Ctrl sinks, Shift is three times as fast, a slider sets the
  speed; walls stop her. *Land* drops her to the ground; a high fall hurts as in the game. Also in the quick menu (and on an own key).
* Jodi's Flight (by BenenG47): while flying her whole body flies – she leans into the flight, banks in turns, dives head
  first, her arms and legs trail, hair and clothes float, and she lands with weight. Set under *Options › Fly*; right click
  *Fly / Land* for the same switches.
* *Map picture*: the free camera with a 4:1 frame takes a picture of the map for a map selection mod (AltMapsUI).
* The beds of the current level where Jodi can save, nearest first, with the room's name and the distance. *Teleport* puts
  Jodi next to the bed, facing it; saving works as usual by using the bed. Followers that follow her come along.
* A teleport skips everything on the way: story steps the game starts when Jodi walks through an area happen only when she
  walks into them later. Jodi's office, Level 3 and the shooting range have no such beds.
* **Map** (off until you switch it on – *Turn on the map* in the tab or *Options › Map*; the pictures need extra video
  memory): a map of the level, made from pictures AltUI takes from above while Jodi walks – only where she has been, per
  floor. The pictures are saved (`Saved/SaveGames/AltUI/Map`), so the map is there again next time; around Jodi they are
  taken anew once per session, on their own. The wheel zooms, dragging moves it, "Up" / "Down" change the
  floor, a click sets a target to teleport to (a click on a bed goes to that bed). Markers for beds, vending machines,
  followers, other people, zombies, Jason and the dead, with a legend under the map; a click on a legend entry hides that
  kind. Three styles (base colour, lit, surfaces), "Retake" takes the pictures around Jodi again, "Fullscreen" fills the
  screen – also as an action for a key or the wheel.
* **Minimap:** in a corner of the screen, square or round, turned with the camera. Corner, shape, size, distance from the
  edge and view are set under *Options › Map*; it hides in the free camera, the photo mode and the ragdolls mode (three
  checks there).

### Objects

* Models of the game (its folders and levels), its weapons and the models of mods – props of pose mods, for example – as
  a catalogue: all, favourites, per folder, level and mod, with a search. AltUI takes the tiles' pictures itself.
* A click puts the model in front of Jodi, a right click spawns it with physics.
* With the mouse beside the panel, like the ragdolls: left drag slides an object (with physics: grab and throw), right
  drag turns it (Shift: freely), the wheel lifts it, Ctrl + wheel scales it.
* The selected object has a frame; the "Selected" block shows it with fields for position, turn and size and links for
  physics, to the floor, copy, remove and deselect.
* Light: every object can carry a light - "Light" in the "Selected" block opens its rows: on / off, point or spot (the spot shines
  down the object and turns with it), colour, brightness, range, cone (slider or typed number), an offset (it starts high up in
  the model, where a lamp's bulb is) and shadows (then the object itself casts none, so a shade does not hide its own light).
  Copies, scenes and positions keep it.
* WORLD › In the world lists the objects in the level and keeps positions per model; WORLD › Scenes saves all objects of
  a level under a name and loads them back (replacing them). The search box filters these lists too.
* Mod models are found by searching the installed mods once in the background; the result is kept, so later starts only
  search new mods.

### Everywhere

* Undo / redo (5 steps) in the status bar.
* Tooltips show which mod a piece comes from.
* The search finds a mod by its pak name too, in every tab.
* The panel opens on the tab it was left on, with the same slot, category or weapon chosen.
* Jodi looks the way you made her as soon as a level has loaded, and in the main menu and on the loading screen too.
* Languages: English, German, Chinese, Russian, Spanish, Polish, French, Japanese, Korean, Portuguese (Brazil), Italian – detected from the game and switchable.

### Controls

* **B** opens and closes the panel (changeable in Options); **Esc** closes it.
* Left click selects, wears or applies; right click opens the context menu; the mouse wheel scrolls.
* While you play (panel closed), the mouse wheel moves the camera closer to Jodi or further away; after the quick
  menu entry "Camera height (wheel)" it moves the camera up or down instead until a left click or Esc. Aiming keeps the
  game's view and leaves the wheel to the weapon (a mod weapon's scope can zoom with it); distance and height are kept.
* While the panel is open, Jodi cannot walk:
  * drag on the background to turn the camera;
  * click on Jodi and drag to turn her – she turns back when the panel closes;
  * +/− changes the distance in 5 % steps, the mouse wheel over Jodi in 4 % steps.
* The round buttons above +/−:
  * **camera light** (the bulb) – lights up what the camera sees beside the panel, in the free camera and in photo mode;
    on / off, colour and brightness in its menu; only brightens, no shine spots; the ring at the top of the menu
    (a tick while on) keeps it on while you play with the panel closed;
  * **free camera** – the mouse turns, W A S D / Q E move, Shift is faster, the wheel sets the speed; within 6 m of Jodi,
    stops at walls; Esc goes back;
  * **photo mode** of the game – Esc goes back;
  * **ragdolls mode** – the panel goes away and the camera is free (W A S D / Q E, Shift + wheel sets the speed, drag on
    nothing turns it, the held middle button turns it without screen edges); figures under the mouse are moved and posed as beside the panel; Esc or B goes back.
* **Quick menu:** hold **4** (changeable) for a wheel of the items you picked – in the Actions tab, or with a right click on a
  tile, a tab or a mod's entry – and let go on one to run it. It also offers slow motion, stop time (also in the game's
  photo mode, whose camera keeps moving), hide Jodi, hide the game's UI, clean Jodi (blood off), dry Jodi (skin and hair; both also as links at the bottom left of the Appearance tab), orders for followers and the buttons and toggles
  of mods in the Mods tab. Any of these can also get a key of its own (Actions › Own keys).
* **Main menu:** **B** opens a small menu – the menu scenes, the loading scene, the next camera, and hiding the game's
  menu.

## Body mods

Body replacer paks all overwrite the same game file, so only one can be active and nothing can switch between them. `bodypak.pyz` (in the release, Python 3.8+, no packages; GPL-3, see LICENSE) converts a replacer into a regular mod pak that keeps the mesh under its own path; any number of converted bodies can be installed side by side and appear as chips in the Body Shape tab. The choice is remembered and re-applied on every level load. Step-by-step instructions with a Windows and a Linux walk-through: [BODY_MODS.md](BODY_MODS.md).

```
python3 bodypak.pyz <Original.pak> [--name BodyAltUI_<Name>] [--title "Display name"] [--out <folder>] [--skins <Skin.pak> …] [--no-face] [--force]
python3 bodypak.pyz SomeBodyReplacer.pak --name BodyAltUI_Some --title "Some body"
python3 bodypak.pyz --add-face BodyAltUI_Some.pak
```

`--name` must match `BodyAltUI_[A-Za-z0-9_]+` (default: derived from the file name); `--title` is the chip text. Copy the resulting `BodyAltUI_<Name>.pak` to `TheKillingAntidote/Mods/` and remove the original replacer from `Mods/` or `~mods/` (or keep it in `~mods/` – it then becomes the "Standard" chip). The mesh is taken as it is (only AltUI's face morphs are added), together with the assets it uses from the same pak – some bodies get their shape from their own animation blueprint (bone scaling) rather than from the mesh, and without it the converted body would look like the standard one. The converter also adds AltUI's own face morphs for the Face tab's face shape sliders (`--no-face` leaves them out; `--add-face` adds them to a pak that is already converted, everything else in it stays). Skin textures become the chip's own skins (switchable per chip with a right click); other files the mesh does not use are left out; the converter lists them. Pak versions 3–11, uncompressed / zlib / Oodle (Kraken); the Oodle decoder is pure Python, ported from [ooz](https://github.com/powzix/ooz) (GPL-3).

**For body-mod authors.** A body can also be built for AltUI directly in the Unreal Editor, without the converter. [`uassets/`](uassets/) holds the two assets that takes – the row structure of the `Body_Scale` table, which carries the body's own bone scales, and the post-process animation blueprint the shape sliders drive – and [uassets/README.md](uassets/README.md) describes where they go and what the mod folder has to look like. Such a pak needs AltUI and does nothing without it, so it is an extra file next to the replacer, not a replacement for it.

## Weapon mods

Weapon mods replace the same files under `Project/Models/Weapon/<Weapon>/`, so two for one weapon exclude each other and nothing can switch between them in the game. `weaponpak.pyz` (in the release, Python 3.8+, no packages; GPL-3, see LICENSE) converts such a replacer into its own `WeaponAltUI_<Name>.pak`; any number of them can be installed side by side, and model and skin are picked per weapon in the Weapons tab and remembered. Step-by-step instructions with a Windows and a Linux walk-through: [WEAPON_MODS.md](WEAPON_MODS.md).

```
python3 weaponpak.pyz <Original.pak> [--name <Name>] [--title "Display name"] [--weapon <Weapon>] [--out <folder>] [--force]
python3 weaponpak.pyz SomeWeaponReplacer.pak --name SomeGun --title "Some gun"
```

`--name` takes the part after the prefix (letters, digits and `_`; default: derived from the file name), `--title` is the chip text, and `--weapon` is only needed where the mod's folder name does not say which weapon it is for. A pak can bring a skin, a model, or both - it becomes one mod with one row per kind. Copy the result to `TheKillingAntidote/Mods/` and remove the original replacer, or it keeps overriding the weapon whatever you pick in the panel.

**When `--weapon` is needed.** The converter reads the weapon from the folder the mod replaces, `Project/Models/Weapon/<Weapon>/`, or from the shot sound it replaces. That works for every gun. The game keeps all six melee weapons in one folder, `Project/Models/Weapon/Meelee/` (spelled that way), so for a melee mod the folder says nothing and the converter stops with `cannot tell which weapon this is (folders: meelee, …) - use --weapon <name>`. The same happens with a mod whose files sit in a folder of its own or that covers more than one weapon. Then name the weapon yourself, spelled exactly as below. Which weapon a melee mod replaces usually says its page or its file name (`RockGuitar_PipeWrench.pak`); after the conversion, the line `meshes:` shows the game's mesh it took, which should match the table:

| In the game | `--weapon` | The game's mesh the mod replaces |
|---|---|---|
| Knife | `Knife` | `KnifeCombat` |
| Fire Axe | `Hatchet` | `hatchet` |
| Machete | `Machete` | `SM_Machete` |
| Adjustable Wrench | `Wrench` | `SM_Wrench` |
| Pipe Wrench | `MonkeyWrench` | `SM_MonkeyWrench` |
| Hammer | `IronHammer` | `SM_IronHammer` |

```
python3 weaponpak.pyz SomeKnife.pak --weapon Knife --name SomeKnife --title "Some knife"
python3 weaponpak.pyz SomeAxe.pak --weapon Hatchet --name SomeAxe --title "Some axe"
python3 weaponpak.pyz SomeMachete.pak --weapon Machete --name SomeMachete --title "Some machete"
python3 weaponpak.pyz SomeWrench.pak --weapon Wrench --name SomeWrench --title "Some wrench"
python3 weaponpak.pyz SomePipeWrench.pak --weapon MonkeyWrench --name SomePipeWrench --title "Some pipe wrench"
python3 weaponpak.pyz SomeHammer.pak --weapon IronHammer --name SomeHammer --title "Some hammer"
```

On Windows the command is `python` instead of `python3`. The guns' names, for the rare case they are needed: `Glock`, `Revolver`, `DesertEagle`, `Shotgun`, `UMP45`, `HK416`, `SA58`, `Bow`, `Speargun`, `GrenadeLauncher`.

**For weapon-mod authors.** A weapon mod can also be built for AltUI directly in the Unreal Editor, without the converter. [`uassets/`](uassets/) holds the two row structures it takes - `S_WeaponSkin` and `S_WeaponModel` - and [uassets/README.md](uassets/README.md) describes the tables, the columns and how a model's meshes have to be named. A finished example to install and to rebuild is in [`examples/WeaponAltUI_Example/`](examples/WeaponAltUI_Example/). Such a pak needs AltUI and does nothing without it. A mod that adds a weapon of its own (an extra weapon, not a replacer) can bring skins, models and sounds for it in the same pak: [docs/modding/altui-integration.md](docs/modding/altui-integration.md#weapons).

## Idle mods

Idle mods replace Jodi's standing animation, so only one can be active and nothing can switch between them.
`idlepak.pyz` (in the release, Python 3.8+, no packages; GPL-3, see LICENSE) converts such a replacer into an
`IdleAltUI_<Name>.pak`: it replaces nothing any more, the game's own idle stays, and the mod becomes one more choice
under *Options › Movement › Standing*.

```
python3 idlepak.pyz <Replacer.pak> [--name <Name>] [--title "Display name"] [--out <folder>] [--force] [--altui <AltUI.pak>]
python3 idlepak.pyz SomeIdleReplacer.pak --name SomeIdle --title "Some idle"
```

AltUI must be installed: the converter builds the new pak partly from `AltUI.pak` (AltUI's own idle template, pointed at
the mod's animation) and looks for it in the usual Steam folders; if it is somewhere else, give the path with
`--altui <path to AltUI.pak>`. Copy the resulting `IdleAltUI_<Name>.pak` to `TheKillingAntidote/Mods/` and remove the
original replacer. The animation is taken byte for byte; everything else in the pak is left out and listed. On Windows the
command is `python` instead of `python3`.

## Walk / run mods

Walk mods replace Jodi's walk or run animation, so only one can be active. `walkpak.pyz` (in the release, Python 3.8+, no
packages; GPL-3, see LICENSE) converts such a replacer into a `WalkAltUI_<Name>.pak`: the game's own walk stays, and the
mod becomes a chip under *Options › Movement › Walk style* (and *Run style*, if it brings a run).

```
python3 walkpak.pyz <Replacer.pak> [--name <Name>] [--title "Display name"] [--out <folder>] [--force] [--altui <AltUI.pak>]
python3 walkpak.pyz SomeWalkReplacer.pak --name Strut --title "Strut"
```

The loop needs the game's movement curves: without `MoveData_Speed` Jodi would stand still, without `Rotation Speed` she
could not turn – walkpak refuses such a pak and names the curve; missing other curves, sync markers or footstep notifies
are listed as warnings. The easiest start for your own walk is a copy of `Female_Walk` in the mod kit with your own bone
tracks: the curves, markers and notifies stay. Like idlepak it builds the new pak partly from `AltUI.pak` (templates
pointed at the mod's animations) and looks for it in the usual Steam folders, else `--altui <path to AltUI.pak>`. Copy the
resulting pak to `TheKillingAntidote/Mods/` and remove the original replacer.

Walk and run are picked separately and combine with the built-in styles and idles. A walk mod chosen together with a run
mod from another pak or an idle mod wins: that side plays normal, and Options says so under its row.

## Settings of other mods

Mods that the player controls in the game can put their settings into AltUI instead of binding keys of their own: a
**Mods** tab lists every mod that registered there and shows its settings - toggles, sliders, numbers, choices,
colours, text fields, info lines, keys and buttons - in AltUI's style. The tab only appears when such a mod is installed.
Every page has presets: the player saves its settings with a photo and applies them with a click, and a mod can ship
ready-made ones in an optional third table - nothing else is needed from the mod. A long page can be split into tabs and
foldable sections with rows of the same table.

**For mod authors.** A mod registers through two data tables in its own folder and an interface on its actor;
[MOD_UI.md](MOD_UI.md) describes both, the assets are in [`uassets/`](uassets/), and a finished example to install and to
rebuild is in [`examples/AltUIMod_Example/`](examples/AltUIMod_Example/).
A mod can also add its own enemies to the Enemies tab and offer a vehicle to the followers (tables `AltUI_Enemies` and
`AltUI_Vehicles`), and give its page a search box, a fixed head, picture fields, a weapon's skins and settings per figure. Pose mods save, play
and record animated poses – with a zombie partner – through `BPI_AltUIPoses`; a map selection mod opens AltUI's map through
`BPI_AltUIMapView`.
The same file describes two hooks for mods that pose Jodi themselves: [bone rotations and hand
targets](MOD_UI.md#turning-jodis-bones-from-your-mod) added to the running animation, and a way to
[pause "Feet follow the ground"](MOD_UI.md#pausing-feet-follow-the-ground-from-your-mod) for a while.

## Custom names

Mod packs often ship cryptic identifiers. The Manage tab lets you give any mod, group, piece, hairstyle, skin, make-up, pose or appearance preset your own display name; the name is used everywhere in the panel and found by the search (the identifier stays searchable too, and the tooltip shows both). Names are stored in `Saved/SaveGames/AltUI_Names.sav`. To edit them as text, close the game and run `python3 altui_names.pyz export` (writes `names.json`), edit the file, then `python3 altui_names.pyz import names.json`; the previous save is kept as `AltUI_Names.sav.bak`. Without a path the tool looks in the game's save folder (Windows `%LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames`, Linux/Proton the Steam compatdata prefix).

**Modding notes.** The techniques behind this mod, written up for other modders: paks and assets without the editor, how the game finds mods, running your own code, what AltUI reads from a mod, asset pitfalls, and generating assets instead of clicking them – [docs/modding/](docs/modding/).

## Building from source

Everything in the paks is generated – no game assets are included.

### Requirements

* Unreal Engine 4.27 built from source.
* Python 3.
* The official sample project *TKA_Workshop* linked in the Steam guide [Workshop Mod Creation](https://steamcommunity.com/sharedfiles/filedetails/?id=3360997448) – it contains the game's class blueprints the mod compiles against.

### Build

* Copy `bpgen/` to `<sample project>/Plugins/TKA_BPGen` and build the project once. Copy `config.example.sh` to `config.sh` and set the paths.
* `./build.sh` – runs the generators (`assets/gen/*.py` → `assets/*.json`), the BPGen commandlet (adds the missing function stubs to the sample project's game classes and creates the widgets and the manager blueprint), cook, pak, verify, deploy (`--no-deploy` to skip). BPGen builds only the blueprints whose generated JSON changed since the last run, plus whatever refers to them; `--full` rebuilds everything from scratch.
* Windows: `buildwin.cmd` runs the same `build.sh` in Git Bash, without the deploy step. Copy `config.windows.example.sh` to `config.sh`, then `buildwin.cmd --plugin` once (compiles `bpgen/` into the sample project).
* Tests: `scripts/unit.py` (generates every asset once, then runs all unit test files in parallel; `scripts/unit.py 'test_cposes*'` for some), editor tests `scripts/edtest.sh $PWD/tests/editor/test_<name>.py`.
* `scripts/bodypak_dist.sh` builds `bodypak.pyz` (Python files + `LICENSE-GPL-3.0.txt`, nothing native); `weaponpak_dist.sh`, `idlepak_dist.sh` and `altui_names_dist.sh` build the other tools. `scripts/oodle_kraken.py` is the Oodle Kraken decoder, a pure-Python port of [ooz](https://github.com/powzix/ooz) (GPL-3). `tools/fetch_ooz.sh` builds the original as `tools/ooz/libooz.so`; the repo's pak tooling and `tests/unit/test_kraken.py` use it through `scripts/oodle_native.py` (ctypes, much faster, reference for the port) – it never goes into the pyz.

## Screenshots

| | |
|---|---|
| **Inventory** – a chosen amount: slider and number field, one entry per target (new in 2.1.0) ![Inventory](versions/2.1.0/screenshots/63-inventory-catalogue-amount.jpg) | **Options › Movement** – “Standing”: the game's idles and an idle mod (new in 2.1.0) ![Options › Movement](versions/2.1.0/screenshots/64-options-movement-standing.jpg) |
| **Poses** – “Use as idle” in a pose's menu (new in 2.1.0) ![Poses](versions/2.1.0/screenshots/65-poses-use-as-idle.jpg) | |
| **Quick menu** – hold 4: a wheel of what you use most – poses, outfits, looks, slow motion, stop time, orders for followers ![Quick menu](versions/2.0.0/screenshots/01-quick-menu.jpg) | **Clothes** – one list per slot, group chips, search, “only worn” ![Clothes](versions/2.0.0/screenshots/02-clothes.jpg) |
| **Clothes** – the chip row folded with “...” ![Clothes](versions/2.0.0/screenshots/03-clothes-chips-folded.jpg) | **Clothes** – favourites above all pieces ![Clothes](versions/2.0.0/screenshots/04-clothes-favourites.jpg) |
| **Clothes** – the chip “No group” chosen; counts per slot ![Clothes](versions/2.0.0/screenshots/05-clothes-no-group-chip.jpg) | **Clothes** – the menu of a piece: one colour per material slot, damage slider ![Clothes](versions/2.0.0/screenshots/06-clothes-menu-colour-per-slot-damage.jpg) |
| **Clothes** – “View mod content”: everything one mod brings ![Clothes](versions/2.0.0/screenshots/07-clothes-mod-content.jpg) | **Outfits** – the game's presets with names; the menu moves an outfit ![Outfits](versions/2.0.0/screenshots/08-outfits-menu-move.jpg) |
| **Outfits** – an outfit opened: its pieces ![Outfits](versions/2.0.0/screenshots/09-outfits-detail.jpg) | **Looks** – complete looks with photo; spawn one as ragdoll, follower or NPC ![Looks](versions/2.0.0/screenshots/10-looks-menu-spawn.jpg) |
| **Looks** – a look opened: clothes, coiffure, skin, make-up ![Looks](versions/2.0.0/screenshots/11-looks-detail-clothes.jpg) | **Looks** – a look opened: eyes, body values, face ![Looks](versions/2.0.0/screenshots/12-looks-detail-body-face.jpg) |
| **Backpack** – worn and carried ![Backpack](versions/2.0.0/screenshots/13-backpack.jpg) | **Inventory** – backpack, Hyper Storage Box and the “All items” catalogue; weight bar ![Inventory](versions/2.0.0/screenshots/14-inventory.jpg) |
| **Inventory** – the catalogue folded, the box takes the space ![Inventory](versions/2.0.0/screenshots/15-inventory-catalogue-folded.jpg) | **Inventory** – the menu of an item ![Inventory](versions/2.0.0/screenshots/16-inventory-menu.jpg) |
| **Coiffure** – hairstyles, natural hair colours ![Coiffure](versions/2.0.0/screenshots/17-coiffure.jpg) | **Poses** – every action animation, chapters, favourites; a speaker marks poses with a sound ![Poses](versions/2.0.0/screenshots/18-poses.jpg) |
| **Weapons** – accessories, shot sound, model; the menu of a mod model ![Weapons](versions/2.0.0/screenshots/19-weapons-accessories-model-menu.jpg) | **Weapons** – a mod model with parts left out – the menu brings them back ![Weapons](versions/2.0.0/screenshots/20-weapons-model-menu-parts.jpg) |
| **Weapons** – “Show item pictures”: the item's or the mod's own picture ![Weapons](versions/2.0.0/screenshots/21-weapons-item-pictures.jpg) | **Weapons** – melee weapons take a model too ![Weapons](versions/2.0.0/screenshots/22-weapons-melee-model.jpg) |
| **Appearance** – the “Vanilla” chip ![Appearance](versions/2.0.0/screenshots/23-appearance-vanilla-chip.jpg) | **Appearance** – only what she wears ![Appearance](versions/2.0.0/screenshots/24-appearance-only-worn.jpg) |
| **Appearance** – the menu of an eye texture: iris colour ![Appearance](versions/2.0.0/screenshots/25-appearance-menu-iris-colour.jpg) | **Appearance** – the menu of make-up: “Tint…” ![Appearance](versions/2.0.0/screenshots/26-appearance-menu-tint.jpg) |
| **Appearance** – tinting with the game's palette and the `#RRGGBB` field below it ![Appearance](versions/2.0.0/screenshots/27-appearance-tint-palette-hex.jpg) | **Appearance** – presets with photo and their menu ![Appearance](versions/2.0.0/screenshots/28-appearance-presets-menu.jpg) |
| **Appearance** – a preset opened ![Appearance](versions/2.0.0/screenshots/29-appearance-preset-detail.jpg) | **Body Shape** – a converted body: bone-scale sliders, jiggle, angle, hip width, nipples ![Body Shape](versions/2.0.0/screenshots/30-body-shape.jpg) |
| **Face** – expressions, blended or added up ![Face](versions/2.0.0/screenshots/31-face-expression.jpg) | **Face** – gaze ![Face](versions/2.0.0/screenshots/32-face-gaze.jpg) |
| **Face** – mouth shapes and “Close mouth” ![Face](versions/2.0.0/screenshots/33-face-mouth.jpg) | **Face** – saved faces with photo and their menu ![Face](versions/2.0.0/screenshots/34-face-saved-faces-menu.jpg) |
| **Face** – a saved face opened ![Face](versions/2.0.0/screenshots/35-face-saved-face-detail.jpg) | **Mods** – settings of other mods ![Mods](versions/2.0.0/screenshots/36-mods.jpg) |
| **Options › General** – language, space for Jodi, ownership, Codex, “All items” catalogue, auto-equip ![Options › General](versions/2.0.0/screenshots/37-options-general.jpg) | **Options › Tiles** – tile sizes, also for outfits, looks, ragdolls and the inventory ![Options › Tiles](versions/2.0.0/screenshots/38-options-tiles.jpg) |
| **Options › Groups** – merging, group names, chip area, chip search ![Options › Groups](versions/2.0.0/screenshots/39-options-groups.jpg) | **Options › Camera** – FOV, distance, height, “camera follows slot / face” ![Options › Camera](versions/2.0.0/screenshots/40-options-camera.jpg) |
| **Options › Controls** – panel key, scroll speed, ragdoll lift per wheel notch ![Options › Controls](versions/2.0.0/screenshots/41-options-controls.jpg) | **Options › Movement** – own walk / run speed, slow motion ![Options › Movement](versions/2.0.0/screenshots/42-options-movement.jpg) |
| **Actions** – key, opacity, the items in the wheel; below, everything available ![Actions](versions/2.0.0/screenshots/43-options-quick-menu.jpg) | **Options › Theme** – colours, a background and a button picture with fill, alignment, hue, sepia and invert, saved themes ![Options › Theme](versions/2.3.0/screenshots/01-options-theme.jpg) |
| **Options › Theme** – the saved colours “oceanic” ![Options › Theme](versions/2.0.0/screenshots/45-options-colours-scheme-oceanic.jpg) | **Options › Theme** – the saved colours “Fire” ![Options › Theme](versions/2.0.0/screenshots/46-options-colours-scheme-fire.jpg) |
| **Options › Slot conflicts** – free the game's slot pairs ![Options › Slot conflicts](versions/2.0.0/screenshots/47-options-slot-conflicts.jpg) | **Options › Tabs** – tab bar with icons and text, tabs switched off ![Options › Tabs](versions/2.0.0/screenshots/48-options-tabs.jpg) |
| **Options › Tabs** – icons only ![Options › Tabs](versions/2.0.0/screenshots/49-options-tabs-icons-only.jpg) | **Manage** – mods and their groups, with chips ![Manage](versions/2.0.0/screenshots/50-manage.jpg) |
| **Ragdolls** – a copy of Jodi, frozen in her pose ![Ragdolls](versions/2.0.0/screenshots/51-ragdolls-copy-of-jodi.jpg) | **Ragdolls** – zombies and their joints ![Ragdolls](versions/2.0.0/screenshots/52-ragdolls-joints.jpg) |
| **Ragdolls** – a saved pose, scenes of the level ![Ragdolls](versions/2.0.0/screenshots/53-ragdolls-poses-scenes.jpg) | **Followers** – backpack and storage box on top; figures with their clothes as tiles ![Followers](versions/2.0.0/screenshots/54-followers.jpg) |
| **Followers** – a follower and an NPC in the level ![Followers](versions/2.0.0/screenshots/55-followers-in-the-level.jpg) | **Codex** – the AltUI manual ![Codex](versions/2.0.0/screenshots/56-codex-manual.jpg) |
| **Codex** – the code locks of the level ![Codex](versions/2.0.0/screenshots/57-codex-passwords.jpg) | **Quick menu** – in the colours of the scheme “oceanic” ![Quick menu](versions/2.0.0/screenshots/58-quick-menu-scheme-oceanic.jpg) |
| **Quick menu** – in the colours of the scheme “Fire” ![Quick menu](versions/2.0.0/screenshots/59-quick-menu-scheme-fire.jpg) | **Main menu** – B: the menu scenes, the loading scene, the next camera, hiding the game's menu ![Main menu](versions/2.0.0/screenshots/60-main-menu-scenes.jpg) |
| **Loading screen** – Jodi as you made her ![Loading screen](versions/2.0.0/screenshots/61-loading-screen.jpg) | **Free camera** – a close-up ![Free camera](versions/2.0.0/screenshots/62-free-camera.jpg) |

## License

MIT – see `LICENSE`. AltUI is a fan project and not affiliated with the game's developer.
