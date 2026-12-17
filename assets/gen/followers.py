"""Followers and NPCs from looks (internal design notes): the saved record per figure, the save game,
names and constants the manager (gen_manager.py: signatures, structs; gen_manager_ui.py: bodies) and the panel share.

A figure is a BP_AltUIFollower (gen_follower.py). AltUI keeps one S_Follower per figure in its own save AltUI_Followers.sav -
the game never saves our figures - and re-spawns them on every level start: active, not fallen, and either a follower that
follows (at Jodi) or one whose level this is (at its place)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *

VOICES = ["Female_1", "Female_2", "Female_3", "Female_4"]   # the game's NPC voices (NPC_Female.Init Npc Appearance rolls one)
S_FOL = M + "/S_Follower"; SG_FOL = M + "/SG_Followers"; FOL_SLOT = "AltUI_Followers"
W_FOLROW = M + "/W_FolRow"   # one figure in the Followers tab (gen_widgets.py)
S_RAGPART = M + "/S_RagPart"
MODE_FOLLOWER, MODE_NPC = 1, 2
MODE_ENEMY = 4   # a figure that hunts Jodi with the NPC AI (Fol Npc Guard); 3 is taken: FolSpawnMode 3 = new look for a record
FOL_DEFEND_RANGE = 2500.0   # cm: a follower without a target takes an enemy figure this near (Fol Defend)
ENEMY_GUN = "Glock"   # what a new enemy figure gets (with infinite ammo): the NPC AI shoots well, its melee approach is poor
ORDER_FOLLOW, ORDER_STAY = "NpcFollow", "NpcStay"   # Npc_Controller orders (Change Order / Receive Order)
FOL_DIST = 150.0          # spawn distance in front of Jodi (cm)
FOL_SYNC = 10.0           # seconds between two syncs of the figures into the save (position, bag, weapons, fallen)
FOL_NPC_GUARD = 0.25      # seconds between two looks at the NPCs' orders (the game's untargeted follow / attack reaches them too; Fol Npc Guard)
FOL_WATCH = 0.02          # seconds between two looks at the figures' clothes counts (a piece from the game's swap dialog gets AltUI's colours at once)
FOL_START_DELAY = 1.5     # seconds after the manager's BeginPlay before the level's figures come (Jodi placed, level streamed)
FOL_QUICK_RANGE = 1500.0  # quick menu: the looked-at follower at most this far (cm)
FOL_QUICK_CONE = 0.8      # ... and within this cosine of the camera direction (about 37 degrees)
FOL_BRING_ROW = 5         # quick menu "all come to me": figures per row in front of Jodi (middle, then right / left in turn)
FOL_BRING_GAP = 80.0      # ... side by side this far apart (cm, two capsules and a little air)
FOL_BRING_ROWGAP = 90.0   # ... the next row this much further away from her (cm)

# real clothes (internal design notes): a figure's pieces are bag entries of its own, as with
# every NPC of the game. Tiles of the Followers tab: a piece the figure has / a piece in Jodi's backpack.
TILE_FOL_CLOTHES = "folc:"   # folc:<id>:<piece>
TILE_BAG_CLOTHES = "bagc:"   # bagc:<piece>
SEWING_KIT = "SewingKit"     # what repairing a piece costs (InventoryPanel.Repair Clothes)


def bring_offset(k):
    """Place of the k-th figure brought by "all come to me": (side, row) - side in FOL_BRING_GAP steps (0, +1, -1, +2, -2), row 0 at
    FOL_DIST, every FOL_BRING_ROW figures one row further back. Fol Bring All computes the same in its graph."""
    col, row = k % FOL_BRING_ROW, k // FOL_BRING_ROW; half = (col + 1) // 2
    return (half if col % 2 else -half), row


def is_old_record(clothes, worn, hair):
    """A record from before real clothes: its Parts carry clothes and hair as copies (it keeps working that way)."""
    return not clothes and not worn and not hair


def back_to_jodi(piece, jodi_bag):
    """A piece leaving a figure goes into Jodi's backpack - unless it is there already (her wardrobe keeps it anyway)."""
    return piece not in jodi_bag


def relook_returns(old, new):
    """Look ändern: the figure's pieces the new look does not bring again go back to Jodi (order kept)."""
    return [p for p in old if p not in new]


def slot_keys_of(piece, keys):
    """AltUI's slot colour keys (<piece>#<slot>) of one piece."""
    pre = piece + "#"
    return [k for k in keys if k.startswith(pre)]


