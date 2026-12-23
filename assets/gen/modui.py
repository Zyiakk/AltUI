"""The Mods tab's contract with other mods - the single source for the generator, the example mod and the tests.

A mod lists its entries in /Game/Mod/<Pak>/AltUI_Entries (row struct S_AltUIModEntry) and their fields in
/Game/Mod/<Pak>/AltUI_Fields (S_AltUIModField). Its actor implements BPI_AltUIMod: AltUI reads each field with
Get AltUI Value and reports every change with On AltUI Changed. One number per field: a toggle is 0/1, a slider or
number its value, a choice the option index, a button always 1. Color fields go through Get AltUI Color / On AltUI Color
Changed, Text fields through Get AltUI Text / On AltUI Text Changed, Info fields only read Get AltUI Text, and Key
fields go through Get AltUI Key / On AltUI Key Changed (the key the player pressed in the panel; an empty key = none).
Get AltUI Greyed tells AltUI which fields to show greyed and locked (2026-11-17).
"""
M = "/Game/Mod/AltUI"
ENTRY_STRUCT = M + "/S_AltUIModEntry"
FIELD_STRUCT = M + "/S_AltUIModField"
LIST_STRUCT = M + "/S_ModFieldList"          # AltUI-internal: map values take no arrays
INTERFACE = M + "/BPI_AltUIMod"
INTERFACE_CLASS = INTERFACE + ".BPI_AltUIMod_C"
ENTRIES_TABLE = "AltUI_Entries"
FIELDS_TABLE = "AltUI_Fields"

ENTRY_MEMBERS = [("Caption", "text", ""), ("Actor", "softclass:/Script/Engine.Actor", ""), ("Order", "int", ""),
                 ("PerFigure", "bool", "")]   # PerFigure (2026-12-14): the page gets a figure row (Jodi, the followers); internal design notes
FIELD_MEMBERS = [("Entry", "name", ""), ("Key", "name", ""), ("Type", "name", ""), ("Label", "text", ""),
                 ("Min", "float", ""), ("Max", "float", ""), ("Step", "float", ""), ("Options", "text", "array"),
                 ("Order", "int", ""), ("NoQuickMenu", "bool", ""),   # NoQuickMenu (2026-11-16): a Button / Toggle field the quick menu does not offer
                 # 2026-12-14 Picture fields (internal design notes), appended: older tables leave them empty
                 ("PicFolder", "string", ""), ("PicPrefix", "string", ""), ("PicCount", "int", ""), ("PicDefault", "softobject:/Script/Engine.Texture2D", "")]
# quick menu: a mod's actions of its own (AltUI_Actions, row struct S_AltUIModAction) - run as On AltUI Changed(Key, 1) on the
# actor of class Actor; Button and Toggle fields of AltUI_Fields are offered as well (a toggle flips: 1 - Get AltUI Value)
ACTION_STRUCT = M + "/S_AltUIModAction"
ACTIONS_TABLE = "AltUI_Actions"
ACTION_MEMBERS = [("Caption", "text", ""), ("Icon", "softobject:/Script/Engine.Texture2D", ""), ("Actor", "softclass:/Script/Engine.Actor", ""),
                  ("Key", "name", ""), ("Order", "int", "")]
# Enemies tab (internal design notes): a mod's own enemies in /Game/Mod/<Pak>/AltUI_Enemies (row struct
# S_AltUIModEnemy) - tiles after the game's kinds, by Order then name; Enemy must derive from Zombie_Base, else the tile is greyed
ENEMY_STRUCT = M + "/S_AltUIModEnemy"
ENEMIES_TABLE = "AltUI_Enemies"
ENEMY_MEMBERS = [("Enemy", "softclass:/Script/Engine.Actor", ""), ("Caption", "text", ""), ("Icon", "softobject:/Script/Engine.Texture2D", ""),
                 ("Order", "int", "")]
