# AltUI scripts

A script is a short text that tells AltUI what to change – one command per line. You paste it into AltUI in the game, look
at what it would do, and run it once. Scripts are made for sharing: tidy up a clothes pack by hand once, export that as a
script, and everybody else gets the same order with one paste.

```
altui script 1
# Evening pack: the clothes into the slots they belong to

mod Evening_Pack_P "Evening pack"

clothSlotMove EP_Skirt_03 Skirt worn      # Plaid mini skirt
clothSlotMove EP_Top_11   Top worn        # Cropped hoodie
clothSlotMove EP_Bag_02   Backpack        # listed there, worn as before
clothSlotReset EP_Choker_01               # back to its original slot
```

## Using a script

1. Copy the script's text.
2. In AltUI, click **Import…** – at the bottom right of Manage › Share or of the Looks page, the same field that reads
   shared looks – and paste with Ctrl+V.
3. **Check** runs nothing. It shows how many pieces would be moved and put back, how many lines change nothing because it
   is already so, which mods of the script are not installed, and every faulty line with its number.
4. **Run everything** applies the script. **Without missing pieces** leaves out the lines on pieces you do not have.

A script is run once. Its result goes into AltUI's normal settings – the same ones you change by hand – and nothing of the
script is kept. Everything it set can be changed by hand afterwards.

"Run everything" also notes the lines on pieces you do not have: they take effect when you install the mod later.

## Writing a script

You rarely write one from nothing. Move the pieces by hand (right click on a piece › "Slot ›"), then open
**Manage › Share**: the section **Slot assignments** lists what you moved, per mod. Tick the mods you want (none ticked
means all of them) and click **Export as script…**. **Reverse script…** gives the script that undoes the same pieces.

The exported text can be edited in any text editor.

## The form

* The first line that is neither empty nor a comment is `altui script 1`. The number is the version of the script
  language. An AltUI that is older than the script says so and runs nothing.
* One line, one command. Words are separated by blanks or tabs.
* Upper and lower case do not matter – in command names, slots, pieces, paks and `worn`.
* `#` starts a comment that runs to the end of the line. Empty lines are fine.
* A word in quotes (`"…"`) may hold blanks and `#`. Inside quotes, `\"` is a quote and `\\` a backslash.
* A line AltUI does not understand – an unknown command, a missing argument, an unknown slot – is reported with its line
  number and skipped. The rest of the script runs. So a script with commands from a newer AltUI still does what the older
  one knows.
* When several lines name the same piece, the last one counts.

### How commands are named

A command's name goes from the general to the specific: **area, thing, action** – `clothSlotMove` is about clothes, about
their slot, and moves it. Commands on the same thing start alike and stand together as the language grows.

## Commands

### `clothSlotMove <piece> <slot> [worn]`

Moves a piece of clothing to another slot: it is listed there. With `worn` it is also worn there – it takes the place of
what sits in that slot and no longer of what sits in its original one. Without `worn` it only stands in the other list
and is worn as before. This is what "Slot ›" and "Also wear it in this slot" in a piece's right-click menu do.

* `<piece>` is the piece's row name in the game's clothes table – the name a mod author gave the row, not the name shown
  in the game. An exported script carries the shown name as a comment behind each line.
* `<slot>` is one of the slots below.
* A move to the piece's own original slot puts it back, like `clothSlotReset`.
* A line on a piece that already has an assignment replaces it, the `worn` part included.

### `clothSlotReset <piece>`

Takes the assignment of a piece away: it is listed and worn in its original slot again ("Original slot" in the menu).

### `mod <pak> "<name>"`

Not a command but a note: the lines after it, up to the next `mod` line, belong to this mod. `<pak>` is the mod's pak
file without `.pak`, `<name>` the name to show; the name may be left out. `mod -` ends it – the lines after it belong to
no mod (pieces of the base game, for example).

It only serves the check: when the pak is not installed, the check names the mod once with its number of lines instead of
listing every piece as unknown.

## Slots

`Bra`, `Shirt`, `Top`, `Sweater`, `Coat`, `Corset`, `Briefs`, `Pants`, `Panties`, `Leggings`, `Skirt`, `Garter`, `Socks`,
`Loose`, `Suit`, `Dress`, `Leotard`, `Swim`, `Shoes`, `Boots`, `Belt`, `Arms`, `Gloves`, `Neck`, `Necklace`, `Glasses`,
`Ears`, `Headwear`, `Mask`, `Tail`, `Backpack`, `Holster`, `Acc`

These are the game's own slot names (version 0.6.x). A slot the installed game does not know is reported as a faulty line.

## Where it is kept

Slot assignments are in `Saved/SaveGames/AltUI_SlotOverrides.sav`, for all save games. A script changes only AltUI's own
files of this kind; it cannot touch the game's save games, files on disk or anything outside AltUI's settings.
