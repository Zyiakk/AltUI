"""Generates assets/30_manager.json: BP_AltUIManager (data layer, state, actions, debug)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from bpdsl import *
import bodyscale_groups as bg
import lookat
import facemorph as fm
import followers
import weapon_skins as ws
import modui as mu
import reactions as rx
import vehicles as vh
import face as fc
import body_presets as bp
import share_bp as sbp
import vlist as vl
import manual
import multislot as ms
import slotmove as sm
import script as scr
import keepitems as ki
import storysave as ss
import mutation as mutn
import navmap as nmap
import flight_ui as flu
import sheer as shr
import chipskins as cs
import survivor as sv
KODEX_DEFAULT = "Encyclopedia"   # Kodex tab: the first entry of its list
from slots import SLOTS, SLOT_GROUP, GROUPS

# ALTUI_COLORLOG=1: per-save slot colours into AltUI_Log.sav - loads (source, count), sync changes, mirror drops, every
# TKAPlayer write by AltUI (spec 2026-10-11-kleidungsfarben-pro-spielstand). Off in the pak that goes out (test_no_release_log).
COLORLOG = os.environ.get("ALTUI_COLORLOG") == "1"
# MATLOG: material swap measuring build (play test 2026-11-18, findings B and C) - the picker's open / close path and every material
# and colour put on a slot, into AltUI_Log.sav, lines start with "mat: ". Off since 2026-11-21 (play test done); ALTUI_MATLOG=1
# builds it in again (tests/unit/test_no_release_log.py fails while it is on, on purpose).
MATLOG = os.environ.get("ALTUI_MATLOG", "0") == "1"

MGR = M + "/BP_AltUIManager"
E_MID_PATH = "/Script/Engine.MaterialInstanceDynamic"
S_ITEM = M + "/S_ClothesItem"
S_LIST = M + "/S_ItemList"
S_NAMES = M + "/S_NameList"
S_SNAP = M + "/S_Snapshot"
S_COLSLOTS = M + "/S_ColorSlots"
S_MATS = M + "/S_Mats"          # the materials a weapon component had before AltUI touched it, one per slot
S_LOOK = M + "/S_Look"; SG_LOOKS = M + "/SG_Looks"; LOOKS_SLOT = "AltUI_Looks"
S_RAGFIG = M + "/S_RagFigure"; S_RAGPRE = M + "/S_RagPreset"; SG_RAG = M + "/SG_Ragdolls"; RAG_SLOT = "AltUI_Ragdolls"   # Ragdolls presets
S_RAGPOSE = M + "/S_RagPose"   # a pose of its own (per figure type), in SG_Ragdolls.Poses
S_JPOSE = M + "/S_JodiPose"; SG_POSES = M + "/SG_Poses"; POSE_SLOT = "AltUI_Poses"   # custom poses (cposes.py): a ragdoll pose taken over for Jodi, Saved/SaveGames/AltUI_Poses.sav
# animated poses (spec 2026-12-11-animierte-posen-design.md): S_JodiPose keeps its old 8 fields in front, the new ones are appended (old saves read them empty: Frames 0 = a still pose);
# S_PoseProp = a static mesh on a bone, S_PosePartner = the second body (zombie etc.) the recording was made with; its Rot/Offset are frame by frame like the pose's
S_POSEPROP = M + "/S_PoseProp"; S_POSEPARTNER = M + "/S_PosePartner"; BPI_POSES = M + "/BPI_AltUIPoses"
S_THEMEP = M + "/S_ThemePreset"   # a saved colour scheme: the THEME base colours in order + both opacities (Settings.ThemePresets by name)
S_PRESETCOL = M + "/S_PresetColors"   # AltUI's own eye / make-up colours of a make-up preset (the game's preset struct has no room for them)
SG_DRAWERS = M + "/SG_Drawers"; DRAWERS_SLOT = "AltUI_Drawers"; S_DRAWER = M + "/S_Drawer"   # clothes drawers (spec 2026-10-20-drawers-design): Saved/SaveGames/AltUI_Drawers.sav
SG_SLOTMOVE = sm.SG_SLOTMOVE; SLOTMOVE_SLOT = sm.SLOTMOVE_SLOT   # pieces moved to another slot (slotmove.py)
SG_PLAYLISTS = M + "/SG_Playlists"; PLAYLISTS_SLOT = "AltUI_Playlists"; S_PLAYLIST = M + "/S_Playlist"; S_VPLAYLIST = M + "/S_VideoPlaylist"   # playlists of poses and of TV videos (spec 2026-11-22-playlists-tv-controls-design): Saved/SaveGames/AltUI_Playlists.sav
SG_NAMES = M + "/SG_Names"; NAMES_SLOT = "AltUI_Names"; NAMES_VERSION = 1
KEEP_TABLE = M + "/AltUI_KeepLoaded"; KEEP_ROW = "AltUI_Keep"   # Keep Loaded: ItemTable row whose ActorClass holds the manager class for the whole game
SG_MODSCAN = M + "/SG_ModScan"; MODSCAN_SLOT = "AltUI_ModScan"; MODSCAN_VERSION = 1   # Scan Mod Items' result between game starts: Saved/SaveGames/AltUI_ModScan.sav   # custom display names: Saved/SaveGames/AltUI_Names.sav (scripts/altui_names.py exports/imports it)
NAME_KINDS = ["mod", "group", "item", "hair", "skin", "makeup", "preset"]
SG_LOG = M + "/SG_Log"; LOG_SLOT = "AltUI_Log"; LOG_MAX = 30000   # debug log: Saved/SaveGames/AltUI_Log.sav, one FString per line (4000 let the weapon-model chatter push the tile captures out)
T_ITEM = "struct:" + S_ITEM
T_LIST = "struct:" + S_LIST
STRINGTABLE = "/Game/Project/Tables/StringTable.StringTable"
from strings import rows as string_rows, LANGS
from theme import THEME, DERIVED, DERIVED_NAMES, BG_ALPHA, TILE_ALPHA, rgb_lit
S_STR = M + "/S_Strings"; T_STRINGS = M + "/Strings"


# a photo with the free cam (spec 2026-10-28-free-cam-photo): Capture Photo with PhotoView keeps the job here and starts the free cam;
# Take Shot (left click) captures from the free cam's point (PhotoFree), Esc / B take the front photo instead (Shot Fallback)
SHOT_VARS = [var("ShotPending", "bool"), var("ShotTarget", "struct:/Script/CoreUObject.Vector"), var("ShotDistance", "float"), var("ShotRise", "float"),
             var("ShotW", "int"), var("ShotH", "int"), var("ShotDir", "string"), var("ShotFile", "string"), var("ShotKind", "name"), var("ShotNumber", "int"),
             var("ShotFace", "bool"), var("ShotLoc", "struct:/Script/CoreUObject.Vector"), var("ShotRot", "struct:/Script/CoreUObject.Rotator"), var("ShotFov", "float"),
             var("PhotoFree", "bool"), var("ShotWidget", "object:/Script/UMG.UserWidget"),
             var("ShotPP", "struct:/Script/Engine.PostProcessSettings"), var("ShotPPW", "float"), var("ShotTaking", "bool"), var("ShotEnd", "bool")]   # the free cam's post-process; photo taken, not yet written   # ShotLoc / ShotRot / ShotFov: the free cam's pose, kept by Take Shot


def nogrey_value():
    """BP_ModNoGreyed's Get AltUI Value: TEST_NOGREY_VALUE for every key (the editor test sees the call arrive)."""
    g = G()
    g.call("v", K_MATH, "Add_FloatFloat", inp={"A": mu.TEST_NOGREY_VALUE, "B": "0.0"}); g.link("v.ReturnValue", "return.Value"); g.chain("entry", "return")
    return g


def mod_figure_stub():
    """BP_ModFigure (editor test test_modui_picture): implements BPI_AltUIMod and BPI_AltUIModFigure - On AltUI Figure keeps the figure in
    Fig, Get AltUI Text answers "<Fig>|<Key>" (AltUI's call reaches the actor and the figure it announced is the one it reads)."""
    t = G(); t.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@entry.Key"}); t.get("gf", "Fig")
    t.call("c1", K_STR, "Concat_StrStr", inp={"A": "@gf.Fig", "B": "|"}); t.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@ks.ReturnValue"})
    t.link("c2.ReturnValue", "return.Text"); t.chain("entry", "return")
    e = G(); e.event("of", mu.FIGURE_INTERFACE_CLASS, mu.ON_FIGURE); e.set("sf", "Fig", inp={"Fig": "@of.Figure"}); e.chain("of", "sf")
    return blueprint(mu.TEST_FIGURE, "/Script/Engine.Actor", interfaces=[mu.INTERFACE, mu.FIGURE_INTERFACE], variables=[var("Fig", "string", default="-")],
                     functions=[fn(mu.GET_TEXT, graph=t)], event_graph=e)


def pop(g, id, text_pin, exec_prev=None, info=False):
    """The game's notice (Pop Attention) with this text, through the manager's Pop Notice - one node, so callers chain into and out of `id`.
    info: the game's "i" icon instead of the warning triangle (Pop Info Notice), for messages that report success."""
    g.n(id, "call_self", function="Pop Info Notice" if info else "Pop Notice", inp={"content": text_pin})
    return id


def text_from_str(g, id, str_pin):
    g.call(id, K_TXT, "Conv_StringToText", inp={"InString": str_pin}); return "@" + id + ".ReturnValue"


# ---------------- Init Slot Groups ----------------
def f_init_slot_groups():
    g = G()
    g.get("gm", "SlotGroup")
    g.call("clr", K_MAP, "Map_Clear", inp={"TargetMap": "@gm.SlotGroup"})
    chain = ["entry", "clr"]
    for i, s in enumerate(SLOTS):
        g.get("gm%d" % i, "SlotGroup")
        k = g.lit_name("k%d" % i, s); v = g.lit_name("v%d" % i, SLOT_GROUP[s])
        g.call("add%d" % i, K_MAP, "Map_Add", inp={"TargetMap": "@gm%d.SlotGroup" % i, "Key": k, "Value": v})
        chain.append("add%d" % i)
    g.chain(*chain)
    return fn("Init Slot Groups", graph=g)


# ---------------- Order Slots(rows) ----------------
def f_order_slots():
    g = G()
    g.get("gs0", "Slots"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gs0.Slots"})
    for i, grp in enumerate(GROUPS):
        p = "g%d" % i
        g.foreach(p, "@entry.rows")
        g.get(p + "_m", "SlotGroup")
        g.call(p + "_f", K_MAP, "Map_Find", inp={"TargetMap": "@%s_m.SlotGroup" % p, "Key": "@%s.Array Element" % p})
        g.call(p + "_eq", K_MATH, "EqualEqual_NameName", inp={"A": "@%s_f.Value" % p, "B": grp})
        g.branch(p + "_b", "@%s_eq.ReturnValue" % p)
        g.get(p + "_s", "Slots")
        g.call(p + "_add", K_ARR, "Array_Add", inp={"TargetArray": "@%s_s.Slots" % p, "NewItem": "@%s.Array Element" % p})
        g.chain(p, p + "_b", p + "_add")
    g.chain("entry", "clr", "g0")
    for i in range(1, len(GROUPS)):
        g.chain("g%d:Completed" % (i - 1), "g%d" % i)
    # append unknown slots (not in the group map) at the end
    g.foreach("gu", "@entry.rows")
    g.get("gu_s", "Slots"); g.call("gu_c", K_ARR, "Array_Contains", inp={"TargetArray": "@gu_s.Slots", "ItemToFind": "@gu.Array Element"})
    g.call("gu_n", K_MATH, "Not_PreBool", inp={"A": "@gu_c.ReturnValue"})
    g.branch("gu_b", "@gu_n.ReturnValue")
    g.get("gu_s2", "Slots"); g.call("gu_add", K_ARR, "Array_Add", inp={"TargetArray": "@gu_s2.Slots", "NewItem": "@gu.Array Element"})
    g.get("gu_m", "SlotGroup"); g.call("gu_madd", K_MAP, "Map_Add", inp={"TargetMap": "@gu_m.SlotGroup", "Key": "@gu.Array Element", "Value": g.lit_name("gu_acc", "Accessories")})
    g.chain("g%d:Completed" % (len(GROUPS) - 1), "gu")
    g.chain("gu", "gu_b", "gu_add", "gu_madd")
    return fn("Order Slots", [param("rows", "name", "array")], graph=g)


# ---------------- Sort Key(s) -> key ----------------
def f_sort_key():
    g = G()
    g.call("low", K_STR, "ToLower", inp={"SourceString": "@entry.s"})
    g.set("st", "TmpStr", inp={"TmpStr": "@low.ReturnValue"})
    g.set("k0", "TmpKey", inp={"TmpKey": "0"})
    g.n("fl", "macro", name="ForLoop", inp={"First Index": "0", "Last Index": "11"})
    # ord = (Index < Len) ? FindSubstring(Alphabet, ch)+1 : 0
    g.get("gts", "TmpStr"); g.call("len", K_STR, "Len", inp={"S": "@gts.TmpStr"})
    g.call("lt", K_MATH, "Less_IntInt", inp={"A": "@fl.Index", "B": "@len.ReturnValue"})
    g.get("gts2", "TmpStr"); g.call("ch", K_STR, "GetSubstring", inp={"SourceString": "@gts2.TmpStr", "StartIndex": "@fl.Index", "Length": "1"})
    g.get("ga", "Alphabet"); g.call("fs", K_STR, "FindSubstring", inp={"SearchIn": "@ga.Alphabet", "Substring": "@ch.ReturnValue", "bUseCase": "false", "bSearchFromEnd": "false", "StartPosition": "-1"})
    g.call("ord1", K_MATH, "Add_IntInt", inp={"A": "@fs.ReturnValue", "B": "1"})
    g.call("ord", K_MATH, "SelectInt", inp={"A": "@ord1.ReturnValue", "B": "0", "bPickA": "@lt.ReturnValue"})
    g.get("gk", "TmpKey"); g.call("mul", K_MATH, "Multiply_Int64Int64", inp={"A": "@gk.TmpKey", "B": "37"})
    g.call("c64", K_MATH, "Conv_IntToInt64", inp={"InInt": "@ord.ReturnValue"})
    g.call("add", K_MATH, "Add_Int64Int64", inp={"A": "@mul.ReturnValue", "B": "@c64.ReturnValue"})
    g.set("sk", "TmpKey", inp={"TmpKey": "@add.ReturnValue"})
    g.get("gk2", "TmpKey")
    g.link("gk2.TmpKey", "return.key")
    g.chain("entry", "st", "k0", "fl")
    g.chain("fl", "sk")                 # LoopBody
    g.chain("fl:Completed", "return")
    return fn("Sort Key", [param("s", "string")], [param("key", "int64")], graph=g)


# ---------------- Default Name(row) / Display Name(kind, row) -> s  (pure) ----------------
def f_default_name():
    """String-table entry for the row, else the row name (the game's own display names)."""
    g = G()
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"})
    g.call("reg", K_STT, "IsRegisteredTableEntry", inp={"TableId": STRINGTABLE, "Key": "@n2s.ReturnValue"})
    g.call("src", K_STT, "GetTableEntrySourceString", inp={"TableId": STRINGTABLE, "Key": "@n2s.ReturnValue"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@src.ReturnValue", "B": "@n2s.ReturnValue", "bPickA": "@reg.ReturnValue"}); g.link("sel.ReturnValue", "return.s")
    return fn("Default Name", [param("row", "name")], [param("s", "string")], graph=g, pure=True)


def f_display_name():
    """Custom name (SG_Names) -> else Default Name (string table for items; row name for hair/skin/makeup, whose tables carry no text)."""
    g = G()
    g.call("isi", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "item"})
    g.n("dn", "call_self", function="Default Name", inp={"row": "@entry.row"}); g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"})
    g.call("dsel", K_MATH, "SelectString", inp={"A": "@dn.s", "B": "@n2s.ReturnValue", "bPickA": "@isi.ReturnValue"})
    g.n("csn", "call_self", function="Chip Skin Name", inp={"row": "@entry.row"})   # an own skin of a body chip: "Adeline (MY Body)" (chipskins.py)
    g.call("isk", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "skin"}); g.call("uck", K_MATH, "BooleanAND", inp={"A": "@isk.ReturnValue", "B": "@csn.found"})
    g.call("dsel2", K_MATH, "SelectString", inp={"A": "@csn.s", "B": "@dsel.ReturnValue", "bPickA": "@uck.ReturnValue"})
    g.n("sn", "call_self", function="Shown Name", inp={"kind": "@entry.kind", "row": "@entry.row", "default": "@dsel2.ReturnValue"}); g.link("sn.name", "return.s")
    return fn("Display Name", [param("kind", "name"), param("row", "name")], [param("s", "string")], graph=g, pure=True)


# ---------------- Scan Mod Items(): ItemOriginMod["<table>:<row>"] = mod folder of every row of every mod table (clothes, hairstyles, skins, makeup, eyes, poses) ----------------
# The loader appends mod rows to the game's tables, so DoesDataTableRowExist says nothing about the origin. DLC_MainTable has one row per mounted mod pak (= mod folder).
# One key per table: the same row name in two tables (clothes "1" and hairstyle "1", eyes "1" and pose "1") are different things of
# possibly different mods (2026-10-10: Iris eyes 1..20 showed as brefg's poses). "look:<row>" is the appearance page's view of skin,
# eye and make-up rows, which it tells apart by row name only (Look Type Of: SkinTable, then EyeTable, then MakeupTable):
# a mod row gets it only when no table earlier in that order has a row of that name.
# Third column: the name in the mod's DLC row (DLC_Struct.Tables) under which the game's loader (TKA_GameInstance.Load DLC, map
# "dlc tables") merges that table; a table that is not listed there is never merged, so its rows are not in the game.
MOD_TABLES = [("Mod_ClothesTable", "item", "Clothes"), ("Mod_HairstyleTable", "hair", "Hairstyle"), ("Mod_SkinTable", "skin", "Skin"),
              ("Mod_MakeupTable", "makeup", "Makeup"), ("Mod_EyesTable", "eye", "Eyes"), ("Mod_AnimationTable", "pose", "Animations")]
LOOK_BEFORE = {"skin": [], "eye": [P_SKIN_T], "makeup": [P_SKIN_T, P_EYE_T]}   # tables that win over a row of this kind on the appearance page


def f_scan_mod_items():
    """ItemOriginMod["<kind>:<row>"] (+ "look:<row>") = mod folder for every row of every mod table; ModCaption[mod] = DLC caption (row name if empty); ModList = mods with a table."""
    g = G()
    g.get("go", "ItemOriginMod"); g.call("mc", K_MAP, "Map_Clear", inp={"TargetMap": "@go.ItemOriginMod"})
    g.get("gc", "ModCaption"); g.call("cc", K_MAP, "Map_Clear", inp={"TargetMap": "@gc.ModCaption"})
    g.get("gl", "ModList"); g.call("lc", K_ARR, "Array_Clear", inp={"TargetArray": "@gl.ModList"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_DLC_T}); g.foreach("fe", "@rn.OutRowNames")
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    # caption of the mod (DLC row), row name as fallback
    g.n("row", "get_row", table=P_DLC_T, inp={"RowName": "@fe.Array Element"}); g.brk("br", P_DLC_S, "@row.OutRow")
    g.call("ce", K_TXT, "TextIsEmpty", inp={"InText": "@br.Caption"}); g.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@br.Caption"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@n2s.ReturnValue", "B": "@cs.ReturnValue", "bPickA": "@ce.ReturnValue"}); g.call("ct", K_TXT, "Conv_StringToText", inp={"InString": "@sel.ReturnValue"})
    g.set("stt", "TmpText", inp={"TmpText": "@ct.ReturnValue"}); g.set("sf", "TmpFound", inp={"TmpFound": "false"})
    g.chain("fe", "row", "stt", "sf"); g.chain("row:Row Not Found", "stt"); prev = "sf"
    # a table is loaded only when the mod's DLC row lists it, as the game's loader does: ~700 mods x 6 load attempts (most of them
    # for files that do not exist) were ~2.5 s of every level start, a FileExists before each still 1.5 s (2026-11-14)
    for i, (tbl, kind, key) in enumerate(MOD_TABLES):
        p = "t%d" % i; bx, ck, dt = p + "_bx", p + "_ck", "@%s_ck.AsData Table" % p
        g.call(p + "_has", K_ARR, "Array_Contains", inp={"TargetArray": "@br.Tables", "ItemToFind": g.lit_name(p + "_k", key)}); g.branch(bx, "@%s_has.ReturnValue" % p)
        g.call(p + "_c1", K_STR, "Concat_StrStr", inp={"A": "/Game/Mod/", "B": "@n2s.ReturnValue"}); g.call(p + "_c2", K_STR, "Concat_StrStr", inp={"A": "@%s_c1.ReturnValue" % p, "B": "/%s.%s" % (tbl, tbl)})
        g.call(p + "_sp", K_SYS, "MakeSoftObjectPath", inp={"PathString": "@%s_c2.ReturnValue" % p}); g.call(p + "_sr", K_SYS, "Conv_SoftObjPathToSoftObjRef", inp={"SoftObjectPath": "@%s_sp.ReturnValue" % p})
        g.call(p + "_ld", K_SYS, "LoadAsset_Blocking", inp={"Asset": "@%s_sr.ReturnValue" % p}); g.cast(ck, E_DATATABLE, "@%s_ld.ReturnValue" % p, pure=False); g.chain(bx, p + "_ld", ck)
        g.call("rows%d" % i, K_DT, "GetDataTableRowNames", inp={"Table": dt}); g.foreach("fr%d" % i, "@rows%d.OutRowNames" % i)
        g.call("rs%d" % i, K_STR, "Conv_NameToString", inp={"InName": "@fr%d.Array Element" % i}); g.call("ks%d" % i, K_STR, "Concat_StrStr", inp={"A": kind + ":", "B": "@rs%d.ReturnValue" % i})
        g.call("kn%d" % i, K_STR, "Conv_StringToName", inp={"InString": "@ks%d.ReturnValue" % i})
        g.get("go%d" % i, "ItemOriginMod"); g.call("ma%d" % i, K_MAP, "Map_Add", inp={"TargetMap": "@go%d.ItemOriginMod" % i, "Key": "@kn%d.ReturnValue" % i, "Value": "@fe.Array Element"})
        g.set("sf%d" % i, "TmpFound", inp={"TmpFound": "true"})
        g.chain(prev, bx); g.chain(ck, "sf%d" % i, "rows%d" % i, "fr%d" % i); g.chain("fr%d" % i, "ma%d" % i)
        if kind in LOOK_BEFORE:
            g.call("ls%d" % i, K_STR, "Concat_StrStr", inp={"A": "look:", "B": "@rs%d.ReturnValue" % i}); g.call("ln%d" % i, K_STR, "Conv_StringToName", inp={"InString": "@ls%d.ReturnValue" % i})
            g.get("glo%d" % i, "ItemOriginMod"); g.call("lma%d" % i, K_MAP, "Map_Add", inp={"TargetMap": "@glo%d.ItemOriginMod" % i, "Key": "@ln%d.ReturnValue" % i, "Value": "@fe.Array Element"})
            ok, ex = "true", []
            for j, t in enumerate(LOOK_BEFORE[kind]):   # DoesDataTableRowExist has exec pins
                x = "dx%d_%d" % (i, j); g.call(x, K_DT, "DoesDataTableRowExist", inp={"Table": t, "RowName": "@fr%d.Array Element" % i}); ex.append(x)
                g.call(x + "n", K_MATH, "Not_PreBool", inp={"A": "@%s.ReturnValue" % x}); g.call(x + "a", K_MATH, "BooleanAND", inp={"A": ok, "B": "@%sn.ReturnValue" % x}); ok = "@%sa.ReturnValue" % x
            g.branch("bl%d" % i, ok); g.chain("ma%d" % i, *ex, "bl%d" % i, "lma%d" % i)
        nxt = "t%d_bx" % (i + 1) if i + 1 < len(MOD_TABLES) else "bf"
        g.chain(bx + ":else", nxt); g.chain(ck + ":CastFailed", nxt)   # table not listed / not loadable -> next table kind
        prev = "fr%d:Completed" % i
    # mod had at least one table -> ModList + ModCaption. A weapon mod (ws.MOD_PREFIXES; skins / models / sounds, scanned by the
    # Weapons tab) has none of these tables but belongs in the list as well - Manage › Mods names it, "Rename mod…" of a weapon tile jumps there
    wp = None
    for i, pref in enumerate(ws.MOD_PREFIXES):
        g.call("wsw%d" % i, K_STR, "StartsWith", inp={"SourceString": "@n2s.ReturnValue", "InPrefix": pref, "SearchCase": "CaseSensitive"})
        if wp is None: wp = "@wsw%d.ReturnValue" % i
        else: g.call("wor%d" % i, K_MATH, "BooleanOR", inp={"A": wp, "B": "@wsw%d.ReturnValue" % i}); wp = "@wor%d.ReturnValue" % i
    g.get("gf", "TmpFound"); g.call("fw", K_MATH, "BooleanOR", inp={"A": "@gf.TmpFound", "B": wp}); g.branch("bf", "@fw.ReturnValue")
    g.get("gl2", "ModList"); g.call("la", K_ARR, "Array_Add", inp={"TargetArray": "@gl2.ModList", "NewItem": "@fe.Array Element"})
    g.get("gc2", "ModCaption"); g.get("gtt", "TmpText"); g.call("ca", K_MAP, "Map_Add", inp={"TargetMap": "@gc2.ModCaption", "Key": "@fe.Array Element", "Value": "@gtt.TmpText"})
    g.chain("entry", "mc", "cc", "lc", "rn", "fe"); g.chain(prev, "bf", "la", "ca")
    # 2026-11-14 measuring: table loads and row entries summed; listed in Build Catalog's acc lines
    perf_acc(g, spans=[("t%d_ld" % i, "t%d_ld" % i, "smi load " + t[2]) for i, t in enumerate(MOD_TABLES)] + [("ma%d" % i, "ma%d" % i, "smi rows") for i in range(len(MOD_TABLES))])
    return fn("Scan Mod Items", graph=g)


# ---------------- Mod Origins(): Scan Mod Items' result from AltUI_ModScan.sav while the mods are the same ----------------
# 2026-11-15: the mods' tables are not in memory at a level start (the game copies their rows into its own tables at game start and
# lets them go), so Scan Mod Items loaded several hundred packages per level (0.9-1.3 s). The result only changes with the mods:
# it is kept with what it was made from and used again while all of that is unchanged -
#  * the mod list: per DLC row its name, caption, version and Tables (ModScanSig),
#  * every row name of the six game tables the mods' rows go into, in order (a new, removed or renamed piece),
#  * how many clothes rows have a mesh in a mod folder (a mod that takes over a vanilla row under its name).
# Anything else: Manage › "Read mods again" (Mod Rescan).
GAME_ROW_TABLES = [("item", P_CT), ("hair", P_HAIR_T), ("skin", P_SKIN_T), ("makeup", P_MAKEUP_T), ("eye", P_EYE_T), ("pose", P_ANIM_T)]


def f_mod_scan_sig():
    """ModScanSig = one line per DLC row "<row>|<caption>|<version>|<table>,<table>..." (the installed mods as the game lists them)."""
    g = G()
    g.get("gs", "ModScanSig"); g.call("sc", K_ARR, "Array_Clear", inp={"TargetArray": "@gs.ModScanSig"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_DLC_T}); g.foreach("fe", "@rn.OutRowNames")
    g.n("row", "get_row", table=P_DLC_T, inp={"RowName": "@fe.Array Element"}, miss="ignore"); g.brk("br", P_DLC_S, "@row.OutRow")
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"}); g.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@br.Caption"})
    g.call("vs", K_STR, "Conv_FloatToString", inp={"InFloat": "@br.Version"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@n2s.ReturnValue", "B": "|"}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@cs.ReturnValue"})
    g.call("c3", K_STR, "Concat_StrStr", inp={"A": "@c2.ReturnValue", "B": "|"}); g.call("c4", K_STR, "Concat_StrStr", inp={"A": "@c3.ReturnValue", "B": "@vs.ReturnValue"})
    g.call("c5", K_STR, "Concat_StrStr", inp={"A": "@c4.ReturnValue", "B": "|"}); g.set("st", "ModScanTmp", inp={"ModScanTmp": "@c5.ReturnValue"})
    g.foreach("ft", "@br.Tables"); g.call("tn", K_STR, "Conv_NameToString", inp={"InName": "@ft.Array Element"})
    g.get("gt", "ModScanTmp"); g.call("t1", K_STR, "Concat_StrStr", inp={"A": "@gt.ModScanTmp", "B": "@tn.ReturnValue"}); g.call("t2", K_STR, "Concat_StrStr", inp={"A": "@t1.ReturnValue", "B": ","})
    g.set("st2", "ModScanTmp", inp={"ModScanTmp": "@t2.ReturnValue"})
    g.get("gs2", "ModScanSig"); g.get("gt2", "ModScanTmp"); g.call("sa", K_ARR, "Array_Add", inp={"TargetArray": "@gs2.ModScanSig", "NewItem": "@gt2.ModScanTmp"})
    g.chain("entry", "sc", "rn", "fe"); g.chain("fe", "row", "st", "ft"); g.chain("row:Row Not Found", "st"); g.chain("ft", "st2"); g.chain("ft:Completed", "sa")
    return fn("Mod Scan Sig", graph=g)


def f_mod_mesh_count():
    """ModScanMeshN = clothes rows whose mesh lies in a mod folder (catches a mod that takes over a vanilla row under its name)."""
    g = G()
    g.set("m0", "ModScanMeshN", inp={"ModScanMeshN": "0"})
    g.call("cr", K_DT, "GetDataTableRowNames", inp={"Table": P_CT}); g.foreach("fc", "@cr.OutRowNames")
    g.n("crow", "get_row", table=P_CT, inp={"RowName": "@fc.Array Element"}, miss="ignore"); g.brk("bc", P_CS, "@crow.OutRow")
    g.call("pn", K_SYS, "GetPathName", inp={"Object": "@bc.Mesh"}); g.call("sw", K_STR, "StartsWith", inp={"SourceString": "@pn.ReturnValue", "InPrefix": "/Game/Mod/", "SearchCase": "IgnoreCase"})
    g.branch("bm", "@sw.ReturnValue"); g.get("gm", "ModScanMeshN"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gm.ModScanMeshN", "B": "1"}); g.set("m1", "ModScanMeshN", inp={"ModScanMeshN": "@inc.ReturnValue"})
    g.chain("entry", "m0", "cr", "fc"); g.chain("fc", "crow", "bm", "m1")
    return fn("Mod Mesh Count", graph=g)


def f_mod_origins():
    """ItemOriginMod / ModCaption / ModList: from AltUI_ModScan.sav when it was made from the same mods and rows (see above), else Scan Mod Items
    and the result saved."""
    g = G()
    g.get("gsq", "ModScanSig"); g.call("sqn", K_ARR, "Array_Length", inp={"TargetArray": "@gsq.ModScanSig"}); g.call("sq0", K_MATH, "EqualEqual_IntInt", inp={"A": "@sqn.ReturnValue", "B": "0"})
    g.branch("bsq", "@sq0.ReturnValue"); g.n("sig", "call_self", function="Mod Scan Sig"); g.n("mmc", "call_self", function="Mod Mesh Count")   # the sig: Mod File Index made it at BeginPlay
    g.get("gmv", "ModScan"); g.call("mv", K_SYS, "IsValid", inp={"Object": "@gmv.ModScan"}); g.branch("bmv", "@mv.ReturnValue")   # loaded there too
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": MODSCAN_SLOT, "UserIndex": "0"}); g.branch("bex", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": MODSCAN_SLOT, "UserIndex": "0"}); g.cast("cl", SG_MODSCAN, "@ld.ReturnValue", pure=False)
    g.set("sm", "ModScan", inp={"ModScan": "@cl.AsSG_ModScan"})
    def sg(id, var):
        g.get(id, var, cls=SG_MODSCAN); g.get(id + "_o", "ModScan"); g.link(id + "_o.ModScan", id + ".self"); return "@%s.%s" % (id, var)
    # version, number of mods, clothes rows with a mod mesh
    g.call("veq", K_MATH, "EqualEqual_IntInt", inp={"A": sg("gv", "SaveVersion"), "B": str(MODSCAN_VERSION)})
    g.call("sl1", K_ARR, "Array_Length", inp={"TargetArray": sg("gsg", "Sig")}); g.get("gms", "ModScanSig"); g.call("sl2", K_ARR, "Array_Length", inp={"TargetArray": "@gms.ModScanSig"})
    g.call("leq", K_MATH, "EqualEqual_IntInt", inp={"A": "@sl1.ReturnValue", "B": "@sl2.ReturnValue"})
    g.get("gmn", "ModScanMeshN"); g.call("meq", K_MATH, "EqualEqual_IntInt", inp={"A": sg("gmn2", "MeshN"), "B": "@gmn.ModScanMeshN"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@veq.ReturnValue", "B": "@leq.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@meq.ReturnValue"})
    g.set("ok0", "ModScanOk", inp={"ModScanOk": "@a2.ReturnValue"}); g.get("gok0", "ModScanOk"); g.branch("bok0", "@gok0.ModScanOk")
    # every mod line the same (case-sensitive)
    g.get("gms2", "ModScanSig"); g.foreach("fs", "@gms2.ModScanSig")
    g.call("sge", K_ARR, "Array_Get", inp={"TargetArray": sg("gsg2", "Sig"), "Index": "@fs.Array Index"})
    g.call("sne", K_STR, "NotEqual_StrStr", inp={"A": "@sge.Item", "B": "@fs.Array Element"}); g.branch("bsn", "@sne.ReturnValue")
    g.set("okf", "ModScanOk", inp={"ModScanOk": "false"}); g.chain("bsn", "okf")   # no early exit: equal lists are the normal case
    g.set("okr", "ModScanOk", inp={"ModScanOk": "false"})
    g.chain("entry", "bsq", "sig", "mmc"); g.chain("bsq:else", "mmc"); g.chain("mmc", "okr", "bmv", "ok0"); g.chain("bmv:else", "ex", "bex", "ld", "cl", "sm", "ok0")
    g.chain("ok0", "bok0", "fs"); g.chain("fs", "bsn")
    if PERFLOG:   # which check sent it to the scan: first mismatch only
        def lg(tag, parts):
            expr = parts[0]
            for i, x in enumerate(parts[1:]):
                g.call("dc%s_%d" % (tag, i), K_STR, "Concat_StrStr", inp={"A": expr, "B": x}); expr = "@dc%s_%d.ReturnValue" % (tag, i)
            g.n("dl" + tag, "call_self", function="Log Line", inp={"text": expr}); return "dl" + tag
        def ins(a, b, *ids):   # a -> ids -> b in the chain that has a -> b
            for c in g.exec:
                for k in range(len(c) - 1):
                    if c[k] == a and c[k + 1] == b: c[k + 1:k + 1] = list(ids); return
            raise AssertionError((a, b))
        def i2s(tag, e): g.call("di" + tag, K_STR, "Conv_IntToString", inp={"InInt": e}); return "@di%s.ReturnValue" % tag
        def b2s(tag, e): g.call("db" + tag, K_STR, "Conv_BoolToString", inp={"InBool": e}); return "@db%s.ReturnValue" % tag
        d0 = lg("0", ["modscan ver=", b2s("v", "@veq.ReturnValue"), " sig saved=", i2s("s1", "@sl1.ReturnValue"), " now=", i2s("s2", "@sl2.ReturnValue"),
                      " mesh saved=", i2s("m1", "@gmn2.MeshN"), " now=", i2s("m2", "@gmn.ModScanMeshN")])
        ins("ok0", "bok0", d0)
        g.get("dgs", "ModScanOk"); g.branch("dbs", "@dgs.ModScanOk")
        ds = lg("s", ["modscan sig i=", i2s("si", "@fs.Array Index"), " saved=", "@sge.Item", " now=", "@fs.Array Element"])
        ins("bsn", "okf", "dbs", ds); g.chain("dbs:else", "okf")
    prev = "fs:Completed"
    # every row name of the six game tables, in order
    for i, (kind, tbl) in enumerate(GAME_ROW_TABLES):
        p = "r%d" % i
        g.get(p + "_go", "ModScanOk"); g.branch(p + "_b", "@%s_go.ModScanOk" % p)
        if prev: g.chain(prev, p + "_b")
        g.call(p + "_rn", K_DT, "GetDataTableRowNames", inp={"Table": tbl})
        g.call(p + "_mf", K_MAP, "Map_Find", inp={"TargetMap": sg(p + "_gr", "Rows"), "Key": g.lit_name(p + "_k", kind)}); g.brk(p + "_br", S_NAMES, "@%s_mf.Value" % p)
        g.set(p + "_sn", "ModScanNames", inp={"ModScanNames": "@%s_br.Names" % p})   # once: a pure Map_Find would copy the list for every row
        g.get(p + "_gn", "ModScanNames"); g.call(p + "_l1", K_ARR, "Array_Length", inp={"TargetArray": "@%s_gn.ModScanNames" % p}); g.call(p + "_l2", K_ARR, "Array_Length", inp={"TargetArray": "@%s_rn.OutRowNames" % p})
        g.call(p + "_le", K_MATH, "EqualEqual_IntInt", inp={"A": "@%s_l1.ReturnValue" % p, "B": "@%s_l2.ReturnValue" % p})
        g.call(p + "_ok", K_MATH, "BooleanAND", inp={"A": "@%s_mf.ReturnValue" % p, "B": "@%s_le.ReturnValue" % p}); g.set(p + "_so", "ModScanOk", inp={"ModScanOk": "@%s_ok.ReturnValue" % p})
        g.get(p + "_go2", "ModScanOk"); g.branch(p + "_b2", "@%s_go2.ModScanOk" % p)
        g.foreach(p + "_fe", "@%s_rn.OutRowNames" % p)
        g.get(p + "_gn2", "ModScanNames"); g.call(p + "_ge", K_ARR, "Array_Get", inp={"TargetArray": "@%s_gn2.ModScanNames" % p, "Index": "@%s_fe.Array Index" % p})
        g.call(p + "_ne", K_MATH, "NotEqual_NameName", inp={"A": "@%s_ge.Item" % p, "B": "@%s_fe.Array Element" % p}); g.branch(p + "_bn", "@%s_ne.ReturnValue" % p)
        # "HutaoHair_1" read back from the save is HutaoHair + number 1, the table's row keeps the whole text: unequal as names -> compare the text
        g.call(p + "_s1", K_STR, "Conv_NameToString", inp={"InName": "@%s_ge.Item" % p}); g.call(p + "_s2", K_STR, "Conv_NameToString", inp={"InName": "@%s_fe.Array Element" % p})
        g.call(p + "_se", K_STR, "NotEqual_StriStri", inp={"A": "@%s_s1.ReturnValue" % p, "B": "@%s_s2.ReturnValue" % p}); g.branch(p + "_bs", "@%s_se.ReturnValue" % p)
        g.set(p + "_sf", "ModScanOk", inp={"ModScanOk": "false"})
        g.chain(p + "_b", p + "_rn", p + "_sn", p + "_so", p + "_b2", p + "_fe"); g.chain(p + "_fe", p + "_bn", p + "_bs", p + "_sf")
        if PERFLOG:
            dl = lg(p + "l", ["modscan rows ", kind, " found=", b2s(p + "f", "@%s_mf.ReturnValue" % p), " saved=", i2s(p + "1", "@%s_l1.ReturnValue" % p), " now=", i2s(p + "2", "@%s_l2.ReturnValue" % p)])
            ins(p + "_so", p + "_b2", dl)
            g.get(p + "_dg", "ModScanOk"); g.branch(p + "_db", "@%s_dg.ModScanOk" % p)
            dr = lg(p + "r", ["modscan row ", kind, " i=", i2s(p + "i", "@%s_fe.Array Index" % p), " saved=", "@%s_s1.ReturnValue" % p, " now=", "@%s_s2.ReturnValue" % p])
            ins(p + "_bs", p + "_sf", p + "_db", dr); g.chain(p + "_db:else", p + "_sf")
        nxt = "r%d_b" % (i + 1) if i + 1 < len(GAME_ROW_TABLES) else "fin"
        g.chain(p + "_b:else", nxt); g.chain(p + "_b2:else", nxt); g.chain(p + "_fe:Completed", nxt)
        prev = None
    # all the same -> the saved result; else scan and save
    g.get("gokf", "ModScanOk"); g.branch("fin", "@gokf.ModScanOk")
    g.set("uo", "ItemOriginMod", inp={"ItemOriginMod": sg("gio", "ItemOriginMod")}); g.set("uc", "ModCaption", inp={"ModCaption": sg("gmc", "ModCaption")}); g.set("ul", "ModList", inp={"ModList": sg("gml", "ModList")})
    g.n("scan", "call_self", function="Scan Mod Items"); g.n("save", "call_self", function="Save Mod Scan")
    g.chain("fin", "uo", "uc", "ul"); g.chain("fin:else", "scan", "save")
    g.chain("bex:else", "scan"); g.chain("cl:CastFailed", "scan"); g.chain("bok0:else", "scan")
    return fn("Mod Origins", graph=g)


def f_save_mod_scan():
    """Scan Mod Items' result with what it was made from (Mod Scan Sig, the game tables' row names) -> AltUI_ModScan.sav."""
    g = G()
    g.get("gmv", "ModScan"); g.call("mv", K_SYS, "IsValid", inp={"Object": "@gmv.ModScan"}); g.branch("bmv", "@mv.ReturnValue")   # Mod File Index's part stays
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_MODSCAN}); g.cast("cc", SG_MODSCAN, "@cr.ReturnValue"); g.set("sm", "ModScan", inp={"ModScan": "@cc.AsSG_ModScan"})
    sets = []
    def put(id, var, val):
        g.get(id + "_o", "ModScan"); g.n(id, "set", var=var, cls=SG_MODSCAN, inp={"self": "@%s_o.ModScan" % id, var: val}); sets.append(id)
    g.get("gs", "ModScanSig"); g.get("gm", "ModScanMeshN"); g.get("gi", "ItemOriginMod"); g.get("gc", "ModCaption"); g.get("gl", "ModList")
    put("v", "SaveVersion", str(MODSCAN_VERSION)); put("s", "Sig", "@gs.ModScanSig"); put("m", "MeshN", "@gm.ModScanMeshN")
    put("io", "ItemOriginMod", "@gi.ItemOriginMod"); put("mc", "ModCaption", "@gc.ModCaption"); put("ml", "ModList", "@gl.ModList")
    for i, (kind, tbl) in enumerate(GAME_ROW_TABLES):
        p = "r%d" % i
        g.call(p + "_rn", K_DT, "GetDataTableRowNames", inp={"Table": tbl}); g.make(p + "_mk", S_NAMES, Names="@%s_rn.OutRowNames" % p)
        g.get(p + "_gr", "Rows", cls=SG_MODSCAN); g.get(p + "_o", "ModScan"); g.link(p + "_o.ModScan", p + "_gr.self")
        g.call(p + "_ad", K_MAP, "Map_Add", inp={"TargetMap": "@%s_gr.Rows" % p, "Key": g.lit_name(p + "_k", kind), "Value": "@%s_mk.S_NameList" % p}); sets += [p + "_rn", p + "_ad"]
    g.get("go", "ModScan"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@go.ModScan", "SlotName": MODSCAN_SLOT, "UserIndex": "0"})
    g.chain("entry", "bmv", sets[0]); g.chain("bmv:else", "cr", "sm", sets[0]); g.chain(*sets, "sv")
    return fn("Save Mod Scan", graph=g)


# files a mod may have that AltUI looks for at every level start (Merge Extra Tables, Game Fingerprint, Scan Mod Entries)
MOD_FILES = ["Mod_ExtraItemTable", "Mod_ExtraWeaponTable", mu.ENTRIES_TABLE, mu.ACTIONS_TABLE, mu.ENEMIES_TABLE, mu.VEHICLES_TABLE]   # AltUI_Enemies: Scan Mod Enemies (2026-11-27); AltUI_Vehicles: Scan Mod Vehicles (2026-11-30)
WEAPON_FILES = [ws.TABLE_NAME, ws.MODEL_TABLE_NAME, ws.SOUND_TABLE_NAME]   # only looked for in mods named WeaponAltUI_* (ws.MOD_PREFIXES)
MOD_FILES += WEAPON_FILES
MT_LANES = 6   # Load Mod Tables (gen_manager_ui): loads in flight at once, one async load node and MtPath<k> per lane
assert MOD_FILES[1] == "Mod_ExtraWeaponTable"
MOD_FILES_TAG = "files=" + ",".join(MOD_FILES) + ";weapons=extra"   # last line of FileSig: another list of files -> the saved index is not used


def f_mod_file_index():
    """ModFiles[<table>] = the mods that have Content/Mod/<mod>/<table>.uasset. A FileExists per mod and file was ~0.25 ms, with ~700 mods
    0.6 s of every level start and 0.3 s of the main menu (2026-11-15); kept in AltUI_ModScan.sav (FileSig, Files) while the mod list
    (Mod Scan Sig) is the same, else looked up anew and saved. BeginPlay, before anything that reads it."""
    g = G()
    g.n("sig", "call_self", function="Mod Scan Sig")
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": MODSCAN_SLOT, "UserIndex": "0"}); g.branch("bex", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": MODSCAN_SLOT, "UserIndex": "0"}); g.cast("cl", SG_MODSCAN, "@ld.ReturnValue", pure=False)
    g.set("sm", "ModScan", inp={"ModScan": "@cl.AsSG_ModScan"})
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_MODSCAN}); g.cast("cc", SG_MODSCAN, "@cr.ReturnValue"); g.set("sm2", "ModScan", inp={"ModScan": "@cc.AsSG_ModScan"})
    def sg(id, var):
        g.get(id, var, cls=SG_MODSCAN); g.get(id + "_o", "ModScan"); g.link(id + "_o.ModScan", id + ".self"); return "@%s.%s" % (id, var)
    # the same mods: every line of the saved list equal
    # FileSig = the mod list (Mod Scan Sig) + MOD_FILES_TAG
    g.get("gmss", "ModScanSig"); g.set("smfs", "ModFileSig", inp={"ModFileSig": "@gmss.ModScanSig"})
    g.get("gmfs", "ModFileSig"); g.call("amfs", K_ARR, "Array_Add", inp={"TargetArray": "@gmfs.ModFileSig", "NewItem": g.lit_str("lmft", MOD_FILES_TAG)})
    g.get("gms", "ModFileSig"); g.call("l1", K_ARR, "Array_Length", inp={"TargetArray": sg("gfs", "FileSig")}); g.call("l2", K_ARR, "Array_Length", inp={"TargetArray": "@gms.ModFileSig"})
    g.call("leq", K_MATH, "EqualEqual_IntInt", inp={"A": "@l1.ReturnValue", "B": "@l2.ReturnValue"}); g.set("ok0", "ModFileOk", inp={"ModFileOk": "@leq.ReturnValue"})
    g.get("gok0", "ModFileOk"); g.branch("bok0", "@gok0.ModFileOk")
    g.get("gms2", "ModFileSig"); g.foreach("fs", "@gms2.ModFileSig")
    g.call("sge", K_ARR, "Array_Get", inp={"TargetArray": sg("gfs2", "FileSig"), "Index": "@fs.Array Index"})
    g.call("sne", K_STR, "NotEqual_StrStr", inp={"A": "@sge.Item", "B": "@fs.Array Element"}); g.branch("bsn", "@sne.ReturnValue")
    g.set("okf", "ModFileOk", inp={"ModFileOk": "false"})
    g.get("gokf", "ModFileOk"); g.branch("fin", "@gokf.ModFileOk")
    g.set("use", "ModFiles", inp={"ModFiles": sg("gfl", "Files")})
    # anew: one FileExists per mod and file
    g.get("gmf", "ModFiles"); g.call("mfc", K_MAP, "Map_Clear", inp={"TargetMap": "@gmf.ModFiles"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_DLC_T}); g.foreach("fe", "@rn.OutRowNames")
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    g.call("pcd", K_PATHS, "ProjectContentDir"); g.call("d1", K_STR, "Concat_StrStr", inp={"A": "@pcd.ReturnValue", "B": "Mod/"})
    g.call("d2", K_STR, "Concat_StrStr", inp={"A": "@d1.ReturnValue", "B": "@n2s.ReturnValue"}); g.call("d3", K_STR, "Concat_StrStr", inp={"A": "@d2.ReturnValue", "B": "/"})
    body = []
    for i, tbl in enumerate(MOD_FILES):
        p = "f%d" % i
        g.call(p + "_p", K_STR, "Concat_StrStr", inp={"A": "@d3.ReturnValue", "B": tbl + ".uasset"}); g.call(p + "_x", K_PATHS, "FileExists", inp={"InPath": "@%s_p.ReturnValue" % p})
        g.branch(p + "_b", "@%s_x.ReturnValue" % p)
        g.get(p + "_g", "ModFiles"); g.call(p + "_f", K_MAP, "Map_Find", inp={"TargetMap": "@%s_g.ModFiles" % p, "Key": g.lit_name(p + "_k", tbl)}); g.brk(p + "_br", S_NAMES, "@%s_f.Value" % p)
        g.set(p + "_t", "ModFileTmp", inp={"ModFileTmp": "@%s_br.Names" % p})
        g.get(p + "_g2", "ModFileTmp"); g.call(p + "_a", K_ARR, "Array_Add", inp={"TargetArray": "@%s_g2.ModFileTmp" % p, "NewItem": "@fe.Array Element"})
        g.get(p + "_g3", "ModFileTmp"); g.make(p + "_mk", S_NAMES, Names="@%s_g3.ModFileTmp" % p)
        g.get(p + "_g4", "ModFiles"); g.call(p + "_m", K_MAP, "Map_Add", inp={"TargetMap": "@%s_g4.ModFiles" % p, "Key": g.lit_name(p + "_k2", tbl), "Value": "@%s_mk.S_NameList" % p})
        g.chain(p + "_b", p + "_t", p + "_a", p + "_m"); body.append(p)
    # the weapon tables only in a weapon mod or a mod with its own extra weapon (one pak = one mod): no file checks for the other ~700 mods
    conds = []
    for i, pref in enumerate(ws.MOD_PREFIXES):
        g.call("wp%d" % i, K_STR, "StartsWith", inp={"SourceString": "@n2s.ReturnValue", "InPrefix": pref, "SearchCase": "CaseSensitive"}); conds.append("@wp%d.ReturnValue" % i)
    cond = conds[0]
    for i, c in enumerate(conds[1:]):
        g.call("wo%d" % i, K_MATH, "BooleanOR", inp={"A": cond, "B": c}); cond = "@wo%d.ReturnValue" % i
    g.call("wxor", K_MATH, "BooleanOR", inp={"A": cond, "B": "@f1_x.ReturnValue"}); cond = "@wxor.ReturnValue"   # f1 = Mod_ExtraWeaponTable (MOD_FILES[1]): a mod with its own extra weapon
    g.branch("wpb", cond)
    heads = ["wpb" if tbl == WEAPON_FILES[0] else p + "_b" for p, tbl in zip(body, MOD_FILES)]
    for a, b in zip(body, heads[1:]):
        g.chain(a + "_m", b); g.chain(a + "_b:else", b)
    g.chain("wpb", body[MOD_FILES.index(WEAPON_FILES[0])] + "_b")
    # into the save: the loaded one keeps Scan Mod Items' part
    def put(id, var, val):
        g.get(id + "_o", "ModScan"); g.n(id, "set", var=var, cls=SG_MODSCAN, inp={"self": "@%s_o.ModScan" % id, var: val})
    g.get("gs3", "ModFileSig"); put("pfs", "FileSig", "@gs3.ModFileSig"); g.get("gmf2", "ModFiles"); put("pfl", "Files", "@gmf2.ModFiles")
    g.get("gsv", "ModScan"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gsv.ModScan", "SlotName": MODSCAN_SLOT, "UserIndex": "0"})
    g.chain("entry", "sig", "smfs", "amfs", "ex", "bex", "ld", "cl", "sm", "ok0"); g.chain("bex:else", "cr", "sm2", "ok0"); g.chain("cl:CastFailed", "cr")
    g.chain("ok0", "bok0", "fs"); g.chain("fs", "bsn", "okf"); g.chain("fs:Completed", "fin", "use")
    g.chain("bok0:else", "mfc"); g.chain("fin:else", "mfc"); g.chain("mfc", "rn", "fe"); g.chain("fe", body[0] + "_b")
    put("pwok", "WOk", "false")   # another mod list: the weapon names are read anew (Ensure Weapon Assets)
    g.n("nst", "call_self", function="Now Stamp"); put("prd", "ReadAt", "@nst.t")   # Manage › Overview: "Mods last read"
    g.chain("fe:Completed", "pfs", "pfl", "pwok", "nst", "prd", "sv")
    return fn("Mod File Index", graph=g)


def mod_file_list(g, p, table, var):
    """The mods that have <table> (Mod File Index) into var (a name array of the caller's own): returns (exec node, array pin) for a ForEachLoop."""
    g.get(p + "_g", "ModFiles"); g.call(p + "_f", K_MAP, "Map_Find", inp={"TargetMap": "@%s_g.ModFiles" % p, "Key": g.lit_name(p + "_k", table)}); g.brk(p + "_br", S_NAMES, "@%s_f.Value" % p)
    g.set(p + "_s", var, inp={var: "@%s_br.Names" % p}); g.get(p + "_l", var)
    return p + "_s", "@%s_l.%s" % (p, var)


def f_origin_mod():
    """Mod folder of a row of one table: kind = item / hair / skin / makeup / eye / pose, or look (a skin, eye or make-up row as the appearance page sees it)."""
    g = G(); g.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@entry.kind"}); g.call("k1", K_STR, "Concat_StrStr", inp={"A": "@ks.ReturnValue", "B": ":"})
    g.call("rs", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"}); g.call("k2", K_STR, "Concat_StrStr", inp={"A": "@k1.ReturnValue", "B": "@rs.ReturnValue"})
    g.call("kn", K_STR, "Conv_StringToName", inp={"InString": "@k2.ReturnValue"})
    g.get("go", "ItemOriginMod"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@go.ItemOriginMod", "Key": "@kn.ReturnValue"})
    g.link("mf.ReturnValue", "return.found"); g.link("mf.Value", "return.mod")
    return fn("Origin Mod", [param("kind", "name"), param("row", "name")], [param("found", "bool"), param("mod", "name")], graph=g, pure=True)


def f_row_mod():
    """Origin Mod for a tile kind of the UI (item / hair / skin / makeup / body / pose): skin and makeup (make-up and eyes) tiles are appearance rows -> look;
    wpn = a Weapons tab tile (model / skin / sound of a weapon mod)."""
    g = G(); g.call("isk", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "skin"}); g.call("imk", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "makeup"})
    g.call("il", K_MATH, "BooleanOR", inp={"A": "@isk.ReturnValue", "B": "@imk.ReturnValue"}); g.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@entry.kind"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "look", "B": "@ks.ReturnValue", "bPickA": "@il.ReturnValue"}); g.call("kn", K_STR, "Conv_StringToName", inp={"InString": "@sel.ReturnValue"})
    g.n("om", "call_self", function="Origin Mod", inp={"kind": "@kn.ReturnValue", "row": "@entry.row"})
    # wpn = a tile of the Weapons tab, named "model:<row>" / "sound:<row>" / <skin row>: the weapon scans know their mods
    g.call("iw", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "wpn"}); g.call("niw", K_MATH, "Not_PreBool", inp={"A": "@iw.ReturnValue"})
    g.n("tr", "call_self", function="Weapon Tile Row", inp={"name": "@entry.row"})
    g.n("mm", "call_self", function="Model Mod", inp={"row": "@tr.row"}); g.n("sm", "call_self", function="Sound Mod", inp={"row": "@tr.row"}); g.n("km", "call_self", function="Skin Mod", inp={"row": "@tr.row"})
    g.call("nm", K_MATH, "Not_PreBool", inp={"A": "@tr.model"}); g.call("ns", K_MATH, "Not_PreBool", inp={"A": "@tr.sound"}); g.call("isk2", K_MATH, "BooleanAND", inp={"A": "@nm.ReturnValue", "B": "@ns.ReturnValue"})
    g.call("fm", K_MATH, "BooleanAND", inp={"A": "@tr.model", "B": "@mm.found"}); g.call("fs", K_MATH, "BooleanAND", inp={"A": "@tr.sound", "B": "@sm.found"}); g.call("fk", K_MATH, "BooleanAND", inp={"A": "@isk2.ReturnValue", "B": "@km.found"})
    g.call("f1", K_MATH, "BooleanOR", inp={"A": "@fm.ReturnValue", "B": "@fs.ReturnValue"}); g.call("wf", K_MATH, "BooleanOR", inp={"A": "@f1.ReturnValue", "B": "@fk.ReturnValue"})
    g.call("wfa", K_MATH, "BooleanAND", inp={"A": "@iw.ReturnValue", "B": "@wf.ReturnValue"}); g.call("ofa", K_MATH, "BooleanAND", inp={"A": "@niw.ReturnValue", "B": "@om.found"})
    g.call("fnd", K_MATH, "BooleanOR", inp={"A": "@wfa.ReturnValue", "B": "@ofa.ReturnValue"}); g.link("fnd.ReturnValue", "return.found")
    g.call("mms", K_STR, "Conv_NameToString", inp={"InName": "@mm.mod"}); g.call("sms", K_STR, "Conv_NameToString", inp={"InName": "@sm.mod"}); g.call("kms", K_STR, "Conv_NameToString", inp={"InName": "@km.mod"})
    g.call("w1", K_MATH, "SelectString", inp={"A": "@sms.ReturnValue", "B": "@kms.ReturnValue", "bPickA": "@tr.sound"}); g.call("w2", K_MATH, "SelectString", inp={"A": "@mms.ReturnValue", "B": "@w1.ReturnValue", "bPickA": "@tr.model"})
    g.call("oms", K_STR, "Conv_NameToString", inp={"InName": "@om.mod"}); g.call("ms", K_MATH, "SelectString", inp={"A": "@w2.ReturnValue", "B": "@oms.ReturnValue", "bPickA": "@iw.ReturnValue"})
    g.call("mn", K_STR, "Conv_StringToName", inp={"InString": "@ms.ReturnValue"}); g.link("mn.ReturnValue", "return.mod")
    return fn("Row Mod", [param("kind", "name"), param("row", "name")], [param("found", "bool"), param("mod", "name")], graph=g, pure=True)


def kind_mod(name, kind):
    """Origin Mod with a fixed kind and only a row parameter: simple_menu conditions call a function with `row` alone."""
    g = G(); g.n("om", "call_self", function="Origin Mod", inp={"kind": kind, "row": "@entry.row"}); g.link("om.found", "return.found"); g.link("om.mod", "return.mod")
    return fn(name, [param("row", "name")], [param("found", "bool"), param("mod", "name")], graph=g, pure=True)


def f_item_mod(): return kind_mod("Item Mod", "item")
def f_hair_mod(): return kind_mod("Hair Mod", "hair")
def f_look_mod(): return kind_mod("Look Mod", "look")
def f_pose_mod(): return kind_mod("Pose Mod", "pose")


def f_context_mod():
    """Mod of the context menu's row: ContextOriginKind (set by the menu next to ContextItem) says which table the row is from
    (Row Mod: wpn = a weapon tile of the mod content view)."""
    g = G(); g.get("gk", "ContextOriginKind"); g.n("om", "call_self", function="Row Mod", inp={"kind": "@gk.ContextOriginKind", "row": "@entry.row"})
    g.link("om.found", "return.found"); g.link("om.mod", "return.mod")
    return fn("Context Mod", [param("row", "name")], [param("found", "bool"), param("mod", "name")], graph=g, pure=True)


def f_mod_caption():
    """Shown name of a mod: custom name, else the DLC caption, else the mod folder name."""
    g = G(); g.get("gc", "ModCaption"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gc.ModCaption", "Key": "@entry.mod"})
    g.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@mf.Value"}); g.call("ms", K_STR, "Conv_NameToString", inp={"InName": "@entry.mod"})
    g.call("dsel", K_MATH, "SelectString", inp={"A": "@cs.ReturnValue", "B": "@ms.ReturnValue", "bPickA": "@mf.ReturnValue"})
    g.n("sn", "call_self", function="Shown Name", inp={"kind": "mod", "row": "@entry.mod", "default": "@dsel.ReturnValue"}); g.link("sn.name", "return.s")
    return fn("Mod Caption", [param("mod", "name")], [param("s", "string")], graph=g, pure=True)


# ---------------- Build Catalog() ----------------
# Pass 1 (per table row): item struct -> ItemByName/ItemSlot, row name appended to SlotNames[slot] (name arrays: cheap copies).
# Pass 2 (per slot, in slot order): items inserted into TmpItems by binary search over the parallel key arrays TmpKeys/TmpKeys2
# (int64, no struct copies), then one Map_Add into Catalog; SlotCounts and AllItems ("All") on the way.
# Equal keys keep table order (insert after equals, like the former linear Insert Sorted).
BSEARCH_STEPS = 13   # ForLoop with a fixed bound instead of WhileLoop: 2^13 > any slot; a shipping build has no runaway-loop guard


PERFLOG = os.environ.get("ALTUI_PERFLOG") == "1"


def perf_acc(g, nodes=(), spans=(), dump_after=None, title=""):
    """ALTUI_PERFLOG: time summed over all passes of a loop. nodes: exec node ids, each timed on its own (pure functions it pulls
    count to it); spans: (first id, last id, label) timed from before first to after last; dump_after: node id after which one
    "acc <title>/<label> <ms>" line per label is logged (Perf Acc Dump). Only plain nodes: the default exec output is taken."""
    if not PERFLOG: return
    k = [0]
    def ins(before, after_, label):
        k[0] += 1; s0 = "pas%d" % k[0]; s1 = "paa%d" % k[0]
        g.n(s0, "call_self", function="Perf Acc Start"); g.n(s1, "call_self", function="Perf Acc", inp={"label": label})
        out = []
        for ch in g.exec:
            new = []
            for i, x in enumerate(ch):
                if x == before and i > 0: new.append(s0)
                new.append(x)
                if x == after_ and i < len(ch) - 1: new.append(s1)
            if ch and ch[-1] == after_ and len(ch) > 1: new.append(s1)
            out.append(new)
        g.exec = out
    for n in nodes: ins(n, n, n)
    for a, b, label in spans: ins(a, b, label)
    if dump_after:
        g.n("padump", "call_self", function="Perf Acc Dump", inp={"title": title})
        g.exec = [ch + ["padump"] if ch and ch[-1] == dump_after else ch for ch in g.exec]


CAT_ROWS_PER_TICK = 200   # Catalog Tick: pass-1 rows per frame (~0.07 ms each)
CAT_CLEARED = ("Catalog", "ItemSlot", "ItemByName", "SlotCounts", "SlotNames", "ColorSlotsOf", "MatSlotsOf", "SmOrig")   # SmOrig: slotmove.py


def slot_of_row(g, p, row_pin, brk):
    """Slot name of a ClothesTable row (break brk): its TypeName if Init Slot Groups knows it, else Unknown. Returns the name pin."""
    g.get(p + "gsg", "SlotGroup"); g.call(p + "kn", K_MAP, "Map_Contains", inp={"TargetMap": "@%sgsg.SlotGroup" % p, "Key": "@%s.TypeName" % brk})
    g.call(p + "tns", K_STR, "Conv_NameToString", inp={"InName": "@%s.TypeName" % brk})
    g.call(p + "sel", K_MATH, "SelectString", inp={"A": "@%stns.ReturnValue" % p, "B": "Unknown", "bPickA": "@%skn.ReturnValue" % p})
    g.call(p + "slot", K_STR, "Conv_StringToName", inp={"InString": "@%ssel.ReturnValue" % p}); return "@%sslot.ReturnValue" % p


def f_catalog_begin():
    """The catalog's start, at once (level start, and the first step of Build Catalog): the maps cleared, the mods' origins (Mod Origins),
    the slot order, and ItemSlot complete - Item Slot is read everywhere (wearing, outfits, Fix Loaded Underwear at level start).
    The rest (display names, sort keys, the per-slot lists) follows in Catalog Rows / Catalog Slot: in the background from Catalog
    Tick, or at once in Build Catalog / Ensure Catalog. 2026-11-16: Build Catalog was ~0.7 s of every level start."""
    g = G()
    for i, m in enumerate(CAT_CLEARED):
        g.get("gm%d" % i, m); g.call("clr%d" % i, K_MAP, "Map_Clear", inp={"TargetMap": "@gm%d.%s" % (i, m)})
    g.set("srd", "CatalogReady", inp={"CatalogReady": "false"})
    g.call("rt", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT})
    g.n("os", "call_self", function="Order Slots", inp={"rows": "@rt.OutRowNames"})
    g.call("ra", K_DT, "GetDataTableRowNames", inp={"Table": P_CT})
    g.call("lena", K_ARR, "Array_Length", inp={"TargetArray": "@ra.OutRowNames"})
    g.set("scr", "CatalogRows", inp={"CatalogRows": "@lena.ReturnValue"}); g.set("scn", "CatNames", inp={"CatNames": "@ra.OutRowNames"})
    g.set("si0", "CatIdx", inp={"CatIdx": "0"}); g.set("ss0", "CatSlotIdx", inp={"CatSlotIdx": "0"}); g.set("st1", "CatStep", inp={"CatStep": "1"})
    g.get("gcn", "CatNames"); g.foreach("fe", "@gcn.CatNames")
    g.call("rn2s", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    g.call("ign", K_STR, "StartsWith", inp={"SourceString": "@rn2s.ReturnValue", "InPrefix": "TKAIgnore", "SearchCase": "IgnoreCase"})
    g.call("nign", K_MATH, "Not_PreBool", inp={"A": "@ign.ReturnValue"}); g.branch("bign", "@nign.ReturnValue")   # as pass 1: no slot for an ignored row
    g.n("row", "get_row", table=P_CT, inp={"RowName": "@fe.Array Element"}, miss="ignore"); g.brk("bc", P_CS, "@row.OutRow")
    slot = slot_of_row(g, "so", "@fe.Array Element", "bc")
    g.get("gis", "ItemSlot"); g.call("madd", K_MAP, "Map_Add", inp={"TargetMap": "@gis.ItemSlot", "Key": "@fe.Array Element", "Value": slot})
    g.n("smi", "call_self", function="Mod Origins")   # Scan Mod Items, or its saved result while the mods are the same
    # a piece moved to another slot (slotmove.py): listed under that slot, the table's slot remembered in SmOrig
    g.n("sm_ld", "call_self", function="Sm Load")
    g.get("sm_g", "SmSlot"); g.call("sm_f", K_MAP, "Map_Find", inp={"TargetMap": "@sm_g.SmSlot", "Key": "@fe.Array Element"}); g.branch("sm_b", "@sm_f.ReturnValue")
    g.get("sm_gi", "ItemSlot"); g.call("sm_ai", K_MAP, "Map_Add", inp={"TargetMap": "@sm_gi.ItemSlot", "Key": "@fe.Array Element", "Value": "@sm_f.Value"})
    g.get("sm_go", "SmOrig"); g.call("sm_ao", K_MAP, "Map_Add", inp={"TargetMap": "@sm_go.SmOrig", "Key": "@fe.Array Element", "Value": slot})
    g.chain("entry", "smi", "sm_ld", *["clr%d" % i for i in range(len(CAT_CLEARED))], "srd", "rt", "os", "ra", "scr", "scn", "si0", "ss0", "st1", "fe")
    g.chain("fe", "bign", "row", "sm_b", "sm_ai", "sm_ao"); g.chain("sm_b:else", "madd")
    return fn("Catalog Begin", graph=g)


def f_catalog_rows():
    """Pass 1 for CatNames[first..last]: the item of each row (display name, sort keys, colour slots, vanilla or mod) into ItemByName,
    its name into SlotNames of its slot. Rows named TKAIgnore* stay out."""
    g = G()
    g.n("fl", "macro", name="ForLoop", inp={"First Index": "@entry.first", "Last Index": "@entry.last"})
    g.get("gcn", "CatNames"); g.call("ag", K_ARR, "Array_Get", inp={"TargetArray": "@gcn.CatNames", "Index": "@fl.Index"}); g.set("srn", "CatRow", inp={"CatRow": "@ag.Item"})
    g.get("grw", "CatRow")
    g.call("rn2s", K_STR, "Conv_NameToString", inp={"InName": "@grw.CatRow"})
    g.call("ign", K_STR, "StartsWith", inp={"SourceString": "@rn2s.ReturnValue", "InPrefix": "TKAIgnore", "SearchCase": "IgnoreCase"})
    g.call("nign", K_MATH, "Not_PreBool", inp={"A": "@ign.ReturnValue"}); g.branch("bign", "@nign.ReturnValue")
    g.n("row", "get_row", table=P_CT, inp={"RowName": "@grw.CatRow"}, miss="ignore")
    g.brk("bc", P_CS, "@row.OutRow")
    # display name / slot frozen in TmpStr2 / TmpName: pure nodes are evaluated once per consumer (Display Name = 2 string-table lookups)
    g.n("dn", "call_self", function="Display Name", inp={"kind": "item", "row": "@grw.CatRow"}); g.set("sdn", "TmpStr2", inp={"TmpStr2": "@dn.s"}); g.get("gdn", "TmpStr2")
    g.n("sk", "call_self", function="Sort Key", inp={"s": "@gdn.TmpStr2"})
    g.call("sub2", K_STR, "GetSubstring", inp={"SourceString": "@gdn.TmpStr2", "StartIndex": "12", "Length": "12"})
    g.n("sk2", "call_self", function="Sort Key", inp={"s": "@sub2.ReturnValue"})
    g.n("inmod", "call_self", function="Item Mod", inp={"row": "@grw.CatRow"}); g.call("van", K_MATH, "Not_PreBool", inp={"A": "@inmod.found"})
    # the slot the piece is listed in: ItemSlot, complete since Catalog Begin - the table's slot, or the one it was moved to (slotmove.py)
    g.n("so_is", "call_self", function="Item Slot", inp={"name": "@grw.CatRow"}); g.set("sslot", "TmpName", inp={"TmpName": "@so_is.slot"}); g.get("gslot", "TmpName")
    # colourable = the table flag or a material of the piece that takes MainColor (the flag is off on most jewellery)
    g.n("cs", "call_self", function="Item Color Slots", inp={"name": "@grw.CatRow"}); g.brk("bcs", S_COLSLOTS, "@cs.slots")
    g.call("nsl", K_ARR, "Array_Length", inp={"TargetArray": "@bcs.Idx"})
    g.call("hassl", K_MATH, "Greater_IntInt", inp={"A": "@nsl.ReturnValue", "B": "0"})
    g.call("colok", K_MATH, "BooleanOR", inp={"A": "@bc.ColorAdjustable", "B": "@hassl.ReturnValue"})
    g.make("mi", S_ITEM, Name="@grw.CatRow", Slot="@gslot.TmpName", DisplayName="@gdn.TmpStr2", SortKey="@sk.key", SortKey2="@sk2.key",
           Icon="@bc.Icon", ColorAdjustable="@colok.ReturnValue", Group="@bc.Group", IsVanilla="@van.ReturnValue")
    g.get("gib2", "ItemByName"); g.call("madd2", K_MAP, "Map_Add", inp={"TargetMap": "@gib2.ItemByName", "Key": "@grw.CatRow", "Value": "@mi.S_ClothesItem"})
    g.get("gsn", "SlotNames"); g.call("snf", K_MAP, "Map_Find", inp={"TargetMap": "@gsn.SlotNames", "Key": "@gslot.TmpName"}); g.brk("snb", S_NAMES, "@snf.Value")
    g.set("sn1", "TmpNames", inp={"TmpNames": "@snb.Names"}); g.get("gtn", "TmpNames"); g.call("sna", K_ARR, "Array_Add", inp={"TargetArray": "@gtn.TmpNames", "NewItem": "@grw.CatRow"})
    g.get("gtn2", "TmpNames"); g.make("snm", S_NAMES, Names="@gtn2.TmpNames"); g.get("gsn2", "SlotNames"); g.call("snadd", K_MAP, "Map_Add", inp={"TargetMap": "@gsn2.SlotNames", "Key": "@gslot.TmpName", "Value": "@snm.S_NameList"})
    g.chain("entry", "fl"); g.chain("fl", "srn", "bign", "row", "sdn", "sslot", "sk", "sk2", "cs", "madd2", "sn1", "sna", "snadd")   # row: "Row Found" is the first exec output
    return fn("Catalog Rows", [param("first", "int"), param("last", "int")], graph=g)


def f_catalog_after_rows():
    """After pass 1: the Unknown slot appended if populated; AllItems emptied for pass 2."""
    g = G()
    unk = g.lit_name("unk", "Unknown"); acc = g.lit_name("acc", "Accessories")
    g.get("gsn3", "SlotNames"); g.call("hasu", K_MAP, "Map_Contains", inp={"TargetMap": "@gsn3.SlotNames", "Key": unk}); g.branch("bu", "@hasu.ReturnValue")
    g.get("gsl", "Slots"); g.call("addu", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gsl.Slots", "NewItem": unk})
    g.get("gsg2", "SlotGroup"); g.call("maddu", K_MAP, "Map_Add", inp={"TargetMap": "@gsg2.SlotGroup", "Key": unk, "Value": acc})
    g.get("ga0", "AllItems"); g.call("aclr", K_ARR, "Array_Clear", inp={"TargetArray": "@ga0.AllItems"})
    g.chain("entry", "bu", "addu", "maddu", "aclr"); g.chain("bu:else", "aclr")
    return fn("Catalog After Rows", graph=g)


def f_catalog_slot():
    """Pass 2 for Slots[index]: its items sorted by sort key (binary search insert) -> Catalog, SlotCounts, appended to AllItems."""
    g = G()
    g.get("gsl", "Slots"); g.call("sg", K_ARR, "Array_Get", inp={"TargetArray": "@gsl.Slots", "Index": "@entry.index"}); g.set("sfa", "CatSlot", inp={"CatSlot": "@sg.Item"}); g.get("gfa", "CatSlot")
    for i, arr in enumerate(("TmpItems", "TmpKeys", "TmpKeys2")):
        g.get("gt%d" % i, arr); g.call("tclr%d" % i, K_ARR, "Array_Clear", inp={"TargetArray": "@gt%d.%s" % (i, arr)})
    g.get("gsn4", "SlotNames"); g.call("snf2", K_MAP, "Map_Find", inp={"TargetMap": "@gsn4.SlotNames", "Key": "@gfa.CatSlot"}); g.brk("snb2", S_NAMES, "@snf2.Value")
    g.set("sn2", "TmpNames", inp={"TmpNames": "@snb2.Names"}); g.get("gtn3", "TmpNames"); g.foreach("fn", "@gtn3.TmpNames")
    g.get("gib3", "ItemByName"); g.call("ibf", K_MAP, "Map_Find", inp={"TargetMap": "@gib3.ItemByName", "Key": "@fn.Array Element"}); g.set("sti", "TmpItem", inp={"TmpItem": "@ibf.Value"})
    g.get("gti", "TmpItem"); g.brk("bti", S_ITEM, "@gti.TmpItem")
    g.set("sk1", "TmpKey1", inp={"TmpKey1": "@bti.SortKey"}); g.set("sk2s", "TmpKey2", inp={"TmpKey2": "@bti.SortKey2"})   # keys frozen: no struct break per search step (TmpKey belongs to Sort Key)
    g.set("lo0", "TmpIdx", inp={"TmpIdx": "0"}); g.get("gk0", "TmpKeys"); g.call("klen", K_ARR, "Array_Length", inp={"TargetArray": "@gk0.TmpKeys"}); g.set("hi0", "TmpI", inp={"TmpI": "@klen.ReturnValue"})
    g.n("bs", "macro", name="ForLoop", inp={"First Index": "0", "Last Index": str(BSEARCH_STEPS - 1)})
    g.get("glo", "TmpIdx"); g.get("ghi", "TmpI"); g.call("open", K_MATH, "Less_IntInt", inp={"A": "@glo.TmpIdx", "B": "@ghi.TmpI"}); g.branch("bopen", "@open.ReturnValue")
    g.call("sum", K_MATH, "Add_IntInt", inp={"A": "@glo.TmpIdx", "B": "@ghi.TmpI"}); g.call("mid", K_MATH, "Divide_IntInt", inp={"A": "@sum.ReturnValue", "B": "2"})
    g.get("gk1", "TmpKeys"); g.call("kmid", K_ARR, "Array_Get", inp={"TargetArray": "@gk1.TmpKeys", "Index": "@mid.ReturnValue"})
    g.get("gk2", "TmpKeys2"); g.call("k2mid", K_ARR, "Array_Get", inp={"TargetArray": "@gk2.TmpKeys2", "Index": "@mid.ReturnValue"})
    g.get("gky", "TmpKey1"); g.get("gky2", "TmpKey2")
    g.call("lt", K_MATH, "Less_Int64Int64", inp={"A": "@gky.TmpKey1", "B": "@kmid.Item"}); g.call("eq", K_MATH, "EqualEqual_Int64Int64", inp={"A": "@gky.TmpKey1", "B": "@kmid.Item"})
    g.call("lt2", K_MATH, "Less_Int64Int64", inp={"A": "@gky2.TmpKey2", "B": "@k2mid.Item"}); g.call("and2", K_MATH, "BooleanAND", inp={"A": "@eq.ReturnValue", "B": "@lt2.ReturnValue"})
    g.call("less", K_MATH, "BooleanOR", inp={"A": "@lt.ReturnValue", "B": "@and2.ReturnValue"}); g.branch("bless", "@less.ReturnValue")
    g.set("hi1", "TmpI", inp={"TmpI": "@mid.ReturnValue"}); g.call("mid1", K_MATH, "Add_IntInt", inp={"A": "@mid.ReturnValue", "B": "1"}); g.set("lo1", "TmpIdx", inp={"TmpIdx": "@mid1.ReturnValue"})
    g.get("gidx", "TmpIdx"); g.get("gti2", "TmpItem"); g.get("gt3", "TmpItems"); g.call("ins", K_ARR, "Array_Insert", inp={"TargetArray": "@gt3.TmpItems", "NewItem": "@gti2.TmpItem", "Index": "@gidx.TmpIdx"})
    g.get("gk3", "TmpKeys"); g.get("gky3", "TmpKey1"); g.call("insk", K_ARR, "Array_Insert", inp={"TargetArray": "@gk3.TmpKeys", "NewItem": "@gky3.TmpKey1", "Index": "@gidx.TmpIdx"})
    g.get("gk4", "TmpKeys2"); g.get("gky4", "TmpKey2"); g.call("insk2", K_ARR, "Array_Insert", inp={"TargetArray": "@gk4.TmpKeys2", "NewItem": "@gky4.TmpKey2", "Index": "@gidx.TmpIdx"})
    # slot done: Catalog, SlotCounts, AllItems
    g.get("gt4", "TmpItems"); g.make("ml", S_LIST, Items="@gt4.TmpItems"); g.get("gc2", "Catalog"); g.call("cadd", K_MAP, "Map_Add", inp={"TargetMap": "@gc2.Catalog", "Key": "@gfa.CatSlot", "Value": "@ml.S_ItemList"})
    g.get("gt5", "TmpItems"); g.call("slen", K_ARR, "Array_Length", inp={"TargetArray": "@gt5.TmpItems"})
    g.get("gsc", "SlotCounts"); g.call("scadd", K_MAP, "Map_Add", inp={"TargetMap": "@gsc.SlotCounts", "Key": "@gfa.CatSlot", "Value": "@slen.ReturnValue"})
    g.get("ga1", "AllItems"); g.get("gt6", "TmpItems"); g.call("app", K_ARR, "Array_Append", inp={"TargetArray": "@ga1.AllItems", "SourceArray": "@gt6.TmpItems"})
    g.chain("entry", "sfa", "tclr0", "tclr1", "tclr2", "sn2", "fn"); g.chain("fn", "sti", "sk1", "sk2s", "lo0", "hi0", "bs")
    g.chain("bs", "bopen", "bless", "hi1"); g.chain("bless:else", "lo1"); g.chain("bs:Completed", "ins", "insk", "insk2")
    g.chain("fn:Completed", "cadd", "scadd", "app")
    return fn("Catalog Slot", [param("index", "int")], graph=g)


def f_catalog_end():
    """The pseudo slot "All" (all slot lists in slot order), the mods' groups and the group aliases; CatalogReady."""
    g = G()
    g.get("ga2", "AllItems"); g.make("mall", S_LIST, Items="@ga2.AllItems")
    alln = g.lit_name("alln", "All"); g.get("gc4", "Catalog"); g.call("madda", K_MAP, "Map_Add", inp={"TargetMap": "@gc4.Catalog", "Key": alln, "Value": "@mall.S_ItemList"})
    g.get("ga3", "AllItems"); g.call("alen", K_ARR, "Array_Length", inp={"TargetArray": "@ga3.AllItems"})
    g.get("gsc2", "SlotCounts"); g.call("scadda", K_MAP, "Map_Add", inp={"TargetMap": "@gsc2.SlotCounts", "Key": alln, "Value": "@alen.ReturnValue"})
    g.n("smg", "call_self", function="Scan Mod Groups"); g.n("bga", "call_self", function="Build Group Aliases")
    g.set("srd", "CatalogReady", inp={"CatalogReady": "true"}); g.set("st0", "CatStep", inp={"CatStep": "0"})
    g.chain("entry", "madda", "scadda", "smg", "bga", "srd", "st0")
    return fn("Catalog End", graph=g)


def f_catalog_finish():
    """Whatever of the catalog is still missing, at once: pass 1 from CatIdx on, then every slot from CatSlotIdx on, then the end."""
    g = G()
    g.get("gst", "CatStep"); g.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gst.CatStep", "B": "1"}); g.branch("b1", "@is1.ReturnValue")
    g.get("gi", "CatIdx"); g.get("gcr", "CatNames"); g.call("cl", K_ARR, "Array_Length", inp={"TargetArray": "@gcr.CatNames"}); g.call("last", K_MATH, "Subtract_IntInt", inp={"A": "@cl.ReturnValue", "B": "1"})
    g.n("rows", "call_self", function="Catalog Rows", inp={"first": "@gi.CatIdx", "last": "@last.ReturnValue"}); g.n("aft", "call_self", function="Catalog After Rows")
    g.set("si", "CatIdx", inp={"CatIdx": "@cl.ReturnValue"}); g.set("st2", "CatStep", inp={"CatStep": "2"})
    g.get("gsi", "CatSlotIdx"); g.get("gsl", "Slots"); g.call("sl", K_ARR, "Array_Length", inp={"TargetArray": "@gsl.Slots"}); g.call("slast", K_MATH, "Subtract_IntInt", inp={"A": "@sl.ReturnValue", "B": "1"})
    g.n("fs", "macro", name="ForLoop", inp={"First Index": "@gsi.CatSlotIdx", "Last Index": "@slast.ReturnValue"})
    g.n("slot", "call_self", function="Catalog Slot", inp={"index": "@fs.Index"})
    g.n("end", "call_self", function="Catalog End")
    g.chain("entry", "b1", "rows", "aft", "si", "st2", "fs"); g.chain("b1:else", "fs"); g.chain("fs", "slot"); g.chain("fs:Completed", "end")
    return fn("Catalog Finish", graph=g)


def f_build_catalog():
    """The whole catalog at once (Rebuild Catalog If Dirty, Read mods again, tests); a level start uses Catalog Begin + Catalog Tick."""
    g = G(); g.n("cb", "call_self", function="Catalog Begin"); g.n("cf", "call_self", function="Catalog Finish")
    g.chain("entry", "cb", "cf")
    return fn("Build Catalog", graph=g)


def f_ensure_catalog():
    """Before anything reads the catalog beyond ItemSlot (panel, quick menu, own keys): the background build finished at once."""
    g = G(); g.get("gr", "CatalogReady"); g.branch("b", "@gr.CatalogReady")
    g.get("gst", "CatStep"); g.call("run", K_MATH, "Greater_IntInt", inp={"A": "@gst.CatStep", "B": "0"}); g.branch("br", "@run.ReturnValue")
    g.n("cf", "call_self", function="Catalog Finish"); g.n("bc", "call_self", function="Build Catalog")   # never started: the whole of it
    g.chain("entry", "b"); g.chain("b:else", "br", "cf"); g.chain("br:else", "bc")
    return fn("Ensure Catalog", graph=g)


def f_catalog_tick():
    """Per frame while the background build runs: CAT_ROWS_PER_TICK rows of pass 1, then one slot of pass 2 per frame, then the end."""
    g = G()
    g.get("gst", "CatStep"); g.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gst.CatStep", "B": "1"}); g.branch("b1", "@is1.ReturnValue")
    g.get("gst2", "CatStep"); g.call("is2", K_MATH, "EqualEqual_IntInt", inp={"A": "@gst2.CatStep", "B": "2"}); g.branch("b2", "@is2.ReturnValue")
    # pass 1
    g.get("gi", "CatIdx"); g.get("gcr", "CatNames"); g.call("cl", K_ARR, "Array_Length", inp={"TargetArray": "@gcr.CatNames"})
    g.call("nx", K_MATH, "Add_IntInt", inp={"A": "@gi.CatIdx", "B": str(CAT_ROWS_PER_TICK)}); g.call("mn", K_MATH, "Min", inp={"A": "@nx.ReturnValue", "B": "@cl.ReturnValue"})
    g.call("last", K_MATH, "Subtract_IntInt", inp={"A": "@mn.ReturnValue", "B": "1"})
    g.n("rows", "call_self", function="Catalog Rows", inp={"first": "@gi.CatIdx", "last": "@last.ReturnValue"})
    g.set("si", "CatIdx", inp={"CatIdx": "@mn.ReturnValue"}); g.get("gi2", "CatIdx"); g.call("dn", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gi2.CatIdx", "B": "@cl.ReturnValue"}); g.branch("bdn", "@dn.ReturnValue")
    g.n("aft", "call_self", function="Catalog After Rows"); g.set("st2", "CatStep", inp={"CatStep": "2"})
    g.chain("entry", "b1", "rows", "si", "bdn", "aft", "st2"); g.chain("b1:else", "b2")
    # pass 2: one slot per frame, the end after the last
    g.get("gsi", "CatSlotIdx"); g.get("gsl", "Slots"); g.call("sl", K_ARR, "Array_Length", inp={"TargetArray": "@gsl.Slots"})
    g.call("more", K_MATH, "Less_IntInt", inp={"A": "@gsi.CatSlotIdx", "B": "@sl.ReturnValue"}); g.branch("bmore", "@more.ReturnValue")
    g.n("slot", "call_self", function="Catalog Slot", inp={"index": "@gsi.CatSlotIdx"})
    g.get("gsi2", "CatSlotIdx"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gsi2.CatSlotIdx", "B": "1"}); g.set("ssi", "CatSlotIdx", inp={"CatSlotIdx": "@inc.ReturnValue"})
    g.n("end", "call_self", function="Catalog End")
    g.chain("b2", "bmore", "slot", "ssi"); g.chain("bmore:else", "end")
    return fn("Catalog Tick", graph=g)


# ---------------- Scan Mod Groups(): ModGroupPairs = unique "<mod>|<group>" in catalog order, GroupModCount[group] = mods using it, VanillaGroups = groups with a vanilla piece,
# ModGroupsOf[mod] / GroupModsOf[group] = the same pairs as lookups (catalog order) ----------------
def pair_lookup_nodes(g, mod_pin, group_pin):
    """ModGroupsOf[mod] += group, GroupModsOf[group] += mod (map values are S_NameList copies: find, append, put back); exec ids."""
    lk = []
    for p, mp, key, val in (("mg", "ModGroupsOf", mod_pin, group_pin), ("gm", "GroupModsOf", group_pin, mod_pin)):
        g.get(p + "g", mp); g.call(p + "f", K_MAP, "Map_Find", inp={"TargetMap": "@%sg.%s" % (p, mp), "Key": key}); g.brk(p + "b", S_NAMES, "@%sf.Value" % p)
        g.set(p + "s", "TmpPairNames", inp={"TmpPairNames": "@%sb.Names" % p}); g.get(p + "t", "TmpPairNames"); g.call(p + "a", K_ARR, "Array_Add", inp={"TargetArray": "@%st.TmpPairNames" % p, "NewItem": val})
        g.get(p + "t2", "TmpPairNames"); g.make(p + "m", S_NAMES, Names="@%st2.TmpPairNames" % p); g.get(p + "g2", mp)
        g.call(p + "ad", K_MAP, "Map_Add", inp={"TargetMap": "@%sg2.%s" % (p, mp), "Key": key, "Value": "@%sm.S_NameList" % p}); lk += [p + "s", p + "a", p + "ad"]
    g.get("cmg", "ModGroupsOf"); g.call("cmgc", K_MAP, "Map_Clear", inp={"TargetMap": "@cmg.ModGroupsOf"}); g.get("cgm", "GroupModsOf"); g.call("cgmc", K_MAP, "Map_Clear", inp={"TargetMap": "@cgm.GroupModsOf"})
    return lk   # clearing: chain "cmgc", "cgmc" where the lookups start over


def f_index_mod_group_pairs():
    """ModGroupsOf / GroupModsOf from ModGroupPairs ("<mod>|<group>") - for a pair list set from outside (editor tests)."""
    g = G(); g.get("gp", "ModGroupPairs"); g.foreach("fe", "@gp.ModGroupPairs"); g.call("ps", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"})
    g.call("sp", K_STR, "Split", inp={"SourceString": "@ps.ReturnValue", "InStr": "|", "SearchCase": "CaseSensitive", "SearchDir": "FromStart"})
    g.call("mn", K_STR, "Conv_StringToName", inp={"InString": "@sp.LeftS"}); g.call("gn", K_STR, "Conv_StringToName", inp={"InString": "@sp.RightS"})
    lk = pair_lookup_nodes(g, "@mn.ReturnValue", "@gn.ReturnValue")
    g.chain("entry", "cmgc", "cgmc", "fe"); g.chain("fe", *lk)
    return fn("Index Mod Group Pairs", graph=g)


def f_scan_mod_groups():
    g = G()
    g.get("gp", "ModGroupPairs"); g.call("pc", K_ARR, "Array_Clear", inp={"TargetArray": "@gp.ModGroupPairs"})
    g.get("gm", "GroupModCount"); g.call("mc", K_MAP, "Map_Clear", inp={"TargetMap": "@gm.GroupModCount"})
    g.get("gv", "VanillaGroups"); g.call("vc", K_ARR, "Array_Clear", inp={"TargetArray": "@gv.VanillaGroups"})
    g.get("ga", "AllItems"); g.foreach("fe", "@ga.AllItems"); g.brk("b", S_ITEM, "@fe.Array Element")
    g.n("imd", "call_self", function="Item Mod", inp={"row": "@b.Name"})
    g.call("gne", K_MATH, "NotEqual_NameName", inp={"A": "@b.Group", "B": "None"}); g.call("ok", K_MATH, "BooleanAND", inp={"A": "@imd.found", "B": "@gne.ReturnValue"}); g.branch("bok", "@ok.ReturnValue")
    # vanilla piece with a group -> VanillaGroups (unique, catalog order)
    g.call("nmd", K_MATH, "Not_PreBool", inp={"A": "@imd.found"}); g.call("vok", K_MATH, "BooleanAND", inp={"A": "@nmd.ReturnValue", "B": "@gne.ReturnValue"}); g.branch("bv", "@vok.ReturnValue")
    g.get("gv2", "VanillaGroups"); g.call("vhas", K_ARR, "Array_Contains", inp={"TargetArray": "@gv2.VanillaGroups", "ItemToFind": "@b.Group"}); g.call("vnh", K_MATH, "Not_PreBool", inp={"A": "@vhas.ReturnValue"}); g.branch("bvn", "@vnh.ReturnValue")
    g.get("gv3", "VanillaGroups"); g.call("va", K_ARR, "Array_Add", inp={"TargetArray": "@gv3.VanillaGroups", "NewItem": "@b.Group"})
    g.call("ms", K_STR, "Conv_NameToString", inp={"InName": "@imd.mod"}); g.call("gs", K_STR, "Conv_NameToString", inp={"InName": "@b.Group"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@ms.ReturnValue", "B": "|"}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@gs.ReturnValue"})
    g.call("pn", K_STR, "Conv_StringToName", inp={"InString": "@c2.ReturnValue"})
    # seen pair: the group is in this mod's (short) list already - not a search through every pair of every mod
    g.get("hpg", "ModGroupsOf"); g.call("hpf", K_MAP, "Map_Find", inp={"TargetMap": "@hpg.ModGroupsOf", "Key": "@imd.mod"}); g.brk("hpb", S_NAMES, "@hpf.Value")
    g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@hpb.Names", "ItemToFind": "@b.Group"}); g.call("nh", K_MATH, "Not_PreBool", inp={"A": "@has.ReturnValue"}); g.branch("bn", "@nh.ReturnValue")
    g.get("gp3", "ModGroupPairs"); g.call("pa", K_ARR, "Array_Add", inp={"TargetArray": "@gp3.ModGroupPairs", "NewItem": "@pn.ReturnValue"})
    g.get("gm2", "GroupModCount"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gm2.GroupModCount", "Key": "@b.Group"})
    g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@mf.Value", "B": "1"})
    g.get("gm3", "GroupModCount"); g.call("ma", K_MAP, "Map_Add", inp={"TargetMap": "@gm3.GroupModCount", "Key": "@b.Group", "Value": "@inc.ReturnValue"})
    # the same pairs as lookups (Manage tab: a mod's groups, a group's mods - without a pass over every pair per row)
    lk = pair_lookup_nodes(g, "@imd.mod", "@b.Group")
    g.chain("entry", "pc", "mc", "vc", "cmgc", "cgmc", "fe"); g.chain("fe", "bok", "bn", "pa", "ma", *lk); g.chain("bok:else", "bv", "bvn", "va")
    return fn("Scan Mod Groups", graph=g)


def f_build_mod_aliases():
    """ModAlias[mod] = first mod with the same shown caption (appearance and weapon chips) - only with the MergeMods option.
    One pass over ModList: cheap enough to run right after a mod is renamed (Set Custom Name)."""
    g = G()
    # ModAlias[mod] = first mod with the same shown caption (appearance chips) - only with the MergeMods option
    g.get("gma", "ModAlias"); g.call("cma", K_MAP, "Map_Clear", inp={"TargetMap": "@gma.ModAlias"}); g.get("gmo", "TmpCaptionOwner"); g.call("cmo", K_MAP, "Map_Clear", inp={"TargetMap": "@gmo.TmpCaptionOwner"})
    g.get("gmm", "MergeMods"); g.branch("bmm", "@gmm.MergeMods"); g.get("gml", "ModList"); g.foreach("fm", "@gml.ModList")
    g.n("mc", "call_self", function="Mod Caption", inp={"mod": "@fm.Array Element"}); g.call("mtr", K_STR, "Trim", inp={"SourceString": "@mc.s"}); g.call("mtr2", K_STR, "TrimTrailing", inp={"SourceString": "@mtr.ReturnValue"})
    g.get("gmo2", "TmpCaptionOwner"); g.call("mmf", K_MAP, "Map_Find", inp={"TargetMap": "@gmo2.TmpCaptionOwner", "Key": "@mtr2.ReturnValue"}); g.branch("bmf", "@mmf.ReturnValue")
    g.get("gma2", "ModAlias"); g.call("maa", K_MAP, "Map_Add", inp={"TargetMap": "@gma2.ModAlias", "Key": "@fm.Array Element", "Value": "@mmf.Value"})
    g.get("gmo3", "TmpCaptionOwner"); g.call("moa", K_MAP, "Map_Add", inp={"TargetMap": "@gmo3.TmpCaptionOwner", "Key": "@mtr2.ReturnValue", "Value": "@fm.Array Element"})
    g.chain("entry", "cma")
    g.chain("cma", "cmo", "bmm", "fm"); g.chain("fm", "bmf", "maa"); g.chain("bmf:else", "moa")
    return fn("Build Mod Aliases", graph=g)


def f_build_group_aliases():
    """GroupAlias[id] = first group id with the same shown caption (custom, else default) - only with the MergeGroups option; else empty.
    Runs at the end of Build Catalog (so after every rename) and when the option toggles."""
    g = G()
    g.get("ga", "GroupAlias"); g.call("ca", K_MAP, "Map_Clear", inp={"TargetMap": "@ga.GroupAlias"})
    g.get("go", "TmpCaptionOwner"); g.call("co", K_MAP, "Map_Clear", inp={"TargetMap": "@go.TmpCaptionOwner"})
    g.get("gm", "MergeGroups"); g.branch("bm", "@gm.MergeGroups")
    g.get("gai", "AllItems"); g.foreach("fe", "@gai.AllItems"); g.brk("b", S_ITEM, "@fe.Array Element")
    g.call("gne", K_MATH, "NotEqual_NameName", inp={"A": "@b.Group", "B": "None"}); g.branch("bg", "@gne.ReturnValue")
    g.n("gc", "call_self", function="Group Caption", inp={"group": "@b.Group"}); g.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@gc.caption"})
    g.call("tr", K_STR, "Trim", inp={"SourceString": "@cs.ReturnValue"}); g.call("tr2", K_STR, "TrimTrailing", inp={"SourceString": "@tr.ReturnValue"})
    g.get("go2", "TmpCaptionOwner"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@go2.TmpCaptionOwner", "Key": "@tr2.ReturnValue"}); g.branch("bf", "@mf.ReturnValue")
    g.get("ga2", "GroupAlias"); g.call("aa", K_MAP, "Map_Add", inp={"TargetMap": "@ga2.GroupAlias", "Key": "@b.Group", "Value": "@mf.Value"})
    g.get("go3", "TmpCaptionOwner"); g.call("oa", K_MAP, "Map_Add", inp={"TargetMap": "@go3.TmpCaptionOwner", "Key": "@tr2.ReturnValue", "Value": "@b.Group"})
    g.n("bma", "call_self", function="Build Mod Aliases")
    g.chain("entry", "ca", "co", "bm", "fe"); g.chain("fe", "bg", "gc", "bf", "aa"); g.chain("bf:else", "oa"); g.chain("fe:Completed", "bma"); g.chain("bm:else", "bma")
    return fn("Build Group Aliases", graph=g)


def f_mod_alias():
    """Representative mod (MergeMods: first mod with the same shown caption), else the mod itself."""
    g = G(); g.get("ga", "ModAlias"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@ga.ModAlias", "Key": "@entry.mod"})
    g.call("vs", K_STR, "Conv_NameToString", inp={"InName": "@mf.Value"}); g.call("gs", K_STR, "Conv_NameToString", inp={"InName": "@entry.mod"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@vs.ReturnValue", "B": "@gs.ReturnValue", "bPickA": "@mf.ReturnValue"}); g.call("s2n", K_STR, "Conv_StringToName", inp={"InString": "@sel.ReturnValue"}); g.link("s2n.ReturnValue", "return.alias")
    return fn("Mod Alias", [param("mod", "name")], [param("alias", "name")], graph=g, pure=True)


def f_group_alias():
    """Representative group id (MergeGroups), else the id itself."""
    g = G(); g.get("ga", "GroupAlias"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@ga.GroupAlias", "Key": "@entry.group"})
    g.call("vs", K_STR, "Conv_NameToString", inp={"InName": "@mf.Value"}); g.call("gs", K_STR, "Conv_NameToString", inp={"InName": "@entry.group"})   # no SelectName in 4.27: select as string
    g.call("sel", K_MATH, "SelectString", inp={"A": "@vs.ReturnValue", "B": "@gs.ReturnValue", "bPickA": "@mf.ReturnValue"}); g.call("s2n", K_STR, "Conv_StringToName", inp={"InString": "@sel.ReturnValue"}); g.link("s2n.ReturnValue", "return.alias")
    return fn("Group Alias", [param("group", "name")], [param("alias", "name")], graph=g, pure=True)


# ---------------- Queries ----------------
def f_items_for_slot():
    g = G()
    g.get("gc", "Catalog"); g.call("find", K_MAP, "Map_Find", inp={"TargetMap": "@gc.Catalog", "Key": "@entry.slot"})
    g.brk("bl", S_LIST, "@find.Value")
    g.link("bl.Items", "return.items")
    return fn("Items For Slot", [param("slot", "name")], [param("items", T_ITEM, "array")], graph=g, pure=True)


def f_slot_count():
    """Items per slot from SlotCounts (filled by Build Catalog; unknown slot -> 0) - no copy of the slot list; in a drawer from DrawerCounts."""
    g = G()
    g.get("g", "SlotCounts"); g.call("find", K_MAP, "Map_Find", inp={"TargetMap": "@g.SlotCounts", "Key": "@entry.slot"})
    g.get("gd", "DrawerCounts"); g.call("dfind", K_MAP, "Map_Find", inp={"TargetMap": "@gd.DrawerCounts", "Key": "@entry.slot"})   # a drawer: its pieces only
    g.get("gcd", "CurrentDrawer"); g.call("ind", K_MATH, "NotEqual_IntInt", inp={"A": "@gcd.CurrentDrawer", "B": "0"})
    g.call("sel", K_MATH, "SelectInt", inp={"A": "@dfind.Value", "B": "@find.Value", "bPickA": "@ind.ReturnValue"}); g.link("sel.ReturnValue", "return.n")
    return fn("Slot Count", [param("slot", "name")], [param("n", "int")], graph=g, pure=True)


# ---------------- Filtered Counts(search, onlyOwned, onlyFav, onlyVanilla, onlyWorn) ----------------
# FilteredCounts: slot -> number of pieces that pass the filters (left list "total (filtered)"); one pass over
# Filtered Items("All"), slots without a match stay absent (Map_Find -> 0). "All" = length of the result.
def f_filtered_counts():
    g = G()
    g.get("gfc0", "FilteredCounts"); g.call("mc", K_MAP, "Map_Clear", inp={"TargetMap": "@gfc0.FilteredCounts"})
    g.get("gcg", "CurrentGroup"); g.n("it", "call_self", function="Filtered Items", inp={"slot": "All", "group": "@gcg.CurrentGroup", "search": "@entry.search", "onlyOwned": "@entry.onlyOwned", "onlyFav": "@entry.onlyFav", "onlyVanilla": "@entry.onlyVanilla", "onlyWorn": "@entry.onlyWorn"})
    g.set("sti", "TmpItems3", inp={"TmpItems3": "@it.items"}); g.get("gti", "TmpItems3")
    g.foreach("fe", "@gti.TmpItems3"); g.brk("b", S_ITEM, "@fe.Array Element")
    g.get("gis", "ItemSlot"); g.call("sf", K_MAP, "Map_Find", inp={"TargetMap": "@gis.ItemSlot", "Key": "@b.Name"})
    g.get("gfc1", "FilteredCounts"); g.call("cf", K_MAP, "Map_Find", inp={"TargetMap": "@gfc1.FilteredCounts", "Key": "@sf.Value"})
    g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@cf.Value", "B": "1"})
    g.get("gfc2", "FilteredCounts"); g.call("ma", K_MAP, "Map_Add", inp={"TargetMap": "@gfc2.FilteredCounts", "Key": "@sf.Value", "Value": "@inc.ReturnValue"})
    g.get("gti2", "TmpItems3"); g.call("len", K_ARR, "Array_Length", inp={"TargetArray": "@gti2.TmpItems3"})
    alln = g.lit_name("la", "All")
    g.get("gfc3", "FilteredCounts"); g.call("maa", K_MAP, "Map_Add", inp={"TargetMap": "@gfc3.FilteredCounts", "Key": alln, "Value": "@len.ReturnValue"})
    g.chain("entry", "mc", "it", "sti", "fe"); g.chain("fe", "ma"); g.chain("fe:Completed", "maa")
    return fn("Filtered Counts", [param("search", "string"), param("onlyOwned", "bool"), param("onlyFav", "bool"), param("onlyVanilla", "bool"), param("onlyWorn", "bool")], graph=g)


def f_item_slot():
    g = G()
    g.get("g", "ItemSlot"); g.call("find", K_MAP, "Map_Find", inp={"TargetMap": "@g.ItemSlot", "Key": "@entry.name"})
    g.link("find.Value", "return.slot")
    return fn("Item Slot", [param("name", "name")], [param("slot", "name")], graph=g, pure=True)


def f_is_worn():
    g = G()
    g.get("g", "Worn"); g.call("c", K_ARR, "Array_Contains", inp={"TargetArray": "@g.Worn", "ItemToFind": "@entry.name"})
    g.link("c.ReturnValue", "return.yes")
    return fn("Is Worn", [param("name", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_is_owned():
    g = G()
    g.get("g", "OwnedSet"); g.call("c", K_SET, "Set_Contains", inp={"TargetSet": "@g.OwnedSet", "ItemToFind": "@entry.name"})
    g.link("c.ReturnValue", "return.yes")
    return fn("Is Owned", [param("name", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_shown_owned():
    """Tile state: owned, or option "not owned items = like owned" (UnownedMode 2)."""
    g = G()
    g.n("io", "call_self", function="Is Owned", inp={"name": "@entry.name"})
    g.get("gm", "UnownedMode"); g.call("m2", K_MATH, "EqualEqual_IntInt", inp={"A": "@gm.UnownedMode", "B": "2"})
    g.call("or", K_MATH, "BooleanOR", inp={"A": "@io.yes", "B": "@m2.ReturnValue"}); g.link("or.ReturnValue", "return.yes")
    return fn("Shown Owned", [param("name", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_worn_in_slot():
    g = G()
    g.set("s0", "TmpName", inp={"TmpName": "None"})
    g.get("gw", "Worn"); g.foreach("fe", "@gw.Worn")
    g.n("isl", "call_self", function="Item Slot", inp={"name": "@fe.Array Element"})
    g.call("eq", K_MATH, "EqualEqual_NameName", inp={"A": "@isl.slot", "B": "@entry.slot"})
    g.get("gt", "TmpName"); g.call("eqn", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.TmpName", "B": "None"})
    g.call("and", K_MATH, "BooleanAND", inp={"A": "@eq.ReturnValue", "B": "@eqn.ReturnValue"})
    g.branch("b", "@and.ReturnValue")
    g.set("s1", "TmpName", inp={"TmpName": "@fe.Array Element"})
    g.get("gt2", "TmpName"); g.link("gt2.TmpName", "return.name")
    g.chain("entry", "s0", "fe"); g.chain("fe", "b", "s1"); g.chain("fe:Completed", "return")
    return fn("Worn In Slot", [param("slot", "name")], [param("name", "name")], graph=g)


# ---------------- State + Actions ----------------
def f_refresh_state():
    g = G()
    g.get("gp", "Player"); g.call("w", P_CPB, "Get Wearing Clothes Names", inp={"self": "@gp.Player"})
    g.set("sw", "Worn", inp={"Worn": "@w.clothes list"})
    g.call("gs", K_GS, "GetGameState"); g.cast("cgs", P_GS, "@gs.ReturnValue")
    g.call("wd", P_GS, "Get Wardrobe Data", inp={"self": "@cgs.AsTKA Game State Base"})
    g.get("gcl", "Clothes", cls=P_WD); g.link("wd.wardrobe data", "gcl.self")
    g.set("so", "Owned", inp={"Owned": "@gcl.Clothes"})
    g.get("gos", "OwnedSet"); g.call("sclr", K_SET, "Set_Clear", inp={"TargetSet": "@gos.OwnedSet"})
    g.get("gos2", "OwnedSet"); g.get("go2", "Owned"); g.call("sadd", K_SET, "Set_AddItems", inp={"TargetSet": "@gos2.OwnedSet", "NewItems": "@go2.Owned"})
    g.chain("entry", "w", "sw", "wd", "so", "sclr", "sadd")
    return fn("Refresh State", graph=g)


# ---------------- Slot conflicts (ClothesTypeTable.IncompatibleTypes, symmetric at runtime) with per-pair exceptions ----------------
# The game takes worn pieces off by slot when Wear The Clothes runs with ignore compatible = false (both directions of the table).
# AltUI reads the table once (ConflictPairs "A|B"), lets the player free pairs (FreedConflicts, saved) and does the check itself,
# then wears with ignore compatible = true. Slot exclusivity and the underwear covering rule stay with the game.
def f_build_conflicts():
    g = G(); g.get("gcp", "ConflictPairs"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gcp.ConflictPairs"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": P_CTT}); g.foreach("fe", "@rn.OutRowNames")
    g.n("row", "get_row", table=P_CTT, inp={"RowName": "@fe.Array Element"}, miss="ignore"); g.brk("br", P_CTS, "@row.OutRow"); g.foreach("ft", "@br.IncompatibleTypes")
    g.call("as", K_STR, "Conv_NameToString", inp={"InName": "@fe.Array Element"}); g.call("bs", K_STR, "Conv_NameToString", inp={"InName": "@ft.Array Element"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@as.ReturnValue", "B": "|"}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@bs.ReturnValue"}); g.call("kn", K_STR, "Conv_StringToName", inp={"InString": "@c2.ReturnValue"})
    g.get("gcp2", "ConflictPairs"); g.call("add", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gcp2.ConflictPairs", "NewItem": "@kn.ReturnValue"})
    g.chain("entry", "clr", "rn", "fe"); g.chain("fe", "row", "ft"); g.chain("ft", "add")
    return fn("Build Conflicts", graph=g)


def pair_keys(g, id, a_pin, b_pin):
    """Name pins "a|b" and "b|a" (a pair is stored in one of the two spellings)."""
    g.call(id + "_as", K_STR, "Conv_NameToString", inp={"InName": a_pin}); g.call(id + "_bs", K_STR, "Conv_NameToString", inp={"InName": b_pin})
    g.call(id + "_a1", K_STR, "Concat_StrStr", inp={"A": "@%s_as.ReturnValue" % id, "B": "|"}); g.call(id + "_ab", K_STR, "Concat_StrStr", inp={"A": "@%s_a1.ReturnValue" % id, "B": "@%s_bs.ReturnValue" % id})
    g.call(id + "_b1", K_STR, "Concat_StrStr", inp={"A": "@%s_bs.ReturnValue" % id, "B": "|"}); g.call(id + "_ba", K_STR, "Concat_StrStr", inp={"A": "@%s_b1.ReturnValue" % id, "B": "@%s_as.ReturnValue" % id})
    g.call(id + "_kab", K_STR, "Conv_StringToName", inp={"InString": "@%s_ab.ReturnValue" % id}); g.call(id + "_kba", K_STR, "Conv_StringToName", inp={"InString": "@%s_ba.ReturnValue" % id})
    return "@%s_kab.ReturnValue" % id, "@%s_kba.ReturnValue" % id


def f_pair_in():
    g = G(); kab, kba = pair_keys(g, "k", "@entry.a", "@entry.b")
    g.call("c1", K_ARR, "Array_Contains", inp={"TargetArray": "@entry.list", "ItemToFind": kab}); g.call("c2", K_ARR, "Array_Contains", inp={"TargetArray": "@entry.list", "ItemToFind": kba})
    g.call("or", K_MATH, "BooleanOR", inp={"A": "@c1.ReturnValue", "B": "@c2.ReturnValue"}); g.link("or.ReturnValue", "return.yes")
    return fn("Pair In", [param("list", "name", "array"), param("a", "name"), param("b", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_conflicts_with():
    g = G(); g.get("gcp", "ConflictPairs"); g.n("pi", "call_self", function="Pair In", inp={"list": "@gcp.ConflictPairs", "a": "@entry.a", "b": "@entry.b"}); g.link("pi.yes", "return.yes")
    return fn("Conflicts With", [param("a", "name"), param("b", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_is_freed():
    g = G(); g.get("gfc", "FreedConflicts"); g.n("pi", "call_self", function="Pair In", inp={"list": "@gfc.FreedConflicts", "a": "@entry.a", "b": "@entry.b"}); g.link("pi.yes", "return.yes")
    return fn("Is Freed", [param("a", "name"), param("b", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_set_freed():
    """freed = the pair may be worn together (both spellings removed, "a|b" added when freed); saved."""
    g = G(); kab, kba = pair_keys(g, "k", "@entry.a", "@entry.b")
    g.get("gf1", "FreedConflicts"); g.call("r1", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gf1.FreedConflicts", "Item": kab})
    g.get("gf2", "FreedConflicts"); g.call("r2", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gf2.FreedConflicts", "Item": kba}); g.branch("b", "@entry.freed")
    g.get("gf3", "FreedConflicts"); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": "@gf3.FreedConflicts", "NewItem": kab}); g.n("sv", "call_self", function="Save Settings")
    g.chain("entry", "r1", "r2", "b", "ad", "sv"); g.chain("b:else", "sv")
    return fn("Set Freed", [param("a", "name"), param("b", "name"), param("freed", "bool")], graph=g)


def f_conflicting_slots():
    """Slots of the worn pieces that the game would take off for a piece of `slot` and that are not freed (TmpConflicts, unique)."""
    g = G(); g.get("gt0", "TmpConflicts"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gt0.TmpConflicts"}); g.foreach("fe", "@entry.worn")
    g.n("isl", "call_self", function="Wear Slot", inp={"name": "@fe.Array Element"})
    g.call("ne", K_MATH, "NotEqual_NameName", inp={"A": "@isl.slot", "B": "@entry.slot"})
    g.n("cw", "call_self", function="Conflicts With", inp={"a": "@entry.slot", "b": "@isl.slot"}); g.n("fr", "call_self", function="Is Freed", inp={"a": "@entry.slot", "b": "@isl.slot"}); g.call("nfr", K_MATH, "Not_PreBool", inp={"A": "@fr.yes"})
    g.call("a1", K_MATH, "BooleanAND", inp={"A": "@ne.ReturnValue", "B": "@cw.yes"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@nfr.ReturnValue"}); g.branch("b", "@a2.ReturnValue")
    g.get("gt1", "TmpConflicts"); g.call("add", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gt1.TmpConflicts", "NewItem": "@isl.slot"})
    g.get("gt2", "TmpConflicts"); g.link("gt2.TmpConflicts", "return.slots")
    g.chain("entry", "clr", "fe"); g.chain("fe", "b", "add"); g.chain("fe:Completed", "return")
    return fn("Conflicting Slots", [param("slot", "name"), param("worn", "name", "array")], [param("slots", "name", "array")], graph=g)


def f_conflicting_worn_slots():
    g = G(); g.get("gp", "Player"); g.call("w", P_CPB, "Get Wearing Clothes Names", inp={"self": "@gp.Player"})
    g.n("cs", "call_self", function="Conflicting Slots", inp={"slot": "@entry.slot", "worn": "@w.clothes list"}); g.link("cs.slots", "return.slots"); g.chain("entry", "w", "cs", "return")
    return fn("Conflicting Worn Slots", [param("slot", "name")], [param("slots", "name", "array")], graph=g)


def take_off_conflicts(g, id, slot_pin, prev):
    """Exec chain: take off (by slot, no covering check) every worn slot that conflicts with slot_pin; returns the exec id to continue from."""
    g.n(id + "_cs", "call_self", function="Conflicting Worn Slots", inp={"slot": slot_pin}); g.foreach(id + "_fo", "@%s_cs.slots" % id)
    g.get(id + "_gp", "Player"); g.n(id + "_to", "call_self", function="Take Off Slot All", inp={"char": "@%s_gp.Player" % id, "slot": "@%s_fo.Array Element" % id})   # several in a slot: all off
    g.chain(prev, id + "_cs", id + "_fo"); g.chain(id + "_fo", id + "_to"); return id + "_fo:Completed"


def f_keep_in_slot():
    """A piece of a slot that may hold several (MultiSlots): what is worn there stays on (multislot.Wear Kept)."""
    g = G(); g.n("isl", "call_self", function="Wear Slot", inp={"name": "@entry.name"}); g.get("gms", "MultiSlots")
    g.call("c", K_ARR, "Array_Contains", inp={"TargetArray": "@gms.MultiSlots", "ItemToFind": "@isl.slot"}); g.link("c.ReturnValue", "return.keep")
    return fn("Keep In Slot", [param("name", "name")], [param("keep", "bool")], graph=g, pure=True)


def f_save_worn():
    """Persist the worn pieces like Jodi.Save Appearance, but without its ownership check: the game's version skips the whole save while
    any worn piece is not in the wardrobe, so with "not owned items" = greyed / like owned nothing would survive a level load."""
    g = G(); g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": P_PSAVE}); g.cast("cs", P_PSAVE, "@cr.ReturnValue")
    g.get("gpl", "Player"); g.call("col", P_PSAVE, "Collect Player Data", inp={"self": "@cs.AsPlayer Save", "player": "@gpl.Player"})
    g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@cs.AsPlayer Save", "SlotName": "TKAPlayer", "UserIndex": "0"})   # Functions.Get Player Save Slot Name = "TKAPlayer"
    g.chain("entry", "cr", "col", "sv")
    if COLORLOG:
        g.call("lvl", K_GS, "GetCurrentLevelName", inp={"bRemovePrefixString": "true"}); g.call("lt", K_STR, "Concat_StrStr", inp={"A": "TKAPlayer <- AltUI (Save Worn) in ", "B": "@lvl.ReturnValue"})
        g.n("lg", "call_self", function="Log Line", inp={"text": "@lt.ReturnValue"}); g.chain("sv", "lvl", "lg")
    return fn("Save Worn", graph=g)


def f_wear():
    """Wear a piece. Catalog piece: AltUI's own conflict check (Conflicting Worn Slots, freed pairs stay on) + Wear The Clothes with
    ignore compatible = true; unknown piece: the game's own check (ignore compatible = false)."""
    g = G(); g.n("isl", "call_self", function="Wear Slot", inp={"name": "@entry.name"}); g.call("known", K_MATH, "NotEqual_NameName", inp={"A": "@isl.slot", "B": "None"}); g.branch("bk", "@known.ReturnValue")   # the slot it is worn as (slotmove.py)
    g.n("sm_ov", "call_self", function="Ov Wear Slot", inp={"name": "@entry.name"})
    g.n("nsw", "call_self", function="Note Self Worn", inp={"name": "@entry.name"})   # put on by hand: no look's piece any more (keepitems.py)
    done = take_off_conflicts(g, "tc", "@isl.slot", "bk")
    g.n("kis", "call_self", function="Keep In Slot", inp={"name": "@entry.name"})
    g.get("gp3", "Player"); g.n("w2", "call_self", function="Wear Kept", inp={"char": "@gp3.Player", "name": "@entry.name", "check covering": "true", "update mask": "true", "ignore compatible": "true", "keep": "@kis.keep", "slot": "@sm_ov.slot"}); g.branch("b2", "@w2.successed")
    g.get("gp", "Player"); g.call("w", P_CPB, "Wear The Clothes", inp={"self": "@gp.Player", "name": "@entry.name", "check covering": "true", "update mask": "true", "ignore compatible": "false"})
    g.branch("b", "@w.successed")
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"})
    g.n("mk", "call_self", function="T", inp={"key": "Msg_WearFailed"}); g.call("mks", K_TXT, "Conv_TextToString", inp={"InText": "@mk.text"})
    g.call("msg", K_STR, "Concat_StrStr", inp={"A": "@mks.ReturnValue", "B": "@n2s.ReturnValue"})
    pop(g, "pop", text_from_str(g, "t", "@msg.ReturnValue"))
    g.n("sa", "call_self", function="Save Worn")
    g.n("ac", "call_self", function="Apply Item Colors", inp={"name": "@entry.name"})   # a piece of one's own colour wears it again
    g.n("ac2", "call_self", function="Apply Item Colors", inp={"name": "@entry.name"})
    g.n("rs", "call_self", function="Refresh State")
    g.chain("entry", "nsw", "bk"); g.chain(done, "w2", "b2", "sa", "ac", "rs"); g.chain("b2:else", "pop"); g.chain("bk:else", "w", "b", "sa", "ac2", "rs"); g.chain("b:else", "pop", "sa")
    return fn("Wear", [param("name", "name")], graph=g)


def f_take_off():
    g = G()
    g.get("gp", "Player"); g.call("t", P_CPB, "Take off this clothes", inp={"self": "@gp.Player", "clothes name": "@entry.name"})
    g.n("nsw", "call_self", function="Note Self Worn", inp={"name": "@entry.name"})
    g.n("sa", "call_self", function="Save Worn")
    g.n("rs", "call_self", function="Refresh State")
    g.chain("entry", "nsw", "t", "sa", "rs")
    return fn("Take Off", [param("name", "name")], graph=g)


def f_debug_status():
    g = G()
    g.get("gr", "CatalogRows"); g.get("gs", "Slots"); g.call("ls", K_ARR, "Array_Length", inp={"TargetArray": "@gs.Slots"})
    g.get("gw", "Worn"); g.call("lw", K_ARR, "Array_Length", inp={"TargetArray": "@gw.Worn"})
    g.get("go", "Owned"); g.call("lo", K_ARR, "Array_Length", inp={"TargetArray": "@go.Owned"})
    g.call("b1", K_STR, "BuildString_Int", inp={"AppendTo": "", "Prefix": "AltUI OK: ", "InInt": "@gr.CatalogRows", "Suffix": " items, "})
    g.call("b2", K_STR, "BuildString_Int", inp={"AppendTo": "@b1.ReturnValue", "Prefix": "", "InInt": "@ls.ReturnValue", "Suffix": " Slots, "})
    g.call("b3", K_STR, "BuildString_Int", inp={"AppendTo": "@b2.ReturnValue", "Prefix": "", "InInt": "@lw.ReturnValue", "Suffix": " worn, "})
    g.call("b4", K_STR, "BuildString_Int", inp={"AppendTo": "@b3.ReturnValue", "Prefix": "", "InInt": "@lo.ReturnValue", "Suffix": " owned"})
    g.n("rs", "call_self", function="Refresh State")
    pop(g, "pop", text_from_str(g, "t", "@b4.ReturnValue"))
    g.chain("entry", "rs", "pop")
    return fn("Debug Status", graph=g)


# ---------------- Find Item(name) -> item, found ----------------
def f_find_item():
    g = G()
    g.get("g", "ItemByName"); g.call("find", K_MAP, "Map_Find", inp={"TargetMap": "@g.ItemByName", "Key": "@entry.name"})
    g.link("find.Value", "return.item"); g.link("find.ReturnValue", "return.found")
    g.chain("entry", "return")
    return fn("Find Item", [param("name", "name")], [param("item", T_ITEM), param("found", "bool")], graph=g)


def f_is_favorite():
    g = G()
    g.get("g", "Favorites"); g.call("c", K_ARR, "Array_Contains", inp={"TargetArray": "@g.Favorites", "ItemToFind": "@entry.name"})
    g.link("c.ReturnValue", "return.yes")
    return fn("Is Favorite", [param("name", "name")], [param("yes", "bool")], graph=g, pure=True)


# ---------------- Filtered Items(slot, group, search, onlyOwned, onlyFav, onlyVanilla) -> items ----------------
# group: None = all groups; "Basis" = pieces without a group (Group == None); onlyVanilla drops pieces from mod tables (IsVanilla)
def f_filtered_items():
    g = G()
    g.n("it", "call_self", function="Items For Slot", inp={"slot": "@entry.slot"})
    g.set("sti", "TmpSlotItems", inp={"TmpSlotItems": "@it.items"}); g.get("gsi", "TmpSlotItems")
    g.get("gt0", "TmpItems"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gt0.TmpItems"})
    g.call("ls", K_STR, "ToLower", inp={"SourceString": "@entry.search"}); g.set("ss", "TmpStr", inp={"TmpStr": "@ls.ReturnValue"})
    g.foreach("fe", "@gsi.TmpSlotItems"); g.brk("b", S_ITEM, "@fe.Array Element")
    # hidden: group "Hidden" -> only hidden pieces (group check skipped); otherwise hidden pieces are dropped
    g.call("gHid", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "Hidden"})
    g.n("ih", "call_self", function="Is Item Hidden", inp={"name": "@b.Name"})
    g.call("hEq", K_MATH, "EqualEqual_BoolBool", inp={"A": "@ih.yes", "B": "@gHid.ReturnValue"})   # hidden == (group is Hidden)
    # group
    g.call("gAll", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "None"})
    g.call("gBasis", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "Basis"})
    g.call("iNone", K_MATH, "EqualEqual_NameName", inp={"A": "@b.Group", "B": "None"})
    g.n("alI", "call_self", function="Group Alias", inp={"group": "@b.Group"}); g.n("alG", "call_self", function="Group Alias", inp={"group": "@entry.group"})   # MergeGroups
    g.call("gEq", K_MATH, "EqualEqual_NameName", inp={"A": "@alI.alias", "B": "@alG.alias"})
    g.call("gB", K_MATH, "BooleanAND", inp={"A": "@gBasis.ReturnValue", "B": "@iNone.ReturnValue"})
    g.call("gOk1", K_MATH, "BooleanOR", inp={"A": "@gAll.ReturnValue", "B": "@gB.ReturnValue"})
    g.call("gOk", K_MATH, "BooleanOR", inp={"A": "@gOk1.ReturnValue", "B": "@gEq.ReturnValue"})
    g.call("gOkH", K_MATH, "BooleanOR", inp={"A": "@gOk.ReturnValue", "B": "@gHid.ReturnValue"})
    # search
    # search: shown name (custom or default), row name, default name, mod caption (shown + default), custom group name + group name
    g.get("gts", "TmpStr"); g.call("sEmpty", K_STR, "IsEmpty", inp={"InString": "@gts.TmpStr"})
    g.call("rn", K_STR, "Conv_NameToString", inp={"InName": "@b.Name"}); g.n("dfn", "call_self", function="Default Name", inp={"row": "@b.Name"})
    g.n("imd", "call_self", function="Item Mod", inp={"row": "@b.Name"}); g.n("mcp", "call_self", function="Mod Caption", inp={"mod": "@imd.mod"})
    g.get("gmc", "ModCaption"); g.call("mdf", K_MAP, "Map_Find", inp={"TargetMap": "@gmc.ModCaption", "Key": "@imd.mod"}); g.call("mds", K_TXT, "Conv_TextToString", inp={"InText": "@mdf.Value"})
    g.n("gcn", "call_self", function="Custom Name", inp={"kind": "group", "row": "@b.Group"})   # Group Caption has exec pins (table row) - custom group name + group id suffice here
    g.call("gn", K_STR, "Conv_NameToString", inp={"InName": "@b.Group"})
    hits = []
    g.call("pkm", K_STR, "Conv_NameToString", inp={"InName": "@imd.mod"})   # the pak (mod folder) name itself: search by file name -
    g.call("pkn", K_MATH, "SelectString", inp={"A": "@pkm.ReturnValue", "B": "", "bPickA": "@imd.found"})   # ... only for a mod piece ("None" would match "no")
    for i, src in enumerate(["@b.DisplayName", "@rn.ReturnValue", "@dfn.s", "@mcp.s", "@mds.ReturnValue", "@gcn.name", "@gn.ReturnValue", "@pkn.ReturnValue"]):
        g.call("lo%d" % i, K_STR, "ToLower", inp={"SourceString": src}); g.get("gts%d" % i, "TmpStr")
        g.call("hit%d" % i, K_STR, "Contains", inp={"SearchIn": "@lo%d.ReturnValue" % i, "Substring": "@gts%d.TmpStr" % i, "bUseCase": "false", "bSearchFromEnd": "false"}); hits.append("@hit%d.ReturnValue" % i)
    prev = hits[0]
    for i, h in enumerate(hits[1:]):
        g.call("or%d" % i, K_MATH, "BooleanOR", inp={"A": prev, "B": h}); prev = "@or%d.ReturnValue" % i
    # owned / favourite
    g.n("io", "call_self", function="Is Owned", inp={"name": "@b.Name"}); g.n("ifv", "call_self", function="Is Favorite", inp={"name": "@b.Name"})
    g.call("nO", K_MATH, "Not_PreBool", inp={"A": "@entry.onlyOwned"}); g.call("oOk", K_MATH, "BooleanOR", inp={"A": "@nO.ReturnValue", "B": "@io.yes"})
    g.call("nF", K_MATH, "Not_PreBool", inp={"A": "@entry.onlyFav"}); g.call("fOk", K_MATH, "BooleanOR", inp={"A": "@nF.ReturnValue", "B": "@ifv.yes"})
    g.call("nV", K_MATH, "Not_PreBool", inp={"A": "@entry.onlyVanilla"}); g.call("vOk", K_MATH, "BooleanOR", inp={"A": "@nV.ReturnValue", "B": "@b.IsVanilla"})
    g.n("iwn", "call_self", function="Is Worn", inp={"name": "@b.Name"})
    g.call("nW", K_MATH, "Not_PreBool", inp={"A": "@entry.onlyWorn"}); g.call("wOk", K_MATH, "BooleanOR", inp={"A": "@nW.ReturnValue", "B": "@iwn.yes"})
    # three branches in a row instead of one AND of everything: pure nodes are evaluated when their branch is reached and
    # BooleanAND/OR do not short-circuit - so the search (8x ToLower + Contains, name and mod lookups) only runs for pieces
    # that passed the cheap filters, and not at all while the search field is empty
    # drawer (spec 2026-10-20-drawers-design): Default (0) shows all, a drawer only its pieces (DrawerSet, Drawer Refresh)
    g.get("gcd", "CurrentDrawer"); g.call("dAll", K_MATH, "EqualEqual_IntInt", inp={"A": "@gcd.CurrentDrawer", "B": "0"})
    g.get("gds", "DrawerSet"); g.call("dIn", K_MAP, "Map_Find", inp={"TargetMap": "@gds.DrawerSet", "Key": "@b.Name"}); g.call("dOk", K_MATH, "BooleanOR", inp={"A": "@dAll.ReturnValue", "B": "@dIn.ReturnValue"})
    g.call("a2d", K_MATH, "BooleanAND", inp={"A": "@oOk.ReturnValue", "B": "@fOk.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a2d.ReturnValue", "B": "@dOk.ReturnValue"})
    g.call("a3a", K_MATH, "BooleanAND", inp={"A": "@a2.ReturnValue", "B": "@hEq.ReturnValue"})
    g.call("a3", K_MATH, "BooleanAND", inp={"A": "@a3a.ReturnValue", "B": "@vOk.ReturnValue"})
    g.call("a4", K_MATH, "BooleanAND", inp={"A": "@gOkH.ReturnValue", "B": "@a3.ReturnValue"})
    g.call("all", K_MATH, "BooleanAND", inp={"A": "@a4.ReturnValue", "B": "@wOk.ReturnValue"})
    g.branch("br", "@all.ReturnValue"); g.branch("bse", "@sEmpty.ReturnValue"); g.branch("bsh", prev)
    g.get("gt1", "TmpItems"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gt1.TmpItems", "NewItem": "@fe.Array Element"})
    g.get("gt2", "TmpItems"); g.link("gt2.TmpItems", "return.items")
    g.chain("entry", "sti", "clr", "ss", "fe"); g.chain("fe", "br", "bse", "add"); g.chain("bse:else", "bsh", "add"); g.chain("fe:Completed", "return")
    return fn("Filtered Items", [param("slot", "name"), param("group", "name"), param("search", "string"), param("onlyOwned", "bool"), param("onlyFav", "bool"), param("onlyVanilla", "bool"), param("onlyWorn", "bool")],
              [param("items", T_ITEM, "array")], graph=g)


# ---------------- Groups Of Slot(slot) -> groups (None -> "Basis"; unique, order of first occurrence; in a drawer only its pieces) ----------------
def f_groups_of_slot():
    g = G()
    g.n("it", "call_self", function="Items For Slot", inp={"slot": "@entry.slot"})
    g.set("sti", "TmpSlotItems", inp={"TmpSlotItems": "@it.items"}); g.get("gsi", "TmpSlotItems")
    g.get("gn0", "TmpNames"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gn0.TmpNames"})
    g.foreach("fe", "@gsi.TmpSlotItems"); g.brk("b", S_ITEM, "@fe.Array Element")
    g.call("isN", K_MATH, "EqualEqual_NameName", inp={"A": "@b.Group", "B": "None"})
    g.call("n2s", K_STR, "Conv_NameToString", inp={"InName": "@b.Group"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "Basis", "B": "@n2s.ReturnValue", "bPickA": "@isN.ReturnValue"})
    g.call("s2n", K_STR, "Conv_StringToName", inp={"InString": "@sel.ReturnValue"}); g.n("al", "call_self", function="Group Alias", inp={"group": "@s2n.ReturnValue"})   # MergeGroups: one chip per shown name
    g.get("gn1", "TmpNames"); g.call("add", K_ARR, "Array_AddUnique", inp={"TargetArray": "@gn1.TmpNames", "NewItem": "@al.alias"})
    # in a drawer only the groups / Hidden of its pieces (Default: all)
    for k, piece in (("", "@b.Name"), ("h", "@bh.Name")):
        g.get("gcd" + k, "CurrentDrawer"); g.call("dAll" + k, K_MATH, "EqualEqual_IntInt", inp={"A": "@gcd%s.CurrentDrawer" % k, "B": "0"})
        g.get("gds" + k, "DrawerSet"); g.call("dIn" + k, K_MAP, "Map_Find", inp={"TargetMap": "@gds%s.DrawerSet" % k, "Key": piece})
        g.call("dOk" + k, K_MATH, "BooleanOR", inp={"A": "@dAll%s.ReturnValue" % k, "B": "@dIn%s.ReturnValue" % k}); g.branch("bd" + k, "@dOk%s.ReturnValue" % k)
    # "Hidden" as the last sub tab if at least one piece of the slot is hidden
    g.set("hf0", "TmpFound", inp={"TmpFound": "false"})
    g.get("gsi2", "TmpSlotItems"); g.foreach("fh", "@gsi2.TmpSlotItems"); g.brk("bh", S_ITEM, "@fh.Array Element")
    g.n("ih", "call_self", function="Is Item Hidden", inp={"name": "@bh.Name"}); g.branch("bih", "@ih.yes"); g.set("hf1", "TmpFound", inp={"TmpFound": "true"})
    g.get("ghf", "TmpFound"); g.branch("bhf", "@ghf.TmpFound")
    hid = g.lit_name("lh", "Hidden"); g.get("gn3", "TmpNames"); g.call("addh", K_ARR, "Array_Add", inp={"TargetArray": "@gn3.TmpNames", "NewItem": hid})
    g.get("gn2", "TmpNames"); g.link("gn2.TmpNames", "return.groups")
    g.chain("entry", "sti", "clr", "fe"); g.chain("fe", "bd", "add"); g.chain("fe:Completed", "hf0", "fh"); g.chain("fh", "bdh", "bih", "hf1"); g.chain("fh:Completed", "bhf", "addh", "return"); g.chain("bhf:else", "return")
    return fn("Groups Of Slot", [param("slot", "name")], [param("groups", "name", "array")], graph=g)


# ---------------- Group Caption(group) -> caption (text from com_ClothesGroup, else the group name) ----------------
def f_group_caption_default():
    g = G()
    g.call("isB", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "Basis"}); g.branch("bb", "@isB.ReturnValue")
    g.n("tb", "call_self", function="T", inp={"key": "Group_Basis"}); g.set("s1", "TmpText", inp={"TmpText": "@tb.text"})
    g.call("isH", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "Hidden"}); g.branch("bh", "@isH.ReturnValue")
    g.n("th", "call_self", function="T", inp={"key": "Group_Hidden"}); g.set("s4", "TmpText", inp={"TmpText": "@th.text"})
    g.call("isM", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.group", "B": "AltUI_More"}); g.branch("bm", "@isM.ReturnValue")
    g.n("tm", "call_self", function="T", inp={"key": "Chip_More"}); g.set("s5", "TmpText", inp={"TmpText": "@tm.text"})
    g.n("row", "get_row", table=P_CG, inp={"RowName": "@entry.group"})
    g.brk("br", P_CGS, "@row.OutRow"); g.set("s2", "TmpText", inp={"TmpText": "@br.GroupName"})
    g.call("tn", K_TXT, "Conv_NameToText", inp={"InName": "@entry.group"}); g.set("s3", "TmpText", inp={"TmpText": "@tn.ReturnValue"})
    g.get("gt", "TmpText"); g.link("gt.TmpText", "return.caption")
    g.chain("entry", "bb", "s1", "return"); g.chain("bb:else", "bh", "s4", "return"); g.chain("bh:else", "bm", "s5", "return"); g.chain("bm:else", "row", "s2", "return"); g.chain("row:Row Not Found", "s3", "return")
    return fn("Group Caption Default", [param("group", "name")], [param("caption", "text")], graph=g)


def f_group_caption():
    """Shown caption of a group: the custom name (Manage tab), else Group Caption Default."""
    g = G()
    g.n("cn", "call_self", function="Custom Name", inp={"kind": "group", "row": "@entry.group"}); g.branch("bcn", "@cn.found")
    g.call("cnt", K_TXT, "Conv_StringToText", inp={"InString": "@cn.name"}); g.set("s0", "TmpText", inp={"TmpText": "@cnt.ReturnValue"})
    g.n("gd", "call_self", function="Group Caption Default", inp={"group": "@entry.group"}); g.set("s1", "TmpText", inp={"TmpText": "@gd.caption"})
    g.get("gt", "TmpText"); g.link("gt.TmpText", "return.caption")
    g.chain("entry", "bcn", "s0", "return"); g.chain("bcn:else", "gd", "s1", "return")
    return fn("Group Caption", [param("group", "name")], [param("caption", "text")], graph=g)


# ---------------- Chip Caption(group) -> caption: Group Caption shortened to GroupLen characters (0 = unlimited) ----------------
# Cut in the middle: head (the longer half) + ".." + tail, the dots do not count - groups that share a prefix stay apart.
# full: never cut (the selected chip while the row is collapsed - it is the only group chip, so there is room).
def f_cut_caption():
    g = G()
    g.call("len", K_STR, "Len", inp={"S": "@entry.text"})
    g.get("gl", "GroupLen"); g.call("lim", K_MATH, "Greater_IntInt", inp={"A": "@gl.GroupLen", "B": "0"})
    g.get("gl2", "GroupLen"); g.call("over", K_MATH, "Greater_IntInt", inp={"A": "@len.ReturnValue", "B": "@gl2.GroupLen"})
    g.call("cut0", K_MATH, "BooleanAND", inp={"A": "@lim.ReturnValue", "B": "@over.ReturnValue"})
    g.call("nfull", K_MATH, "Not_PreBool", inp={"A": "@entry.full"}); g.call("cut", K_MATH, "BooleanAND", inp={"A": "@cut0.ReturnValue", "B": "@nfull.ReturnValue"})
    g.get("gl3", "GroupLen"); g.call("h1", K_MATH, "Add_IntInt", inp={"A": "@gl3.GroupLen", "B": "1"}); g.call("head", K_MATH, "Divide_IntInt", inp={"A": "@h1.ReturnValue", "B": "2"})
    g.get("gl4", "GroupLen"); g.call("tailn", K_MATH, "Subtract_IntInt", inp={"A": "@gl4.GroupLen", "B": "@head.ReturnValue"})
    g.call("left", K_STR, "Left", inp={"SourceString": "@entry.text", "Count": "@head.ReturnValue"}); g.call("right", K_STR, "Right", inp={"SourceString": "@entry.text", "Count": "@tailn.ReturnValue"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@left.ReturnValue", "B": ".."}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@right.ReturnValue"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@c2.ReturnValue", "B": "@entry.text", "bPickA": "@cut.ReturnValue"})
    g.call("s2t", K_TXT, "Conv_StringToText", inp={"InString": "@sel.ReturnValue"}); g.link("s2t.ReturnValue", "return.caption")
    return fn("Cut Caption", [param("text", "string"), param("full", "bool")], [param("caption", "text")], graph=g, pure=True)


def f_chip_caption():
    g = G()
    g.n("gc", "call_self", function="Group Caption", inp={"group": "@entry.group"})
    g.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gc.caption"}); g.n("cut", "call_self", function="Cut Caption", inp={"text": "@t2s.ReturnValue", "full": "@entry.full"})
    g.set("st", "TmpText", inp={"TmpText": "@cut.caption"}); g.get("gt", "TmpText"); g.link("gt.TmpText", "return.caption")
    g.chain("entry", "gc", "st", "return")
    return fn("Chip Caption", [param("group", "name"), param("full", "bool")], [param("caption", "text")], graph=g)


# ---------------- Item Tip(item, kind, category) -> tip ----------------
def f_item_tip():
    """Lines: shown name · [Standard: default, when a custom name is set] · "s: " slot label (item) / category text (hair, skin, makeup, body)
    · "Vanilla" or "PAK: " mod caption [+ "pak: " pak name] · [item with group: "G: " group caption [+ "g: " id]] (id lines unless TipNoIds)
    · "id: " row. Options: TipNoPrefix drops every prefix (s:, PAK:, pak:, G:, g:, id:), TipNoIds drops the pak: / g: / id: lines."""
    g = G(); g.brk("b", S_ITEM, "@entry.item")
    g.call("rn", K_STR, "Conv_NameToString", inp={"InName": "@b.Name"})
    g.call("isi", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "item"})
    g.get("gnp", "TipNoPrefix"); g.get("gni", "TipNoIds"); g.call("nni", K_MATH, "Not_PreBool", inp={"A": "@gni.TipNoIds"})

    def pfx(id, key, colon=False):   # prefix string, empty with TipNoPrefix
        g.n(id + "t", "call_self", function="T", inp={"key": key}); g.call(id + "s", K_TXT, "Conv_TextToString", inp={"InText": "@%st.text" % id}); src = "@%ss.ReturnValue" % id
        if colon:
            g.call(id + "c", K_STR, "Concat_StrStr", inp={"A": src, "B": ": "}); src = "@%sc.ReturnValue" % id
        g.call(id, K_MATH, "SelectString", inp={"A": "", "B": src, "bPickA": "@gnp.TipNoPrefix"}); return "@%s.ReturnValue" % id
    ps = pfx("ps", "Tip_Slot"); pP = pfx("pkm", "Lbl_KindMod", True); pp = pfx("pp", "Tip_Pak"); pG = pfx("pkg", "Lbl_KindGroup", True); pg = pfx("pg", "Tip_Grp"); pi = pfx("pi", "Tip_Id")
    # "Standard: <default>" only when a custom name is in effect; default = Default Name (item) or the row name
    g.n("dn", "call_self", function="Default Name", inp={"row": "@b.Name"}); g.call("dfs", K_MATH, "SelectString", inp={"A": "@dn.s", "B": "@rn.ReturnValue", "bPickA": "@isi.ReturnValue"})
    g.n("cn", "call_self", function="Custom Name", inp={"kind": "@entry.kind", "row": "@b.Name"})
    g.n("td", "call_self", function="T", inp={"key": "Tip_Default"}); g.call("sd", K_TXT, "Conv_TextToString", inp={"InText": "@td.text"})
    g.call("d1", K_STR, "Concat_StrStr", inp={"A": "\n", "B": "@sd.ReturnValue"}); g.call("d2", K_STR, "Concat_StrStr", inp={"A": "@d1.ReturnValue", "B": "@dfs.ReturnValue"})
    g.call("dsel", K_MATH, "SelectString", inp={"A": "@d2.ReturnValue", "B": "", "bPickA": "@cn.found"})
    # "s: " slot label (item) or the category text
    g.n("isl", "call_self", function="Item Slot", inp={"name": "@b.Name"})
    g.call("sn", K_STR, "Conv_NameToString", inp={"InName": "@isl.slot"}); g.call("sk", K_STR, "Concat_StrStr", inp={"A": "Slot_", "B": "@sn.ReturnValue"})
    g.call("skn", K_STR, "Conv_StringToName", inp={"InString": "@sk.ReturnValue"}); g.n("ts", "call_self", function="T", inp={"key": "@skn.ReturnValue"})
    g.call("ss", K_TXT, "Conv_TextToString", inp={"InText": "@ts.text"}); g.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@entry.category"})
    g.call("s3", K_MATH, "SelectString", inp={"A": "@ss.ReturnValue", "B": "@cs.ReturnValue", "bPickA": "@isi.ReturnValue"}); g.call("l3a", K_STR, "Concat_StrStr", inp={"A": ps, "B": "@s3.ReturnValue"})
    # a piece moved to another slot (slotmove.py): a line "Originally: <the table's slot>"
    g.get("sm_g", "SmOrig"); g.call("sm_f", K_MAP, "Map_Find", inp={"TargetMap": "@sm_g.SmOrig", "Key": "@b.Name"}); g.call("sm_on", K_MATH, "BooleanAND", inp={"A": "@sm_f.ReturnValue", "B": "@isi.ReturnValue"})
    g.call("sm_sn", K_STR, "Conv_NameToString", inp={"InName": "@sm_f.Value"}); g.call("sm_sk", K_STR, "Concat_StrStr", inp={"A": "Slot_", "B": "@sm_sn.ReturnValue"}); g.call("sm_skn", K_STR, "Conv_StringToName", inp={"InString": "@sm_sk.ReturnValue"})
    g.n("sm_ts", "call_self", function="T", inp={"key": "@sm_skn.ReturnValue"}); g.call("sm_ss", K_TXT, "Conv_TextToString", inp={"InText": "@sm_ts.text"})
    g.n("sm_tp", "call_self", function="T", inp={"key": "Tip_SlotOrig"}); g.call("sm_ps", K_TXT, "Conv_TextToString", inp={"InText": "@sm_tp.text"})
    g.call("sm_c1", K_STR, "Concat_StrStr", inp={"A": "\n", "B": "@sm_ps.ReturnValue"}); g.call("sm_c2", K_STR, "Concat_StrStr", inp={"A": "@sm_c1.ReturnValue", "B": "@sm_ss.ReturnValue"})
    g.call("sm_sel", K_MATH, "SelectString", inp={"A": "@sm_c2.ReturnValue", "B": "", "bPickA": "@sm_on.ReturnValue"}); g.call("l3", K_STR, "Concat_StrStr", inp={"A": "@l3a.ReturnValue", "B": "@sm_sel.ReturnValue"})
    # origin: "Vanilla" or "PAK: <caption>" [+ "\npak: <pak>" when ids are shown]
    g.n("imd", "call_self", function="Row Mod", inp={"kind": "@entry.kind", "row": "@b.Name"}); g.n("mcp", "call_self", function="Mod Caption", inp={"mod": "@imd.mod"})
    g.call("ms", K_STR, "Conv_NameToString", inp={"InName": "@imd.mod"}); g.call("o1", K_STR, "Concat_StrStr", inp={"A": pP, "B": "@mcp.s"})
    g.call("showp", K_MATH, "BooleanAND", inp={"A": "true", "B": "@nni.ReturnValue"})   # pak line always (unless TipNoIds); "only when it differs" dropped 2026-09-21
    g.call("o2", K_STR, "Concat_StrStr", inp={"A": "\n", "B": pp}); g.call("o3", K_STR, "Concat_StrStr", inp={"A": "@o2.ReturnValue", "B": "@ms.ReturnValue"})
    g.call("o4", K_MATH, "SelectString", inp={"A": "@o3.ReturnValue", "B": "", "bPickA": "@showp.ReturnValue"}); g.call("o5", K_STR, "Concat_StrStr", inp={"A": "@o1.ReturnValue", "B": "@o4.ReturnValue"})
    g.n("tv", "call_self", function="T", inp={"key": "Tip_Vanilla"}); g.call("sv", K_TXT, "Conv_TextToString", inp={"InText": "@tv.text"})
    g.call("org", K_MATH, "SelectString", inp={"A": "@o5.ReturnValue", "B": "@sv.ReturnValue", "bPickA": "@imd.found"})
    # group (item only): "\nG: <caption>" [+ "\ng: <id>" when ids are shown] -> TmpStr
    g.call("gn", K_MATH, "EqualEqual_NameName", inp={"A": "@b.Group", "B": "None"}); g.call("ngn", K_MATH, "Not_PreBool", inp={"A": "@gn.ReturnValue"})
    g.call("hasg", K_MATH, "BooleanAND", inp={"A": "@ngn.ReturnValue", "B": "@isi.ReturnValue"}); g.branch("bg", "@hasg.ReturnValue")
    g.n("gc", "call_self", function="Group Caption", inp={"group": "@b.Group"}); g.call("gcs", K_TXT, "Conv_TextToString", inp={"InText": "@gc.caption"})
    g.call("gs", K_STR, "Conv_NameToString", inp={"InName": "@b.Group"})
    g.call("g1", K_STR, "Concat_StrStr", inp={"A": "\n", "B": pG}); g.call("g2", K_STR, "Concat_StrStr", inp={"A": "@g1.ReturnValue", "B": "@gcs.ReturnValue"})
    g.call("showg", K_MATH, "BooleanAND", inp={"A": "true", "B": "@nni.ReturnValue"})   # g line always (unless TipNoIds)
    g.call("g3", K_STR, "Concat_StrStr", inp={"A": "\n", "B": pg}); g.call("g4", K_STR, "Concat_StrStr", inp={"A": "@g3.ReturnValue", "B": "@gs.ReturnValue"})
    g.call("g5", K_MATH, "SelectString", inp={"A": "@g4.ReturnValue", "B": "", "bPickA": "@showg.ReturnValue"}); g.call("g6", K_STR, "Concat_StrStr", inp={"A": "@g2.ReturnValue", "B": "@g5.ReturnValue"})
    g.set("sg1", "TmpStr", inp={"TmpStr": "@g6.ReturnValue"}); g.set("sg0", "TmpStr", inp={"TmpStr": ""})
    # "\nid: <row>" unless TipNoIds
    # weapon tiles carry "model:" / "sound:" in their name for the click handler - the id is the row alone
    g.call("iwp", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "wpn"}); g.n("wtr", "call_self", function="Weapon Tile Row", inp={"name": "@b.Name"})
    g.call("wrs", K_STR, "Conv_NameToString", inp={"InName": "@wtr.row"}); g.call("idr", K_MATH, "SelectString", inp={"A": "@wrs.ReturnValue", "B": "@rn.ReturnValue", "bPickA": "@iwp.ReturnValue"})
    g.call("i1", K_STR, "Concat_StrStr", inp={"A": "\n", "B": pi}); g.call("i2", K_STR, "Concat_StrStr", inp={"A": "@i1.ReturnValue", "B": "@idr.ReturnValue"})
    g.call("i3", K_MATH, "SelectString", inp={"A": "@i2.ReturnValue", "B": "", "bPickA": "@nni.ReturnValue"})
    # assemble: name [\n Standard: default] \n s: slot \n origin [\n G: group] [\n id: row]
    g.get("go", "TmpStr")
    g.call("l1", K_STR, "Concat_StrStr", inp={"A": "@b.DisplayName", "B": "@dsel.ReturnValue"}); g.call("l2", K_STR, "Concat_StrStr", inp={"A": "@l1.ReturnValue", "B": "\n"})
    g.call("l4", K_STR, "Concat_StrStr", inp={"A": "@l2.ReturnValue", "B": "@l3.ReturnValue"}); g.call("l5", K_STR, "Concat_StrStr", inp={"A": "@l4.ReturnValue", "B": "\n"})
    g.call("l6", K_STR, "Concat_StrStr", inp={"A": "@l5.ReturnValue", "B": "@org.ReturnValue"}); g.call("l7", K_STR, "Concat_StrStr", inp={"A": "@l6.ReturnValue", "B": "@go.TmpStr"})
    g.call("l8", K_STR, "Concat_StrStr", inp={"A": "@l7.ReturnValue", "B": "@i3.ReturnValue"})
    g.call("tt", K_TXT, "Conv_StringToText", inp={"InString": "@l8.ReturnValue"}); g.link("tt.ReturnValue", "return.tip")
    g.chain("entry", "bg", "gc", "sg1", "return"); g.chain("bg:else", "sg0", "return")
    return fn("Item Tip", [param("item", T_ITEM), param("kind", "name"), param("category", "text")], [param("tip", "text")], graph=g)


SG = M + "/SG_AltUI"
SLOT_NAME = "AltUI"


# ---------------- Language: T(key) pure, Detect Language, Init Strings ----------------
def f_t():
    g = G()
    g.get("gs", "Strings"); g.call("f", K_MAP, "Map_Find", inp={"TargetMap": "@gs.Strings", "Key": "@entry.key"})
    g.call("vs", K_TXT, "Conv_TextToString", inp={"InText": "@f.Value"}); g.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@entry.key"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@vs.ReturnValue", "B": "@ks.ReturnValue", "bPickA": "@f.ReturnValue"})   # no SelectText in 4.27
    g.call("st", K_TXT, "Conv_StringToText", inp={"InString": "@sel.ReturnValue"}); g.link("st.ReturnValue", "return.text")
    return fn("T", [param("key", "name")], [param("text", "text")], graph=g, pure=True)


def f_detect_language():
    """LangChoice > 0 -> Lang = LangChoice - 1; otherwise the game language: prefix from LANGS[1:] (de* -> 1, zh* -> 2, ru* -> 3, es* -> 4, pl* -> 5, fr* -> 6, ja* -> 7, ko* -> 8, pt* -> 9, it* -> 10), else 0 (en)."""
    g = G()
    g.get("gc", "LangChoice"); g.call("gt", K_MATH, "Greater_IntInt", inp={"A": "@gc.LangChoice", "B": "0"}); g.branch("b", "@gt.ReturnValue")
    g.call("m1", K_MATH, "Subtract_IntInt", inp={"A": "@gc.LangChoice", "B": "1"}); g.set("s1", "Lang", inp={"Lang": "@m1.ReturnValue"})
    g.call("cl", "/Script/Engine.KismetInternationalizationLibrary", "GetCurrentLanguage")
    prev = "0"
    for i, lang in enumerate(LANGS[1:], 1):
        g.call("p%d" % i, K_STR, "StartsWith", inp={"SourceString": "@cl.ReturnValue", "InPrefix": lang, "SearchCase": "IgnoreCase"})
        g.call("i%d" % i, K_MATH, "SelectInt", inp={"A": str(i), "B": prev, "bPickA": "@p%d.ReturnValue" % i}); prev = "@i%d.ReturnValue" % i
    g.set("s2", "Lang", inp={"Lang": prev})
    g.chain("entry", "b", "s1"); g.chain("b:else", "s2")
    return fn("Detect Language", graph=g)


def f_init_strings():
    """Fill the Strings map for Lang: column LANGS[Lang], empty cell -> en."""
    g = G()
    g.get("gs", "Strings"); g.call("mc", K_MAP, "Map_Clear", inp={"TargetMap": "@gs.Strings"})
    g.call("rn", K_DT, "GetDataTableRowNames", inp={"Table": T_STRINGS}); g.foreach("fe", "@rn.OutRowNames")
    g.n("row", "get_row", table=T_STRINGS, inp={"RowName": "@fe.Array Element"}, miss="ignore"); g.brk("br", S_STR, "@row.OutRow")   # row names of the same table
    g.get("gl", "Lang"); g.call("sen", K_TXT, "Conv_TextToString", inp={"InText": "@br.en"}); prev = "@sen.ReturnValue"
    for i, lang in enumerate(LANGS[1:], 1):
        g.call("is%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": "@gl.Lang", "B": str(i)}); g.call("s%s" % lang, K_TXT, "Conv_TextToString", inp={"InText": "@br." + lang})
        g.call("t%d" % i, K_MATH, "SelectString", inp={"A": "@s%s.ReturnValue" % lang, "B": prev, "bPickA": "@is%d.ReturnValue" % i}); prev = "@t%d.ReturnValue" % i
    g.call("emp", K_STR, "IsEmpty", inp={"InString": prev}); g.call("tf", K_MATH, "SelectString", inp={"A": "@sen.ReturnValue", "B": prev, "bPickA": "@emp.ReturnValue"})
    g.call("tft", K_TXT, "Conv_StringToText", inp={"InString": "@tf.ReturnValue"})
    g.get("gs2", "Strings"); g.call("ma", K_MAP, "Map_Add", inp={"TargetMap": "@gs2.Strings", "Key": "@fe.Array Element", "Value": "@tft.ReturnValue"})
    g.chain("entry", "mc", "rn", "fe"); g.chain("fe", "row", "ma")
    return fn("Init Strings", graph=g)


# ---------------- Load Settings / Save Settings / Toggle Favorite ----------------
# Persisted settings (manager variable, SG_AltUI variable, kind, default). kind: "copy" = as is; "name" = None means unset;
# "float0" = saves before SAVE_VERSION 1 had no version and used 0 as "never set" -> default (with SaveVersion >= 1 a 0 is a real value:
# camera distance 0 %, opacity 0 %). "int2" = an int whose default changed with SAVE_VERSION 2: a save from before holds the
# old default 0, which becomes the new default once (LeftFree: "no space for Jodi" -> "one third"). "pos0" = a float that is
# never 0 when set (zoom in play): 0 = not in the file yet -> default, whatever the version. Both Load Settings and
# Save Settings are generated from this table.
SAVE_VERSION = 2
LIGHT_COLOR = "(R=1,G=0.76,B=0.515,A=1)"   # camera light default: warm white, sRGB (255, 226, 190) as a linear colour
SETTINGS = [("Favorites", "Favorites", "copy", None), ("HiddenItems", "HiddenItems", "copy", None),
            ("CachedOnlyOwned", "OnlyOwned", "copy", None), ("CachedOnlyFav", "OnlyFav", "copy", None), ("CachedOnlyVanilla", "OnlyVanilla", "copy", None), ("CachedOnlyWorn", "OnlyWorn", "copy", None),
            ("ScrollMult", "ScrollMult", "float0", 4.0), ("TileScale", "TileScale", "float0", 1.0),
            ("Unlimited", "Unlimited", "copy", None), ("LeftFree", "LeftFree", "int2", 1), ("SubTabsCollapsed", "SubTabsCollapsed", "copy", None), ("LookOnlyFav", "LookOnlyFav", "copy", None), ("LookOnlyWorn", "LookOnlyWorn", "copy", None), ("LookChipsCollapsed", "LookChipsCollapsed", "copy", None), ("PoseChipsCollapsed", "PoseChipsCollapsed", "copy", None), ("PoseKind", "PoseKind", "copy", None), ("PoseMoving", "PoseMoving", "copy", None), ("PoseManual", "PoseManual", "copy", None), ("WeaponSkins", "WeaponSkins", "copy", None), ("AppliedPaint", "AppliedPaint", "copy", None), ("WeaponModels", "WeaponModels", "copy", None), ("WeaponSounds", "WeaponSounds", "copy", None), ("SkinChipsCollapsed", "SkinChipsCollapsed", "copy", None), ("GroupLen", "GroupLen", "copy", None), ("ChipH", "ChipH", "copy", None),
            ("CamFov", "CamFov", "float0", 0.8), ("CamDist", "CamDist", "float0", 1.0), ("PlayDist", "PlayDist", "pos0", 1.0), ("PlayHeight", "PlayHeight", "copy", None), ("CamHeight", "CamHeight", "copy", None), ("CamRightHeight", "CamRightHeight", "copy", None), ("IconOwn", "IconOwn", "copy", None), ("ForceSkin", "ForceSkin", "copy", None), ("ForceSkipMag", "ForceSkipMag", "copy", None), ("ForceSkipOptics", "ForceSkipOptics", "copy", None), ("ForceSkipBarrel", "ForceSkipBarrel", "copy", None), ("ForceSkipGrip", "ForceSkipGrip", "copy", None),
            ("BodyVariant", "BodyVariant", "copy", None), ("BodyScales", "BodyScales", "copy", None), ("LangChoice", "LangChoice", "copy", None),
            ("PanToSlot", "PanToSlot", "copy", None), ("FreeNoCollide", "FreeNoCollide", "copy", None), ("FreeNoLimit", "FreeNoLimit", "copy", None), ("PlayWheelZoom", "PlayWheelZoom", "copy", None), ("TiltPanelOff", "TiltPanelOff", "copy", None), ("OfficeJump", "OfficeJump", "copy", None), ("FootIKOn", "FootIKOn", "copy", None), ("FootContactOn", "FootContactOn", "copy", None), ("GazeOn", "GazeOn", "copy", None), ("GazeValues", "GazeValues", "copy", None), ("ClothFitOn", "ClothFitOn", "copy", None), ("NoNotices", "NoNotices", "copy", None), ("TvAlways", "TvAlways", "copy", None), ("RagMarkersOff", "RagMarkersOff", "copy", None), ("RingsOff", "RingsOff", "copy", None), ("AllowNude", "AllowNude", "copy", None), ("OnlyModsNames", "OnlyModsNames", "copy", None), ("CaseSensitiveNames", "CaseSensitiveNames", "copy", None), ("MergeGroups", "MergeGroups", "copy", None), ("MergeMods", "MergeMods", "copy", None), ("ChipSearchShown", "ChipSearchShown", "copy", None), ("DrawersHidden", "DrawersHidden", "copy", None), ("LookDamage", "LookDamage", "copy", None), ("DamagePersist", "DamagePersist", "copy", None), ("KeptDamage", "KeptDamage", "copy", None), ("DrawerKept", "DrawerKept", "copy", None), ("ChipsHidden", "ChipsHidden", "copy", None), ("TipNoPrefix", "TipNoPrefix", "copy", None), ("TipNoIds", "TipNoIds", "copy", None), ("FreedConflicts", "FreedConflicts", "copy", None), ("RandNoUndress", "RandNoUndress", "copy", None), ("LooksSort", "LooksSort", "copy", None), ("RandNoDress", "RandNoDress", "copy", None), ("MultiSlots", "MultiSlots", "copy", None), ("KeepItems", "KeepItems", "copy", None), ("SnapWorn", "SnapWorn", "copy", None), ("HairSwatchesOpen", "HairSwatchesOpen", "copy", None),
            ("UnownedMode", "UnownedMode", "copy", None), ("LegacySlotColors", "SlotColors", "copy", None), ("SlotColorsPerSave", "SlotColorsPerSave", "copy", None), ("OutfitSlotColors", "OutfitSlotColors", "copy", None), ("ModEntry", "ModEntry", "copy", None), ("ReactEntry", "ReactEntry", "copy", None), ("ModTab", "ModTab", "copy", None), ("ModFolded", "ModFolded", "copy", None), ("Page", "LastPage", "name", None), ("LookCat", "LastLookCat", "name", None),
            ("PoseCat", "LastPoseCat", "name", None), ("CurrentWeapon", "LastWeapon", "name", None),   # where the panel was left (the clothes slot: LastSlot below)
            ("EyeColors", "EyeColors", "copy", None), ("MakeupColors", "MakeupColors", "copy", None),
            ("FaceValues", "Face", "copy", None), ("FaceGroup", "LastFaceGroup", "name", None), ("FaceAdd", "FaceAdd", "copy", None), ("Mutation", "Mutation", "copy", None), ("SkinOil", "SkinOil", "copy", None),
            ("PresetColors", "PresetColors", "copy", None), ("ToggleKey", "ToggleKey", "name", None),
            ("OptionsCat", "LastOptionsCat", "name", None), ("ActCat", "LastActCat", "name", None), ("KodexSel", "LastKodex", "name", None), ("InvGroup", "LastInvGroup", "name", None), ("KodexAll", "KodexAll", "copy", None), ("InvCatalog", "InvCatalog", "copy", None), ("InvNoAutoEquip", "InvNoAutoEquip", "copy", None), ("InvAutoNoStory", "InvAutoNoStory", "copy", None),("AutoItems", "AutoItems", "copy", None), ("AutoGuns", "AutoGuns", "copy", None), ("InvFoldBag", "InvFoldBag", "copy", None), ("InvFoldBox", "InvFoldBox", "copy", None), ("InvFoldCat", "InvFoldCat", "copy", None), ("InvMax", "InvMax", "name", None), ("FolFoldBag", "FolFoldBag", "copy", None), ("FolFoldBox", "FolFoldBox", "copy", None), ("FolFoldRows", "FolFoldRows", "copy", None), ("FolShow", "FolShow", "copy", None), ("RagKey", "RagKey", "name", None), ("HiddenTabs", "HiddenTabs", "copy", None), ("TabOrder", "TabOrder", "copy", None),
            ("QuickKey", "QuickKey", "name", None), ("QuickItems", "QuickItems", "copy", None), ("KeyBindKeys", "KeyBindKeys", "copy", None), ("KeyBindItems", "KeyBindItems", "copy", None),
            ("TabStyle", "TabStyle", "copy", None), ("TabIconRight", "TabIconRight", "copy", None), ("TabOneRow", "TabOneRow", "copy", None), ("BgImage", "BgImage", "copy", None), ("BgFit", "BgFit", "copy", None), ("BgHAlign", "BgHAlign", "copy", None), ("BgVAlign", "BgVAlign", "copy", None), ("BtnImage", "BtnImage", "copy", None), ("BgHue", "BgHue", "copy", None), ("BgSepia", "BgSepia", "copy", None), ("BgInvert", "BgInvert", "copy", None), ("ImgThumbs", "ImgThumbs", "copy", None), ("ObjLoadIcons", "ObjLoadIcons", "copy", None), ("BtnHue", "BtnHue", "copy", None), ("BtnSepia", "BtnSepia", "copy", None), ("BtnInvert", "BtnInvert", "copy", None), ("ThemePresets", "ThemePresets", "copy", None),
            ("ManageChipsCollapsed", "ManageChipsCollapsed", "copy", None), ("ModPresetsFolded", "ModPresetsFolded", "copy", None), ("BodyPresetsFolded", "BodyPresetsFolded", "copy", None), ("QuickAlpha", "QuickAlpha", "copy", None), ("MoveOn", "MoveOn", "copy", None), ("WalkSpeedPct", "WalkSpeedPct", "copy", None), ("RunSpeedPct", "RunSpeedPct", "copy", None), ("WalkStyle", "WalkStyle", "name", None), ("RunStyle", "RunStyle", "name", None), ("IdleStyle", "IdleStyle", "name", None), ("IdlePose", "IdlePose", "name", None), ("PoseLoop", "PoseLoop", "copy", None), ("NoRenderedIcons", "NoRenderedIcons", "copy", None), ("RagWheelCm", "RagWheelCm", "copy", None), ("SlowMoPct", "SlowMoPct", "copy", None), ("FlySpeed", "FlySpeed", "copy", None), ("EnemyCount", "EnemyCount", "copy", None), ("EnemyDist", "EnemyDistM", "copy", None), ("EnemyMode", "EnemyMode", "copy", None), ("EnemyActiveMode", "EnemyActiveMode", "copy", None), ("HandOn", "HandOn", "copy", None), ("HandRange", "HandRange", "copy", None), ("HandBatch", "HandBatch", "copy", None), ("HandNoHand", "HandNoHand", "copy", None), ("AcceptedFingerprint", "AcceptedFingerprint", "copy", None), ("OutfitScale", "OutfitScale", "copy", None), ("LookScale", "LookScale", "copy", None), ("RagScale", "RagScale", "copy", None), ("InvScale", "InvScale", "copy", None), ("OutfitCols", "OutfitCols", "copy", None), ("OutfitRows", "OutfitRows", "copy", None),
            ("LightOn", "LightOn", "copy", None), ("LightColor", "LightColor", "copy", None), ("LightPower", "LightPower", "copy", None), ("LightKeep", "LightKeep", "copy", None),
            ("CurrentDrawer", "CurrentDrawer", "copy", None)]   # 0 = never set: tile size / 3 x 3
SETTINGS += nmap.SETTINGS   # Navigation map: recording switch, style
SETTINGS += flu.SETTINGS   # Jodi's Flight: Options > Fly (flight_ui.py)
SETTINGS += cs.SETTINGS   # own skins of body chips: chips switched off
# playlists / pose sound / TV (spec 2026-11-22-playlists-tv-controls-design). Floats: 0 = never set, hence TvQuiet (0 = full volume) and PlaylistSecs 0 -> 60
PLAYLIST_SETTINGS = [("PoseMuted", "name", "array"), ("PlaylistSecs", "float", ""), ("TvQuiet", "float", ""), ("TvRepeat", "bool", ""), ("PoseList", "int", "")]
SETTINGS += [(k, k, "copy", None) for k, _, _ in PLAYLIST_SETTINGS]
SETTINGS += [("NoFavBlock", "NoFavBlock", "copy", None)]
SETTINGS += [("FolRunOn", "FolRunOn", "copy", None), ("FolDirectOff", "FolDirectOff", "copy", None)]   # Options > Move "Followers run outside the play area" (off by default since 2026-12-21; the earlier inverted FolRunOff is not read); "Followers run straight to you without a path", stored inverted (on by default)   # Options > Tiles "Show favourites on top of everything", stored inverted (on by default)
# animated custom poses (cposes.py / posepartner.py): poses whose partner is switched off ("cposep:<pose name>"; on by default)
CPOSE_SETTINGS = [("CPosePartnerOff", "name", "array"), ("CPRecSecs", "float", "")]   # CPRecSecs: recording length (0 = never set -> 5 s)
SETTINGS += [(k, k, "copy", None) for k, _, _ in CPOSE_SETTINGS]   # Options > Tiles "Show favourites on top of everything", stored inverted (on by default)
THEME_SETTINGS = [("Theme" + k, "Theme" + k, "col0", rgb_lit(rgb)) for k, rgb, _ in THEME] + [("BgAlpha", "BgAlpha", "float0", BG_ALPHA), ("TileAlpha", "TileAlpha", "float0", TILE_ALPHA), ("BgImgAlpha", "BgImgAlpha", "float0", 1.0)]


def sg_get(g, id, sg_var):
    """Settings.<sg_var> -> pin (get via class SG_AltUI)."""
    g.get(id + "_s", "Settings"); g.get(id, sg_var, cls=SG); g.link(id + "_s.Settings", id + ".self"); return "@%s.%s" % (id, sg_var)


def load_setting(g, i, mgr_var, sg_var, kind, default, versioned_pin):
    """Nodes that take Settings.<sg_var> into <mgr_var>; returns the exec ids (a "name" entry ends in a branch whose else-path is the skip)."""
    src = sg_get(g, "lg%d" % i, sg_var)
    if kind == "float0":
        g.call("lz%d" % i, K_MATH, "Greater_FloatFloat", inp={"A": src, "B": "0.0"}); g.call("lv%d" % i, K_MATH, "BooleanOR", inp={"A": versioned_pin, "B": "@lz%d.ReturnValue" % i})
        g.call("ld%d" % i, K_MATH, "SelectFloat", inp={"A": src, "B": str(default), "bPickA": "@lv%d.ReturnValue" % i}); src = "@ld%d.ReturnValue" % i
    if kind == "pos0":
        g.call("lz%d" % i, K_MATH, "Greater_FloatFloat", inp={"A": src, "B": "0.0"})
        g.call("ld%d" % i, K_MATH, "SelectFloat", inp={"A": src, "B": str(default), "bPickA": "@lz%d.ReturnValue" % i}); src = "@ld%d.ReturnValue" % i
    if kind == "col0":   # a colour the settings file does not have yet (all zero, alpha 0 included) -> the default
        g.call("lz%d" % i, K_MATH, "EqualEqual_LinearColorLinearColor", inp={"A": src, "B": "(R=0,G=0,B=0,A=0)"})
        g.call("ld%d" % i, K_MATH, "SelectColor", inp={"A": str(default), "B": src, "bPickA": "@lz%d.ReturnValue" % i}); src = "@ld%d.ReturnValue" % i
    if kind == "int2":
        g.call("lo%d" % i, K_MATH, "Less_IntInt", inp={"A": sg_get(g, "lver%d" % i, "SaveVersion"), "B": "2"})
        g.call("lz%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": src, "B": "0"}); g.call("lm%d" % i, K_MATH, "BooleanAND", inp={"A": "@lo%d.ReturnValue" % i, "B": "@lz%d.ReturnValue" % i})
        g.call("ld%d" % i, K_MATH, "SelectInt", inp={"A": str(default), "B": src, "bPickA": "@lm%d.ReturnValue" % i}); src = "@ld%d.ReturnValue" % i
    g.set("ls%d" % i, mgr_var, inp={mgr_var: src})
    if kind == "name":
        g.call("ln%d" % i, K_MATH, "NotEqual_NameName", inp={"A": src, "B": "None"}); g.branch("lb%d" % i, "@ln%d.ReturnValue" % i)
        return ["lb%d" % i, "ls%d" % i]
    return ["ls%d" % i]


def f_load_settings():
    g = G()
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": SLOT_NAME, "UserIndex": "0"}); g.branch("b", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": SLOT_NAME, "UserIndex": "0"}); g.cast("cl", SG, "@ld.ReturnValue")
    g.set("s1", "Settings", inp={"Settings": "@cl.AsSG_AltUI"})
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG}); g.cast("cc", SG, "@cr.ReturnValue")
    g.set("s2", "Settings", inp={"Settings": "@cc.AsSG_AltUI"})
    # Settings None after a failed load/cast (corrupt file, class change) -> fresh object like Load Presets/Outfits/Looks
    g.get("gs", "Settings"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gs.Settings"}); g.branch("bv", "@iv.ReturnValue")
    g.call("ver", K_MATH, "GreaterEqual_IntInt", inp={"A": sg_get(g, "gver", "SaveVersion"), "B": "1"}); versioned = "@ver.ReturnValue"
    # one entry after the other; every open end of the previous one leads into the next ("name": its skip branch too)
    tail = ["bv"]; first = None
    for i, (mgr_var, sg_var, kind, default) in enumerate(SETTINGS):
        ids = load_setting(g, i, mgr_var, sg_var, kind, default, versioned); first = first or ids[0]
        for t in tail: g.chain(t, ids[0])
        g.chain(*ids); tail = [ids[-1]] + ([ids[0] + ":else"] if kind == "name" else [])   # unset name -> keep the manager default
    # 2026-10-26: the quick menu left Options for the Actions tab - a saved category "Quick" would show an empty page
    g.get("goq", "OptionsCat"); g.call("eoq", K_MATH, "EqualEqual_NameName", inp={"A": "@goq.OptionsCat", "B": "Quick"}); g.branch("boq", "@eoq.ReturnValue")
    g.set("soq", "OptionsCat", inp={"OptionsCat": "General"})
    # theme: stored (ThemeSet) -> take over, otherwise defaults; derived colours in both cases
    g.branch("bth", sg_get(g, "gth", "ThemeSet")); ttail = ["bth"]
    for i, (mgr_var, sg_var, kind, default) in enumerate(THEME_SETTINGS, len(SETTINGS)):
        ttail += load_setting(g, i, mgr_var, sg_var, kind, default, versioned)
    g.n("rth", "call_self", function="Reset Theme"); g.n("ath", "call_self", function="Apply Theme")
    # last slot only if set (else the first slot, see Open Panel)
    g.get("gl", "LastSlot", cls=SG); g.get("gls", "Settings"); g.link("gls.Settings", "gl.self")
    g.call("eqn", K_MATH, "EqualEqual_NameName", inp={"A": "@gl.LastSlot", "B": "None"}); g.branch("bn", "@eqn.ReturnValue")
    g.set("sc", "CurrentSlot", inp={"CurrentSlot": "@gl.LastSlot"})
    g.chain("entry", "ex", "b", "ld", "s1", "bv"); g.chain("b:else", "cr", "s2", first); g.chain("bv:else", "cr")
    for t in tail: g.chain(t, "boq")
    g.chain("boq", "soq", "bth"); g.chain("boq:else", "bth")
    g.chain(*ttail, "ath"); g.chain("bth:else", "rth", "ath"); g.chain("ath", "bn"); g.chain("bn:else", "sc")
    return fn("Load Settings", graph=g)


def f_save_settings():
    g = G()
    g.get("gs", "Settings"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gs.Settings"}); g.branch("bv", "@iv.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG}); g.cast("cc", SG, "@cr.ReturnValue")
    g.set("s2", "Settings", inp={"Settings": "@cc.AsSG_AltUI"})
    tail = ["bv"]
    for i, (mgr_var, sg_var, kind, default) in enumerate(SETTINGS + THEME_SETTINGS):
        g.get("gs%d" % i, "Settings"); g.get("g%d" % i, mgr_var)
        g.n("w%d" % i, "set", var=sg_var, cls=SG, inp={"self": "@gs%d.Settings" % i, sg_var: "@g%d.%s" % (i, mgr_var)}); tail.append("w%d" % i)
    for name, val in (("LastSlot", "@gcs.CurrentSlot"), ("ThemeSet", "true"), ("SaveVersion", str(SAVE_VERSION))):
        g.get("gs_" + name, "Settings"); g.n("s_" + name, "set", var=name, cls=SG, inp={"self": "@gs_%s.Settings" % name, name: val}); tail.append("s_" + name)
    g.get("gcs", "CurrentSlot")
    g.get("gsv", "Settings"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gsv.Settings", "SlotName": SLOT_NAME, "UserIndex": "0"})
    g.set("stz", "SettingsSaveTimer", inp={"SettingsSaveTimer": "0.0"})   # a pending deferred save (Save Settings Soon) is done by this one
    g.n("sss", "call_self", function="Sync Save Slot Colors")   # AltUI's slot colours live in the game's save (spec 2026-10-11-kleidungsfarben-pro-spielstand)
    g.chain("entry", "sss", "stz", *tail, "sv"); g.chain("bv:else", "cr", "s2", tail[1])
    return fn("Save Settings", graph=g)


# ---------------- custom display names: SG_Names (AltUI_Names.sav), key "<kind>:<row>" ----------------
def f_name_key():
    g = G()
    g.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@entry.kind"}); g.call("rs", K_STR, "Conv_NameToString", inp={"InName": "@entry.row"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@ks.ReturnValue", "B": ":"}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@rs.ReturnValue"})
    g.call("kn", K_STR, "Conv_StringToName", inp={"InString": "@c2.ReturnValue"}); g.link("kn.ReturnValue", "return.key")
    return fn("Name Key", [param("kind", "name"), param("row", "name")], [param("key", "name")], graph=g, pure=True)


def f_custom_name():
    """found/name from Names.Names[<kind>:<row>]; Names invalid -> not found."""
    g = G()
    g.get("gn", "Names"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gn.Names"})
    g.get("gm", "Names", cls=SG_NAMES); g.get("gn2", "Names"); g.link("gn2.Names", "gm.self")
    g.n("k", "call_self", function="Name Key", inp={"kind": "@entry.kind", "row": "@entry.row"})
    g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gm.Names", "Key": "@k.key"})
    g.call("ne", K_STR, "IsEmpty", inp={"InString": "@mf.Value"}); g.call("nn", K_MATH, "Not_PreBool", inp={"A": "@ne.ReturnValue"})
    g.call("f1", K_MATH, "BooleanAND", inp={"A": "@iv.ReturnValue", "B": "@mf.ReturnValue"}); g.call("f2", K_MATH, "BooleanAND", inp={"A": "@f1.ReturnValue", "B": "@nn.ReturnValue"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@mf.Value", "B": "", "bPickA": "@f2.ReturnValue"})
    g.link("f2.ReturnValue", "return.found"); g.link("sel.ReturnValue", "return.name")
    return fn("Custom Name", [param("kind", "name"), param("row", "name")], [param("found", "bool"), param("name", "string")], graph=g, pure=True)


def f_shown_name():
    g = G()
    g.n("cn", "call_self", function="Custom Name", inp={"kind": "@entry.kind", "row": "@entry.row"})
    g.call("sel", K_MATH, "SelectString", inp={"A": "@cn.name", "B": "@entry.default", "bPickA": "@cn.found"}); g.link("sel.ReturnValue", "return.name")
    return fn("Shown Name", [param("kind", "name"), param("row", "name"), param("default", "string")], [param("name", "string")], graph=g, pure=True)


def f_set_custom_name():
    """Trimmed name -> Names map (empty = remove), save, mark the catalog dirty; a mod's name also rebuilds the mod aliases
    (MergeMods) at once - the Weapons tab's chips read them and must not wait for a catalog rebuild."""
    g = G()
    g.call("tr", K_STR, "Trim", inp={"SourceString": "@entry.name"}); g.call("tr2", K_STR, "TrimTrailing", inp={"SourceString": "@tr.ReturnValue"})
    g.get("gn", "Names"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gn.Names"}); g.branch("bv", "@iv.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_NAMES}); g.cast("cc", SG_NAMES, "@cr.ReturnValue"); g.set("sn", "Names", inp={"Names": "@cc.AsSG_Names"})
    g.n("k", "call_self", function="Name Key", inp={"kind": "@entry.kind", "row": "@entry.row"})
    g.get("gm", "Names", cls=SG_NAMES); g.get("gn2", "Names"); g.link("gn2.Names", "gm.self")
    g.call("em", K_STR, "IsEmpty", inp={"InString": "@tr2.ReturnValue"}); g.branch("be", "@em.ReturnValue")
    g.call("rm", K_MAP, "Map_Remove", inp={"TargetMap": "@gm.Names", "Key": "@k.key"})
    g.call("ad", K_MAP, "Map_Add", inp={"TargetMap": "@gm.Names", "Key": "@k.key", "Value": "@tr2.ReturnValue"})
    g.set("sd", "CatalogDirty", inp={"CatalogDirty": "true"}); g.n("sv", "call_self", function="Save Names")
    g.call("ism", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "mod"}); g.branch("bmo", "@ism.ReturnValue"); g.n("bma", "call_self", function="Build Mod Aliases")
    g.chain("entry", "bv", "be", "rm", "sd", "sv", "bmo", "bma"); g.chain("bv:else", "cr", "sn", "be"); g.chain("be:else", "ad", "sd")
    return fn("Set Custom Name", [param("kind", "name"), param("row", "name"), param("name", "string")], graph=g)


def f_load_names():
    g = G()
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": NAMES_SLOT, "UserIndex": "0"}); g.branch("b", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": NAMES_SLOT, "UserIndex": "0"}); g.cast("cl", SG_NAMES, "@ld.ReturnValue"); g.set("s1", "Names", inp={"Names": "@cl.AsSG_Names"})
    g.get("gs", "Names"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gs.Names"}); g.branch("bv", "@iv.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_NAMES}); g.cast("cc", SG_NAMES, "@cr.ReturnValue"); g.set("s2", "Names", inp={"Names": "@cc.AsSG_Names"})
    g.chain("entry", "ex", "b", "ld", "s1", "bv"); g.chain("b:else", "cr", "s2"); g.chain("bv:else", "cr")
    return fn("Load Names", graph=g)


def f_save_names():
    g = G()
    g.get("gn", "Names"); g.get("gv", "Names"); g.n("sv", "set", var="SaveVersion", cls=SG_NAMES, inp={"self": "@gv.Names", "SaveVersion": str(NAMES_VERSION)})
    g.call("sg", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gn.Names", "SlotName": NAMES_SLOT, "UserIndex": "0"})
    g.chain("entry", "sv", "sg")
    return fn("Save Names", graph=g)


# ---------------- Theme (base colours -> derived colours; widgets refresh via ThemeVersion) ----------------
def f_reset_theme():
    g = G(); tail = ["entry"]
    for key, rgb, _ in THEME:
        g.set("s" + key, "Theme" + key, inp={"Theme" + key: rgb_lit(rgb)}); tail.append("s" + key)
    g.set("sba", "BgAlpha", inp={"BgAlpha": str(BG_ALPHA)}); g.set("sta", "TileAlpha", inp={"TileAlpha": str(TILE_ALPHA)}); tail += ["sba", "sta"]
    g.chain(*tail); return fn("Reset Theme", graph=g)


def f_theme_color():
    """Base colour by key (Bg, Accent, ...); unknown key -> black."""
    g = G(); prev = "entry"
    for i, (key, _, _) in enumerate(THEME):
        g.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.key", "B": key}); g.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        g.get("g%d" % i, "Theme" + key); rid = "return" if i == 0 else "r%d" % i
        if i: g.n(rid, "return_new")
        g.link("g%d.Theme%s" % (i, key), rid + ".color"); g.chain(prev, "b%d" % i, rid); prev = "b%d:else" % i
    g.n("rx", "return_new"); g.chain(prev, "rx")
    return fn("Theme Color", [param("key", "name")], [param("color", S_LINCOLOR)], graph=g)


def f_set_theme_color():
    g = G(); prev = "entry"
    for i, (key, _, _) in enumerate(THEME):
        g.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.key", "B": key}); g.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        g.set("s%d" % i, "Theme" + key, inp={"Theme" + key: "@entry.color"}); g.chain(prev, "b%d" % i, "s%d" % i); prev = "b%d:else" % i
    return fn("Set Theme Color", [param("key", "name"), param("color", S_LINCOLOR)], graph=g)


def f_layout_fraction():
    """LeftFree index -> free fraction of the screen (0 none, 1 third, 2 half, 3 quarter, 4 fifth)."""
    g = G(); src = "0.0"
    for i, (idx, frac) in enumerate(LAYOUT_FRACTIONS):
        g.call("e%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.index", "B": str(idx)})
        g.call("s%d" % i, K_MATH, "SelectFloat", inp={"A": str(frac), "B": src, "bPickA": "@e%d.ReturnValue" % i}); src = "@s%d.ReturnValue" % i
    g.link("s%d.ReturnValue" % (len(LAYOUT_FRACTIONS) - 1), "return.fraction"); g.chain("entry", "return")
    return fn("Layout Fraction", [param("index", "int")], [param("fraction", "float")], graph=g)


LAYOUT_FRACTIONS = [(1, 0.3333), (2, 0.5), (3, 0.25), (4, 0.2)]   # LeftFree index -> fraction (0 = none)
LAYOUTS = [(0, "Lbl_LayoutNone"), (4, "Lbl_LayoutFifth"), (3, "Lbl_LayoutQuarter"), (1, "Lbl_LayoutThird"), (2, "Lbl_LayoutHalf")]   # display order (by size)


def f_toggle_favorite():
    g = G()
    g.n("isf", "call_self", function="Is Favorite", inp={"name": "@entry.name"}); g.branch("b", "@isf.yes")
    g.get("gf", "Favorites"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gf.Favorites", "Item": "@entry.name"})
    g.get("gf2", "Favorites"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gf2.Favorites", "NewItem": "@entry.name"})
    g.n("sv", "call_self", function="Save Settings")
    g.get("go", "PanelOpen"); g.branch("bo", "@go.PanelOpen"); g.n("rl", "call_self", function="Rebuild List")
    g.chain("entry", "b", "rm", "sv"); g.chain("b:else", "add", "sv"); g.chain("sv", "bo", "rl")
    return fn("Toggle Favorite", [param("name", "name")], graph=g)


# ---------------- Is Item Hidden / Toggle Item Hidden (names avoid AActor.bHidden / IsHidden) ----------------
def f_is_item_hidden():
    g = G()
    g.get("g", "HiddenItems"); g.call("c", K_ARR, "Array_Contains", inp={"TargetArray": "@g.HiddenItems", "ItemToFind": "@entry.name"})
    g.link("c.ReturnValue", "return.yes")
    return fn("Is Item Hidden", [param("name", "name")], [param("yes", "bool")], graph=g, pure=True)


def f_toggle_item_hidden():
    """Hide/unhide a piece; if the last hidden piece of the current slot was unhidden, leave the "Hidden" sub tab."""
    g = G()
    g.n("ish", "call_self", function="Is Item Hidden", inp={"name": "@entry.name"}); g.branch("b", "@ish.yes")
    g.get("gh", "HiddenItems"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gh.HiddenItems", "Item": "@entry.name"})
    g.get("gh2", "HiddenItems"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gh2.HiddenItems", "NewItem": "@entry.name"})
    g.n("sv", "call_self", function="Save Settings")
    # current group "Hidden" but no hidden piece left in the slot -> back to "All"
    g.get("gcg", "CurrentGroup"); g.call("eqh", K_MATH, "EqualEqual_NameName", inp={"A": "@gcg.CurrentGroup", "B": "Hidden"}); g.branch("bg", "@eqh.ReturnValue")
    g.get("gcs", "CurrentSlot"); g.n("gr", "call_self", function="Groups Of Slot", inp={"slot": "@gcs.CurrentSlot"})
    hid = g.lit_name("lh", "Hidden"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gr.groups", "ItemToFind": hid}); g.branch("bh", "@has.ReturnValue")
    g.set("scg", "CurrentGroup", inp={"CurrentGroup": "None"})
    g.get("go", "PanelOpen"); g.branch("bo", "@go.PanelOpen"); g.n("rt", "call_self", function="Rebuild SubTabs"); g.n("rl", "call_self", function="Rebuild List")
    g.chain("entry", "b", "rm", "sv"); g.chain("b:else", "add", "sv"); g.chain("sv", "bg", "gr", "bh", "bo"); g.chain("bh:else", "scg", "bo"); g.chain("bg:else", "bo"); g.chain("bo", "rt", "rl")
    return fn("Toggle Item Hidden", [param("name", "name")], graph=g)


# ---------------- Free cam (pure maths; the actor handling lives in gen_manager_ui.py) ----------------
FREE_RADIUS = 600.0   # cm, sphere around Jodi's actor location (4 m felt too tight in the game)
S_VEC = "struct:/Script/CoreUObject.Vector"


def _bit(g, id, keys, bit):
    """keys & bit != 0 -> bool pin."""
    g.call(id + "_a", K_MATH, "And_IntInt", inp={"A": keys, "B": str(bit)}); g.call(id, K_MATH, "NotEqual_IntInt", inp={"A": "@%s_a.ReturnValue" % id, "B": "0"}); return "@%s.ReturnValue" % id


def f_free_cam_dir():
    """Movement direction from the key bits (1 W, 2 S, 4 A, 8 D, 16 Q, 32 E), yaw and pitch: forward along the view (with pitch: looking down + W flies down),
    right horizontal, up = world Z; normalised (0 stays 0)."""
    g = G()
    g.call("rot", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "0.0", "Yaw": "@entry.yaw"}); g.call("rotv", K_MATH, "MakeRotator", inp={"Roll": "0.0", "Pitch": "@entry.pitch", "Yaw": "@entry.yaw"})
    g.call("fwd", K_MATH, "GetForwardVector", inp={"InRot": "@rotv.ReturnValue"}); g.call("rgt", K_MATH, "GetRightVector", inp={"InRot": "@rot.ReturnValue"})
    g.call("up", K_MATH, "MakeVector", inp={"X": "0.0", "Y": "0.0", "Z": "1.0"})
    def axis(id, vec, plus, minus):
        g.call(id + "_p", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": _bit(g, id + "_bp", "@entry.keys", plus)})
        g.call(id + "_m", K_MATH, "SelectFloat", inp={"A": "-1.0", "B": "0.0", "bPickA": _bit(g, id + "_bm", "@entry.keys", minus)})
        g.call(id + "_s", K_MATH, "Add_FloatFloat", inp={"A": "@%s_p.ReturnValue" % id, "B": "@%s_m.ReturnValue" % id})
        g.call(id, K_MATH, "Multiply_VectorFloat", inp={"A": vec, "B": "@%s_s.ReturnValue" % id}); return "@%s.ReturnValue" % id
    f = axis("af", "@fwd.ReturnValue", 1, 2); r = axis("ar", "@rgt.ReturnValue", 8, 4); u = axis("au", "@up.ReturnValue", 32, 16)
    g.call("s1", K_MATH, "Add_VectorVector", inp={"A": f, "B": r}); g.call("s2", K_MATH, "Add_VectorVector", inp={"A": "@s1.ReturnValue", "B": u})
    g.call("n", K_MATH, "Normal", inp={"A": "@s2.ReturnValue", "Tolerance": "0.0001"})
    g.link("n.ReturnValue", "return.dir")
    return fn("Free Cam Dir", [param("keys", "int"), param("yaw", "float"), param("pitch", "float")], [param("dir", S_VEC)], graph=g, pure=True)


FREE_KEYS = ((("W", "Up"), 1), (("S", "Down"), 2), (("A", "Left"), 4), (("D", "Right"), 8), (("Q",), 16), (("E",), 32), (("LeftShift", "RightShift"), 64))


def f_free_cam_keys():
    """Key bits (1 W, 2 S, 4 A, 8 D, 16 Q, 32 E, 64 Shift) from the controller's key state (IsInputKeyDown is pure: const + output)."""
    g = G(); g.get("gpc", "PC"); total = None
    for i, (keys, bit) in enumerate(FREE_KEYS):
        cond = None
        for j, k in enumerate(keys):
            g.call("k%d_%d" % (i, j), E_PC, "IsInputKeyDown", inp={"self": "@gpc.PC", "Key": k}); pin = "@k%d_%d.ReturnValue" % (i, j)
            if cond is None: cond = pin
            else: g.call("o%d_%d" % (i, j), K_MATH, "BooleanOR", inp={"A": cond, "B": pin}); cond = "@o%d_%d.ReturnValue" % (i, j)
        g.call("b%d" % i, K_MATH, "SelectInt", inp={"A": str(bit), "B": "0", "bPickA": cond}); pin = "@b%d.ReturnValue" % i
        if total is None: total = pin
        else: g.call("s%d" % i, K_MATH, "Add_IntInt", inp={"A": total, "B": pin}); total = "@s%d.ReturnValue" % i
    g.link(total[1:], "return.keys")
    return fn("Free Cam Keys", outputs=[param("keys", "int")], graph=g, pure=True)


def f_free_cam_clamp():
    """Pull target back onto the sphere of radius FREE_RADIUS around center (inside: unchanged)."""
    g = G()
    g.call("d", K_MATH, "Subtract_VectorVector", inp={"A": "@entry.target", "B": "@entry.center"})
    g.call("len", K_MATH, "VSize", inp={"A": "@d.ReturnValue"}); g.call("gt", K_MATH, "Greater_FloatFloat", inp={"A": "@len.ReturnValue", "B": str(FREE_RADIUS)})
    g.call("n", K_MATH, "Normal", inp={"A": "@d.ReturnValue", "Tolerance": "0.0001"}); g.call("m", K_MATH, "Multiply_VectorFloat", inp={"A": "@n.ReturnValue", "B": str(FREE_RADIUS)})
    g.call("on", K_MATH, "Add_VectorVector", inp={"A": "@entry.center", "B": "@m.ReturnValue"})
    g.call("sel", K_MATH, "SelectVector", inp={"A": "@on.ReturnValue", "B": "@entry.target", "bPickA": "@gt.ReturnValue"})
    g.link("sel.ReturnValue", "return.v")
    return fn("Free Cam Clamp", [param("center", S_VEC), param("target", S_VEC)], [param("v", S_VEC)], graph=g, pure=True)


# UI functions: signatures here (so widgets can reference them), bodies in gen_manager_ui.py
import menuscene
UI_SIGNATURES = ([fn("Makeup Probe")] if os.environ.get("ALTUI_MAKEUPPROBE") == "1" else []) + menuscene.SIGNATURES + nmap.SIGNATURES + sbp.SIGNATURES + shr.SIGNATURES + cs.SIGNATURES + [
    # weapon tiles: Row Mod resolves kind "wpn" through them (tooltips)
    fn("Weapon Tile Row", [param("name", "name")], [param("row", "name"), param("model", "bool"), param("sound", "bool")], pure=True),
    fn("Model Mod", [param("row", "name")], [param("found", "bool"), param("mod", "name")], pure=True),
    fn("Skin Mod", [param("row", "name")], [param("found", "bool"), param("mod", "name")], pure=True),
    fn("Sound Mod", [param("row", "name")], [param("found", "bool"), param("mod", "name")], pure=True),
    # Inventory tab (backpack items + storage box)
    fn("Inv Box Count", [param("item", "name")], [param("num", "int")]), fn("Weapon Gun", [param("weapon", "name")], [param("gun", "object:" + P_GUN)], pure=True),
    fn("Att Matches", [param("row", "name"), param("type", "int")], [param("yes", "bool")]), fn("Mounted Part", [param("type", "int")], [param("row", "name")]),
    fn("Att Section", [param("type", "int")]), fn("Attach Fill", [param("type", "int")]), fn("Att Note", [param("key", "name")]), fn("Rebuild Weapon Attach"),
    fn("Weapon Attach Clicked", [param("name", "name")]),
        fn("Rebuild Inventory"), fn("Inv Box Data", outputs=[param("data", "object:" + P_HBDATA)]),
    fn("Inv Row", [param("item", "name")], [param("found", "bool"), param("group", "name"), param("caption", "text"), param("icon", "object:" + E_TEX2D),
                                           param("consumable", "bool"), param("weight", "int"), param("pick", "int"), param("kind", "name"), param("cat", "name")]),
    fn("Inv Tile Caption", [param("caption", "string"), param("count", "int")], [param("text", "string")], pure=True), fn("Rebuild Inv Chips"),
    fn("Select Inv Group", [param("name", "name")]), fn("Inv Section", [param("box", "bool"), param("group", "name")]), fn("Inv Empty", [param("box", "bool")]),
    fn("Inv Fill", [param("box", "bool"), param("group", "name")]), fn("Inv Gun Tip", [param("caption", "text"), param("parts", "name", "array")], [param("tip", "text")]),
    fn("Inv Bag Sig", outputs=[param("sig", "int")]), fn("Poll Inventory"),
    fn("Inv Fill Cat", [param("box", "bool"), param("group", "name")]), fn("Rebuild Inv Cat"),
    # followers (internal design notes; bodies: gen_manager_ui.py, section Followers)
    fn("Load Fol Save"), fn("Save Fol Save"), fn("Fol Front", outputs=[param("tf", "struct:/Script/CoreUObject.Transform")]), fn("Fol Index", [param("id", "name")], [param("index", "int")]),
    fn("Spawn Look As Follower", [param("index", "int")]), fn("Spawn Look As Npc", [param("index", "int")]), fn("Spawn Look Follower", [param("index", "int"), param("mode", "int")]),
    fn("Finish Look Follower"), fn("Fol Spawn", [param("index", "int")]), fn("Fol Sync", [param("index", "int")]), fn("Fol Clothes To Jodi", [param("char", "object:" + P_CPB), param("piece", "name")]),
    fn("Fol Record Clothes To Jodi", [param("index", "int"), param("keep", "name", "array")]), fn("Fol Watch"), fn("Fol Sync All"), fn("Fol Tick"), fn("Fol Despawn", [param("index", "int")]),
    fn("Fol Level Start"), fn("Fol Order", [param("index", "int"), param("order", "name")]), fn("Fol Set Mode", [param("index", "int"), param("mode", "int")]),
    fn("Fol Set Active", [param("index", "int"), param("on", "bool")]), fn("Fol Set Invulnerable", [param("index", "int"), param("on", "bool")]), fn("Fol Set Inf Ammo", [param("index", "int"), param("on", "bool")]), fn("Fol New Jason"), fn("Hand Watch"), fn("Fol Revive", [param("index", "int")]),
    fn("Fol Remove", [param("index", "int")]), fn("Fol Rename", [param("index", "int"), param("name", "string")]), fn("Fol Relook", [param("index", "int"), param("look", "int")]), fn("Fol Refresh"),
    fn("Rebuild Followers"), fn("Fol Row Clicked", [param("id", "name")]), fn("Fol Row Context", [param("id", "name")]), fn("Fol Menu", [param("index", "int")]),
    fn("Fol Menu Action", [param("name", "name")]), fn("Drawer Finish Rename", [param("chip", "name"), param("name", "string")]), fn("Playlist Finish Rename", [param("slot", "name"), param("name", "string")]), fn("Fol Finish Rename", [param("id", "name"), param("name", "string")]), fn("Fol Chip", [param("name", "name")]),
    fn("Fol Here", [param("index", "int")]), fn("Clean Snap", [param("snap", "struct:" + S_SNAP)], [param("clean", "struct:" + S_SNAP), param("removed", "int")]),
    fn("Keep Missing", [param("old", "struct:" + S_SNAP), param("new", "struct:" + S_SNAP)], [param("snap", "struct:" + S_SNAP)]),
    fn("Look Clean Copy", [param("index", "int")]), fn("Look Has Missing", [param("index", "int")], [param("yes", "bool")]), fn("Fol Here At", [param("index", "int"), param("tf", "struct:/Script/CoreUObject.Transform")]), fn("Fol Bring All"), fn("Fol Give", [param("item", "name"), param("num", "int"), param("box", "bool")]), fn("Fol Give Box Gun", [param("gun", "int")]),
    fn("Fol Take", [param("id", "name"), param("item", "name"), param("num", "int"), param("box", "bool")]), fn("On Fol Clicked", [param("name", "name")]),
    fn("Fol Clothes Take", [param("id", "name"), param("piece", "name")]), fn("Fol Clothes Give", [param("piece", "name")]),
    fn("Fol Repair", [param("id", "name"), param("piece", "name"), param("all", "bool")]),
    fn("On Fol Context", [param("name", "name")]), fn("Fol Tile Action", [param("name", "name")]), fn("Fol Quick", [param("all", "bool"), param("order", "name")]),
    fn("Inv Got Gun", [param("data", "struct:" + P_GUN_S)]), fn("Inv Layout"), fn("Inv Head Chips"), fn("Inv Head Clicked", [param("name", "name")]),
    fn("On Inv Search Changed", [param("text", "text")]), fn("Inv Cat Bag", [param("item", "name"), param("packs", "int"), param("count", "int")]), fn("Inv Cat Box", [param("item", "name"), param("packs", "int"), param("count", "int")]),
    fn("Inv Tile Parse", [param("name", "name")], [param("box", "name"), param("item", "name"), param("index", "int")], pure=True), fn("Inv Set Ctx"),
    fn("Inv Store", [param("item", "name"), param("num", "int")]), fn("Inv Take", [param("item", "name"), param("num", "int")]), fn("Inv Clamp", [param("num", "int"), param("have", "int")], [param("n", "int")], pure=True), fn("Inv Take Gun", [param("index", "int")]),
    fn("Inv Action", [param("action", "name")]), fn("On Inv Clicked", [param("name", "name")]), fn("On Inv Context", [param("name", "name")]),
    # Mutation look (mutation.py)
    fn("Mutate Mesh", [param("mesh", "object:/Script/Engine.MeshComponent"), param("mut", "struct:" + mutn.S_MUT), param("rt", "object:/Script/Engine.TextureRenderTarget2D"), param("size", "int"),
                       param("base", "object:/Script/Engine.MaterialInstanceDynamic")],
       [param("out", "object:/Script/Engine.TextureRenderTarget2D")]),
    fn("Load Mutation Assets"), fn("Mutation Orig Of", [param("mid", "object:/Script/Engine.MaterialInstanceDynamic")], [param("orig", "struct:" + mutn.S_ORIG)]), fn("Mutation Skin Tex", [param("mut", "struct:" + mutn.S_MUT), param("body", "name")], [param("tex", "object:/Script/Engine.TextureRenderTarget2D")]), fn("Mutate Copy", [param("mesh", "object:/Script/Engine.MeshComponent"), param("mut", "struct:" + mutn.S_MUT)]),
    fn("Mutation Active", [param("mut", "struct:" + mutn.S_MUT)], [param("yes", "bool")], pure=True),
    fn("Apply Skin Oil"), fn("Skin Oil Row Changed", [param("key", "name"), param("fixed", "bool"), param("value", "float")]),
    fn("Apply Jodi Mutation"), fn("Mutation Watch"), fn("Mutation Row Changed", [param("key", "name"), param("fixed", "bool"), param("value", "float")]), fn("Mutation Reset"), fn("Mutation Eyes Off", [param("was", "bool")]), fn("Mutation Story Slot", [param("mesh", "object:/Script/Engine.MeshComponent"), param("body", "object:/Script/Engine.MaterialInstanceDynamic"), param("on", "bool")]),
    fn("Mutation Glow Layer", [param("mesh", "object:/Script/Engine.SkeletalMeshComponent"), param("comp", "object:/Script/Engine.SkeletalMeshComponent"), param("strength", "float")],
       [param("out", "object:/Script/Engine.SkeletalMeshComponent")]),
    # Face tab
    fn("Apply Face"), fn("Load Face Morphs"), fn("Load Face Morphs Rows", [param("name", "name")], [param("rows", "name", "map", value_type="struct:" + fm.STRUCT_PATH)]), fn("Apply Face Shape"), fn("Face Shape Supported", [param("since", "int")], [param("ok", "bool"), param("tip", "text")], pure=True),
    fn("Apply Face Shape On", [param("char", "object:" + E_CHARACTER), param("values", "name", "map", value_type="float"), param("rows", "name", "map", value_type="struct:" + fm.STRUCT_PATH)]),
    fn("Face Row Changed", [param("key", "name"), param("fixed", "bool"), param("value", "float")]), fn("Face All Fixed"), fn("Face All Game"), fn("Face Shape Reset", [param("area", "name")]), fn("On Face Clicked", [param("index", "int")]), fn("On Face Context", [param("index", "int")]), fn("Set Face Name", [param("index", "int"), param("name", "string")]),
    fn("Toggle Panel"), fn("Open Panel"), fn("Close Panel"), fn("Rebuild Left"), fn("Rebuild List"), fn("Rebuild SubTabs"),
    fn("Select Slot", [param("name", "name")]), fn("Take Off Slot", [param("name", "name")]),
    fn("On Item Clicked", [param("name", "name")]), fn("On Item Context", [param("name", "name")]),
    fn("Select SubTab", [param("name", "name")]), fn("On Search Changed", [param("text", "text")]),
    fn("On Chip Search Changed", [param("text", "text")]), fn("Chip Shown", [param("group", "name")], [param("yes", "bool")], pure=True),
    fn("On Look Chip Search Changed", [param("text", "text")]), fn("Look Chip Shown", [param("group", "name")], [param("yes", "bool")], pure=True),
    fn("On Menu Action", [param("name", "name")]), fn("On Link Context", [param("name", "name")]), fn("Random Slot Changed", [param("slot", "name"), param("undress", "bool"), param("on", "bool")]), fn("Close Menu"),
    # Outfits (vanilla data: Outfits_Save in slot "Outfits")
    fn("Load Outfits"), fn("Save Outfits"), fn("Rebuild TopTabs"), fn("Rebuild Outfits"),] + ([fn("Select Page Inner", [param("name", "name")])] if os.environ.get("ALTUI_TABLOG") == "1" else []) + [ fn("Select Page", [param("name", "name")]),
    fn("On Outfit Clicked", [param("index", "int")]), fn("On Outfit Context", [param("index", "int")]), fn("Delete Outfit", [param("index", "int")]),
    # Attire & Backpack (vanilla: Jodi.Use Clothes from Bag / Got Clothes, Bag_Comp, InventoryPanel.Repair Clothes)
    fn("Rebuild Bag"), fn("Bag Toggle Wear", [param("name", "name")]), fn("Bag Remove", [param("name", "name")]),
    fn("Bag Repair", [param("name", "name")]), fn("Bag To Wardrobe", [param("name", "name")]), fn("Put In Bag", [param("name", "name")]), fn("Mark Owned", [param("name", "name")]), fn("Hair Mark Owned", [param("name", "name")]),
    fn("Is Damaged", [param("name", "name")], [param("yes", "bool")]), fn("In Bag", [param("name", "name")], [param("yes", "bool")]),
    fn("On Bag Item Context", [param("name", "name")]), fn("Bag Cleanup"),
    # Coiffure / Appearance / Body Shape
    fn("Join Names", [param("names", "name", "array")], [param("key", "string")]),
    fn("Outfit Key", [param("index", "int")], [param("key", "string")]), fn("Outfit Old Key", [param("index", "int")], [param("key", "string")]), fn("Migrate Outfit Keys"), fn("Rebuild Kodex Cats"), fn("Select Kodex", [param("name", "name")]), fn("Rebuild Kodex"), fn("Kodex Unlocked Rows", [param("notes", "string", "array")]), fn("Kodex Archive Rows"), fn("Kodex Tile Clicked", [param("index", "int")]), fn("Kodex Noop Rename", [param("index", "int"), param("name", "string")]), fn("Kodex Back"), fn("Kodex Place Text", [param("dist", "float"), param("dz", "float")], [param("text", "string")], pure=True), fn("Collect Kodex Locks"), fn("Kodex Toggle Code", [param("index", "int")]), fn("Spawn Ragdoll Copy"), fn("Remove Ragdolls"), fn("Ragdoll Grab Update"), fn("Spawn Look Ragdoll", [param("index", "int")]), fn("Finish Look Ragdoll"), fn("Spawn Zombie Ragdoll", [param("index", "int")]), fn("Finish Zombie Ragdoll"), fn("Rag Kind Name", [param("index", "int")], [param("name", "string")]), fn("Rag Kind Clicked", [param("index", "int")]), fn("Enemy Kind Clicked", [param("index", "int")]), fn("Rebuild Enemies"), fn("Poll Enemies"), fn("Poll Tv"), fn("Tv Status"), fn("Enemy Action", [param("name", "name")]), fn("Enemy Mode Chip", [param("name", "name")]), fn("Enemy Prune", outputs=[param("n", "int")]), fn("Enemy Set Mode", [param("mode", "int")]), fn("Enemy Remove All"), fn("Enemy Remove Nearest"), fn("Enemy Kill All"), fn("Enemy Toggle Passive"), fn("Enemy Item", [param("item", "string")], [param("ok", "bool"), param("caption", "string"), param("tex", "object:" + E_TEX2D)]), fn("Run Enemy Item", [param("item", "string")]), fn("Enemy Spawn", [param("index", "int")]), fn("Enemy Spawn One", [param("cls", "class:/Script/Engine.Actor"), param("spot", "struct:/Script/CoreUObject.Vector"), param("face", "struct:/Script/CoreUObject.Vector")], [param("ok", "bool")]), fn("Enemy Apply Mode", [param("actor", "object:/Script/Engine.Actor"), param("mode", "int")]), fn("Look Ragdoll Poll"), fn("Rebuild Ragdolls"), fn("Ragdoll Action", [param("name", "name")]), fn("Rag Refresh"), fn("Rag Lift", [param("notches", "float"), param("ctrl", "bool")]), fn("Rag Turn Update"), fn("Rag Pin Grab"), fn("Start Ragdoll Mode"), fn("Ragdoll Mode Step", [param("dt", "float")]), fn("Toggle Aimed Ragdoll", [param("cursor", "bool")]), fn("Load Rag Save"), fn("Save Rag Preset", [param("name", "string")]), fn("Load Rag Preset", [param("index", "int")]), fn("Delete Rag Preset", [param("index", "int")]), fn("Rag Pose Type", [param("kind", "string")], [param("type", "string")], pure=True), fn("Store Rag Pose", [param("pose", "struct:" + S_RAGPOSE)]), fn("Save Rag Pose", [param("figure", "int"), param("name", "string")]), fn("Load Rag Pose", [param("figure", "int"), param("pose", "int")]), fn("Delete Rag Pose", [param("pose", "int")]), fn("Rag Load Next"), fn("Rag Load Place"), fn("Rag Load Apply"), fn("Rag Load Zombie"), fn("Rag Save Click"), fn("Context Chip Apply", [param("name", "name")]), fn("Context Chip Delete", [param("name", "name")]), fn("Rag Move Update", [param("dx", "float"), param("rotate", "bool")]), fn("Toggle Ragdolls Active"), fn("Kodex Valid", [param("name", "name")], [param("yes", "bool")], pure=True), fn("Sync Weapon Paint", [param("weapon", "name"), param("paint", "name")]),
    fn("Mod Field Valid", [param("field", "struct:" + mu.FIELD_STRUCT)], [param("yes", "bool")]), fn("Mod Entry Pos", [param("order", "int")], [param("index", "int")]),
    fn("Add Mod Field", [param("key", "name"), param("field", "struct:" + mu.FIELD_STRUCT)]), fn("Flush Mod Fields"), fn("Scan Mod Entries"),
    fn("Mod Item Id", [param("key", "name"), param("n", "int")], [param("id", "name")]), fn("Mod Section Folded", [param("sec", "name"), param("min", "float")], [param("yes", "bool")]),
    fn("Mod Pic Files", [param("folder", "string"), param("prefix", "string"), param("count", "int")]), fn("Mod Pic Dir", [param("folder", "string")], [param("dir", "string")], pure=True),
    fn("Mod Pic Thumb", [param("folder", "string"), param("file", "string")], [param("tex", "object:/Script/Engine.Texture")]),
    fn("Mod Pic Chips", [param("widget", "object:/Script/UMG.UserWidget"), param("field", "struct:" + mu.FIELD_STRUCT)]), fn("Mod Pic Chosen", [param("name", "name")]), fn("Mod WSkin Chips", [param("widget", "object:/Script/UMG.UserWidget"), param("field", "struct:" + mu.FIELD_STRUCT)]), fn("Poll WSkin Fields"),
    fn("Mod Pic Redo", [param("name", "name")]), fn("Mod Chip", [param("name", "name")]), fn("Mod Figure List"), fn("Mod Figure Row", [param("per", "bool")]),
    fn("Mod Figure Chosen", [param("name", "name")]), fn("Write Thumb To", [param("src", "object:" + E_TEX2D), param("kind", "int"), param("dir", "string"), param("name", "string"), param("key", "string")], [param("tex", "object:/Script/Engine.Texture")]),
    fn("Mod Page Layout"), fn("Mod Label Hit", [param("label", "text")]), fn("Mod Search Hits"), fn("Clear Mod Search"), fn("On Mod Search Changed", [param("text", "text")]), fn("Select Mod Tab", [param("name", "name")]), fn("Mod Fold Flip", [param("section", "name")]), fn("Toggle Mod Section", [param("section", "name")]),
    fn("Mod Field Changed", [param("key", "name"), param("value", "float")]),
    fn("Mod Color Changed", [param("key", "name"), param("color", S_LINCOLOR)]), fn("Mod Text Changed", [param("key", "name"), param("text", "string")]),
    fn("Open Mod Color", [param("key", "name"), param("color", S_LINCOLOR)]),
    # Key fields: the panel catches the next key for the field in KeyCapture (see W_AltUI OnPreviewKeyDown / OnPreviewMouseButtonDown);
    # a field with Min >= 1 takes mouse buttons too (KeyWaitMouse), armed once the starting click is released (KeyWaitArmed)
    fn("Mod Key Changed", [param("key", "name"), param("pressed", mu.KEY_TYPE)]), fn("Begin Key Capture", [param("field", "object:/Script/UMG.UserWidget")]),
    fn("Key Captured", [param("pressed", mu.KEY_TYPE)]), fn("Cancel Key Capture"), fn("Arm Key Wait"), fn("Key Wait Mouse", [param("button", mu.KEY_TYPE)], [param("taken", "bool")]), fn("Close Light Menu"), fn("Capturing Key", outputs=[param("yes", "bool")], pure=True),
    fn("Remember Outfit Colors", [param("index", "int")]), fn("Outfit Slot Colors", [param("index", "int")]),
    fn("Outfit Name By Key", [param("key", "string")], [param("name", "string")]),
    fn("Outfit Name", [param("index", "int")], [param("name", "string")]),
    fn("Set Outfit Name By Key", [param("key", "string"), param("name", "string")]),
    fn("Set Outfit Name", [param("index", "int"), param("name", "string")]),
    fn("Start Outfit Rename", [param("index", "int")]),
    *[f for k in ("Outfit", "Look", "Preset", "Face") for f in [fn("Move %s In Array" % k, [param("index", "int"), param("to", "int")]), fn("Move " + k, [param("index", "int"), param("to", "int")])]
      + [fn("%s Move %s" % (k, d), [param("index", "int")]) for d in ("Left", "Right", "First", "Last")]],
    fn("Material Takes Color", [param("mat", "object:/Script/Engine.MaterialInterface")], [param("yes", "bool")]),
    fn("Item Color Slots", [param("name", "name")], [param("slots", "struct:" + S_COLSLOTS)]),
    fn("Rebuild Hair"), fn("Hair Clicked", [param("name", "name")]), fn("Open Hair Color"), fn("Slot Color Key", [param("name", "name"), param("slot", "int")], [param("key", "name")], pure=True),
    fn("Open Slot Color", [param("name", "name"), param("slot", "int")]),
    fn("Item Mat Slots", [param("name", "name")], [param("slots", "struct:" + S_COLSLOTS)]),
    fn("Own Slot Mat", [param("name", "name"), param("slot", "int")], [param("mat", "object:/Script/Engine.MaterialInterface"), param("ok", "bool")]),
    fn("Mat Of Slot", [param("source", "string")], [param("mat", "object:/Script/Engine.MaterialInterface"), param("ok", "bool")]),
    fn("Set Slot Mat On", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int"), param("source", "string")]),
    fn("Apply Item Mats On", [param("char", "object:" + P_CPB), param("name", "name"), param("mats", "name", "map", value_type="string")]),
    fn("Restore Slot Mat On", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int")]),
    fn("Slot Set Mat", [param("name", "name"), param("slot", "int"), param("source", "string")]),
    fn("Slot Reset Mat", [param("name", "name"), param("slot", "int")]), fn("Item Reset Mats", [param("name", "name")]),
    fn("Item Has Own Mat", [param("name", "name")], [param("yes", "bool")]), fn("Open Mat Picker", [param("name", "name")]), fn("Close Mat Picker"), fn("Mat Pick End"), fn("Rebuild Mat Pick Bar"), fn("Open Mat Pick Menu", [param("name", "name"), param("place", "bool")]),
    fn("Mat Pick Row", [param("name", "name"), param("slot", "int"), param("caption", "name")], [param("action", "name"), param("text", "text")], pure=True), fn("Menu Open", outputs=[param("open", "bool")]),
    fn("Reset Dropped Mats", [param("next", "name", "map", value_type="string")]),
    fn("Look Mats", [param("snap", "struct:" + S_SNAP)], [param("mats", "name", "map", value_type="string")]),
    fn("With Kept Mats", [param("next", "name", "map", value_type="string")], [param("mats", "name", "map", value_type="string")]),
    fn("Item Has Own Color", [param("name", "name")], [param("found", "bool")]), fn("Apply Item Colors", [param("name", "name")]),
    fn("Set Slot Color", [param("name", "name"), param("slot", "int"), param("color", S_LINCOLOR)]),
    fn("Pop Notice", [param("content", "text")]), fn("Pop Info Notice", [param("content", "text")]),
    fn("Set Slot Color On", [param("char", "object:" + P_CPB), param("name", "name"), param("slot", "int"), param("color", S_LINCOLOR)]),
    fn("Fol Apply Slot Colors", [param("char", "object:" + P_CPB), param("colors", "name", "map", value_type=S_LINCOLOR)]),
    fn("Fol Apply Slot Mats", [param("char", "object:" + P_CPB), param("mats", "name", "map", value_type="string")]),
    fn("Save Slot Color", [param("name", "name"), param("slot", "int"), param("color", S_LINCOLOR)]),
    fn("Apply All Item Colors"), fn("Slot Reset Color", [param("name", "name")]), fn("Restore Piece Color", [param("name", "name")]), fn("Relay Game Color", [param("name", "name")]), fn("Game Color Of", [param("name", "name")], outputs=[param("color", S_LINCOLOR), param("known", "bool")]), fn("Check Game Color", [param("name", "name"), param("color", S_LINCOLOR)]), fn("Note Game Color", [param("name", "name")]), fn("Note Worn Game Colors"), fn("Poll Game Colors"), fn("Mats Drifted", [param("name", "name")], outputs=[param("yes", "bool")]), fn("Wearer Is Player", outputs=[param("yes", "bool")], pure=True), fn("Load Save Slot Colors"), fn("Sync Save Slot Colors"), fn("Load Save Slot Mats"), fn("Sync Save Slot Mats"),
    fn("Apply Makeup Colors"), fn("Open Makeup Color", [param("name", "name")]),
    fn("Set Makeup Color", [param("row", "name"), param("color", S_LINCOLOR)]), fn("Makeup Reset Color", [param("name", "name")]),
    fn("Row Is Makeup", [param("row", "name")], [param("found", "bool")], pure=True),
    fn("Row Has Makeup Color", [param("row", "name")], [param("found", "bool")], pure=True),
    fn("Apply Eye Colors"), fn("Open Eye Color", [param("part", "name"), param("row", "name")]),
    fn("Eye Color Key", [param("part", "name"), param("row", "name")], [param("key", "name")], pure=True),
    fn("Current Look Row", [param("type", "name")], [param("row", "name")]),
    fn("Set Eye Color", [param("part", "name"), param("color", S_LINCOLOR)]), fn("Eye Reset Colors", [param("row", "name")]),
    # Manage tab / mod content / hair swatches (bodies in gen_manager_ui.py; widgets call these)
    fn("Open Mod Content", [param("mod", "name")]), fn("Hair Swatch Clicked", [param("key", "name")]), fn("On Manage Search Changed", [param("text", "text")]), fn("On Look Search Changed", [param("text", "text")]), fn("On Pose Search Changed", [param("text", "text")]), fn("On Hair Search Changed", [param("text", "text")]), fn("On Obj Search Changed", [param("text", "text")]), fn("On Act Search Changed", [param("text", "text")]), fn("Obj Fields Commit"), fn("On Weapon Search Changed", [param("text", "text")]), fn("Select Weapon", [param("name", "name")]), fn("Weapon Skin Clicked", [param("name", "name")]), fn("Set Weapon Skin", [param("weapon", "name"), param("row", "name")]), fn("Apply Weapon Look Followers", [param("weapon", "name")]),
    fn("Focus Name Row", [param("row", "object:" + E_USERWIDGET), param("backwards", "bool")]),   # W_NameRow (40_widgets) is not known here
    fn("Refresh Manage Rows"), fn("Manage Search For", [param("s", "string")]),   # W_NameRow links / commit
    fn("Finish Item Rename", [param("name", "name"), param("text", "string")]),   # W_ClothesButton rename field (Enter)
    fn("Manage Go To", [param("kind", "name"), param("row", "name")]),   # W_NameRow icon click
    fn("Rebuild Look Cats"), fn("Rebuild Look"), fn("Select Look Cat", [param("name", "name")]), fn("Look Clicked", [param("name", "name")]),
    fn("Look Caption", [param("type", "name")], [param("caption", "text")]), fn("Look Count", [param("type", "name"), param("filtered", "bool")], [param("n", "int")]),
    fn("Is Look Selected", [param("type", "name"), param("style", "name")], [param("yes", "bool")]),
    fn("Rebuild Body"), fn("Poll Body"), fn("Save Appearance Data"),
    fn("Scan Body Mods"), fn("Keep Slot Materials", [param("mesh", "object:" + E_SKINNED)]), fn("Restore Slot Materials", [param("mesh", "object:" + E_SKINNED)]), fn("Apply Body", [param("name", "name")]), fn("Apply Saved Body"), fn("Select Body", [param("name", "name")]),
    fn("Bag All Worn"), fn("Wear Queue Step"), fn("Finish Apply Snapshot"), fn("Apply Body Scales"), fn("Apply Body Physics"), fn("Body Physics Step", [param("dt", "float")]), fn("Body Scale Watch"), fn("Body Scale Factors", [param("name", "name")], outputs=[param("factors", "float", "array")]),
    fn("Set Body Scale Factors", [param("name", "name"), param("factors", "float", "array"), param("defer", "bool")]), fn("Save Settings Soon"), fn("Settings Save Step", [param("dt", "float")]), fn("Reset Body Scales"), fn("Poll Body Scales"),
    fn("Select Language", [param("choice", "int")]), fn("Apply Strings"),
    fn("Focus Code", outputs=[param("code", "int")]), fn("Update Focus"),
    fn("Hair Reset Color", [param("name", "name")]), fn("On Hair Context", [param("name", "name")]), fn("Apply Nude"), fn("Apply Office Jump"), fn("Apply Fol Run"), fn("Apply Foot IK"), fn("Apply Gaze"), fn("Apply Flight"), fn("Fly Toggle"), fn("Fix Loaded Underwear"), fn("Fix Menu Underwear"), fn("Apply Saved Colors"), fn("Find Menu Wearer"),
    fn("Rebuild Options"), fn("Poll Options"), fn("Apply Options"), fn("Apply Theme"), fn("Open Theme Color", [param("key", "name")]),
    fn("Theme Edit Box", [param("box", "object:" + E_EDIT), param("bg", S_LINCOLOR)]), fn("Theme Multi Edit Box", [param("box", "object:/Script/UMG.MultiLineEditableTextBox")]), fn("Theme Check Box", [param("box", "object:" + E_CHECK)]),
    fn("Theme Scroll Box", [param("box", "object:/Script/UMG.ScrollBox")]),
    fn("Color Hex", outputs=[param("s", "string")], pure=True), fn("Hex Commit", [param("s", "string")]), fn("Color Clip Copy"), fn("Color Clip Paste"), fn("Has Color Clip", outputs=[param("yes", "bool")], pure=True), fn("Focus Color Keys"), fn("Menu Amount Set", [param("n", "int")]), fn("Panel Key Close", [param("esc", "bool")]), fn("Focus Log Key", [param("what", "string")]),   # W_HexBar
    fn("Set Item Damage", [param("name", "name"), param("v", "float")]),   # W_MenuSlider
    fn("Link Slider Changed", [param("key", "name"), param("v", "float")]),   # W_LinkSlider (playlists.py)
    fn("Nav Row Context", [param("key", "name")]),   # W_NavRow with a key: a TV video's menu (playlists.py)
    fn("Place Hex Bar"),   # W_HexBar Tick: under the palette window
    fn("Select Key", [param("name", "name")]),
    fn("Load Presets"), fn("Preset Icon", [param("number", "int")], [param("tex", "object:" + E_TEX2D)]), fn("Preset Clicked", [param("index", "int")]),
    fn("Preset Delete", [param("index", "int")]), fn("Preset Add"), fn("On Preset Context", [param("index", "int")]), fn("Preset Index", [param("name", "name")], [param("index", "int")]),
    fn("Capture Preset Icon", [param("number", "int")]),
    fn("Select Layout", [param("name", "name")]), fn("Rebuild Status"), fn("Redo Weapon Icons"), fn("Set View Shift"),
    fn("Start Free Cam"), fn("Stop Free Cam"),
    fn("Free Cam Look", [param("delta", "struct:/Script/CoreUObject.Vector2D")]), fn("Free Cam Wheel", [param("delta", "float")]), fn("Free Cam Step", [param("dt", "float"), param("rag", "bool")]),
    fn("Cam Tick", [param("dt", "float")]), fn("Wheel Dist", [param("dt", "float")]), fn("Play Zoom"), fn("Nudge Tilt", [param("deg", "float")]), fn("Tilt Tick"), fn("Start Play Wheel", [param("mode", "int")]), fn("End Play Wheel"), fn("Begin Jodi Drag", [param("right", "bool"), param("shift", "bool")], [param("yes", "bool")]), fn("Jodi Drag", [param("dx", "float"), param("dy", "float"), param("shift", "bool")]), fn("End Jodi Drag"), fn("Start Photo Mode"), fn("End Photo Mode"),
    fn("Can Wear", [param("name", "name")], [param("yes", "bool")]), fn("Random Candidates", [param("slot", "name")]), fn("Select Unowned", [param("name", "name")]),
    fn("Take Snapshot", outputs=[param("snap", "struct:" + S_SNAP)]), fn("Push History"), fn("Apply Snapshot", [param("snap", "struct:" + S_SNAP), param("keep", "bool")]), fn("Undo"), fn("Redo"),
    fn("Load Looks"), fn("Save Looks"), fn("Log Line", [param("text", "string")]), fn("Looks Count", outputs=[param("n", "int")]), fn("Look Order"), fn("Look Before", [param("a", "int"), param("b", "int")], [param("before", "bool")]), fn("Now Stamp", outputs=[param("t", "int64")]), fn("Stamp Date", [param("t", "int64")], [param("s", "string")]), fn("Rebuild Manage Overview"), fn("Build Name Dupes"), fn("Name Dupe Tip", [param("kind", "name"), param("default", "string")], [param("tip", "string")]), fn("Look Date Tip", [param("index", "int")], [param("s", "string")]), fn("Add Look"), fn("Update Look", [param("index", "int")]), fn("Delete Look", [param("index", "int")]),
    fn("Look Name", [param("index", "int")], [param("name", "string")]), fn("Set Look Name", [param("index", "int"), param("name", "string")]), fn("Apply Look", [param("index", "int"), param("keep", "bool")]),
    fn("Rebuild Looks"), fn("On Look Clicked", [param("index", "int")]), fn("On Look Context", [param("index", "int")]), fn("Start Look Rename", [param("index", "int")]),
    fn("Look Icon", [param("id", "int")], [param("tex", "object:" + E_TEX2D)]), fn("Capture Look Photo", [param("id", "int")]),
    fn("Defer Shot", [param("target", "struct:/Script/CoreUObject.Vector"), param("distance", "float"), param("rise", "float"), param("width", "int"), param("height", "int"), param("dir", "string"), param("file", "string")]),
    fn("Take Shot"), fn("Shot Fallback"), fn("End Shot Frame"),
    fn("Shot Frame", [param("aspect", "float")], [param("w", "float"), param("h", "float"), param("frac", "float")], pure=True),
    fn("Capture Photo", [param("target", "struct:/Script/CoreUObject.Vector"), param("distance", "float"), param("rise", "float"), param("width", "int"), param("height", "int"), param("dir", "string"), param("file", "string")]), fn("Finish Photo"),
    # content view
    fn("Content Open", [param("page", "name")], [param("yes", "bool")]), fn("Tab Shown", [param("page", "name")], [param("yes", "bool")], pure=True), fn("First Visible Page", [], [param("page", "name")]), fn("Add Top Tab", [param("page", "name")]), fn("Tab Order Now"), fn("Tab Order Done"), fn("Tab Move Step", [param("name", "name"), param("delta", "int")]), fn("Tab Move End", [param("name", "name"), param("last", "bool")]), fn("Tab Move Left", [param("name", "name")]), fn("Tab Move Right", [param("name", "name")]), fn("Tab Move First", [param("name", "name")]), fn("Tab Move Last", [param("name", "name")]), fn("Toggle Tab Hidden", [param("page", "name")]), fn("Rebuild Option Cats"), fn("Select Option Cat", [param("name", "name")]), fn("Rebuild Tab Chips"), fn("Select Tab Style", [param("name", "name")]), fn("Preset Name Row", [param("index", "int")], [param("row", "name")], pure=True), fn("Sort Chips", [param("groups", "name", "array"), param("look", "bool")], [param("sorted", "name", "array")]),
    fn("Theme Save"), fn("Manage Row Group", [param("kind", "name"), param("row", "name")], [param("group", "name")]), fn("Manage Row In Group", [param("kind", "name"), param("row", "name")], [param("yes", "bool")]),
    fn("Manage Groups", [], [param("groups", "name", "array")]), fn("Rebuild Manage Chips"), fn("Select Manage Group", [param("name", "name")]), fn("On Manage Chip Search Changed", [param("text", "text")]), fn("Clear Manage Chip Search Text"), fn("Outfit Scale", [], [param("scale", "float")], pure=True), fn("Look Scale", [], [param("scale", "float")], pure=True), fn("Rag Scale", [], [param("scale", "float")], pure=True), fn("Inv Scale", [], [param("scale", "float")], pure=True),
    fn("Outfit Cols", [], [param("n", "int")], pure=True), fn("Quick Alpha", [], [param("alpha", "float")], pure=True), fn("Speed Pct", [param("v", "float")], [param("pct", "float")], pure=True), fn("Speed Slider", [param("pct", "float")], [param("v", "float")], pure=True), fn("Apply Move"), fn("Reset Move Speeds"), fn("Toggle Move"), fn("Select Move Style", [param("name", "name")]), fn("Outfit Rows", [], [param("n", "int")], pure=True), fn("Weapon Count Text", [param("weapon", "name")], [param("text", "text")]), fn("Save Theme Preset", [param("name", "string")], [param("ok", "bool")]), fn("Apply Theme Preset", [param("name", "name")]), fn("Delete Theme Preset", [param("name", "name")]), fn("Rebuild Theme Presets"), fn("SubTab Context", [param("name", "name")]), fn("Preset Shown Name", [param("index", "int")], [param("s", "string"), param("default", "string")], pure=True), fn("Quick Sector At", [param("dx", "float"), param("dy", "float"), param("radius", "float"), param("count", "int")], [param("index", "int")], pure=True),
    fn("Quick Item Kind", [param("item", "string")], [param("kind", "string"), param("id", "string")], pure=True), fn("Quick Index Outfits"), fn("Quick Find", [param("item", "string")], [param("ok", "bool"), param("index", "int")]),
    fn("Quick Item Caption", [param("item", "string")], [param("caption", "text")]), fn("Quick Item Icon", [param("item", "string")], [param("tex", "object:" + E_TEX2D)]),
    fn("Quick Add", [param("item", "string")]), fn("Run Quick Item", [param("item", "string")]), fn("Start Next Snapshot"), fn("Open Quick Wheel"), fn("Quick Lock", [param("on", "bool")]), fn("Quick Hover", [param("dx", "float"), param("dy", "float"), param("radius", "float")]),
    fn("Close Quick Wheel"), fn("Quick Release"), fn("Quick Cancel"), fn("Rebuild Quick Options"), fn("Quick Noop"), fn("Perf Mark", [param("label", "string")]), fn("Mod Rescan"), fn("Perf Acc Start"), fn("Perf Acc", [param("label", "string")]), fn("Perf Acc Dump", [param("title", "string")]), fn("Focus Panel"), fn("Quick Context Toggle"), fn("Tab Context", [param("name", "name")]), fn("Mod Entry Context", [param("name", "name")]), fn("Mod Field Context", [param("key", "name")]), *vl.signatures("Ofl"), *vl.signatures("Clo"), *vl.signatures("Qa"), fn("Rebuild Quick Available"), fn("Init Outfit Tile", [param("tile", "object:/Script/UMG.UserWidget"), param("index", "int")]), fn("Quick Toggle", [param("item", "string")]), fn("Bind Begin", [param("item", "string")]), fn("Bind Run", [param("key", mu.KEY_TYPE)]), fn("Quick Action", [param("name", "name")]),
    fn("Quick Key Captured", [param("pressed", mu.KEY_TYPE)]), fn("Mod Action Pos", [param("order", "int")], [param("index", "int")]), fn("Scan Mod Enemies"), fn("Scan Mod Vehicles"), fn("Mod Vehicle Pos", [param("order", "int"), param("k1", "int64"), param("k2", "int64")], [param("index", "int")]), fn("Veh Class", [param("key", "name")], [param("cls", "class:/Script/Engine.Actor"), param("ok", "bool")]), fn("Veh Key Of", [param("actor", "object:/Script/Engine.Actor")], [param("key", "name")]), fn("Veh Mode Changed"), fn("Veh Jodi In"), fn("Veh Jodi Out"), fn("Veh Choice Key", [param("index", "int"), param("command", "bool")], [param("key", "name")]), fn("Veh Board One", [param("index", "int"), param("command", "bool")], [param("ok", "bool")]), fn("Veh Release", [param("id", "name")]), fn("Veh Forget", [param("id", "name")]), fn("Veh Dismiss", [param("id", "name")]), fn("Veh Disembark", [param("id", "name")]), fn("Veh Formation"), fn("Veh Flow"), fn("Veh Flow Ensure"), fn("Veh Submenu"), fn("Veh Set Choice", [param("index", "int"), param("choice", "string")]), fn("Voice Submenu"), fn("Voice Set Choice", [param("index", "int"), param("voice", "name")]), fn("Veh Quick", [param("all", "bool"), param("out", "bool")]), fn("Mod Enemy Pos", [param("order", "int"), param("k1", "int64"), param("k2", "int64")], [param("index", "int")]), fn("Enemy Class", [param("index", "int")], [param("cls", "class:/Script/Engine.Actor"), param("ok", "bool")]), fn("Mod Shipped Pos", [param("order", "int")], [param("index", "int")]),
    # mod presets (gen_manager_ui.py, "Mod presets")
    fn("Mod Key Split", [param("key", "name")], [param("pak", "name"), param("row", "name")], pure=True), fn("Mod Preset Slot", [param("pak", "name")], [param("slot", "string")], pure=True),
    fn("Load Body Presets"), fn("Save Body Presets"),
    fn("Body Preset Item", [param("item", "string")], [param("ok", "bool"), param("caption", "string"), param("index", "int"), param("live", "bool")]),
    fn("Body Preset Item Icon", [param("item", "string")], [param("tex", "object:" + E_TEX2D)]), fn("Run Body Preset", [param("item", "string")]),
    fn("Toggle Body Presets Folded"), fn("On Body Preset Clicked", [param("index", "int")]), fn("On Body Preset Context", [param("index", "int")]),
    fn("Start Body Preset Rename", [param("index", "int")]), fn("Body Preset Move In Array", [param("index", "int"), param("to", "int")]), fn("Body Preset Move", [param("index", "int"), param("to", "int")]),
    *[fn("BodyPreset Move " + d, [param("index", "int")]) for d in ("Left", "Right", "First", "Last")],
    fn("Update Body Preset Front", [param("index", "int")]), fn("Update Body Preset View", [param("index", "int")]),
    fn("Collect Body Preset Tiles"), fn("Body Preset Index", [param("tile", "int")], [param("index", "int")], pure=True),
    fn("Body Preset Default Name", [param("n", "int")], [param("name", "string")], pure=True), fn("Body Preset Name", [param("tile", "int")], [param("name", "string")]),
    fn("Add Body Preset"), fn("Update Body Preset", [param("index", "int")]), fn("Delete Body Preset", [param("index", "int")]),
    fn("Set Body Preset Name", [param("index", "int"), param("name", "string")]), fn("Refresh Body Page"),
    fn("Apply Body Preset Data", [param("index", "int")]), fn("Apply Body Preset", [param("index", "int")]),
    fn("Rebuild Body Presets"), fn("Capture Body Preset Photo", [param("id", "int")]), fn("Body Preset Icon", [param("id", "int")], [param("tex", "object:" + E_TEX2D)]),
    fn("Mod Preset Save", [param("pak", "name")], [param("save", "object:" + mu.SG_MODPRESETS)]), fn("Write Mod Presets", [param("pak", "name")]),
    fn("Mod Entry Actor", [param("key", "name")], [param("actor", "object:/Script/Engine.Actor")]), fn("Capture Mod Values", [param("key", "name"), param("actor", "object:/Script/Engine.Actor")]),
    fn("Shipped To Tmp", [param("shipped", "name")]), fn("Apply Mod Values", [param("key", "name"), param("actor", "object:/Script/Engine.Actor")]),
    fn("Mod Preset Is Own", [param("index", "int")], [param("yes", "bool"), param("arr", "int")]), fn("Mod Preset Name", [param("index", "int")], [param("name", "string")]),
    fn("Mod Preset Icon", [param("pak", "name"), param("stem", "string")], [param("tex", "object:" + E_TEX2D)]), fn("Mod Preset Tile Icon", [param("index", "int")], [param("tex", "object:" + E_TEX2D)]),
    fn("Rebuild Mod Presets"), fn("Add Mod Preset"), fn("Update Mod Preset", [param("index", "int")]), fn("Delete Mod Preset", [param("index", "int")]),
    fn("Set Mod Preset Name", [param("index", "int"), param("name", "string")]), fn("Apply Mod Preset", [param("index", "int")]), fn("On Mod Preset Clicked", [param("index", "int")]),
    fn("On Mod Preset Context", [param("index", "int")]), fn("Start Mod Preset Rename", [param("index", "int")]), fn("Mod Preset Move", [param("index", "int"), param("to", "int")]),
    *[fn("ModPreset Move " + d, [param("index", "int")]) for d in ("Left", "Right", "First", "Last")], fn("Capture Mod Preset Photo", [param("stem", "string")]),
    fn("Mod Preset To Tmp", [param("index", "int")], [param("ok", "bool")]), fn("Open Mod Preset Content", [param("index", "int")]), fn("Rebuild Mod Preset Content"),
    fn("Mod Preset Toggle Off", [param("key", "name")]),
    fn("Update Mod Preset Front", [param("index", "int")]), fn("Update Mod Preset View", [param("index", "int")]),
    fn("Mod Preset Item", [param("item", "string")], [param("ok", "bool"), param("caption", "string"), param("entry", "name"), param("shipped", "name"), param("arr", "int")]),
    fn("Run Mod Preset", [param("item", "string")]), fn("Mod Preset Item Icon", [param("item", "string")], [param("tex", "object:" + E_TEX2D)]), fn("Quick Mod Info", [param("item", "string")], [param("ok", "bool"), param("caption", "string")]),
    fn("Quick Mod Actor", [param("item", "string")], [param("actor", "object:/Script/Engine.Actor")]), fn("Quick Item Live", [param("item", "string")], [param("yes", "bool")]), fn("Quick Remove", [param("item", "string")]), fn("Quick Move", [param("item", "string"), param("delta", "int")]), fn("Open Content", [param("kind", "name"), param("index", "int")]),
    fn("Open Outfit Content", [param("index", "int")]), fn("Open Look Content", [param("index", "int")]), fn("Open Preset Content", [param("index", "int")]), fn("Open Face Content", [param("index", "int")]), fn("Close Content"),
    fn("Content Snapshot", [param("kind", "name"), param("index", "int")], [param("ok", "bool")]), fn("Rebuild Content"),
    fn("On Content Item Context", [param("name", "name")]), fn("Go To Item", [param("name", "name")]), fn("Scroll To Highlight"),
    fn("Content Kind", [param("slot", "name")], [param("kind", "name")]), fn("Content Item Clicked", [param("name", "name")]), fn("Content Use", [param("name", "name")]),
]


# ---------------- Event Graph (base; rebuilt completely in 50_manager_ui.json) ----------------
def event_graph():
    g = G()
    g.event("bp", E_ACTOR, "ReceiveBeginPlay")
    g.call("own", E_ACTOR, "GetOwner"); g.cast("cpc", P_PC, "@own.ReturnValue", pure=False, miss="ignore")   # spawned by the camera hook with the controller as owner
    g.set("spc", "PC", inp={"PC": "@cpc.AsTKA Controller"})
    g.call("ei", E_ACTOR, "EnableInput", inp={"PlayerController": "@spc.Output_Get"})
    g.call("gp", E_CTRL, "K2_GetPawn", inp={"self": "@spc.Output_Get"}); g.cast("cj", P_JODI, "@gp.ReturnValue", pure=False, miss="ignore")   # no Jodi (main menu): stay idle
    g.set("spl", "Player", inp={"Player": "@cj.AsJodi"})
    g.n("isg", "call_self", function="Init Slot Groups"); g.n("bc", "call_self", function="Build Catalog"); g.n("rs", "call_self", function="Refresh State")
    g.chain("bp", "cpc", "spc", "ei", "cj", "spl", "isg", "bc", "rs")
    # test entry points for editor Python (events have no locals -> call_method works)
    g.custom("tb", "Test Build"); g.n("tb_i", "call_self", function="Init Slot Groups"); g.n("tb_b", "call_self", function="Build Catalog")
    g.chain("tb", "tb_i", "tb_b")
    g.custom("tk", "Test Sort Key", [param("s", "string")]); g.n("tk_k", "call_self", function="Sort Key", inp={"s": "@tk.s"})
    g.set("tk_s", "TmpKey", inp={"TmpKey": "@tk_k.key"}); g.chain("tk", "tk_k", "tk_s")
    # Test Items(slot): TmpNames = names in order, TmpIdx = count, TmpName/TmpFound = Group/IsVanilla of the first
    g.custom("ti", "Test Items", [param("slot", "name")])
    g.n("ti_it", "call_self", function="Items For Slot", inp={"slot": "@ti.slot"})
    g.get("ti_gn", "TmpNames"); g.call("ti_clr", K_ARR, "Array_Clear", inp={"TargetArray": "@ti_gn.TmpNames"})
    g.call("ti_len", K_ARR, "Array_Length", inp={"TargetArray": "@ti_it.items"}); g.set("ti_cnt", "TmpIdx", inp={"TmpIdx": "@ti_len.ReturnValue"})
    g.set("ti_n0", "TmpName", inp={"TmpName": "None"}); g.set("ti_f0", "TmpFound", inp={"TmpFound": "false"})
    g.foreach("ti_fe", "@ti_it.items"); g.brk("ti_b", S_ITEM, "@ti_fe.Array Element")
    g.get("ti_gn2", "TmpNames"); g.call("ti_add", K_ARR, "Array_Add", inp={"TargetArray": "@ti_gn2.TmpNames", "NewItem": "@ti_b.Name"})
    g.call("ti_eq0", K_MATH, "EqualEqual_IntInt", inp={"A": "@ti_fe.Array Index", "B": "0"}); g.branch("ti_bb", "@ti_eq0.ReturnValue")
    g.set("ti_sg", "TmpName", inp={"TmpName": "@ti_b.Group"}); g.set("ti_sv", "TmpFound", inp={"TmpFound": "@ti_b.IsVanilla"})
    g.chain("ti", "ti_clr", "ti_cnt", "ti_n0", "ti_f0", "ti_fe"); g.chain("ti_fe", "ti_add", "ti_bb", "ti_sg", "ti_sv")
    g.custom("tw", "Test Worn In Slot", [param("slot", "name")]); g.n("tw_w", "call_self", function="Worn In Slot", inp={"slot": "@tw.slot"})
    g.set("tw_s", "TmpName", inp={"TmpName": "@tw_w.name"}); g.chain("tw", "tw_w", "tw_s")
    return g


assets = [
    struct(S_ITEM, [param("Name", "name"), param("Slot", "name"), param("DisplayName", "string"), param("SortKey", "int64"), param("SortKey2", "int64"),
                    param("Icon", "object:" + E_TEX2D), param("ColorAdjustable", "bool"), param("Group", "name"), param("IsVanilla", "bool")]),
    struct(S_LIST, [param("Items", T_ITEM, "array")]),
    struct(S_NAMES, [param("Names", "name", "array")]),
    # bone-scale sliders: S_BodyScale = ABP_BodyScale's variables (row struct of a body pak's Body_Scale table), S_Floats = map value (BP maps take no arrays)
    struct(S_BODYSCALE, [param(v, "struct:/Script/CoreUObject.Vector") for v, _, _ in bg.GROUPS] + [param(n, "float") for n in bg.GAZE_MEMBERS]),   # gaze: appended (bodyscale_groups.GAZE_MEMBERS)
    # face shape: row struct of a body pak's Face_Morphs table (row Default = face morph version, a row per eye morph = its lid move)
    struct(fm.STRUCT_PATH, [param(n, {"int": "int", "float": "float", "vector": "struct:/Script/CoreUObject.Vector"}[t]) for n, t in fm.MEMBERS]),
    struct(ws.STRUCT_PATH, [param(n, {"name": "name", "text": "text", "tex": "object:" + E_TEX2D, "mat": "object:/Script/Engine.MaterialInterface"}[t]) for n, t in ws.MEMBERS]),
    struct(ws.MODEL_STRUCT_PATH, [param(n, {"name": "name", "text": "text", "tex": "object:" + E_TEX2D}[t]) for n, t in ws.MODEL_MEMBERS]),
    struct(ws.SOUND_STRUCT_PATH, [param(n, {"name": "name", "text": "text", "sound": "object:/Script/Engine.SoundBase"}[t]) for n, t in ws.SOUND_MEMBERS]),
    # editor test: converted mods (the structs above must exist first, hence here and not in gen_stubs) - the old folder
    # prefix on the skin mod is deliberate, it is what the scan has to keep reading
    datatable("/Game/Mod/WeaponAltUI_SkinTest/" + ws.TABLE_NAME, ws.STRUCT_PATH, rows={"TestSkin": {"Weapon": "UMP45", "Caption": "Test Skin"}}),
    datatable("/Game/Mod/WeaponAltUI_ModelTest/" + ws.MODEL_TABLE_NAME, ws.MODEL_STRUCT_PATH, rows={"TestModel": {"Weapon": "UMP45", "Caption": "Test Model"}}),
    # the model mod's own version of a game paint (weaponpak: a replaced GunPaint material) - shown only beside its model
    datatable("/Game/Mod/WeaponAltUI_ModelTest/" + ws.TABLE_NAME, ws.STRUCT_PATH, rows={"TestModel_Camo": {"Weapon": "UMP45", "Caption": "Camo (Test Model)", "Material": "/Engine/EngineMaterials/DefaultMaterial.DefaultMaterial"}}),
    datatable("/Game/Mod/WeaponAltUI_SoundTest/" + ws.SOUND_TABLE_NAME, ws.SOUND_STRUCT_PATH, rows={"TestSound": {"Weapon": "UMP45", "Caption": "Test Sound"}}),
    # Mods tab: the contract with other mods (modui.py) + a stub mod for the editor tests
    struct(mu.ENTRY_STRUCT, [param(n, t, c) for n, t, c in mu.ENTRY_MEMBERS]),
    struct(mu.FIELD_STRUCT, [param(n, t, c) for n, t, c in mu.FIELD_MEMBERS]),
    struct(mu.LIST_STRUCT, [param("Fields", "struct:" + mu.FIELD_STRUCT, "array")]),
    struct(mu.ACTION_STRUCT, [param(n, t, c) for n, t, c in mu.ACTION_MEMBERS]),
    struct(mu.PRESET_STRUCT, [param(n, t, c, value_type="string") if c == "map" else param(n, t, c) for n, t, c in mu.PRESET_MEMBERS]),
    struct(mu.VEHICLE_STRUCT, [param(n, t, c) for n, t, c in mu.VEHICLE_MEMBERS]),   # vehicles for followers (internal design notes)
    vh.interface_asset(),
    struct(mu.ENEMY_STRUCT, [param(n, t, c) for n, t, c in mu.ENEMY_MEMBERS]),   # a mod's own enemies (internal design notes)
    # a player's preset of one mod page: the values by field Key, split by kind (internal design notes)
    struct(mu.S_MODPRESET, [param("Entry", "name"), param("Name", "string"), param("Id", "int"), param("Values", "name", "map", value_type="float"),
                            param("Colors", "name", "map", value_type=S_LINCOLOR), param("Texts", "name", "map", value_type="string"),
                            param("Off", "name", "array")]),   # keys kept but not applied (content view of the preset: unticked)
    blueprint(mu.SG_MODPRESETS, "/Script/Engine.SaveGame", variables=[var("Version", "int", default=str(mu.PRESET_VERSION)), var("NextId", "int", default="1"),
              var("Presets", "struct:" + mu.S_MODPRESET, "array"), var("ShippedNames", "name", "map", value_type="string"),
              var("ShippedOff", "name", "array"),   # "<shipped row>|<key>": a value of a shipped preset the player does not apply
              var("ShippedHidden", "name", "array")]),   # shipped rows the player hid (context menu "Hide"; the page's restore link shows them again)
    blueprint(mu.INTERFACE, blueprint_type="interface", functions=[
        fn(mu.GET_VALUE, [param("Key", "name")], [param("Value", "float")]),
        fn(mu.ON_CHANGED, [param("Key", "name"), param("Value", "float")]),
        fn(mu.GET_COLOR, [param("Key", "name")], [param("Color", S_LINCOLOR)]), fn(mu.ON_COLOR, [param("Key", "name"), param("Color", S_LINCOLOR)]),
        fn(mu.GET_TEXT, [param("Key", "name")], [param("Text", "string")]), fn(mu.ON_TEXT, [param("Key", "name"), param("Text", "string")]),
        fn(mu.GET_KEY, [param("Key", "name")], [param("Pressed", mu.KEY_TYPE)]), fn(mu.ON_KEY, [param("Key", "name"), param("Pressed", mu.KEY_TYPE)]),
        fn(mu.GET_GREYED, [param("Key", "name")], [param("Greyed", "bool")])]),   # last (2026-11-17): a mod with an older copy answers false
    # 2026-12-14 the figure of a PerFigure page (internal design notes): an interface of its own, so BPI_AltUIMod
    # and every mod built against it stay as they are; Figure "" = Jodi, else the follower's id
    blueprint(mu.FIGURE_INTERFACE, blueprint_type="interface", functions=[fn(mu.ON_FIGURE, [param("Figure", "string")])]),
    mod_figure_stub(),   # editor test test_modui_picture
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.ENTRIES_TABLE), mu.ENTRY_STRUCT, rows=mu.TEST_ENTRIES),
    blueprint(mu.TEST_NOGREY, "/Script/Engine.Actor", interfaces=[mu.INTERFACE], functions=[fn(mu.GET_VALUE, graph=nogrey_value())]),   # editor test test_modui_greyed
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.FIELDS_TABLE), mu.FIELD_STRUCT, rows=mu.TEST_FIELDS),
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.ACTIONS_TABLE), mu.ACTION_STRUCT, rows=mu.TEST_ACTIONS),
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.PRESETS_TABLE), mu.PRESET_STRUCT, rows=mu.TEST_PRESETS),
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.VEHICLES_TABLE), mu.VEHICLE_STRUCT, rows=mu.TEST_VEHICLES),   # editor test test_mod_vehicles
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD, mu.ENEMIES_TABLE), mu.ENEMY_STRUCT, rows=mu.TEST_ENEMIES),   # editor test test_mod_enemies
    datatable("/Game/Mod/%s/%s" % (mu.TEST_MOD2, mu.FIELDS_TABLE), mu.FIELD_STRUCT, rows=mu.TEST_FIELDS2),   # editor test test_text_ids
    struct(mu.TEXTID_INNER, [param("Note", "text")]),
    struct(mu.TEXTID_STRUCT, [param("Caption", "text"), param("Words", "text", "array"), param("Inner", "struct:" + mu.TEXTID_INNER), param("ByName", "name", "map", value_type="text")]),
    datatable(mu.TEXTID_TABLE, mu.TEXTID_STRUCT, rows=mu.TEXTID_ROWS), datatable(mu.TEXTID_KEPT, mu.TEXTID_STRUCT, rows=mu.TEXTID_ROWS, keep_text_ids=True),
    struct(S_FLOATS, [param("Values", "float", "array")]),
    struct(S_AUTOGUN, [param("AmmoName", "name"), param("Parts", "name", "array")]),   # a gun marked "always auto-equip", as it was when marked (Settings.AutoGuns by weapon)
    # colourable material slots of a piece: index in the mesh + slot name for the menu row (map values take no arrays)
    struct(S_COLSLOTS, [param("Idx", "int", "array"), param("Caption", "name", "array")]),
    struct(S_MATS, [param("Mats", "object:/Script/Engine.MaterialInterface", "array")]),   # a map cannot hold an array, a struct can
    struct(mutn.S_ORIG, [param("Main", "object:/Script/Engine.Texture"), param("Normal", "object:/Script/Engine.Texture")]),
    struct(mutn.S_MUT, [param("Color", "float"), param("Glow", "float"), param("Veins", "bool"), param("Eyes", "bool"),
                        param("Skin", "name"), param("Story", "bool")]),   # Story (appended): slot 0 = the story's skin variant   # mutation look (mutation.py); all 0/false = none, Skin = the skin row the colour is mixed on
    struct(S_SNAP, [param("Worn", "name", "array"), param("Makeup", "name", "map", value_type="struct:" + P_MDATA_S), param("Skin", "name"), param("Hair", "name"),
                    param("Colors", "name", "map", value_type=S_LINCOLOR), param("HairColor", S_LINCOLOR), param("Boobs", "float"), param("Waist", "float"), param("Hip", "float"), param("Body", "name"),
                    param("Scales", "float", "array"),
                    # colours of one's own: per material slot (<piece>#<slot>) and per eye part (Iris / Sclera / Corner / Lashes).
                    # A look from before these fields brings empty maps, which means "factory colour" - old looks keep working.
                    param("SlotColors", "name", "map", value_type=S_LINCOLOR), param("EyeColors", "name", "map", value_type=S_LINCOLOR),
                    param("MakeupColors", "name", "map", value_type=S_LINCOLOR),
                    # the face (morph -> weight, face.py); a look from before this field brings an empty map = the game's own face
                    # and whether its expressions are added up (FaceAdd); a look from before brings false = blended, the default
                    param("Face", "name", "map", value_type="float"), param("FaceAdd", "bool"),
                    # the mutation look (mutation.py); a look from before brings zeros = no mutation
                    param("Mutation", "struct:" + mutn.S_MUT),
                    # oiled skin (Settings.SkinOil): OilOn + its value; a look from before brings false = the game decides
                    param("OilOn", "bool"), param("Oil", "float"),
                    # the swapped materials (<piece>#<slot> -> "<source piece>#<source slot>"); a look from before brings an empty map = none
                    param("SlotMats", "name", "map", value_type="string"),
                    # the damage of its pieces (piece -> 0..1, Options "Looks keep the damage"); a look from before brings an empty map = none kept, the damage is left alone
                    param("Damage", "name", "map", value_type="float"),
                    # see-through slots (sheer.py; <piece>#<slot> or <piece>#* -> R on, G keep pattern, A amount); a look from before brings an empty map = none
                    param("SlotSheer", "name", "map", value_type=S_LINCOLOR)]),
    struct(fc.S_FACE, [param("Name", "string"), param("Id", "int"), param("Values", "name", "map", value_type="float"), param("FaceAdd", "bool")]),
    blueprint(fc.SG_FACES, "/Script/Engine.SaveGame", variables=[var("Faces", "struct:" + fc.S_FACE, "array"), var("NextId", "int", default="1")]),
    struct(sbp.S_SHAREAPP, [param("Name", "string"), param("HairstyleName", "name"), param("MakeupData", "name", "map", value_type="struct:" + P_MDATA_S), param("SkinName", "name"),
                            param("HairColor", S_LINCOLOR), param("Waist", "float"), param("Hip", "float"), param("BoobsSize", "float"),
                            param("EyeColors", "name", "map", value_type=S_LINCOLOR), param("MakeupColors", "name", "map", value_type=S_LINCOLOR),
                            param("Mutation", "struct:" + mutn.S_MUT), param("OilOn", "bool"), param("Oil", "float")]),
    struct(sbp.S_SHAREREF, [param("Entry", "string"), param("Type", "name"), param("Item", "name"), param("Label", "string"), param("Mod", "name")]),
    struct(sbp.S_SHAREOUTFIT, [param("Name", "string"), param("Pieces", "name", "map", value_type=sbp.S_COLOR), param("SlotColors", "name", "map", value_type=S_LINCOLOR), param("SlotMats", "name", "map", value_type="string"), param("SlotSheer", "name", "map", value_type=S_LINCOLOR)]),
    struct(bp.S_BODYPRESET, [param("Body", "name"), param("Name", "string"), param("Id", "int"), param("Factors", "float", "array"),
                             param("Boobs", "float"), param("Waist", "float")]),
    blueprint(bp.SG_BODYPRESETS, "/Script/Engine.SaveGame", variables=[var("Version", "int", default=str(bp.VERSION)), var("NextId", "int", default="1"),
                                                                       var("Presets", "struct:" + bp.S_BODYPRESET, "array")]),
    struct(S_LOOK, [param("Name", "string"), param("Id", "int"), param("Snap", "struct:" + S_SNAP),
                    # Unix seconds UTC (Now Stamp); appended: an older look brings 0 = unknown
                    param("Created", "int64"), param("Changed", "int64")]),
    # a make-up preset's own colours, by the preset's IconNumber (Settings.PresetColors); a preset without an entry brings the factory colours
    struct(S_PRESETCOL, [param("EyeColors", "name", "map", value_type=S_LINCOLOR), param("MakeupColors", "name", "map", value_type=S_LINCOLOR),
                         param("Mutation", "struct:" + mutn.S_MUT),   # its mutation look (appended); an older preset brings zeros = none
                         param("OilOn", "bool"), param("Oil", "float")]),   # its oiled skin (appended); an older preset brings false = the game decides
    struct(S_THEMEP, [param("Colors", S_LINCOLOR, "array"), param("BgAlpha", "float"), param("TileAlpha", "float"),
                      # a theme since 2026-10-16 keeps its pictures too (HasImages); an older one brings false and leaves them alone
                      param("HasImages", "bool")] + [param(k, t) for k, t in [('BgImage', 'string'), ('BgFit', 'int'), ('BgHAlign', 'int'), ('BgVAlign', 'int'), ('BgImgAlpha', 'float'), ('BgHue', 'float'), ('BgSepia', 'float'), ('BgInvert', 'bool'), ('BtnImage', 'string'), ('BtnHue', 'float'), ('BtnSepia', 'float'), ('BtnInvert', 'bool')]]),
    blueprint(SG_LOOKS, "/Script/Engine.SaveGame", variables=[var("Looks", "struct:" + S_LOOK, "array"), var("NextId", "int", default="1")]),
    # Ragdolls tab: a saved scene = its level + one entry per figure (look, where its body is, its pose, state and joints)
    *followers.structs(),   # S_Follower + SG_Followers (followers.py)
    struct(S_RAGFIG, [param("Name", "string"), param("Look", "struct:" + S_SNAP), param("Where", "struct:/Script/CoreUObject.Transform"),
                      param("PoseBones", "name", "array"), param("PoseLocal", "struct:/Script/CoreUObject.Transform", "array"), param("Active", "bool"),
                      param("Locked", "name", "array"), param("Loose", "name", "array"),
                      param("Kind", "string"), param("Parts", "struct:/Game/Mod/AltUI/S_RagPart", "array"), param("Pinned", "name", "array"), param("Attackable", "bool"), param("GazeSide", "float"), param("GazeUp", "float"), param("HasGaze", "bool")]),   # zombie / NPC figures: class + every mesh with materials (empty for Jodi copies); attackable: a proxy figure lets zombies attack it (false = an old scene); gaze morphs since 2026-10-26 (HasGaze: older ones leave the gaze)
    struct(S_RAGPRE, [param("Name", "string"), param("Level", "string"), param("Figures", "struct:" + S_RAGFIG, "array")]),
    # a pose of its own: per figure type ("Jodi" or the base kind of a zombie / NPC), every bone's local rotation + the pelvis' tilt
    # relative to the figure's facing and its height above the floor (internal design notes)
    struct(S_RAGPOSE, [param("Name", "string"), param("Type", "string"), param("Bones", "name", "array"), param("Rot", "struct:/Script/CoreUObject.Rotator", "array"),
                       param("RootRot", "struct:/Script/CoreUObject.Rotator"), param("RootHeight", "float"),
                       param("Locked", "name", "array"), param("Loose", "name", "array"), param("HasJoints", "bool"), param("GazeSide", "float"), param("GazeUp", "float"), param("HasGaze", "bool")]),   # joint states since 2026-10-17 (HasJoints: older poses leave them); gaze morphs since 2026-10-26 (HasGaze: older ones leave the gaze)
    blueprint(SG_RAG, "/Script/Engine.SaveGame", variables=[var("Presets", "struct:" + S_RAGPRE, "array"), var("Poses", "struct:" + S_RAGPOSE, "array")]),
    struct(S_POSEPROP, [param("Mesh", "string"), param("Bone", "name"), param("Rel", "struct:/Script/CoreUObject.Transform")]),
    struct(S_POSEPARTNER, [param("Kind", "string"), param("Meshes", "string", "array"), param("Props", "struct:" + S_POSEPROP, "array"), param("Bones", "name", "array"),
                           param("Rot", "struct:/Script/CoreUObject.Rotator", "array"), param("RootRots", "struct:/Script/CoreUObject.Rotator", "array"),
                           param("RootHeights", "float", "array"), param("Offset", "struct:/Script/CoreUObject.Transform", "array")]),
    struct(S_JPOSE, [param("Name", "string"), param("Bones", "name", "array"), param("Rot", "struct:/Script/CoreUObject.Rotator", "array"),
                     param("RootRot", "struct:/Script/CoreUObject.Rotator"), param("RootHeight", "float"), param("GazeSide", "float"), param("GazeUp", "float"), param("HasGaze", "bool"),
                     param("Frames", "int"), param("Rate", "float"), param("Loop", "bool"), param("RootRots", "struct:/Script/CoreUObject.Rotator", "array"), param("RootHeights", "float", "array"),
                     param("RootShift", "struct:/Script/CoreUObject.Vector", "array"), param("Props", "struct:" + S_POSEPROP, "array"), param("Partner", "struct:" + S_POSEPARTNER)]),   # as S_RagPose without type and joints (cposes.py)
    blueprint(SG_POSES, "/Script/Engine.SaveGame", variables=[var("Poses", "struct:" + S_JPOSE, "array")]),
    # the interface for mods (animated poses, spec 2026-12-11): the manager implements it (cposes.py: Save Pose, Play Pose, Stop Pose, Pose Version, Record Pose, Stop Recording, Recording State, Take Recording)
    blueprint(BPI_POSES, blueprint_type="interface", functions=[
        fn("Save Pose", [param("Pose", "struct:" + S_JPOSE), param("Replace", "bool")], [param("Name", "string"), param("Result", "int")]),
        fn("Play Pose", [param("Name", "string")], [param("Ok", "bool")]), fn("Stop Pose"), fn("Pose Version", outputs=[param("Version", "int")]),
        # version 2 (2026-12-15): the recorder for mods (cposes.py f_record_pose / f_stop_recording / f_recording_state)
        fn("Record Pose", [param("Name", "string"), param("Seconds", "float"), param("Loop", "bool"), param("Partner", "object:/Script/Engine.Actor"), param("SaveWhenDone", "bool")], [param("Ok", "bool")]),
        fn("Stop Recording", [param("Save", "bool")], [param("Name", "string"), param("Result", "int")]),
        fn("Recording State", outputs=[param("Recording", "bool"), param("Seconds", "float"), param("Name", "string"), param("Result", "int")]),
        fn("Take Recording", outputs=[param("Pose", "struct:" + S_JPOSE), param("Ok", "bool")])]),
    nmap.interface_asset(),   # the interface for AltMapsUI (map view in the main menu, navmap.py): the manager implements it
    blueprint(SG_LOG, "/Script/Engine.SaveGame", variables=[var("Lines", "string", "array")]),
    blueprint(SG_NAMES, "/Script/Engine.SaveGame", variables=[var("SaveVersion", "int"), var("Names", "name", "map", value_type="string")]),
    blueprint(SG_MODSCAN, "/Script/Engine.SaveGame", variables=[var("SaveVersion", "int"), var("Sig", "string", "array", instance_editable=True), var("MeshN", "int", instance_editable=True),   # editable: tests/editor/test_origin.py changes them
                                                               var("Rows", "name", "map", value_type="struct:" + S_NAMES, instance_editable=True),
                                                               var("ItemOriginMod", "name", "map", value_type="name"), var("ModCaption", "name", "map", value_type="text"), var("ModList", "name", "array"),
                                                               var("FileSig", "string", "array", instance_editable=True), var("Files", "name", "map", value_type="struct:" + S_NAMES), var("ReadAt", "int64"),   # Unix seconds of the last look-up (Mod File Index anew), Manage › Overview; 0 = before 2026-11-16
                                                               var("MeshPaths", "string", "array", instance_editable=True),
                                                               var("WOk", "bool", instance_editable=True), var("WSkinOwner", "name", "map", value_type="name"), var("WSkinWeapon", "name", "map", value_type="name"), var("WSkinList", "name", "array"), var("WSkinHasMat", "name", "array"), var("WModelOwner", "name", "map", value_type="name"), var("WModelWeapon", "name", "map", value_type="name"), var("WModelList", "name", "array"), var("WSoundOwner", "name", "map", value_type="name"), var("WSoundWeapon", "name", "map", value_type="name"), var("WSoundList", "name", "array")]),   # weapon mods' names (Ensure Weapon Scans) while the file index holds   # weapon model meshes once loaded: preloaded at a level start
    struct(S_DRAWER, [param("Id", "int"), param("Name", "string"), param("Items", "name", "array")]),
    blueprint(SG_DRAWERS, "/Script/Engine.SaveGame", variables=[var("Drawers", "struct:" + S_DRAWER, "array"), var("NextId", "int")]),
    struct(S_PLAYLIST, [param("Id", "int"), param("Name", "string"), param("Items", "name", "array")]),          # Items: AnimationTable rows, in playing order
    struct(S_VPLAYLIST, [param("Id", "int"), param("Name", "string"), param("Items", "string", "array")]),      # Items: file names in Videos/TV (with extension), in playing order
    *sm.blueprints(),
    blueprint(SG_PLAYLISTS, "/Script/Engine.SaveGame", variables=[var("PoseLists", "struct:" + S_PLAYLIST, "array"), var("VideoLists", "struct:" + S_VPLAYLIST, "array"), var("NextId", "int")]),   # one NextId for both kinds
    struct(S_STR, [param(l, "text") for l in LANGS]),
    datatable(T_STRINGS, S_STR, rows=string_rows()),
    # one row, as every mod pak has: the game's loader merges it into DLC_MainTable under the pak name, and only a pak
    # with a row is a mod the game knows about - it is what the mod list shows and the only list of installed mods a
    # Blueprint can read (TKA_GameInstance keeps none). The table shipped empty until now, so AltUI was in neither.
    # Keep Loaded (2026-11-16, appended below: after the manager, whose class the row names): one ItemTable row whose ActorClass is the manager class - ItemTable lives until the game ends, so the
    # class with all it references stays loaded and every later main menu / level spawns it without loading ~16 MB of Blueprint
    # again (that load was the 2-3 s hang under the fade). Price 0 and group None: the game's vending, hyper box and bag lists skip it.
    datatable(M + "/TKA_Mod_Table", "/Game/Project/Tables/DLC_Struct",
              rows={"AltUI": {"Caption": "AltUI", "Desc": "Wardrobe and appearance panel, opens with B", "Version": 1.4, "Tables": ["Skin"]}}),
    # the Survivor skins (survivor.py) are AltUI's Mod_SkinTable, merged by the loader because the DLC row above lists "Skin". It is
    # written by scripts/survivor_skins.py at pak time, not here: BPGen cannot reference the game's textures (the kit lacks them)
    # the Reactions tab (reactions.py): AltUI's own entries and fields in the Mods tab's format, found by Scan Mod Entries like any mod's
    datatable(rx.ENTRIES_PATH, mu.ENTRY_STRUCT, rows=rx.ENTRIES), datatable(rx.FIELDS_PATH, mu.FIELD_STRUCT, rows=rx.fields()),
    blueprint(M + "/SG_AltUI", "/Script/Engine.SaveGame",
              variables=[var("Favorites", "name", "array"), var("HiddenItems", "name", "array"), var("OnlyOwned", "bool"), var("OnlyFav", "bool"), var("OnlyVanilla", "bool"), var("OnlyWorn", "bool"), var("SubTabsCollapsed", "bool"), var("LookOnlyFav", "bool"), var("LookOnlyWorn", "bool"), var("LookChipsCollapsed", "bool"), var("PoseChipsCollapsed", "bool"), var("PoseKind", "name", "map", value_type="name"), var("PoseMoving", "name", "map", value_type="bool"), var("PoseManual", "name", "map", value_type="bool"), var("WeaponSkins", "name", "map", value_type="name"), var("AppliedPaint", "name", "map", value_type="name"), var("WeaponModels", "name", "map", value_type="name"), var("WeaponSounds", "name", "map", value_type="name"), var("SkinChipsCollapsed", "bool"), var("GroupLen", "int"), var("ChipH", "int"), var("LastSlot", "name"),
                         var("ScrollMult", "float", default="0"), var("TileScale", "float", default="0"),   # 0 = never set -> default
                         var("Unlimited", "bool"), var("LeftFree", "int", default="1"), var("CamFov", "float", default="0"), var("CamDist", "float", default="0"), var("PlayDist", "float"), var("PlayHeight", "float"), var("CamHeight", "float"), var("CamRightHeight", "bool"), var("IconOwn", "name", "array"), var("IconRedo", "name", "array"), var("ForceSkin", "name", "array"), var("ForceSkipMag", "name", "array"), var("ForceSkipOptics", "name", "array"), var("ForceSkipBarrel", "name", "array"), var("ForceSkipGrip", "name", "array"), var("OnlyModsNames", "bool", default="true"), var("CaseSensitiveNames", "bool"), var("MergeGroups", "bool"), var("MergeMods", "bool"), var("ChipSearchShown", "bool", default="true"), var("DrawersHidden", "bool"), var("LookDamage", "bool"), var("DamagePersist", "bool"), var("KeptDamage", "name", "map", value_type="float"), var("DrawerKept", "int"), var("ChipsHidden", "bool"), var("TipNoPrefix", "bool"), var("TipNoIds", "bool"), var("FreedConflicts", "name", "array"), var("RandNoUndress", "name", "array"), var("RandNoDress", "name", "array"), var("MultiSlots", "name", "array"), var("LooksSort", "int"), *ki.saved_variables(), var("HairSwatchesOpen", "bool"), var("BodyVariant", "name"), var("LangChoice", "int"), var("PanToSlot", "bool"), var("FreeNoCollide", "bool"), var("FreeNoLimit", "bool"), var("PlayWheelZoom", "bool"), var("TiltPanelOff", "bool"), var("OfficeJump", "bool"), var("FootIKOn", "bool"), var("FootContactOn", "bool"), var("GazeOn", "bool"), var("GazeValues", "name", "map", value_type="float"), var("ClothFitOn", "bool"), var("NoNotices", "bool"), var("TvAlways", "bool"), var("RagMarkersOff", "bool"), var("RingsOff", "bool"), var("AllowNude", "bool"), var("OutfitNames", "string", "map", value_type="string"), var("OutfitKeysColor", "bool"), var("OutfitColors", "string", "map", value_type=S_LINCOLOR), var("OutfitMats", "string", "map", value_type="string"), var("OutfitSheer", "string", "map", value_type=S_LINCOLOR), var("OutfitIdsDone", "bool"),
                         var("UnownedMode", "int"),
                         var("BodyScales", "name", "map", value_type="struct:" + S_FLOATS),
                         var("LightOn", "bool"), var("LightColor", S_LINCOLOR, default=LIGHT_COLOR), var("LightPower", "float", default="0.5"), var("LightKeep", "bool"), var("CurrentDrawer", "int"),   # camera light (absent in older files -> these defaults)
                         var("ThemeSet", "bool"), var("BgAlpha", "float", default="0"), var("TileAlpha", "float", default="0"), var("BgImgAlpha", "float", default="0"), var("ToggleKey", "name"), var("ModEntry", "name"), var("ReactEntry", "name"), var("ModTab", "name", "map", value_type="name"), var("ModFolded", "name", "map", value_type="bool"), var("LastPage", "name"), var("LastLookCat", "name"), var("LastPoseCat", "name"), var("LastWeapon", "name"),
                         var("SlotColors", "name", "map", value_type=S_LINCOLOR), var("GameColorSeen", "name", "map", value_type=S_LINCOLOR), var("SlotColorsPerSave", "bool"), var("EyeColors", "name", "map", value_type=S_LINCOLOR), var("MakeupColors", "name", "map", value_type=S_LINCOLOR), var("OutfitSlotColors", "name", "map", value_type=S_LINCOLOR),
                         var("SaveVersion", "int"), var("PresetColors", "int", "map", value_type="struct:" + S_PRESETCOL), var("Face", "name", "map", value_type="float"), var("LastFaceGroup", "name"), var("FaceAdd", "bool"), var("Mutation", "struct:" + mutn.S_MUT), var("SkinOil", "float", default="-1.0"), var("LastOptionsCat", "name"), var("LastActCat", "name"), var("LastInvGroup", "name"), var("LastKodex", "name"), var("KodexAll", "bool"), var("InvCatalog", "bool"), var("InvNoAutoEquip", "bool"), var("InvAutoNoStory", "bool"),var("AutoItems", "name", "map", value_type="int"), var("AutoGuns", "name", "map", value_type="struct:" + S_AUTOGUN), var("InvFoldBag", "bool"), var("InvFoldBox", "bool"), var("InvFoldCat", "bool"), var("InvMax", "name"), var("FolFoldBag", "bool"), var("FolFoldBox", "bool"), var("FolFoldRows", "name", "array"), var("FolShow", "int"), var("RagKey", "name"), var("HiddenTabs", "name", "array"), var("TabOrder", "name", "array"), var("QuickKey", "name"), var("QuickItems", "string", "array"), var("KeyBindKeys", "name", "array"), var("KeyBindItems", "string", "array"), var("TabStyle", "int"), var("TabIconRight", "bool"), var("TabOneRow", "bool"), var("BgImage", "string"), var("BgFit", "int"), var("BgHAlign", "int", default="1"), var("BgVAlign", "int", default="1"), var("BtnImage", "string"), var("BgHue", "float"), var("BgSepia", "float"), var("BgInvert", "bool"), var("ImgThumbs", "bool"), var("ObjLoadIcons", "bool"), var("BtnHue", "float"), var("BtnSepia", "float"), var("BtnInvert", "bool"), var("ThemePresets", "name", "map", value_type="struct:" + S_THEMEP),
                         var("OutfitScale", "float"), var("LookScale", "float"), var("RagScale", "float"), var("InvScale", "float"), var("OutfitCols", "int"), var("OutfitRows", "int"), var("ManageChipsCollapsed", "bool"), var("ModPresetsFolded", "bool"), var("BodyPresetsFolded", "bool"), var("QuickAlpha", "float"), var("MoveOn", "bool"), var("WalkSpeedPct", "float"), var("RunSpeedPct", "float"), var("WalkStyle", "name"), var("RunStyle", "name"), var("IdleStyle", "name"), var("IdlePose", "name"), var("PoseLoop", "bool"), var("NoRenderedIcons", "bool"), var("RagWheelCm", "float"), var("SlowMoPct", "float"), var("FlySpeed", "float"), var("EnemyCount", "int", default="1"), var("EnemyDistM", "float", default="2.0"), var("EnemyMode", "int", default="4"), var("EnemyActiveMode", "int", default="4"), var("HandOn", "bool"), var("HandRange", "float"), var("HandBatch", "float"), var("HandNoHand", "bool"), var("AcceptedFingerprint", "string")] + nmap.SG_VARS + flu.SG_VARS + cs.SG_VARS + [var("NoFavBlock", "bool"), var("FolRunOn", "bool"), var("FolDirectOff", "bool")] + [var(k, t, c) for k, t, c in PLAYLIST_SETTINGS] + [var(k, t, c) for k, t, c in CPOSE_SETTINGS] + [var("Theme" + k, S_LINCOLOR) for k, _, _ in THEME]),   # SaveVersion 0 = save from before the versioning (0 = "never set" for floats)
    blueprint(MGR, E_ACTOR,
              variables=[var("Player", "object:" + P_JODI), var("Wearer", "object:" + P_JODI_BASE), var("MenuTries", "int"), var("PC", "object:" + P_PC), var("ControlDisabled", "bool"),
                         var("Names", "object:" + SG_NAMES), var("CatalogDirty", "bool"),
                         var("CurrentDrawer", "int"), var("DrawerSet", "name", "map", value_type="bool"), var("DrawerCounts", "name", "map", value_type="int"),   # 0 = Default (all)
                         var("ItemOriginMod", "name", "map", value_type="name"), var("ModCaption", "name", "map", value_type="text"), var("ModList", "name", "array"), var("ModScan", "object:" + SG_MODSCAN), var("ModScanSig", "string", "array"), var("ModScanTmp", "string"), var("ModScanMeshN", "int"), var("ModScanOk", "bool"), var("ModScanNames", "name", "array"), var("ModFiles", "name", "map", value_type="struct:" + S_NAMES), var("ModFileOk", "bool"), var("ModFileTmp", "name", "array"),
                         var("ModFilesMerge", "name", "array"), var("CatalogReady", "bool"), var("TkS", "float"), var("TkS2", "float"), var("PerfLine", "string"), var("MfKeys", "name", "array"), var("MfFields", "struct:" + mu.FIELD_STRUCT, "array"), var("MfDone", "name", "array"), var("MfOrd", "int", "array"), var("MfPos", "int"), var("MfKey", "name"), var("MfField", "struct:" + mu.FIELD_STRUCT), var("ModFileSig", "string", "array"), var("ModFilesWeapon", "name", "array"), var("MtDone", "int"), var("FolTableWait", "int"), var("MtBusy", "bool"), var("MtScan", "bool"), *[var("MtPath%d" % k, "string") for k in range(MT_LANES)], var("MtPaths", "string", "array"), var("MtIdx", "int"), var("MtHeld", "object:/Script/CoreUObject.Object", "array"), var("CatStep", "int"), var("CatIdx", "int"), var("CatSlotIdx", "int"), var("CatNames", "name", "array"), var("CatRow", "name"), var("CatSlot", "name"), var("ModFilesFp", "name", "array"), var("ModFilesEntries", "name", "array"), var("ModFilesActions", "name", "array"),
                         var("ViewMod", "name"), var("UsageWhere", "name", "map", value_type="string"), var("UsageMods", "name", "map", value_type="struct:" + S_NAMES), var("UsageKeys", "name", "array"), var("UsageList", "name", "array"), var("UsageModTmp", "name"), var("UsageKey", "name"), var("UsageUsed", "name", "array"), var("UsageUnused", "name", "array"), var("UsageUnknown", "name", "array"), var("UsageMeasurable", "name", "array"), var("UsageStr", "string"), var("UsageHit", "bool"), var("UsageList2", "name", "array"), var("UsageToks", "string", "array"), var("UsageCat", "string"), var("UsageNames", "string"), var("UsageOut", "string"), var("UsageCnt", "int"), var("UsageRunA", "int"), var("UsageRunB", "int"), var("UsageRows", "int"), var("UsageScanned", "bool"), var("ModViewItems", T_ITEM, "array"), var("ModViewPoses", "name", "array"), var("ContentFrom", "name"), var("ManageCat", "name", default="Overview"), var("ManageSub", "name"), var("ManageSubCounts", "name", "map", value_type="int"), var("ManageSubFiltered", "name", "map", value_type="int"), var("ManageSearchActive", "bool"), var("LookSearchText", "string"), var("ChipSearchText", "string"), var("LookChipSearchText", "string"), var("TmpRest", "string"), var("TmpRest2", "text"), var("TmpMod", "name"), var("ConflictPairs", "name", "array"), var("TmpConflicts", "name", "array"), *ms.held_vars(), *sm.VARS, *scr.VARS, *ss.variables(), *ki.variables(), var("TmpSubSave", "name"), var("OnlyModsNames", "bool", default="true"), var("CaseSensitiveNames", "bool"), var("MergeGroups", "bool"), var("MergeMods", "bool"), var("ChipSearchShown", "bool", default="true"), var("DrawersHidden", "bool"), var("LookDamage", "bool"), var("DamagePersist", "bool"), var("KeptDamage", "name", "map", value_type="float"), var("DrawerKept", "int"), var("ChipsHidden", "bool"), var("ModAlias", "name", "map", value_type="name"), var("TipNoPrefix", "bool"), var("TipNoIds", "bool"), var("FreedConflicts", "name", "array"), var("RandNoUndress", "name", "array"), var("RandNoDress", "name", "array"), var("MultiSlots", "name", "array"), var("LooksSort", "int"), var("HairSwatchesOpen", "bool"),
                         var("UnownedMode", "int"),
                         var("ManageSearchText", "string"), var("ContextKind", "name"), var("TmpNames3", "name", "array"), var("TmpStr3", "string"),
                         var("ModGroupPairs", "name", "array"), var("ModGroupsOf", "name", "map", value_type="struct:" + S_NAMES), var("GroupModsOf", "name", "map", value_type="struct:" + S_NAMES), var("TmpPairNames", "name", "array"), var("TmpModGroups", "name", "array"), var("TmpGroupMods", "name", "array"), var("VanillaGroups", "name", "array"), var("GroupModCount", "name", "map", value_type="int"), var("GroupAlias", "name", "map", value_type="name"), var("TmpCaptionOwner", "string", "map", value_type="name"), var("ManageRowWidgets", "object:" + E_USERWIDGET, "array"), var("RenameTile", "object:" + E_WIDGET), var("TmpParentMod", "name"), var("TmpTex", "object:" + E_TEX2D), var("TmpTex2", "object:" + E_TEX2D), var("TmpStrings2", "string", "array"), var("TmpVector", "struct:/Script/CoreUObject.Vector"),
                         var("Slots", "name", "array"), var("SlotGroup", "name", "map", value_type="name"),
                         var("Catalog", "name", "map", value_type=T_LIST), var("ItemSlot", "name", "map", value_type="name"),
                         var("CatalogRows", "int"), var("Worn", "name", "array"), var("Owned", "name", "array"), var("OwnedSet", "name", "set"), var("SlotCounts", "name", "map", value_type="int"), var("SlotNames", "name", "map", value_type="struct:" + S_NAMES),
                         var("Alphabet", "string", default="0123456789abcdefghijklmnopqrstuvwxyz"),
                         var("TmpI", "int"), var("TmpKey", "int64"), var("NowSpan", "struct:/Script/CoreUObject.Timespan"), var("TmpKey1", "int64"), var("TmpKey2", "int64"), var("TmpKeys", "int64", "array"), var("TmpKeys2", "int64", "array"), var("TmpStr", "string"), var("TmpItems", T_ITEM, "array"), var("TmpItems3", T_ITEM, "array"), var("FilteredCounts", "name", "map", value_type="int"),
                         var("TmpIdx", "int"), var("TmpFound", "bool"), var("TmpName", "name"), var("TmpNames", "name", "array"), var("TmpItem", T_ITEM),
                         var("TmpGroup", "name"), var("PanelOpen", "bool"),
                         var("CurrentSlot", "name"), var("CurrentGroup", "name"), var("SearchText", "string"), var("LockStrategy", "int", default="0"),
                         var("Favorites", "name", "array"), var("HiddenItems", "name", "array"), var("TmpText", "text"), var("TmpStrings", "string", "array"), var("TmpStr2", "string"), var("Settings", "object:" + M + "/SG_AltUI"), var("ContextItem", "name"), var("ContextOriginKind", "name", default="item"), var("LastButton", "object:" + E_WIDGET), var("CachedOnlyOwned", "bool"), var("CachedOnlyFav", "bool"), var("CachedOnlyVanilla", "bool"), var("CachedOnlyWorn", "bool"), var("SubTabsCollapsed", "bool"), var("GroupLen", "int"), var("OptGroupLen", "float"), var("ChipH", "int"), var("OptChipH", "float"),
                         var("ItemByName", "name", "map", value_type=T_ITEM), var("TmpSlotItems", T_ITEM, "array"), var("AllItems", T_ITEM, "array"), var("Outfits", "object:" + P_OUTFITS), var("Page", "name", default="Clothes"), var("ContextOutfit", "int"),
                         var("LookCat", "name", default="Skin"), var("LookCatSave", "name"), var("LookGroup", "name"), var("LookOnlyFav", "bool"), var("LookOnlyWorn", "bool"), var("LookChipsCollapsed", "bool"), var("LookRowKinds", "name", "array"), var("LookRows", "name", "array"), var("PoseRows", "name", "array"), var("PoseTiles", "object:/Script/UMG.UserWidget", "array"), var("PoseCounts", "name", "map", value_type="int"), var("PoseCountsF", "name", "map", value_type="int"), var("PoseGroup", "name"), var("PoseChipsCollapsed", "bool"), var("PoseSearchText", "string"), var("HairSearchText", "string"), var("PoseMod", "name"), var("PoseMod2", "name"), var("SweepMod", "name"), var("SweepMod2", "name"), var("SweepTime", "float"), var("SweepKnown", "object:/Script/Engine.Actor", "array"), var("TvShownFile", "string"), var("PoseKind", "name", "map", value_type="name"), var("PoseMoving", "name", "map", value_type="bool"), var("PoseManual", "name", "map", value_type="bool"), var("PoseCat", "name"), var("PoseSection", "name", "map", value_type="name"), var("PoseSections", "name", "array"), var("MeasureRow", "name"), var("MeasureTime", "float"), var("MeasureRun", "float"), var("MeasureMin", "struct:/Script/CoreUObject.Vector"), var("MeasureMax", "struct:/Script/CoreUObject.Vector"), var("MeasureSum", "float"), var("MeasureN", "int"), var("ScanWait", "float"), var("MeasurePos", "struct:/Script/CoreUObject.Vector"), var("ScanRows", "name", "array"), var("ScanIndex", "int"), var("Scanning", "bool"), var("PoseKnown", "object:/Script/Engine.Actor", "array"), var("TmpActors", "object:/Script/Engine.Actor", "array"), var("TmpActors2", "object:/Script/Engine.Actor", "array"), var("WeaponSkins", "name", "map", value_type="name"), var("AppliedPaint", "name", "map", value_type="name"), var("WeaponModels", "name", "map", value_type="name"), var("ModelOwner", "name", "map", value_type="name"), var("ModelWeapon", "name", "map", value_type="name"), var("ModelList", "name", "array"), var("ModelIconOf", "name", "map", value_type="object:" + E_TEX2D), var("WeaponSounds", "name", "map", value_type="name"), var("SoundOwner", "name", "map", value_type="name"), var("SoundWeapon", "name", "map", value_type="name"), var("SoundList", "name", "array"), var("SoundOf", "name", "map", value_type="object:/Script/Engine.SoundBase"), var("SoundRows", "name", "array"), var("OrigSound", "object:/Script/CoreUObject.Object", "map", value_type="object:/Script/Engine.SoundBase"), var("TmpSound", "object:/Script/Engine.SoundBase"), var("IconOwn", "name", "array"), var("IconRedo", "name", "array"), var("IconSpawnWait", "int"), var("IconReach", "float"), var("IconBeam", "bool"), var("IconLen", "float"), var("IconMuzzleComp", "object:/Script/Engine.SceneComponent"), var("ForceSkin", "name", "array"), var("ForceSkipMag", "name", "array"), var("ForceSkipOptics", "name", "array"), var("ForceSkipBarrel", "name", "array"), var("ForceSkipGrip", "name", "array"), var("SkinTakes", "bool", default="true"), var("SkinTakesOf", "name", "map", value_type="bool"), var("OrigMat", "object:/Script/CoreUObject.Object", "map", value_type="object:/Script/Engine.MaterialInterface"), var("OrigMats", "object:/Script/CoreUObject.Object", "map", value_type="struct:" + S_MATS), var("TmpMats", "struct:" + S_MATS), var("ModelRows", "name", "array"), var("OrigMesh", "object:/Script/CoreUObject.Object", "map", value_type="object:/Script/CoreUObject.Object"), var("TmpSkelComps", "object:/Script/Engine.ActorComponent", "array"), var("TmpStatComps", "object:/Script/Engine.ActorComponent", "array"), var("TmpSkelMeshes", "object:/Script/Engine.SkeletalMesh", "array"), var("TmpStatMeshes", "object:/Script/Engine.StaticMesh", "array"), var("TmpMesh", "object:/Script/CoreUObject.Object"), var("SkinOwner", "name", "map", value_type="name"), var("SkinMatOf", "name", "map", value_type="object:/Script/Engine.MaterialInterface"), var("SkinWeapon", "name", "map", value_type="name"), var("SkinList", "name", "array"), var("SkinRows", "name", "array"), var("SkinKinds", "name", "array"), var("TmpSkin", "struct:" + ws.STRUCT_PATH), var("TmpModel", "struct:" + ws.MODEL_STRUCT_PATH), var("TmpModelMiss", "name"), var("TmpComps", "object:/Script/Engine.ActorComponent", "array"), var("ScopeComps", "object:/Script/Engine.ActorComponent", "array"), var("TmpComps2", "object:/Script/Engine.ActorComponent", "array"), var("TmpComp", "object:/Script/Engine.SceneComponent"), var("TmpRot", "struct:/Script/CoreUObject.Rotator"), var("CurrentWeapon", "name", default="UMP45"), var("SkinGroup", "name"), var("SkinChipsCollapsed", "bool"), var("WeaponSearchText", "string"), var("FocusHeight", "float"), var("ViewFace", "int", default="-1"), var("ThemePresets", "name", "map", value_type="struct:" + S_THEMEP), var("ThemeColorsTmp", S_LINCOLOR, "array"), var("ThemePresetKeys", "name", "array"), var("ThemeSaveOk", "bool"), var("OutfitScale", "float"), var("LookScale", "float"), var("RagScale", "float"), var("InvScale", "float"), var("OutfitCols", "int"), var("OutfitRows", "int"),
                         var("ManageGroup", "name"), var("QStripe", "int"), var("ManageChipsCollapsed", "bool"), var("ManageCountTmp", "int"), var("ManageChipSearchText", "string"), var("ManageNoGroup", "bool"), var("ManageInGroup", "bool"), var("ManageGroupKeys", "string", "array"),
                         var("ManageGroupList", "name", "array"), var("ManageChipOrder", "name", "array"), var("ManageGroupTmp", "name"), var("NameDupes", "string", "map", value_type="string"), var("OvwCounts", "name", "map", value_type="int"), var("ManageScrollRow", "object:/Script/UMG.UserWidget"), var("ManageChipCap", "text"), var("QuickAlpha", "float"), var("OptQuickAlpha", "float"), var("OptBgImgAlpha", "float"), var("OptBgHue", "float"), var("OptBgSepia", "float"), var("OptBtnHue", "float"), var("OptBtnSepia", "float"), var("MoveOn", "bool"), var("WalkSpeedPct", "float"), var("RunSpeedPct", "float"), var("Move", "object:/Game/Mod/AltUI/BP_AltUIMove"), var("Hand", "object:/Game/Mod/AltUI/BP_AltUIHand"), var("OptHandRange", "float"), var("OptHandBatch", "float"), var("WalkStyle", "name"), var("RunStyle", "name"), var("IdleStyle", "name"), var("IdleMods", "name", "array"), var("IdleCaptions", "name", "map", value_type="text"), var("WalkMods", "name", "array"), var("WalkCaptions", "name", "map", value_type="text"), var("WalkModWalk", "name", "array"), var("WalkModRun", "name", "array"), var("IdlePose", "name"), var("PoseLoop", "bool"), var("IdlePoseStill", "float"), var("IdlePoseOn", "bool"), var("IdlePoseMod", "name"), var("IdlePoseKnown", "object:/Script/Engine.Actor", "array"), var("AnimLogLast", "string"), var("FocusLogLast", "string"), var("FocusLogFrames", "int"), var("FocusLogRefocus", "int"), var("NoRenderedIcons", "bool"), var("RagWheelCm", "float"), var("SlowMoPct", "float"), var("HandOn", "bool"), var("HandRange", "float"), var("HandBatch", "float"), var("HandNoHand", "bool"), var("AcceptedFingerprint", "string"), var("PendingFingerprint", "string"), var("FpExtraRows", "int"), var("OptRagWheel", "float"), var("OptSlowMo", "float"), var("SlowMoOn", "bool"), var("FreezeOn", "bool"), var("TimeSet", "float"), var("JodiHidden", "bool"), var("CPoseHeld", "bool"), var("CPRecOn", "bool"), var("CPoseFrames", "int"), var("SceneOn", "bool"), var("OptWalkSpeed", "float"), var("OptRunSpeed", "float"), var("OptOutfitScale", "float"), var("OptLookScale", "float"), var("OptRagScale", "float"), var("OptInvScale", "float"), var("OptOutfitCols", "float"), var("OptOutfitRows", "float"), var("WCntFilter", "bool"), var("WCntRows", "name", "array"), var("WCntAll", "int"), var("WCntHit", "int"), var("WCntM", "string"), var("WCntS", "string"), var("SortOut", "name", "array"), var("SortHead", "name", "array"), var("SortTail", "name", "array"), var("SortK1", "int64", "array"), var("SortK2", "int64", "array"),
                         var("SortKey1", "int64"), var("SortKey2", "int64"), var("SortLo", "int"), var("SortHi", "int"), var("SortStr", "string"), var("ChipOrder", "name", "array"), var("SlotMatsTmp", "name", "map", value_type="object:/Script/Engine.MaterialInterface"), var("WeaponActors", "name", "map", value_type="object:" + P_WEAPON), var("PaintSameActor", "bool"), var("TvActor", "object:" + P_TV), var("TvDist", "float"), var("NavBeds", "object:" + P_BED, "array"), *nmap.MGR_VARS, *flu.MGR_VARS, *flu.OPT_VARS, *cs.MGR_VARS, var("NoFavBlock", "bool"), var("FolRunOn", "bool"), var("FolDirectOff", "bool"), var("FolNavGrown", "bool"), var("FolNavBest", "float"), var("FolNavMin", "struct:/Script/CoreUObject.Vector"), var("FolNavMax", "struct:/Script/CoreUObject.Vector"), var("FolNavVol", "object:/Script/NavigationSystem.NavMeshBoundsVolume"), var("FolNavScale", "struct:/Script/CoreUObject.Vector"), var("FolNavLoc", "struct:/Script/CoreUObject.Vector"), *[var(k, t, c) for k, t, c in PLAYLIST_SETTINGS], *[var(k, t, c) for k, t, c in CPOSE_SETTINGS], var("NavDist", "float", "array"), var("NavDistTmp", "float"), var("NavIdx", "int"), var("NavOk", "bool"), var("NavFolHave", "bool"), var("NavFolSpot", "struct:/Script/CoreUObject.Vector"), var("NavKey", "float", "array"), var("NavDistRaw", "float"), var("NavNear", "int"), var("NavMinD", "float"), var("NavSigns", "object:/Script/Engine.Actor", "array"), var("NavN1D", "float"), var("NavN2D", "float"), var("NavN1T", "string"), var("NavN2T", "string"), var("NavBestD", "float"), var("NavBestLoc", "struct:/Script/CoreUObject.Vector"), var("NavFound", "bool"), var("FlyOn", "bool"), var("FlySpeed", "float"), var("EnemyCount", "int", default="1"), var("EnemyDist", "float", default="2.0"), var("EnemyMode", "int", default="4"), var("EnemyActiveMode", "int", default="4"), var("EnemyActors", "object:/Script/Engine.Actor", "array"), var("EnemyBodies", "object:/Script/Engine.Actor", "array"), var("OptEnemyCount", "float"), var("OptEnemyDist", "float"), var("EnemyLiveN", "int"), var("EnemyView", "int"), var("EnemyKindOf", "object:/Script/Engine.Actor", "map", value_type="int"), var("EnemyModeOf", "object:/Script/Engine.Actor", "map", value_type="int"), var("FolPage", "name", default="Followers"), var("EnemyRowN", "int"), var("EnemyBest", "object:/Script/Engine.Actor"), var("EnemyBestD", "float"), var("EnemyMade", "int"), var("EnItemTex", "object:" + E_TEX2D), var("OptFlySpeed", "float"), var("FlyOldMax", "float"), var("FlyOldBrake", "float"), var("FlyOldAccel", "float"), var("FlyInput", "object:/Script/Engine.Actor"), var("WeaponPollKeys", "name", "array"), var("LookTypes", "name", "array"), var("LookOrder", "int", "array"), var("LookOrdI", "int"), var("LookBef", "bool"), var("LookKeys1", "int64", "array"), var("LookKeys2", "int64", "array"), var("TmpInts", "int", "array"), var("MakeupDirty", "bool"), var("BoobsChanged", "bool"), var("ColorMode", "name", default="Clothes"),
                         var("ColorSlot", "int"), var("ColorRow", "name"), var("MakeupBak", "name", "map", value_type="struct:" + P_MDATA_S), var("ColorProbe", "bool"), var("ColorSlotsTmp", "struct:" + S_COLSLOTS), var("TmpMat", "object:" + E_MID_PATH), var("GameMIDTmp", "object:" + E_MID_PATH),
                         var("ColorMat", "object:/Script/CoreUObject.Object", "map", value_type="bool"),
                         var("ColorSlotsOf", "name", "map", value_type="struct:" + S_COLSLOTS),
                         var("SlotMats", "name", "map", value_type="string"), *shr.VARS,
                         # material picker (Open Mat Picker): target piece (None = not picking), its active slot, where the panel stood
                         var("MatPickTarget", "name"), var("MatPickSlot", "int"),
                         var("MatPickBack", "name"), var("MatPickBackSlot", "name"), var("MatPickBackGroup", "name"), var("MatPickScrolls", "float", "array"),
                         var("MatSlotsOf", "name", "map", value_type="struct:" + S_COLSLOTS), var("MatSlotsTmp", "struct:" + S_COLSLOTS), var("MatSlotMat", "object:/Script/Engine.MaterialInterface"), var("MatTmp", "object:/Script/Engine.MaterialInterface"), var("MatOkTmp", "bool"), var("OwnMatTmp", "object:/Script/Engine.MaterialInterface"), var("MatBaseTmp", "object:/Script/Engine.MaterialInterface"), var("MatDriftTmp", "bool"), var("MatResetAny", "bool"),
                         var("SlotColors", "name", "map", value_type=S_LINCOLOR), var("GameColorSeen", "name", "map", value_type=S_LINCOLOR), var("LegacySlotColors", "name", "map", value_type=S_LINCOLOR), var("SlotColorsPerSave", "bool"), var("SlotColorsLoaded", "bool"), var("SlotMatsLoaded", "bool"), var("SyncChanged", "bool"), var("GameColorDirty", "bool"), var("TmpNamesSync", "name", "array"), var("EyeColors", "name", "map", value_type=S_LINCOLOR), var("MakeupColors", "name", "map", value_type=S_LINCOLOR), var("OutfitSlotColors", "name", "map", value_type=S_LINCOLOR), var("OutfitIdCache", "string", "array"), var("OutfitIdCount", "string", "map", value_type="int"), var("OidBefore", "string", "array"), var("OidMap", "string", "map", value_type="string"), var("OidNames", "string", "map", value_type="string"), var("OidCols", "string", "map", value_type=S_LINCOLOR), var("OidMats", "string", "map", value_type="string"), var("OidKeys", "string", "array"), var("OidNameKeys", "name", "array"), var("OidNews", "string", "array"), var("OidKey", "string"), var("OidStr", "string"), var("OidOut", "string"), var("OidTo", "int"), var("OidColor", S_LINCOLOR),
                         var("BodyBreast", "float"), var("BodyWaist", "float"), var("TmpNames2", "name", "array"), var("TmpNamesGC", "name", "array"), var("TmpNames4", "name", "array"), var("TmpName2", "name"), var("TmpName3", "name"), var("TmpBool", "bool"), var("TmpWorn", "bool"),
                         var("TmpColor", S_LINCOLOR), var("TmpColors", "name", "map", value_type=S_LINCOLOR), var("TmpColors2", "name", "map", value_type=S_LINCOLOR), var("TmpFColors2", "name", "map", value_type=S_LINCOLOR),
                         var("LooksSave", "object:" + SG_LOOKS),
                         var("ShTokK", "int", "array"), var("ShTokS", "string", "array"), var("ShTokN", "float", "array"), var("ShTokP", "int", "array"),
                         var("ShSegs", "string", "array"), var("ShPieces", "string", "array"), var("ShInStr", "bool"), var("ShLastSeg", "bool"), var("ShPieceOff", "int"), var("ShPieceVal", "int"), var("ShCur", "int"), var("ShStrPos", "int"), var("ShBuf", "string"), var("ShEsc", "bool"), var("ShSkip", "int"),
                         var("ShOk", "bool"), var("ShErr", "string"), var("ShErrPos", "int"), var("ShPos", "int"), var("ShOut", "string", "array"), var("ShT0", "float"), var("ShRS", "string"), var("ShRN", "float"), var("ShRB", "bool"), *sbp.field_vars(), *sbp.DOCUMENT_VARS, var("TmpLook", "struct:" + S_LOOK), var("ContextLook", "int"), var("LookIcons", "int", "map", value_type="object:" + E_TEX2D),
                         var("PhotoRT", "object:/Script/Engine.TextureRenderTarget2D"), var("PhotoKind", "name"), var("PhotoView", "bool"), var("PhotoKeep", "bool"), var("PhotoFace", "bool"),
                         *SHOT_VARS, var("WeaponIcons", "name", "map", value_type="object:" + E_TEX2D), var("PhotoWeapon", "name"), var("PhotoSkin", "name"), var("PhotoModel", "name"), var("IconWeaponActor", "object:/Script/Engine.Actor"), var("PhotoOnly", "object:/Script/Engine.Actor"), var("PhotoDir", "string"), var("PhotoFile", "string"), var("ScrollMult", "float", default="4.0"), var("TileScale", "float", default="1.0"), var("OptScroll", "float"), var("OptScale", "float"),
                         var("Presets", "object:" + P_PRESET_SAVE), 
                         var("TickCount", "int"), var("TabP0", "float"), var("LogSave", "object:" + SG_LOG), var("IconFrames", "int"), var("IconActor", "object:/Script/Engine.SceneCapture2D"), var("IconNumber", "int"),
                         var("Unlimited", "bool"), var("LeftFree", "int", default="1"), var("ViewShift", "float"), var("SettingsSaveTimer", "float"), var("CamMod", "object:" + M + "/CM_AltUICam"), var("CamFov", "float", default="0.8"), var("CamDist", "float", default="1.0"), var("PlayDist", "float", default="1.0"), var("PlayCamJodi", "object:" + P_JODI), var("PlayCamBase", "float"), var("PlayHeight", "float"), var("PlayTilt", "float"), var("PlayCamBaseOff", "struct:/Script/CoreUObject.Vector"), var("PlayWheelMode", "int"), var("PlayHWidget", "object:/Script/UMG.UserWidget"), var("PlayHInput", "object:/Script/Engine.Actor"), var("CamHeight", "float"), var("CamRightHeight", "bool"), var("OptFov", "float"), var("OptDist", "float"), var("OptHeight", "float"), var("DistSaveTimer", "float"), var("IconLight", "object:/Script/Engine.SpotLight"), var("LightOn", "bool"), var("LightColor", S_LINCOLOR, default=LIGHT_COLOR), var("LightPower", "float", default="0.5"), var("LightKeep", "bool"), var("LightActor", "object:" + M + "/BP_AltUILight"), var("LightShown", "bool"), var("LightMenuOpen", "bool"), var("UndoStack", "struct:" + S_SNAP, "array"), var("RedoStack", "struct:" + S_SNAP, "array"), var("TmpSnap", "struct:" + S_SNAP), var("TmpSnap2", "struct:" + S_SNAP), var("PresetIcons", "int", "map", value_type="object:" + E_TEX2D), var("TmpPreset", "struct:" + P_PRESET_S), var("ContextPreset", "int"), var("TmpIcons", "object:" + E_TEX2D, "array"),
                         # content view (View content): open index per tab (-1 = closed), the rendered snapshot + title, tile origin for "Show in tab", highlight/scroll target
                         var("ViewOutfit", "int", default="-1"), var("ViewLook", "int", default="-1"), var("ViewPreset", "int", default="-1"), var("ViewSnap", "struct:" + S_SNAP), var("ViewTitle", "string"),
                         var("ContextSlot", "name"), var("OpenPage", "name"), var("ModEntry", "name"), var("ReactEntry", "name"), var("ModPageKeys", "name", "array"), var("ModEntrySwap", "name"), var("TrOpts", "text", "array"), var("TrField", "struct:" + mu.FIELD_STRUCT), var("TrEntry", "struct:" + mu.ENTRY_STRUCT), var("ModActor", "object:/Script/Engine.Actor"), var("KeyCapture", "object:/Script/UMG.UserWidget"), var("SwallowUp", "bool"), var("KeyWaitMouse", "bool"), var("KeyWaitArmed", "bool"), var("ModScanned", "bool"), var("ModEntryKeys", "name", "array"), var("ModEntries", "name", "map", value_type="struct:" + mu.ENTRY_STRUCT), var("ModFields", "name", "map", value_type="struct:" + mu.LIST_STRUCT), var("ModFieldsTmp", "struct:" + mu.FIELD_STRUCT, "array"), var("ModPosTmp", "int"), var("ModTab", "name", "map", value_type="name"), var("ModFolded", "name", "map", value_type="bool"),   # mod tabs (internal design notes): saved
                         var("ModTabKeys", "name", "array"), var("ModTabLabels", "text", "array"), var("ModTabActive", "name"), var("ModTabLabelOf", "name", "map", value_type="text"), var("ModSecMin", "name", "map", value_type="float"),
                         var("ModFieldTab", "name", "array"), var("ModFieldSec", "name", "array"), var("ModSecFilled", "name", "array"), var("ModLTab", "name"), var("ModLSec", "name"), var("ModLTabN", "int"), var("ModLHdrN", "int"),
                         var("ModShow", "int", "array"), var("ModShowPre", "bool", "array"), var("ModShowFold", "int", "array"), var("ModShowSec", "name", "array"), var("ModShowArea", "name", "array"),
                         # 2026-11-26 fixed head and search of a mod page (internal design notes); nothing of it is saved
                         var("ModShowFixed", "bool", "array"), var("ModShowTab", "name", "array"), var("ModSearchText", "string"), var("ModSearching", "bool"), var("ModSearchWords", "string", "array"),
                         var("ModHasSearch", "bool"), var("ModSearchHint", "text"), var("ModPinAt", "int", default="-1"), var("ModPinGap", "bool"), var("ModTabsFixed", "bool"), var("ModHit", "bool", "array"),
                         var("ModHitTabs", "name", "array"), var("ModHitSecs", "name", "array"), var("ModSecHit", "name", "array"), var("ModHitTmp", "bool"), var("ModNoHits", "bool"), var("ModCurTabId", "name"), var("ModFieldCount", "name", "map", value_type="int"), var("MfCount", "int"),
                         # 2026-12-14 Picture fields and the figure row (internal design notes); nothing of it is saved
                         var("ModFigure", "string"), var("ModFigIds", "string", "array"), var("ModFigNames", "string", "array"), var("ModPicFiles", "string", "array"),
                         var("ModWSkinKeys", "name", "array"), var("ModNeedsActor", "bool"),
                         var("WeaponOrigIcon", "name", "map", value_type="object:" + E_TEX2D), var("ExtraItemRows", "name", "array"), var("OrigIconTmp", "object:" + E_TEX2D),   # 2026-12-23 own "Original" tile picture (Weapon Orig Icon)   # 2026-12-23 WeaponSkin fields (Mod Pic Chosen) / a page that needs the mod's actor
                         var("ModPicDirs", "name", "map", value_type="string"), var("ModPicSizes", "name", "map", value_type="struct:/Script/CoreUObject.Vector2D"), var("ModPicTmp", "object:/Script/Engine.Texture"), var("ModPicName", "string"),
                         var("OutfitSC", "name", "map", value_type=S_LINCOLOR), var("OutfitSM", "name", "map", value_type="string"), var("OutfitPieces", "name", "array"), var("OutfitKeyTmp", "string"), var("ClickKind", "name"), var("LookCatKeep", "name"), var("HighlightItem", "name"), var("KeepHighlight", "bool"), var("ScrollWidget", "object:" + E_WIDGET),   # TmpSection (W_ContentSection) lives in the augment: the widget class exists only after 40_widgets
                         var("TmpFColors", "name", "map", value_type=S_COLOR),
                         var("TmpOutfit", "struct:" + P_OUTFIT_S),   # Move Outfit In Array
                         var("OutfitKeyMap", "string", "map", value_type="string"), var("MigKeys", "string", "array"), var("MigNews", "string", "array"), var("MigNames", "name", "array"), var("TmpLinColor", S_LINCOLOR),   # Migrate Outfit Keys
                         var("BodyMods", "name", "array"), var("BodyCaptions", "name", "map", value_type="text"), var("StandardMesh", "object:" + E_SKELMESH),
                         var("BodyMesh", "object:" + E_SKELMESH), var("CurrentBody", "name"), var("BodyVariant", "name"),
                         var("WearQueue", "name", "array"), var("WearWait", "int"), var("PendingSnap", "struct:" + S_SNAP), var("SnapPending", "bool"), var("PendingMissing", "string", "array"), var("PendingUnowned", "string", "array"), var("NoticeLines", "string", "array"),
                         var("NextSnap", "struct:" + S_SNAP), var("NextPending", "bool"),
                         var("BodyScales", "name", "map", value_type="struct:" + S_FLOATS), var("BodyDefaults", "struct:" + S_BODYSCALE), *[var("Body" + k, "float", default=repr(d)) for k, d in zip(bg.GAZE_MEMBERS, lookat.GAZE_DEFAULT_DEG)],   # Jodi's body's gaze angles (Apply Body Gaze; the look-at driver, ragdoll copies)
                         var("ScaleActive", "bool"), var("FaceShapeVersion", "int"), var("FaceLidRows", "name", "map", value_type="struct:" + fm.STRUCT_PATH), var("FaceShapeOk", "bool"), var("FsRow", "struct:" + fm.STRUCT_PATH),
                         var("FsNoValues", "name", "map", value_type="float"), var("FsNoRows", "name", "map", value_type="struct:" + fm.STRUCT_PATH), var("FsTmpRows", "name", "map", value_type="struct:" + fm.STRUCT_PATH),   # face shape (face_shape.py): the chip's Face_Morphs; FsNo* stay empty; FsTmpRows: Load Face Morphs Rows builds its result there
                         var("FsMoveL", "struct:/Script/CoreUObject.Vector"), var("FsMoveR", "struct:/Script/CoreUObject.Vector"), var("FsGrowL", "float"), var("FsGrowR", "float"), var("FsRollL", "float"), var("FsRollR", "float"), var("FsCloseL", "float"), var("FsCloseR", "float"),
                         var("BodySupportShown", "bool"), var("BodySupportShownBody", "name"), var("FaceShapeShown", "bool"), var("FaceShapeShownVersion", "int"), var("LastPostProcess", "object:/Script/Engine.AnimInstance"), var("BodyPhysTimer", "float"), var("PhysApplied", "bool"), var("JiggleApplied", "bool"),
                         var("BodyScaleVals", "float", "array"), var("TmpFloats", "float", "array"), var("PadFloats", "float", "array"), var("LastHeight", "float", default="1.0"),
                         var("Lang", "int"), var("LangChoice", "int"), var("Strings", "name", "map", value_type="text"),
                         var("PanToSlot", "bool"), var("FreeNoCollide", "bool"), var("FreeNoLimit", "bool"), var("PlayWheelZoom", "bool"), var("TiltPanelOff", "bool"), var("OfficeJump", "bool"), var("FootIKOn", "bool"), var("FootContactOn", "bool"), var("GazeOn", "bool"), var("GazeValues", "name", "map", value_type="float"), var("ClothFitOn", "bool"), var("ClothFitApplied", "bool"), var("NoNotices", "bool"), var("TvAlways", "bool"), var("RagMarkersOff", "bool"), var("RingsOff", "bool"), var("AllowNude", "bool"), var("FocusOn", "bool"), var("FocusZ", "float"), var("FocusZoom", "float", default="1.0"), var("TmpFloat", "float"),
                         var("CamMode", "int"), var("FreeCam", "object:/Script/Engine.CameraActor"), var("CamInput", "object:" + E_ACTOR), var("FreeCtrlRot", "struct:/Script/CoreUObject.Rotator"), var("JodiDrag", "bool"), var("JodiDragRight", "bool"), var("JodiDragZ0", "float"), var("JodiMeshRot", "struct:/Script/CoreUObject.Rotator"), var("FreeYaw", "float"), var("FreePitch", "float"), var("FreeSpeed", "float", default="200.0"),
                         var("ThemeVersion", "int"), var("ToggleKey", "name", default="B"), var("BgAlpha", "float", default=str(BG_ALPHA)), var("TileAlpha", "float", default=str(TILE_ALPHA)), var("BgImgAlpha", "float", default="1.0"), var("ThemeKey", "name")]
                        + [var("Theme" + k, S_LINCOLOR) for k, _, _ in THEME] + [var(n, S_LINCOLOR) for n in DERIVED_NAMES]
                        + [var("SkinOil", "float", default="-1.0"), var("OilGameTarget", "float", default="-1.0")]   # oiled skin: -1 = the game decides / never stepped in
                        + [var("Mutation", "struct:" + mutn.S_MUT), var("MutSkinRT", "object:/Script/Engine.TextureRenderTarget2D"),   # mutation look (mutation.py)
                           var("MutTmpRT", "object:/Script/Engine.TextureRenderTarget2D"), var("MutDragging", "bool"), var("MutEyesWas", "bool"),
                           var("MutTexD", "object:/Script/Engine.Texture"), var("MutTexN", "object:/Script/Engine.Texture"), var("MutTexE", "object:/Script/Engine.Texture"), var("MutEyeMat", "object:/Script/Engine.MaterialInterface"),
                           var("MutStoryMat", "object:/Script/Engine.MaterialInterface"), var("MutStoryMID", "object:/Script/Engine.MaterialInstanceDynamic"),
                           var("MutGlowComp", "object:/Script/Engine.SkeletalMeshComponent"), var("MutOrig", "object:/Script/Engine.MaterialInstanceDynamic", "map", value_type="struct:" + mutn.S_ORIG), var("MutBase", "struct:" + mutn.S_ORIG), var("MutHasBase", "bool"), var("MutColorOn", "bool"), var("MutGlowTmp", "object:/Script/Engine.SkeletalMeshComponent")]
                        + [var("FaceValues", "name", "map", value_type="float"),var("FaceGroup", "name", default=fc.GROUPS[0]), var("OptionsCat", "name", default="General"), var("ActCat", "name", default="All"), var("ActSearchText", "string"), var("KodexSel", "name", default=KODEX_DEFAULT), var("InvGroup", "name"), var("KodexAll", "bool"), var("InvCatalog", "bool"), var("InvNoAutoEquip", "bool"), var("InvAutoNoStory", "bool"),var("AutoItems", "name", "map", value_type="int"), var("AutoGuns", "name", "map", value_type="struct:" + S_AUTOGUN), var("InvFoldBag", "bool"), var("InvFoldBox", "bool"), var("InvFoldCat", "bool"), var("InvMax", "name"), var("FolFoldBag", "bool"), var("FolFoldBox", "bool"), var("FolFoldRows", "name", "array"), var("FolShow", "int"), var("RagKey", "name", default="G"), var("RagLookDrag", "bool"), var("RagMouseX", "float"), var("RagMouseY", "float"), var("RagMidLook", "bool"), var("RagMidX", "float"), var("RagMidY", "float"), var("RagZombie", "object:" + E_ACTOR), var("RagZombieIdx", "int"), var("RagAttached", "object:" + E_ACTOR, "array"), var("RagSockTmp", "name"), var("RagNameTmp", "string"), var("RagPartsTmp", "struct:/Game/Mod/AltUI/S_RagPart", "array"), var("KodexRows", "name", "array"), var("KodexOpen", "int", default="-1"), var("KodexNotes", "string", "array"), var("KodexParts", "string", "array"), var("KodexLocks", "object:" + P_PWCOMP, "array"), var("KodexLockDist", "float", "array"), var("KodexShown", "int", "array"), var("KodexIdx", "int"), var("KodexDistTmp", "float"), var("RagClick", "bool"), var("RagGrab", "bool"), var("RagGrabDist", "float"), var("RagHandle", "object:/Script/Engine.PhysicsHandleComponent"), var("Ragdolls", "object:/Game/Mod/AltUI/BP_AltUIRagdoll", "array"), var("RagPose", "struct:/Script/Engine.PoseSnapshot"), var("RagWaitN", "int"), var("RagWaitCount", "int"), var("RagWaitSame", "int"), var("RagCnt", "int"), var("RagNextName", "string"), var("RagLoop", "object:/Game/Mod/AltUI/BP_AltUIRagdoll", "array"), var("RagCounter", "int"), var("RagMove", "bool"), var("RagRotate", "bool"), var("RagTurn", "bool"), var("RagLimb", "bool"), var("RagCurl", "bool"), var("RagCurlFinger", "int"), var("RagCurlStart", "float"), var("RagCurlPos0", "struct:/Script/CoreUObject.Vector2D"), var("RagCurlDir", "struct:/Script/CoreUObject.Vector2D"), var("RagEye", "bool"), var("RagEyeWhich", "int"), var("RagLooks", "object:/Game/Mod/AltUI/BP_AltUIRagdoll", "map", value_type="struct:" + S_SNAP), var("RagSave", "object:" + SG_RAG), var("RagJodiSnap", "struct:" + S_SNAP), var("RagLoadQueue", "struct:" + S_RAGFIG, "array"), var("RagLoadIdx", "int"), var("RagLoading", "bool"), var("RagFigTmp", "struct:" + S_RAGFIG, "array"), var("RagFound", "int"), var("RagLevel", "string"), var("RagReactivate", "bool"), var("RagMoveActor", "object:/Game/Mod/AltUI/BP_AltUIRagdoll"), var("RagGrabActor", "object:/Game/Mod/AltUI/BP_AltUIRagdoll"), var("RagGrabBone", "name"), var("RagPickActor", "object:/Game/Mod/AltUI/BP_AltUIRagdoll"), var("RagPickBone", "name"), var("RagPickPoint", "struct:/Script/CoreUObject.Vector"), var("RagMoveZ", "float"), var("RagMoveOffset", "struct:/Script/CoreUObject.Vector"), var("HiddenTabs", "name", "array"), var("TabOrder", "name", "array"), var("TabEff", "name", "array"), var("TabBar", "name", "array"), var("TabDefaults", "name", "array"), var("TabAt", "int"), var("TabFirst", "name"), var("TabStyle", "int"), var("TabIconRight", "bool"), var("TabOneRow", "bool"), var("BgImage", "string"), var("BgFit", "int"), var("BgHAlign", "int", default="1"), var("BgVAlign", "int", default="1"), var("BtnImage", "string"), var("BgHue", "float"), var("BgSepia", "float"), var("BgInvert", "bool"), var("ImgThumbs", "bool"), var("ObjLoadIcons", "bool"), var("BtnHue", "float"), var("BtnSepia", "float"), var("BtnInvert", "bool"), var("ButtonOn", "bool"), var("ButtonBrush", "struct:/Script/SlateCore.SlateBrush"), var("QuickKey", "name", default="4"), var("QuickItems", "string", "array"), var("KeyBindKeys", "name", "array"), var("KeyBindItems", "string", "array"),   # own keys: key display name -> quick menu item
                          var("BindCapture", "string"), var("BindHint", "text"), var("KbLoop", "string", "array"), var("QuickOpen", "bool"), var("QuickShown", "string", "array"), var("QuickMarked", "int", default="-1"), var("QOk", "bool"), var("QIdx", "int"), var("QOutfitIdx", "string", "map", value_type="int"), var("TileKeys", "name", "array"), *vl.state_vars("Ofl"), *vl.state_vars("Clo"), *vl.state_vars("Qa"), var("QaItems", "string", "array"), var("QPaks", "name", "array"), var("ContextQuick", "string"), var("CamClosePanel", "bool"), var("QaTint", "bool", "array"), var("QaHeads", "string", "array"), var("QcItems", "string", "array"), var("QcCat", "name", "array"), var("QcCap", "string", "array"), var("QcCurCat", "name"), var("QcCurHead", "string"), var("ActCats", "name", "array"), var("ActCatHead", "name", "map", value_type="string"), var("ActCatN", "name", "map", value_type="int"), var("ActHitN", "name", "map", value_type="int"), var("ActPrev", "name"), var("ActModHead", "bool"), var("ActHits", "int"), var("ActAnchorKey", "name", "map", value_type="string"), var("ActAnchorOff", "name", "map", value_type="float"), var("ActAnchorTmp", "string"), var("CloItems", T_ITEM, "array"), var("CloFavIdx", "int", "array"), var("PerfT", "float"), var("PerfFrameT", "float"), var("LstT0", "float"), var("LstOn", "bool"), var("LstTrace", "string"), var("LstW0", "float"), var("LstW1", "float"), var("LstGc", "bool"), var("LstTk0", "float", default="-1.0"), var("LstF0", "int64"), var("LstF1", "int64"), var("PerfAccT", "float"), var("PerfAcc", "string", "map", value_type="float"), var("PerfMs", "float"), var("QStr", "string"), var("QTex", "object:" + E_TEX2D), var("QNames", "name", "array"), var("QLoop", "name", "array"), var("QItemsLoop", "string", "array"), var("QRowFields", "struct:" + mu.FIELD_STRUCT, "array"), var("QModOk", "bool"), var("QModCaption", "string"), var("SnapUnder", "name", "array"), var("QRun", "string"), var("QStr2", "string"), var("QuickCapture", "bool"), var("QuickKeyHint", "text"),
                         var("ModActions", "name", "map", value_type="struct:" + mu.ACTION_STRUCT), var("ModActionKeys", "name", "array"), var("ModEnemiesScanned", "bool"), var("ModFilesEnemies", "name", "array"), var("ModEnemyKeys", "name", "array"), var("ModEnemyOrd", "int", "array"), var("ModEnemyK1", "int64", "array"), var("ModEnemyK2", "int64", "array"), var("ModEnemies", "name", "map", value_type="struct:" + mu.ENEMY_STRUCT), var("ModEnemyNames", "name", "map", value_type="string"), var("ModEnemyIcon", "name", "map", value_type="object:" + E_TEX2D), var("ModEnemyOk", "name", "map", value_type="bool"), var("ModEnemyName", "string"), var("ModVehiclesScanned", "bool"), var("ModFilesVehicles", "name", "array"), var("ModVehicleKeys", "name", "array"), var("ModVehicleOrd", "int", "array"), var("ModVehicleK1", "int64", "array"), var("ModVehicleK2", "int64", "array"), var("ModVehicles", "name", "map", value_type="struct:" + mu.VEHICLE_STRUCT), var("ModVehicleNames", "name", "map", value_type="string"), var("ModVehicleIcon", "name", "map", value_type="object:" + E_TEX2D), var("ModVehicleSpacing", "name", "map", value_type="float"), var("ModVehicleOk", "name", "map", value_type="bool"), var("ModVehicleName", "string"), var("JodiVehicle", "object:/Script/Engine.Actor"), var("JodiVehicleKey", "name"), var("VehLastKey", "name"), var("VehBound", "bool"), var("VehKeyTmp", "name"), var("VehActors", "name", "map", value_type="object:/Script/Engine.Actor"), var("VehKeys", "name", "map", value_type="name"), var("VehSince", "name", "map", value_type="float"), var("VehOnFoot", "name", "array"), var("FolBringAt", "name", "map", value_type="struct:/Script/CoreUObject.Transform"), var("VehFollowing", "name", "array"), var("VehIds", "name", "array"), var("VehFlowOn", "bool"), var("VehN", "int"), var("VehA", "float"), var("VehFormNeed", "bool"), var("VehFighting", "name", "array"), var("VehFightAt", "name", "map", value_type="float"), var("VehThreat", "bool"), var("VehChoiceTmp", "name"), var("VehTarget", "object:/Script/Engine.Actor"), var("QFields", "struct:" + mu.FIELD_STRUCT, "array"),
                         # mod presets (internal design notes): saves per pak, shipped rows "<pak>|<row>" in Order, the tiles
                         # of the shown page ("ship:<row>" or "<Id>"), photos "<pak>|<Id>"; MP* = the page's pak / row / save and scratch
                         var("ModPresetSaves", "name", "map", value_type="object:" + mu.SG_MODPRESETS), var("ModShipped", "name", "map", value_type="struct:" + mu.PRESET_STRUCT),
                         var("ModShippedKeys", "name", "array"), var("ModPresetTiles", "string", "array"), var("ModPresetIcons", "string", "map", value_type="object:" + E_TEX2D),
                         var("ContextModPreset", "int"), var("TmpModPreset", "struct:" + mu.S_MODPRESET), var("MPSave", "object:" + mu.SG_MODPRESETS), var("MPPak", "name"), var("MPRow", "name"),
                         var("MPFields", "struct:" + mu.FIELD_STRUCT, "array"), var("MPValues", "name", "map", value_type="float"), var("MPColors", "name", "map", value_type=S_LINCOLOR),
                         var("MPTexts", "name", "map", value_type="string"), var("ModPresetsFolded", "bool"), var("MPHiddenN", "int"), var("MPKeep", "name", "array"), var("MPKeys", "name", "array"), var("MPType", "name"), var("MPNum", "float"), var("MPStr", "string"), var("MPHdrTab", "text"), var("MPHdrSub", "text"), var("MPLoad", "object:" + mu.SG_MODPRESETS), var("MPRunEntry", "name"), var("MPRunShip", "name"), var("MPRunActor", "object:/Script/Engine.Actor"), var("MPItemShip", "name"), var("MPPresetsTmp", "struct:" + mu.S_MODPRESET, "array"), var("MPIdx", "int"), var("MPOwn", "bool"), var("MPHas", "bool"), var("MPShipN", "int"), var("MPShipTo", "int"), var("MPFrom", "int"), var("MPItemPre", "string"), var("MPOffTmp", "name", "array"), var("MPPhotoStem", "string"), var("ViewMPTile", "int", default="-1"),
                         var("QModCls", "softclass:/Script/Engine.Actor"), var("QModKey", "name"), var("QModToggle", "bool"), var("QModIcon", "softobject:/Script/Engine.Texture2D"),
                           var("FacesSave", "object:" + fc.SG_FACES),
                           var("BodyPresetSave", "object:" + bp.SG_BODYPRESETS), var("BodyPresetTiles", "int", "array"),
                           var("BodyPresetIcons", "int", "map", value_type="object:" + E_TEX2D), var("ContextBodyPreset", "int"),
                           var("TmpBodyPreset", "struct:" + bp.S_BODYPRESET), var("BodyPresetsFolded", "bool"),
                           var("BPIdx", "int"), var("BPOk", "bool"), var("BPCaption", "string"), var("BPLive", "bool"), var("ContextFace", "int"), var("FaceIcons", "int", "map", value_type="object:" + E_TEX2D), var("TmpFace", "struct:" + fc.S_FACE),
                           var("FaceDirty", "bool"), var("FaceAdd", "bool"), var("PresetColors", "int", "map", value_type="struct:" + S_PRESETCOL)],   # FaceAdd: expressions added up instead of blended (default off = blended)
              functions=[f_init_slot_groups(), f_order_slots(), f_sort_key(), f_display_name(), f_scan_mod_items(), f_mod_scan_sig(), f_mod_mesh_count(), f_mod_origins(), f_save_mod_scan(), f_mod_file_index(), f_catalog_begin(), f_catalog_rows(), f_catalog_after_rows(), f_catalog_slot(), f_catalog_end(), f_catalog_finish(), f_build_catalog(), f_ensure_catalog(), f_catalog_tick(),
                         f_items_for_slot(), f_slot_count(), f_filtered_counts(), f_cut_caption(), f_chip_caption(), f_item_slot(), f_is_worn(), f_is_owned(), f_worn_in_slot(),
                         f_shown_owned(), f_refresh_state(), f_build_conflicts(), f_pair_in(), f_conflicts_with(), f_is_freed(), f_set_freed(), f_conflicting_slots(), f_conflicting_worn_slots(), f_keep_in_slot()] + ms.functions() + sm.core_functions() + ki.functions() + [f_save_worn(), f_wear(), f_take_off(), f_debug_status(), f_find_item(), f_is_favorite(), f_filtered_items(),
                         f_groups_of_slot(), f_group_caption_default(), f_group_caption(), f_scan_mod_groups(), f_index_mod_group_pairs(), f_build_mod_aliases(), f_build_group_aliases(), f_group_alias(), f_mod_alias(), f_item_tip(), f_load_settings(), f_save_settings(), f_default_name(), f_origin_mod(), f_row_mod(), f_item_mod(), f_hair_mod(), f_look_mod(), f_pose_mod(), f_context_mod(), f_mod_caption(), f_name_key(), f_custom_name(), f_shown_name(), f_set_custom_name(), f_load_names(), f_save_names(), f_toggle_favorite(), f_is_item_hidden(), f_toggle_item_hidden(), f_t(), f_detect_language(), f_init_strings(),
                         f_reset_theme(), f_theme_color(), f_set_theme_color(), f_layout_fraction(), f_free_cam_dir(), f_free_cam_keys(), f_free_cam_clamp()] + UI_SIGNATURES),
]
assets.append(datatable(KEEP_TABLE, P_ITEM_S, rows={KEEP_ROW: {"HyperBoxGroup": "None", "Price": 0, "ActorClass": MGR + ".BP_AltUIManager_C"}}))   # Keep Loaded
write(os.path.join(os.path.dirname(__file__), "..", "30_manager.json"), assets)