# Vehicles for followers (internal design notes): a mod's vehicles in /Game/Mod/<Pak>/AltUI_Vehicles (row struct
# S_AltUIModVehicle); Vehicle must implement BPI_AltUIVehicle (checked on the spawned instance), Spacing in m (<= 0: 15)
VEHICLE_STRUCT = M + "/S_AltUIModVehicle"
VEHICLES_TABLE = "AltUI_Vehicles"
VEHICLE_MEMBERS = [("Vehicle", "softclass:/Script/Engine.Actor", ""), ("Caption", "text", ""), ("Icon", "softobject:/Script/Engine.Texture2D", ""),
                   ("Order", "int", ""), ("Spacing", "float", "")]
QUICK_TYPES = ["Button", "Toggle"]      # field types the quick menu offers (unless the field has NoQuickMenu)
TYPES = ["Header", "Button", "Toggle", "Slider", "Choice", "Number", "Color", "Text", "Info", "Key", "Tab", "Pin", "Search", "Picture", "WeaponSkin"]   # Tab: the fields after it are on that tab (needs a label)
# 2026-11-26 (internal design notes): rows that structure the page - no W_ModField, no value. Pin = the end of
# the fixed head (the fields before it stay above the scroll area), Search = the page gets a search box that filters by label
NO_WIDGET = ["Tab", "Pin", "Search"]
RANGED = ["Slider", "Number"]            # need Min < Max
TEXTUAL = ["Text", "Info", "Picture"]   # read with Get AltUI Text
# 2026-12-14 Picture: chips of the files <PicPrefix><n><ext> (n = 1..PicCount, ext in PIC_EXT) that exist in Saved/SaveGames/<PicFolder>/,
# after a chip for PicDefault; the value is the chosen file name ("Deck_3.jpg"), "" = the default. Previews (2026-12-19): in the aspect of
# PicDefault (pic_thumb_units; square without one), each picture's middle cut to it, written once to
# Saved/SaveGames/<PIC_THUMB_DIR>/<folder and file, "/" and "." as "_">_<w>x<h>.png; a right click on a chip draws its preview again
PICTURE = "Picture"
# 2026-12-23 WeaponSkin (internal design notes): Key = an item row (weapon); AltUI shows that
# weapon's skins as picture chips (row Icon, PicDefault for "Original", nothing rendered) and keeps the choice itself (WeaponSkins)
WEAPON_SKIN = "WeaponSkin"
ACTORLESS = ["WeaponSkin", "Header", "Tab", "Pin", "Search"]   # types that need no mod actor: a page of only these is not "inactive"
PIC_EXT = [".png", ".jpg", ".jpeg"]
PIC_MAX = 100                             # PicCount is clamped to it (every number costs three file checks)
PIC_THUMB_DIR = "SaveGames/AltUI/ModThumbs/"   # under ProjectSavedDir
PIC_THUMB_SHORT = 56.0                    # layout units of a preview's short side (the theme's square previews: 45)
PIC_THUMB_RATIO = 4.0                     # the long side at most this many short sides (a 512 x 2048 deck: exactly 4)
PIC_THUMB_PX = 3                          # preview pixels per layout unit (theme_images.THUMB_PX)
PIC_CHIP = "MPic:"                        # chip group: MPic:<field key>|<file> ("" = the default picture)
FIG_CHIP = "MFig:"                        # chip group: MFig:<figure id> ("" = Jodi)
# 2026-12-14 the figure of a PerFigure page: a separate, optional interface on the mod's actor (BPI_AltUIMod stays as it was) - On AltUI Figure
# (Figure: "" = Jodi, else the follower's id), then AltUI reads every field again with the usual Get functions
FIGURE_INTERFACE = M + "/BPI_AltUIModFigure"
FIGURE_INTERFACE_CLASS = FIGURE_INTERFACE + ".BPI_AltUIModFigure_C"
ON_FIGURE = "On AltUI Figure"
FIGURE_TAG = "AltUI.Figure."              # every figure AltUI spawns carries the actor tag AltUI.Figure.<id> (the same id as in On AltUI Figure)