def new_pieces(before, now):
    """Pieces a figure has now and did not have at the last sync (the game's swap dialog gave them)."""
    return [p for p in now if p not in before]

KIND_LOOK, KIND_JASON = 0, 1   # S_Follower.Kind
STATE_FOLLOWS, STATE_WAITS, STATE_NPC, STATE_INACTIVE, STATE_FALLEN = "Fol_Follows", "Fol_Waits", "Fol_Npc", "Fol_Inactive", "Fol_Fallen"
STATE_ENEMY = "Fol_Enemy"


# Followers tab rows are a table: name, status, then one column per chip in this order. A chip a state does not have leaves its
# column empty, so the chips of all rows stay in line. Widths (layout units) from the longest caption over all languages.
FOL_COLS = [("Follow", ["Fol_Follow"]), ("Wait", ["Fol_Wait"]), ("Here", ["Fol_Here"]), ("Mode", ["Fol_ToNpc", "Fol_ToFollower"]),
            ("Active", ["Fol_Active"]), ("Invuln", ["Fol_Invulnerable"]), ("Ammo", ["Fol_InfAmmo"]), ("Fold", ["Chip_More"]), ("More", ["Chip_More"])]   # Fold: "..." folds the row's tiles; More: gear icon, the menu
FOL_ICON_COLS = ("Invuln", "Ammo")   # chips with a 2:1 symbol instead of the caption (infinity + heart / cartridges), caption as tooltip
FOL_ICON_W = 2 * 18                  # the symbol's width: twice W_SubTab's SUB_ICON
FOL_NAME_W = 150          # name column, the status below it (longer names are cut at its edge; the status sets the minimum)
FOL_ROW_GAP = 12          # space between two rows (and above the first) = the gap between backpack and box (6 + 6)
CHIP_CHAR, CHIP_PAD = 7.5, 24   # chip text (12 pt): units per character; padding + frame of a chip
STATE_CHAR, STATE_PAD = 6.5, 16   # status text (11 pt); gap to the chips


def _longest(keys):
    import strings
    return max(len(t) for k in keys for t in strings.STRINGS[k])


def col_width(keys):
    """Width of a chip column: its longest caption (any language) plus the chip's padding."""
    return int(round(_longest(keys) * CHIP_CHAR + CHIP_PAD))


def _units(t):
    """Text length in characters, a wide (CJK) character counting two."""
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in t)


def column_widths(k, keys):
    """Per language (strings.LANGS order) - a symbol column is as wide as its symbol in every language."""
    import strings
    return [int(FOL_ICON_W + CHIP_PAD)] * len(strings.LANGS) if k in FOL_ICON_COLS else col_widths(keys)


def col_widths(keys):
    """Width of a chip column per language (strings.LANGS order): the longest caption in that language (empty -> English, as
    the panel shows it). Sized for every language at once, the columns no longer fitted one line in the half view once
    the "..." column came (2026-10-20)."""
    import strings
    out = []
    for i, _ in enumerate(strings.LANGS):
        n = max(_units(strings.STRINGS[k][i] or strings.STRINGS[k][0]) for k in keys)
        out.append(int(round(n * CHIP_CHAR + CHIP_PAD)))
    return out


def state_width():
    return int(round(_longest([STATE_FOLLOWS, STATE_WAITS, STATE_NPC, STATE_ENEMY, STATE_INACTIVE, STATE_FALLEN]) * STATE_CHAR + STATE_PAD))


def state_key(mode, order, active, fallen):
    """String key of a figure's status line (strings.py): fallen beats inactive beats mode / order."""
    if fallen: return STATE_FALLEN
    if not active: return STATE_INACTIVE
    if mode == MODE_NPC: return STATE_NPC
    if mode == MODE_ENEMY: return STATE_ENEMY
    return STATE_FOLLOWS if order == ORDER_FOLLOW else STATE_WAITS


def spawn_at_place(mode, order, record_level, level):
    """Where a figure comes on a level start / activation: True = at its saved place, False = in front of Jodi (a following
    follower always comes along; everybody else stays in its level)."""
    following = mode == MODE_FOLLOWER and order == ORDER_FOLLOW
    return (not following) and record_level == level


def comes_on_level_start(active, fallen, mode, order, record_level, level):
    """A figure is spawned on a level start if it is active, not fallen, and either follows Jodi or belongs to this level."""
    if not active or fallen: return False
    return (mode == MODE_FOLLOWER and order == ORDER_FOLLOW) or record_level == level