def pic_files(existing, prefix, count):
    """The chips of a Picture field after the default one, in their order: for n = 1..count (clamped to PIC_MAX), every extension of
    PIC_EXT whose file exists. existing = the file names that exist in the folder (the reference for Mod Pic Files)."""
    out = []
    for n in range(1, max(0, min(count, PIC_MAX)) + 1):
        for ext in PIC_EXT:
            name = "%s%d%s" % (prefix, n, ext)
            if name in existing: out.append(name)
    return out


def pic_thumb_units(w, h):
    """(width, height) in layout units of a Picture field's previews, for its default picture of w x h pixels: the short side
    PIC_THUMB_SHORT, the long one in the picture's aspect, at most PIC_THUMB_RATIO times the short one; no default (0 x 0): square."""
    w, h = max(float(w), 1.0), max(float(h), 1.0)
    if h >= w: return PIC_THUMB_SHORT, PIC_THUMB_SHORT * min(h / w, PIC_THUMB_RATIO)
    return PIC_THUMB_SHORT * min(w / h, PIC_THUMB_RATIO), PIC_THUMB_SHORT


def pic_thumb_px(units):
    """Pixel size of a preview of `units` (layout units)."""
    return tuple(int(round(PIC_THUMB_PX * u)) for u in units)


def pic_thumb_name(folder, file, px):
    """The preview's file name in PIC_THUMB_DIR, its pixel size in it (another aspect draws a new one):
    "DeadSk8/Decks", "Deck_3.jpg", (168, 672) -> "DeadSk8_Decks_Deck_3_jpg_168x672.png"."""
    return (folder.strip("/") + "/" + file).replace("/", "_").replace(".", "_") + "_%dx%d.png" % px


def figure_rows(records, follower_mode=1):
    """The figure row of a PerFigure page: [("", "Jodi")] + (id, name) of every record that is a follower (Mode 1), active and not fallen, in
    the save's order; empty when there is no such follower (the row is hidden then). records: dicts with Id, Name, Mode, Active, Fallen."""
    fol = [(r["Id"], r["Name"]) for r in records if r["Mode"] == follower_mode and r["Active"] and not r["Fallen"]]
    return [("", "Jodi")] + fol if fol else []

GET_VALUE = "Get AltUI Value"
ON_CHANGED = "On AltUI Changed"
GET_COLOR = "Get AltUI Color"; ON_COLOR = "On AltUI Color Changed"   # Color fields
GET_TEXT = "Get AltUI Text"; ON_TEXT = "On AltUI Text Changed"       # Text (both) and Info (read only) fields
GET_KEY = "Get AltUI Key"; ON_KEY = "On AltUI Key Changed"          # Key fields: parameter Pressed (a Key)
KEY_TYPE = "struct:/Script/InputCore.Key"
# 2026-11-17 (internal design notes): the mod greys out a field - asked with the values, for every
# field type but GREYED_SKIP; added last to BPI_AltUIMod: an older copy has no such function, the answer is false = not greyed
GET_GREYED = "Get AltUI Greyed"                                      # parameter Key, output Greyed (bool)
GREYED_SKIP = ["Header", "Info", "Tab", "WeaponSkin"]                               # no value, nothing to grey

# editor test test_mod_enemies: Order first, then the name (Caption, else the row name); a class that is no Zombie_Base and one that
# does not exist are kept but not ok. Expected order: First (0), Alpha, NoName ("T_NoName" = row name), Zed (1), Lamp (2), Gone (3)
TEST_ZOMBIE = "/Game/Project/Zombie/Zombie_Base.Zombie_Base_C"
TEST_ENEMIES = {"T_Zed": {"Enemy": TEST_ZOMBIE, "Caption": "Zed", "Order": 1},
                "T_Alpha": {"Enemy": TEST_ZOMBIE, "Caption": "Alpha", "Order": 1},
                "T_NoName": {"Enemy": TEST_ZOMBIE, "Caption": "", "Order": 1},
                "T_First": {"Enemy": TEST_ZOMBIE, "Caption": "Zz first", "Order": 0},
                "T_Lamp": {"Enemy": "/Script/Engine.PointLight", "Caption": "Lamp", "Order": 2},
                "T_Gone": {"Enemy": "/Game/Mod/AltUIMod_Test/BP_NoSuchEnemy.BP_NoSuchEnemy_C", "Caption": "Gone", "Order": 3}}
TEST_ENEMY_ORDER = ["T_First", "T_Alpha", "T_NoName", "T_Zed", "T_Lamp", "T_Gone"]
TEST_ENEMY_OK = [True, True, True, True, False, False]

# editor test test_mod_vehicles: Order, then name; a missing class is kept but not ok. BP_AltUITestVehicle: gen_vehicle_stub.py
TEST_VEHICLE = "/Game/Mod/AltUIMod_Test/BP_AltUITestVehicle.BP_AltUITestVehicle_C"
TEST_VEHICLES = {"TV_Car": {"Vehicle": TEST_VEHICLE, "Caption": "Car", "Order": 1, "Spacing": 8.0},
                 "TV_Ship": {"Vehicle": TEST_VEHICLE, "Caption": "Ship", "Order": 0, "Spacing": 0.0},
                 "TV_Gone": {"Vehicle": "/Game/Mod/AltUIMod_Test/BP_NoSuchVehicle.BP_NoSuchVehicle_C", "Caption": "Gone", "Order": 2}}
TEST_VEHICLE_ORDER = ["TV_Ship", "TV_Car", "TV_Gone"]
TEST_VEHICLE_OK = [True, True, False]
TEST_VEHICLE_SPACING = [1500.0, 800.0, 1500.0]

TEST_ACTIONS = {"Later": {"Caption": "Later", "Actor": "/Script/Engine.PointLight", "Key": "B", "Order": 2},
                "Sooner": {"Caption": "Sooner", "Actor": "/Script/Engine.PointLight", "Key": "A", "Order": 1}}

# editor test test_text_ids (2026-11-15): a second stub mod whose field row is named like one of AltUIMod_Test's, with other
# texts, and a table with text in every kind of column (own namespace per package; NSLOCTEXT cells keep theirs)
TEST_MOD2 = "AltUIMod_Twin"
TEST_FIELDS2 = {"F_Slider": {"Entry": "Twin", "Key": "Size", "Type": "Choice", "Label": "Twin size", "Options": ["Small", "Big"], "Order": 1}}
TEXTID_INNER = "/Game/Mod/%s/S_TextIdInner" % TEST_MOD2; TEXTID_STRUCT = "/Game/Mod/%s/S_TextId" % TEST_MOD2
TEXTID_TABLE = "/Game/Mod/%s/TextIdTable" % TEST_MOD2; TEXTID_KEPT = "/Game/Mod/%s/TextIdKept" % TEST_MOD2
TEXTID_ROWS = {"R1": {"Caption": "One", "Words": ["w0", "w1"], "Inner": {"Note": "inner"}, "ByName": {"a": "va"}},
               "R2": {"Caption": 'NSLOCTEXT("OwnNs", "OwnKey", "Own")', "Words": [], "Inner": {"Note": 'INVTEXT("fixed")'}, "ByName": {}}}

# editor test test_modui_greyed: an actor of the stub mod that implements BPI_AltUIMod like a mod from before Get AltUI Greyed - it
# fills Get AltUI Value only (TEST_NOGREY_VALUE for every key); Get AltUI Greyed must answer false for it
TEST_NOGREY = "/Game/Mod/AltUIMod_Test/BP_ModNoGreyed"; TEST_NOGREY_VALUE = "7.0"