def structs():
    """S_Follower (one figure) and the save game holding them (bpgen order: after S_RagPart, before the manager)."""
    return [struct(S_FOL, [param("Id", "name"), param("Name", "string"), param("Mode", "int"), param("Order", "name"), param("Active", "bool"),
                           param("Invulnerable", "bool"), param("Fallen", "bool"), param("Parts", "struct:" + S_RAGPART, "array"),
                           param("MorphNames", "name", "array"), param("MorphValues", "float", "array"),
                           param("Items", "name", "map", value_type="int"), param("Guns", "struct:" + P_GUN_S, "array"),
                           param("Level", "string"), param("Where", "struct:/Script/CoreUObject.Transform"),
                           param("Heel", "struct:/Script/CoreUObject.Vector"),   # heels of the look: X Heels Height Ratio, Y Heel Height, Z Feet Additive
                           param("Scales", "float", "array"), param("BodyDef", "struct:" + S_BODYSCALE),   # the look's body sliders (factors) and its body's Body_Scale defaults
                           param("Clothes", "name", "array"), param("Worn", "name", "array"),   # real clothes: its bag's pieces, what it wears
                           param("Colors", "name", "map", value_type=S_LINCOLOR), param("Damage", "name", "map", value_type="float"),   # its Clothes Colors / Save Clothes Damaged
                           param("SlotColors", "name", "map", value_type=S_LINCOLOR),   # AltUI's slot colours of its pieces (<piece>#<slot>)
                           param("Hair", "name"), param("HairColor", S_LINCOLOR),   # its hairstyle (HairstyleTable row) and colour; all empty = an old record
                           # its make-up (worn MakeupTable rows, AltUI's make-up colours): drawn into a target of its own - Jodi's skin
                           # samples one global render target (Skin_RenderTarget), so a copied skin showed HER make-up. Kept false = an old record
                           param("MakeupRows", "name", "array"), param("MakeupColors", "name", "map", value_type=S_LINCOLOR), param("MakeupKept", "bool"),
                           # its voice: VoiceTable row (Character_Base.Play Voice With Name looks it up by Npc Name); None = an old record, gets one on its next spawn
                           param("Voice", "name"),
                           # infinite ammo: BP_AltUIFollower.Count Weapon Ammo says 9999, a reload fills the magazine without taking from its bag; false = an old record
                           param("InfAmmo", "bool"),
                           # what the figure is: KIND_LOOK (BP_AltUIFollower wearing a look) or KIND_JASON (BP_AltUIJason, the story's Jason); 0 = an old record
                           param("Kind", "int"),
                           # gear menu "attackable" off: bCanBeDamaged false - zombies take only figures that can be damaged; false = attackable / an old record
                           param("NoAttack", "bool"),
                           # the look's mutation (mutation.py), drawn into a skin target of its own on spawn; zeros = none / an old record
                           param("Mutation", "struct:/Game/Mod/AltUI/S_Mutation"),
                           # pieces the game tore off (Character_Player_Base.Try to Destruct Clothing takes them out of the bag for good):
                           # gear menu "Restore outfit" gives them back; empty = none / an old record
                           param("Lost", "name", "array"),
                           # the look's outfit: what it wore when made / given a new look - "Restore outfit" puts exactly this on again;
                           # empty = an old record (restore then keeps what it wears and the torn-off pieces)
                           param("Outfit", "name", "array"),
                           # the look's breast / waist (Makeup Data Boobs Size / Waist): set as the figure's breasts size / waist adjust, which its
                           # anim reads (Get Boobs Size / Get Waist Adjust); 0 = an old record (as before: the follower rolls nothing in Init Npc Appearance)
                           param("Boobs", "float"), param("Waist", "float"),
                           # AltUI's material swaps of its pieces (<piece>#<slot> -> "<source piece>#<source slot>"); empty = none / an old record
                           param("SlotMats", "name", "map", value_type="string"),
                           # vehicle for followers: "" like Jodi, "-" none, else "<pak>|<row>" (internal design notes)
                           param("VehicleChoice", "string"),
                           # AltUI's see-through slots of its pieces (sheer.py, same keys and values as Jodi's SlotSheer); empty = none / an old record
                           param("SlotSheer", "name", "map", value_type=S_LINCOLOR)]),
            blueprint(SG_FOL, "/Script/Engine.SaveGame", variables=[var("Followers", "struct:" + S_FOL, "array"), var("Counter", "int")])]