# editor tests: a stub mod with entries in reverse order and one field for every rule of what is left out
TEST_MOD = "AltUIMod_Test"
TEST_ENTRIES = {"Second": {"Caption": "Second", "Actor": "/Script/Engine.PointLight", "Order": 2},
                "First": {"Caption": "First", "Actor": "/Script/Engine.PointLight", "Order": 1},
                "Empty": {"Caption": "Empty", "Actor": "/Script/Engine.PointLight", "Order": 3},
                "Tabs": {"Caption": "Tabs", "Actor": "/Script/Engine.PointLight", "Order": 4},
                "Pinned": {"Caption": "Pinned", "Actor": "/Script/Engine.PointLight", "Order": 5},
                "PinGap": {"Caption": "PinGap", "Actor": "/Script/Engine.PointLight", "Order": 6},
                "PinLate": {"Caption": "PinLate", "Actor": "/Script/Engine.PointLight", "Order": 7},
                "Figures": {"Caption": "Figures", "Actor": "/Script/Engine.PointLight", "Order": 8, "PerFigure": True}}   # 2026-12-14 figure row + Picture
TEST_FIELDS = {
    "F_Slider": {"Entry": "First", "Key": "Size", "Type": "Slider", "Label": "Size", "Min": 0.0, "Max": 10.0, "Step": 0.5, "Order": 2},
    "F_Header": {"Entry": "First", "Key": "Head", "Type": "Header", "Label": "Section", "Order": 1},
    "F_Toggle": {"Entry": "First", "Key": "On", "Type": "Toggle", "Label": "On", "Order": 3},
    "F_Choice": {"Entry": "Second", "Key": "Mode", "Type": "Choice", "Label": "Mode", "Options": ["A", "B"], "Order": 1},
    "F_Button": {"Entry": "Second", "Key": "Go", "Type": "Button", "Label": "Go", "Order": 2},
    "F_Quiet": {"Entry": "Second", "Key": "Quiet", "Type": "Button", "Label": "Quiet", "Order": 3, "NoQuickMenu": True},   # in the panel, not in the quick menu
    # tabs (internal design notes): lead field, tab A (header folded by default + field, open header + field),
    # an empty tab, tab B, a tab without a label (left out: its field joins tab B). Ids: tabs A, E, #2; headers HA, #1
    "T_Lead": {"Entry": "Tabs", "Key": "Lead", "Type": "Toggle", "Label": "Lead", "Order": 1},
    "T_TabA": {"Entry": "Tabs", "Key": "A", "Type": "Tab", "Label": "Tab A", "Order": 2},
    "T_HeadA": {"Entry": "Tabs", "Key": "HA", "Type": "Header", "Label": "Folded", "Min": 1.0, "Order": 3},
    "T_InA": {"Entry": "Tabs", "Key": "InA", "Type": "Toggle", "Label": "In A", "Order": 4},
    "T_HeadOpen": {"Entry": "Tabs", "Key": "None", "Type": "Header", "Label": "Open", "Order": 5},
    "T_InA2": {"Entry": "Tabs", "Key": "InA2", "Type": "Toggle", "Label": "In A 2", "Order": 6},
    "T_Empty": {"Entry": "Tabs", "Key": "E", "Type": "Tab", "Label": "Empty", "Order": 7},
    "T_TabB": {"Entry": "Tabs", "Key": "None", "Type": "Tab", "Label": "Tab B", "Order": 8},
    "T_InB": {"Entry": "Tabs", "Key": "InB", "Type": "Toggle", "Label": "In B", "Order": 9},
    "T_NoLabel": {"Entry": "Tabs", "Key": "X", "Type": "Tab", "Label": "", "Order": 10},
    "T_InB2": {"Entry": "Tabs", "Key": "InB2", "Type": "Toggle", "Label": "In B 2", "Order": 11},
    # fixed head and search (internal design notes)
    # Pinned: search row, a fixed section, the pin right before the first tab (tab row fixed), a second pin and search (no effect)
    "P_Search": {"Entry": "Pinned", "Key": "S", "Type": "Search", "Label": "Find a setting", "Order": 0},
    "P_Head": {"Entry": "Pinned", "Key": "PH", "Type": "Header", "Label": "Main", "Order": 1},
    "P_On": {"Entry": "Pinned", "Key": "POn", "Type": "Toggle", "Label": "Power", "Order": 2},
    "P_Pin": {"Entry": "Pinned", "Key": "None", "Type": "Pin", "Label": "", "Order": 3},
    "P_TabA": {"Entry": "Pinned", "Key": "A", "Type": "Tab", "Label": "Light", "Order": 10},
    "P_Bright": {"Entry": "Pinned", "Key": "Bright", "Type": "Slider", "Label": "Brightness", "Min": 0.0, "Max": 1.0, "Order": 11},
    "P_HeadSun": {"Entry": "Pinned", "Key": "HS", "Type": "Header", "Label": "Sun", "Min": 1.0, "Order": 12},
    "P_SunB": {"Entry": "Pinned", "Key": "SunB", "Type": "Slider", "Label": "Sun brightness", "Min": 0.0, "Max": 1.0, "Order": 13},
    "P_SunC": {"Entry": "Pinned", "Key": "SunC", "Type": "Color", "Label": "Tint", "Order": 14},
    "P_Pin2": {"Entry": "Pinned", "Key": "None", "Type": "Pin", "Label": "", "Order": 15},
    "P_Search2": {"Entry": "Pinned", "Key": "S2", "Type": "Search", "Label": "x", "Order": 16},
    "P_TabB": {"Entry": "Pinned", "Key": "B", "Type": "Tab", "Label": "Weather", "Order": 20},
    "P_Rain": {"Entry": "Pinned", "Key": "Rain", "Type": "Toggle", "Label": "Rain", "Order": 21},
    "P_Fog": {"Entry": "Pinned", "Key": "Fog", "Type": "Toggle", "Label": "Bright fog", "Order": 22},
    # PinGap: a lead field between the pin and the first tab - the tab row scrolls
    "G_On": {"Entry": "PinGap", "Key": "GOn", "Type": "Toggle", "Label": "Power", "Order": 1},
    "G_Pin": {"Entry": "PinGap", "Key": "None", "Type": "Pin", "Label": "", "Order": 2},
    "G_Lead": {"Entry": "PinGap", "Key": "GLead", "Type": "Toggle", "Label": "Lead", "Order": 3},
    "G_TabA": {"Entry": "PinGap", "Key": "A", "Type": "Tab", "Label": "One", "Order": 4},
    "G_InA": {"Entry": "PinGap", "Key": "GInA", "Type": "Toggle", "Label": "In one", "Order": 5},
    "G_TabB": {"Entry": "PinGap", "Key": "B", "Type": "Tab", "Label": "Two", "Order": 6},
    "G_InB": {"Entry": "PinGap", "Key": "GInB", "Type": "Toggle", "Label": "In two", "Order": 7},
    # PinLate: no tabs; a pin splits the page; a section ends at the pin
    "L_Head": {"Entry": "PinLate", "Key": "LH", "Type": "Header", "Label": "Top", "Order": 1},
    "L_A": {"Entry": "PinLate", "Key": "LA", "Type": "Toggle", "Label": "Alpha", "Order": 2},
    "L_Pin": {"Entry": "PinLate", "Key": "None", "Type": "Pin", "Label": "", "Order": 3},
    "L_B": {"Entry": "PinLate", "Key": "LB", "Type": "Toggle", "Label": "Beta", "Order": 4},
    # 2026-12-14 Figures (PerFigure): a Picture field (files TEST_PIC_FILES in Saved/SaveGames/TEST_PIC_DIR, made by the editor test) and a colour
    "Q_Pic": {"Entry": "Figures", "Key": "Deck", "Type": "Picture", "Label": "Deck", "Order": 1, "PicFolder": "AltUITest/Pics", "PicPrefix": "Pic_", "PicCount": 3,
              "PicDefault": "/Engine/EngineResources/DefaultTexture.DefaultTexture"},
    "Q_Grip": {"Entry": "Figures", "Key": "Grip", "Type": "Color", "Label": "Grip", "Order": 2},
    "Q_WSkin": {"Entry": "Figures", "Key": "UMP45", "Type": "WeaponSkin", "Label": "Skin", "Order": 3},
    # left out: unknown type, choice without options, slider without range, unknown entry
    "X_Type": {"Entry": "First", "Key": "Bad1", "Type": "Colour", "Label": "x", "Order": 9},
    "X_NoOpts": {"Entry": "First", "Key": "Bad2", "Type": "Choice", "Label": "x", "Order": 9},
    "X_Range": {"Entry": "First", "Key": "Bad3", "Type": "Slider", "Label": "x", "Min": 5.0, "Max": 5.0, "Order": 9},
    "X_Entry": {"Entry": "Nowhere", "Key": "Bad4", "Type": "Toggle", "Label": "x", "Order": 9},
}

# editor test test_modui_picture (2026-12-14): the files the test puts into Saved/SaveGames/<TEST_PIC_DIR>/ and the chips expected of Q_Pic; BP_ModFigure
# implements both interfaces - On AltUI Figure keeps the figure, Get AltUI Text answers "<figure>|<key>"
TEST_PIC_DIR = "AltUITest/Pics"
TEST_PIC_FILES = ["Pic_1.png", "Pic_2.jpeg", "Pic_3.jpg", "Pic_3.png", "Pic_4.png", "Other_1.png", "Pic_10.png"]
TEST_PIC_CHIPS = ["Pic_1.png", "Pic_2.jpeg", "Pic_3.png", "Pic_3.jpg"]
TEST_FIGURE = "/Game/Mod/AltUIMod_Test/BP_ModFigure"

# presets for a mod page (internal design notes): the player's own in Saved/SaveGames/<PRESET_SLOT_PREFIX><pak>.sav,
# a mod's own in /Game/Mod/<Pak>/AltUI_Presets (row struct S_AltUIModPreset) - Values: field Key -> value as text, read by the field's type
PRESET_STRUCT = M + "/S_AltUIModPreset"
PRESETS_TABLE = "AltUI_Presets"
PRESET_MEMBERS = [("Entry", "name", ""), ("Caption", "text", ""), ("Icon", "softobject:/Script/Engine.Texture2D", ""), ("Order", "int", ""),
                  ("Values", "name", "map")]   # map value type: string (gen_manager.py)
S_MODPRESET = M + "/S_ModPreset"; SG_MODPRESETS = M + "/SG_ModPresets"; PRESET_SLOT_PREFIX = "AltUI_ModPresets_"; PRESET_VERSION = 1
PRESET_NUM_TYPES = ["Toggle", "Slider", "Number", "Choice"]   # a number per field (Values)
PRESET_TYPES = PRESET_NUM_TYPES + ["Color", "Text"]           # Colors / Texts; Key, Button, Info, Header never go into a preset

# editor tests: shipped presets of the stub mod - one with a key the entry does not have, one with a value that is no number,
# one for an entry the mod does not have (left out by the scan)
TEST_PRESETS = {"Big": {"Entry": "First", "Caption": "Big", "Order": 2, "Values": {"Size": "8", "On": "true", "Nope": "1"}},
                "Small": {"Entry": "First", "Caption": "Small", "Order": 1, "Values": {"Size": "x1", "On": "0"}},
                "Lost": {"Entry": "Nowhere", "Caption": "Lost", "Order": 0, "Values": {}}}
