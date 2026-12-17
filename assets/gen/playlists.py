"""Playlists of poses and of TV videos (internal design notes).

Named lists like the clothes drawers (gen_manager_ui.py, f_load_drawers ...), kept in Saved/SaveGames/AltUI_Playlists.sav
(SG_Playlists): PoseLists (S_Playlist, Items = AnimationTable rows) and VideoLists (S_VideoPlaylist, Items = file names of
Videos/TV), each entry in playing order, one NextId for both kinds. An entry whose mod / file is gone stays in its list; it is
not shown and skipped when playing.

Both kinds get the same list functions from one factory (list_fns): prefix "Pl" for poses, "Vl" for videos -
  <P> Index(id) -> index, <P> Name Taken(name) -> yes, <P> Next Name() -> name, <P> New(item) -> id, <P> Toggle Item(id, item),
  <P> Rename(id, name), <P> Move(id, delta), <P> Delete(id), <P> Move Item(id, item, delta), <P> Items(id) -> items.
Every writing one saves and ends in "<P> Changed"(id), which lets the open page follow."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from bpdsl import *
from gen_manager import SG_PLAYLISTS, PLAYLISTS_SLOT, S_PLAYLIST, S_VPLAYLIST, M

KINDS = {"Pl": (S_PLAYLIST, "PoseLists", "name"), "Vl": (S_VPLAYLIST, "VideoLists", "string")}   # prefix -> struct, SG member, item type

VARS = [var("PlaylistSave", "object:" + SG_PLAYLISTS)]
for _p, (_s, _m, _t) in KINDS.items():
    VARS += [var(_p + "Idx", "int"), var(_p + "N", "int"), var(_p + "Taken", "bool"), var(_p + "NewId", "int"), var(_p + "ItemsTmp", _t, "array"), var(_p + "At", "int"),
             var(_p + "MenuId", "int"), var(_p + "Tabs", "int", "map", value_type="object:" + M + "/W_SlotTab")]   # the playlist a sidebar menu is for; id -> sidebar entry (rename)
# Poses page: PlOn = a playlist is the chosen sidebar entry (PoseCat "Pl:<id>"), PoseShow = the rows Rebuild Poses walks (all rows, or
# the playlist's in its order); TV page: the list shown (0 = all videos) and the file a video menu is for
# playing a pose playlist: ListPlayId (0 = none), the place of the running entry, seconds it has run; ListPlayBusy = the playlist itself
# is changing poses right now (Stop Pose then does not end it)
VARS += [var("ListPlayId", "int"), var("ListPlayIdx", "int"), var("ListPlayTime", "float"), var("ListPlayBusy", "bool"), var("ListPlayRow", "name"), var("ListPlayAt", "int")]
PLAYLIST_SECS = 60.0; SECS_MIN, SECS_MAX, SECS_STEP = 10.0, 600.0, 5.0   # "Change after": default and the slider's range
W_LSLIDER = M + "/W_LinkSlider"
# TV: TvAllVideos = the TV's whole file list (the TV itself holds only the active playlist's files then), TvTimes = file -> the place
# it was left at, TvActiveList = the playlist the TV runs through (0 = all videos), TvListActor = the TV all this belongs to,
# TvRowFiles = the files of the rows shown, TvCurFile = the file playing
TS = "struct:/Script/CoreUObject.Timespan"
SKIPS = (-60, -20, 20, 60)   # the TV's skip links, seconds
REPEAT_LEAD = 0.35   # "Repeat title": this many seconds before a video's end it is sent back to its start
VOL_MAX = 200.0   # the volume slider's top, percent: 100 = as the game plays it (found quiet in the play test 2026-11-22)
E_MEDIAPLAYER = "/Script/MediaAssets.MediaPlayer"; E_SYNTH = "/Script/AudioMixer.SynthComponent"   # MediaSoundComponent is a SynthComponent
VARS += [var("TvLogIdx", "int"),   # TVLOG: the current video last seen
         var("TvLastIdx", "int"), var("TvLastTime", "float"), var("TvLastDur", "float"), var("TvForcePending", "bool"), var("TvForceIdx", "int"),   # Tv End Tick: the playing video as the last frame saw it (Dur 0 = do not judge)
         var("TvAllVideos", "string", "array"), var("TvTimes", "string", "map", value_type=TS), var("TvActiveList", "int"), var("TvListActor", "object:/Script/Engine.Actor"),
         var("TvRowFiles", "string", "array"), var("TvCurFile", "string"), var("TvNewVideos", "string", "array"), var("TvKeepFile", "string"), var("TvIdTmp", "int"), var("TvCntTmp", "int")]
VARS += [var("PlOn", "bool"), var("PoseShow", "name", "array"), var("PlKeyTmp", "name"), var("PlRestored", "bool"), var("TvShownList", "int"), var("TvContextFile", "string")]


def sname(struct): return struct.rsplit("/", 1)[-1]


def pl_arr(g, p, member):
    """PlaylistSave.<member> as a pin (after Load Playlists)."""
    g.get(p + "s", "PlaylistSave"); g.get(p, member, cls=SG_PLAYLISTS); g.link(p + "s.PlaylistSave", p + ".self"); return "@%s.%s" % (p, member)


def id_of(g, p, str_pin, chop=3):
    """The int after the prefix of a slot / action name ("Pl:<id>", "T:<id>")."""
    g.call(p + "r", K_STR, "RightChop", inp={"SourceString": str_pin, "Count": str(chop)}); g.call(p, K_STR, "Conv_StringToInt", inp={"InString": "@%sr.ReturnValue" % p})
    return "@%s.ReturnValue" % p


def f_load_playlists():
    """PlaylistSave from AltUI_Playlists.sav once (a new one when there is none)."""
    g = G(); g.get("gs", "PlaylistSave"); g.call("v", K_SYS, "IsValid", inp={"Object": "@gs.PlaylistSave"}); g.branch("bv", "@v.ReturnValue")
    g.call("ex", K_GS, "DoesSaveGameExist", inp={"SlotName": PLAYLISTS_SLOT, "UserIndex": "0"}); g.branch("be", "@ex.ReturnValue")
    g.call("ld", K_GS, "LoadGameFromSlot", inp={"SlotName": PLAYLISTS_SLOT, "UserIndex": "0"}); g.cast("cl", SG_PLAYLISTS, "@ld.ReturnValue"); g.set("s1", "PlaylistSave", inp={"PlaylistSave": "@cl.AsSG_Playlists"})
    g.get("gs2", "PlaylistSave"); g.call("v2", K_SYS, "IsValid", inp={"Object": "@gs2.PlaylistSave"}); g.branch("bv2", "@v2.ReturnValue")
    g.call("cr", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_PLAYLISTS}); g.cast("cc", SG_PLAYLISTS, "@cr.ReturnValue"); g.set("s2", "PlaylistSave", inp={"PlaylistSave": "@cc.AsSG_Playlists"})
    g.chain("entry", "bv"); g.chain("bv:else", "ex", "be", "ld", "s1", "bv2"); g.chain("be:else", "cr", "s2"); g.chain("bv2:else", "cr")
    return fn("Load Playlists", graph=g)


def f_save_playlists():
    g = G(); g.get("gs", "PlaylistSave"); g.call("sv", K_GS, "SaveGameToSlot", inp={"SaveGameObject": "@gs.PlaylistSave", "SlotName": PLAYLISTS_SLOT, "UserIndex": "0"})
    g.chain("entry", "sv"); return fn("Save Playlists", graph=g)


def list_fns(P, ts):
    """The list functions of one kind (see the module text). ts: gen_manager_ui's string helper."""
    S, member, item_t = KINDS[P]; SN = sname(S)
    arr = lambda g, p: pl_arr(g, p, member)
    v = lambda k: P + k   # this kind's tmp variable

    def f_index():
        """The place of playlist `id` in the save's array, -1 if there is none."""
        g = G(); g.n("ld", "call_self", function="Load Playlists"); g.set("s0", v("Idx"), inp={v("Idx"): "-1"})
        g.foreach("fe", arr(g, "ga")); g.brk("b", S, "@fe.Array Element")
        g.call("eq", K_MATH, "EqualEqual_IntInt", inp={"A": "@b.Id", "B": "@entry.id"}); g.branch("beq", "@eq.ReturnValue"); g.set("si", v("Idx"), inp={v("Idx"): "@fe.Array Index"})
        g.get("gi", v("Idx")); g.link("gi." + v("Idx"), "return.index")
        g.chain("entry", "ld", "s0", "fe"); g.chain("fe", "beq", "si"); g.chain("fe:Completed", "return")
        return fn(P + " Index", [param("id", "int")], [param("index", "int")], graph=g)

    def f_name_taken():
        g = G(); g.n("ld", "call_self", function="Load Playlists"); g.set("s0", v("Taken"), inp={v("Taken"): "false"}); g.foreach("fe", arr(g, "ga")); g.brk("b", S, "@fe.Array Element")
        g.call("eq", K_STR, "EqualEqual_StriStri", inp={"A": "@b.Name", "B": "@entry.name"}); g.branch("beq", "@eq.ReturnValue"); g.set("st", v("Taken"), inp={v("Taken"): "true"})
        g.get("gt", v("Taken")); g.link("gt." + v("Taken"), "return.yes")
        g.chain("entry", "ld", "s0", "fe"); g.chain("fe", "beq", "st"); g.chain("fe:Completed", "return")
        return fn(P + " Name Taken", [param("name", "string")], [param("yes", "bool")], graph=g)

    def f_next_name():
        """"Playlist <n>" in the panel's language, n the smallest number no playlist of this kind is named with."""
        g = G(); g.n("ld", "call_self", function="Load Playlists"); word = ts(g, "dw", "Playlist_Word"); g.call("wsp", K_STR, "Concat_StrStr", inp={"A": word, "B": " "})
        g.call("ln", K_ARR, "Array_Length", inp={"TargetArray": arr(g, "ga")}); g.call("l1", K_MATH, "Add_IntInt", inp={"A": "@ln.ReturnValue", "B": "1"})
        g.set("s0", v("N"), inp={v("N"): "0"}); g.n("fl", "macro", name="ForLoop", inp={"First Index": "1", "Last Index": "@l1.ReturnValue"})
        g.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@fl.Index"}); g.call("cand", K_STR, "Concat_StrStr", inp={"A": "@wsp.ReturnValue", "B": "@is.ReturnValue"})
        g.n("tk", "call_self", function=P + " Name Taken", inp={"name": "@cand.ReturnValue"}); g.call("ntk", K_MATH, "Not_PreBool", inp={"A": "@tk.yes"})
        g.get("gn", v("N")); g.call("n0", K_MATH, "EqualEqual_IntInt", inp={"A": "@gn." + v("N"), "B": "0"}); g.call("ok", K_MATH, "BooleanAND", inp={"A": "@ntk.ReturnValue", "B": "@n0.ReturnValue"})
        g.branch("bok", "@ok.ReturnValue"); g.set("sn", v("N"), inp={v("N"): "@fl.Index"})
        g.get("gn2", v("N")); g.call("ns", K_STR, "Conv_IntToString", inp={"InInt": "@gn2." + v("N")}); g.call("nm", K_STR, "Concat_StrStr", inp={"A": "@wsp.ReturnValue", "B": "@ns.ReturnValue"})
        g.link("nm.ReturnValue", "return.name")
        g.chain("entry", "ld", "s0", "fl"); g.chain("fl", "tk", "bok", "sn"); g.chain("fl:Completed", "return")
        return fn(P + " Next Name", [], [param("name", "string")], graph=g)

    def is_item(g, id, pin):
        """Bool pin: `pin` names an entry (a name other than None / a string that is not empty)."""
        if item_t == "name": g.call(id, K_MATH, "NotEqual_NameName", inp={"A": pin, "B": "None"}); return "@%s.ReturnValue" % id
        g.call(id + "e", K_STR, "IsEmpty", inp={"InString": pin}); g.call(id, K_MATH, "Not_PreBool", inp={"A": "@%se.ReturnValue" % id}); return "@%s.ReturnValue" % id

    def f_new():
        """A new playlist at the end, named Next Name; `item` (set) goes into it. Returns its id (NextId is shared by both kinds)."""
        g = G(); g.n("ld", "call_self", function="Load Playlists"); g.get("gs", "PlaylistSave"); g.get("gni", "NextId", cls=SG_PLAYLISTS); g.link("gs.PlaylistSave", "gni.self")
        g.call("mx", K_MATH, "Max", inp={"A": "@gni.NextId", "B": "1"}); g.set("sid", v("NewId"), inp={v("NewId"): "@mx.ReturnValue"})
        g.n("nn", "call_self", function=P + " Next Name"); g.get("gid", v("NewId"))
        g.make("mk", S, Id="@gid." + v("NewId"), Name="@nn.name"); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": arr(g, "ga"), "NewItem": "@mk." + SN})
        g.get("gid2", v("NewId")); g.call("nx", K_MATH, "Add_IntInt", inp={"A": "@gid2." + v("NewId"), "B": "1"}); g.get("gs2", "PlaylistSave")
        g.n("snx", "set", var="NextId", cls=SG_PLAYLISTS, inp={"self": "@gs2.PlaylistSave", "NextId": "@nx.ReturnValue"}); g.n("sv", "call_self", function="Save Playlists")
        g.branch("bhi", is_item(g, "hi", "@entry.item"))
        g.get("gid3", v("NewId")); g.n("tg", "call_self", function=P + " Toggle Item", inp={"id": "@gid3." + v("NewId"), "item": "@entry.item"})
        g.get("gid5", v("NewId")); g.n("ch", "call_self", function=P + " Changed", inp={"id": "@gid5." + v("NewId")})   # Toggle Item tells by itself
        g.get("gid4", v("NewId")); g.link("gid4." + v("NewId"), "return.id")
        g.chain("entry", "ld", "sid", "nn", "ad", "snx", "sv", "bhi", "tg", "return"); g.chain("bhi:else", "ch", "return")
        return fn(P + " New", [param("item", item_t)], [param("id", "int")], graph=g)

    def write_back(g, p, items_pin, changed=True):
        """Playlist @ix.index gets `items_pin` as its Items (Id / Name from break "b"); saved; returns the exec ids."""
        g.make(p + "mk", S, Id="@b.Id", Name="@b.Name", Items=items_pin)
        g.call(p + "set", K_ARR, "Array_Set", inp={"TargetArray": arr(g, p + "gb"), "Index": "@ix.index", "Item": "@%smk.%s" % (p, SN), "bSizeToFit": "false"})
        g.n(p + "sv", "call_self", function="Save Playlists"); g.n(p + "ch", "call_self", function=P + " Changed", inp={"id": "@entry.id"})
        return [p + "set", p + "sv"] + ([p + "ch"] if changed else [])

    def f_toggle_item():
        """`item` to the end of playlist `id`, or out of it; saved."""
        g = G(); g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "ga"), "Index": "@ix.index"}); g.brk("b", S, "@gt.Item"); g.set("st", v("ItemsTmp"), inp={v("ItemsTmp"): "@b.Items"})
        T = v("ItemsTmp")
        g.get("gt1", T); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gt1." + T, "ItemToFind": "@entry.item"}); g.branch("bh", "@has.ReturnValue")
        g.get("gt2", T); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gt2." + T, "Item": "@entry.item"})
        g.get("gt3", T); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": "@gt3." + T, "NewItem": "@entry.item"})
        g.get("gt4", T); wb = write_back(g, "w", "@gt4." + T)
        g.chain("entry", "ix", "bok", "st", "bh", "rm", wb[0]); g.chain("bh:else", "ad", wb[0]); g.chain(*wb)
        return fn(P + " Toggle Item", [param("id", "int"), param("item", item_t)], graph=g)

    def f_move_item():
        """`item` one place earlier (delta -1) / later (+1) in playlist `id`; at the ends nothing happens."""
        g = G(); g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "ga"), "Index": "@ix.index"}); g.brk("b", S, "@gt.Item"); g.set("st", v("ItemsTmp"), inp={v("ItemsTmp"): "@b.Items"})
        T = v("ItemsTmp")
        g.get("gt1", T); g.call("fi", K_ARR, "Array_Find", inp={"TargetArray": "@gt1." + T, "ItemToFind": "@entry.item"}); g.set("sat", v("At"), inp={v("At"): "@fi.ReturnValue"})
        g.get("gat", v("At")); g.call("j", K_MATH, "Add_IntInt", inp={"A": "@gat." + v("At"), "B": "@entry.delta"})
        g.get("gt2", T); g.call("v1", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@gt2." + T, "IndexToTest": "@gat." + v("At")}); g.call("v2", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@gt2." + T, "IndexToTest": "@j.ReturnValue"})
        g.call("both", K_MATH, "BooleanAND", inp={"A": "@v1.ReturnValue", "B": "@v2.ReturnValue"}); g.branch("bb", "@both.ReturnValue")
        g.get("gt3", T); g.call("sw", K_ARR, "Array_Swap", inp={"TargetArray": "@gt3." + T, "FirstIndex": "@gat." + v("At"), "SecondIndex": "@j.ReturnValue"})
        g.get("gt4", T); wb = write_back(g, "w", "@gt4." + T)
        g.chain("entry", "ix", "bok", "st", "sat", "bb", "sw", *wb)
        return fn(P + " Move Item", [param("id", "int"), param("item", item_t), param("delta", "int")], graph=g)

    def f_rename():
        g = G(); g.call("tr", K_STR, "Trim", inp={"SourceString": "@entry.name"}); g.call("tr2", K_STR, "TrimTrailing", inp={"SourceString": "@tr.ReturnValue"})
        g.call("em", K_STR, "IsEmpty", inp={"InString": "@tr2.ReturnValue"}); g.branch("bem", "@em.ReturnValue")
        g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "ga"), "Index": "@ix.index"}); g.brk("b", S, "@gt.Item")
        g.make("mk", S, Id="@b.Id", Name="@tr2.ReturnValue", Items="@b.Items")
        g.call("set", K_ARR, "Array_Set", inp={"TargetArray": arr(g, "gb"), "Index": "@ix.index", "Item": "@mk." + SN, "bSizeToFit": "false"}); g.n("sv", "call_self", function="Save Playlists")
        g.n("ch", "call_self", function=P + " Changed", inp={"id": "@entry.id"})
        g.chain("entry", "bem"); g.chain("bem:else", "ix", "bok", "set", "sv", "ch")
        return fn(P + " Rename", [param("id", "int"), param("name", "string")], graph=g)

    def f_move():
        """Playlist `id` one place up (delta -1) / down (+1) in its list; at the ends nothing happens."""
        g = G(); g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("j", K_MATH, "Add_IntInt", inp={"A": "@ix.index", "B": "@entry.delta"})
        a = arr(g, "ga"); g.call("v1", K_ARR, "Array_IsValidIndex", inp={"TargetArray": a, "IndexToTest": "@ix.index"}); g.call("v2", K_ARR, "Array_IsValidIndex", inp={"TargetArray": a, "IndexToTest": "@j.ReturnValue"})
        g.call("ok", K_MATH, "BooleanAND", inp={"A": "@v1.ReturnValue", "B": "@v2.ReturnValue"}); g.branch("bok", "@ok.ReturnValue")
        g.call("sw", K_ARR, "Array_Swap", inp={"TargetArray": arr(g, "gb"), "FirstIndex": "@ix.index", "SecondIndex": "@j.ReturnValue"})
        g.n("sv", "call_self", function="Save Playlists"); g.n("ch", "call_self", function=P + " Changed", inp={"id": "@entry.id"})
        g.chain("entry", "ix", "bok", "sw", "sv", "ch"); return fn(P + " Move", [param("id", "int"), param("delta", "int")], graph=g)

    def f_delete():
        """Playlist `id` goes (its entries stay what they are)."""
        g = G(); g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.call("rm", K_ARR, "Array_Remove", inp={"TargetArray": arr(g, "ga"), "IndexToRemove": "@ix.index"}); g.n("sv", "call_self", function="Save Playlists")
        g.n("ch", "call_self", function=P + " Changed", inp={"id": "@entry.id"})
        g.chain("entry", "ix", "bok", "rm", "sv", "ch")
        return fn(P + " Delete", [param("id", "int")], graph=g)

    def f_items():
        """The entries of playlist `id` in their order (none when there is no such playlist)."""
        g = G(); g.get("g0", v("ItemsTmp")); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@g0." + v("ItemsTmp")})
        g.n("ix", "call_self", function=P + " Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "ga"), "Index": "@ix.index"}); g.brk("b", S, "@gt.Item"); g.set("st", v("ItemsTmp"), inp={v("ItemsTmp"): "@b.Items"})
        g.get("g1", v("ItemsTmp")); g.link("g1." + v("ItemsTmp"), "return.items")
        g.chain("entry", "clr", "ix", "bok", "st", "return"); g.chain("bok:else", "return")
        return fn(P + " Items", [param("id", "int")], [param("items", item_t, "array")], graph=g)

    return [f_index(), f_name_taken(), f_next_name(), f_new(), f_toggle_item(), f_move_item(), f_rename(), f_move(), f_delete(), f_items()]


def _empty():
    g = G(); g.chain("entry"); return g


def f_changed_stub(P):
    g = G(); g.chain("entry"); return fn(P + " Changed", [param("id", "int")], graph=g)


def key_of(g, p, id_pin, prefix="Pl:"):
    """The sidebar slot name of playlist `id_pin` ("Pl:<id>") as a name pin."""
    g.call(p + "i", K_STR, "Conv_IntToString", inp={"InInt": id_pin}); g.call(p + "c", K_STR, "Concat_StrStr", inp={"A": prefix, "B": "@%si.ReturnValue" % p})
    g.call(p, K_STR, "Conv_StringToName", inp={"InString": "@%sc.ReturnValue" % p}); return "@%s.ReturnValue" % p


def menu_fns(P, ts, tt, create_widget, set_manager, ui):
    """Menus of one kind: "<P> Tab Menu" (right click on a sidebar entry), "<P> Submenu" ("Playlist ›" in an entry's menu),
    "<P> Menu Action" (rows "<P>:<action>"). The entry a row acts on: ContextItem (pose row) / TvContextFile (video file); the
    playlist shown: the Poses sidebar entry (PoseCat "Pl:<id>") / TvShownList."""
    S, member, item_t = KINDS[P]; SN = sname(S); A = P + ":"
    arr = lambda g, p: pl_arr(g, p, member)
    ctx_var = "ContextItem" if P == "Pl" else "TvContextFile"

    def ctx(g, p): g.get(p, ctx_var); return "@%s.%s" % (p, ctx_var)

    def shown(g, p):
        if P == "Vl": g.get(p, "TvShownList"); return "@%s.TvShownList" % p
        g.get(p + "c", "PoseCat"); g.call(p + "s", K_STR, "Conv_NameToString", inp={"InName": "@%sc.PoseCat" % p}); return id_of(g, p, "@%ss.ReturnValue" % p)   # no playlist chosen -> 0 -> no such playlist

    def f_tab_menu():
        """Right click on a playlist in the sidebar: rename, move up / down, delete (asks), cancel."""
        g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); idp = id_of(g, "id", "@s.ReturnValue")
        g.call("pos", K_MATH, "Greater_IntInt", inp={"A": idp, "B": "0"}); g.branch("bp", "@pos.ReturnValue"); g.set("sm", P + "MenuId", inp={P + "MenuId": idp})
        head, tail = ui.fol_menu_open(g)
        rows = []
        for i, (act, key) in enumerate(((A + "Rename", "Menu_Rename"), (A + "Up", "Menu_MoveUp"), (A + "Down", "Menu_MoveDown"), (A + "DelAsk", "Menu_Delete"), ("Cancel", "Menu_Cancel"))):
            rows += ui.menu_row(g, i, act, tt(g, "t%d" % i, key))
        show = ui.fol_menu_show(g)
        g.chain("entry", "bp", "sm", head); g.chain(tail, *rows, show); return fn(P + " Tab Menu", [param("name", "name")], graph=g)

    def f_submenu():
        """"Playlist ›" in an entry's menu: a second menu right of the first (which stays) - each playlist with a tick when the entry is
        in it ("<P>:T:<id>" puts it in / takes it out), then "+ New playlist" ("<P>:NewWith")."""
        g = G(); g.get("go", "SubMenu"); g.call("vo", K_SYS, "IsValid", inp={"Object": "@go.SubMenu"}); g.branch("bvo", "@vo.ReturnValue")
        g.call("ro", E_WIDGET, "RemoveFromParent", inp={"self": "@go.SubMenu"})
        sw = create_widget(g, "sm", ui.W_MENU); g.set("ssm", "SubMenu", inp={"SubMenu": sw}); set_manager(g, "smm", ui.W_MENU, sw); g.get("gs0", "SubMenu"); g.call("clr", ui.W_MENU, "Clear Rows", inp={"self": "@gs0.SubMenu"})
        g.n("ld", "call_self", function="Load Playlists")
        def row(p, action_pin, caption_pin):
            rw = create_widget(g, p, ui.W_ROW); set_manager(g, p + "m", ui.W_ROW, rw); g.call(p + "i", ui.W_ROW, "Init", inp={"self": rw, "action": action_pin, "caption": caption_pin})
            g.get(p + "g", "SubMenu"); g.call(p + "a", ui.W_MENU, "Add Row", inp={"self": "@%sg.SubMenu" % p, "widget": rw}); return [p + "_cr", p + "m", p + "i", p + "a"]
        g.foreach("fe", arr(g, "ga")); g.brk("b", S, "@fe.Array Element")
        g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@b.Items", "ItemToFind": ctx(g, "gci")}); g.call("pre", K_MATH, "SelectString", inp={"A": "✓  ", "B": "     ", "bPickA": "@has.ReturnValue"})
        g.call("cap", K_STR, "Concat_StrStr", inp={"A": "@pre.ReturnValue", "B": "@b.Name"}); g.call("capt", K_TXT, "Conv_StringToText", inp={"InString": "@cap.ReturnValue"})
        r1 = row("r1", key_of(g, "ann", "@b.Id", A + "T:"), "@capt.ReturnValue"); r2 = row("r2", A + "NewWith", tt(g, "tnw", "Menu_PlaylistNew"))
        # right of the first menu, at the height of the click
        g.get("gs1", "SubMenu"); g.call("atv", E_USERWIDGET, "AddToViewport", inp={"self": "@gs1.SubMenu", "ZOrder": "111"})
        g.get("gm", "Menu"); g.call("geo", E_WIDGET, "GetCachedGeometry", inp={"self": "@gm.Menu"}); g.call("lsz", "/Script/UMG.SlateBlueprintLibrary", "GetLocalSize", inp={"Geometry": "@geo.ReturnValue"})
        g.call("bls", K_MATH, "BreakVector2D", inp={"InVec": "@lsz.ReturnValue"}); g.call("tr", K_MATH, "MakeVector2D", inp={"X": "@bls.X", "Y": "0.0"}); g.self_("me")
        g.call("l2v", "/Script/UMG.SlateBlueprintLibrary", "LocalToViewport", inp={"WorldContextObject": "@me.self", "Geometry": "@geo.ReturnValue", "LocalCoordinate": "@tr.ReturnValue"})
        g.call("bvp", K_MATH, "BreakVector2D", inp={"InVec": "@l2v.ViewportPosition"}); g.call("mp", "/Script/UMG.WidgetLayoutLibrary", "GetMousePositionOnViewport"); g.call("bmp", K_MATH, "BreakVector2D", inp={"InVec": "@mp.ReturnValue"})
        g.call("y", K_MATH, "Subtract_FloatFloat", inp={"A": "@bmp.Y", "B": str(float(ui.sz(14)))}); g.call("pos", K_MATH, "MakeVector2D", inp={"X": "@bvp.X", "Y": "@y.ReturnValue"})
        g.get("gs2", "SubMenu"); g.call("pa", ui.W_MENU, "Place At", inp={"self": "@gs2.SubMenu", "pos": "@pos.ReturnValue"})
        g.chain("entry", "bvo", "ro", "sm_cr"); g.chain("bvo:else", "sm_cr"); g.chain("sm_cr", "ssm", "smm", "clr", "ld", "fe"); g.chain("fe", *r1); g.chain("fe:Completed", *r2, "atv", "mp", "pa")
        return fn(P + " Submenu", graph=g)

    def f_menu_action():
        """Rows "<P>:<action>": Sub (opens the submenu, the entry's menu stays), and after closing the menus: Rename (field in the sidebar
        entry), Up / Down, DelAsk (a second menu: really?), DelYes, T:<id> (the entry in / out of playlist id), NewWith (new playlist
        with the entry), RemoveHere / Earlier / Later (the entry in the playlist shown)."""
        g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.call("a", K_STR, "RightChop", inp={"SourceString": "@s.ReturnValue", "Count": "3"})
        g.call("isSub", K_STR, "EqualEqual_StrStr", inp={"A": "@a.ReturnValue", "B": "Sub"}); g.branch("bSub", "@isSub.ReturnValue"); g.n("sub", "call_self", function=P + " Submenu")
        g.n("cm", "call_self", function="Close Menu"); prev = "cm"; br = {}
        for k in ("Rename", "Up", "Down", "DelAsk", "DelYes", "NewWith", "RemoveHere", "Earlier", "Later"):
            g.call("is" + k, K_STR, "EqualEqual_StrStr", inp={"A": "@a.ReturnValue", "B": k}); g.branch("b" + k, "@is%s.ReturnValue" % k); g.chain(prev, "b" + k); prev = "b%s:else" % k; br[k] = "b" + k
        g.call("isT", K_STR, "StartsWith", inp={"SourceString": "@a.ReturnValue", "InPrefix": "T:", "SearchCase": "CaseSensitive"}); g.branch("bT", "@isT.ReturnValue"); g.chain(prev, "bT")
        g.get("gmi", P + "MenuId"); MI = "@gmi.%sMenuId" % P
        # rename: the sidebar entry's field, with the playlist's name
        g.n("rix", "call_self", function=P + " Index", inp={"id": MI}); g.call("rgt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "ra"), "Index": "@rix.index"}); g.brk("rb", S, "@rgt.Item")
        g.get("gch", P + "Tabs"); g.call("fc", K_MAP, "Map_Find", inp={"TargetMap": "@gch.%sTabs" % P, "Key": MI}); g.branch("bfc", "@fc.ReturnValue")
        g.call("brn", ui.W_TAB, "Begin Rename", inp={"self": "@fc.Value", "current": "@rb.Name"}); g.chain(br["Rename"], "rix", "bfc", "brn")
        g.n("mu", "call_self", function=P + " Move", inp={"id": MI, "delta": "-1"}); g.chain(br["Up"], "mu")
        g.n("md", "call_self", function=P + " Move", inp={"id": MI, "delta": "1"}); g.chain(br["Down"], "md")
        # delete: a fresh menu asks
        g.n("dix", "call_self", function=P + " Index", inp={"id": MI}); g.call("dgt", K_ARR, "Array_Get", inp={"TargetArray": arr(g, "da"), "Index": "@dix.index"}); g.brk("db", S, "@dgt.Item")
        g.call("dq", K_STR, "Replace", inp={"SourceString": ts(g, "dqt", "Playlist_DeleteYes"), "From": "%s", "To": "@db.Name", "SearchCase": "CaseSensitive"}); g.call("dqx", K_TXT, "Conv_StringToText", inp={"InString": "@dq.ReturnValue"})
        head, tail = ui.fol_menu_open(g, "q", fresh=True); rows = ui.menu_row(g, 10, A + "DelYes", "@dqx.ReturnValue") + ui.menu_row(g, 11, "Cancel", tt(g, "qn", "Menu_Cancel")); show = ui.fol_menu_show(g, "qv")
        g.chain(br["DelAsk"], "dix", head); g.chain(tail, *rows, show)
        g.n("del", "call_self", function=P + " Delete", inp={"id": MI}); g.chain(br["DelYes"], "del")
        g.n("nw", "call_self", function=P + " New", inp={"item": ctx(g, "gc1")}); g.chain(br["NewWith"], "nw")
        g.n("rh", "call_self", function=P + " Toggle Item", inp={"id": shown(g, "sh1"), "item": ctx(g, "gc2")}); g.chain(br["RemoveHere"], "rh")
        g.n("me", "call_self", function=P + " Move Item", inp={"id": shown(g, "sh2"), "item": ctx(g, "gc3"), "delta": "-1"}); g.chain(br["Earlier"], "me")
        g.n("ml", "call_self", function=P + " Move Item", inp={"id": shown(g, "sh3"), "item": ctx(g, "gc4"), "delta": "1"}); g.chain(br["Later"], "ml")
        g.n("tg", "call_self", function=P + " Toggle Item", inp={"id": id_of(g, "tid", "@a.ReturnValue", 2), "item": ctx(g, "gc5")}); g.chain("bT", "tg")
        g.chain("entry", "bSub", "sub"); g.chain("bSub:else", "cm")
        return fn(P + " Menu Action", [param("name", "name")], graph=g)

    return [f_tab_menu(), f_submenu(), f_menu_action()]


def pose_fns(ts, tt, create_widget, set_manager, ui):
    """Poses page: the playlists in the sidebar, the rows of the chosen one."""

    def f_playlist_finish_rename():
        """Enter in a sidebar entry's name field (W_SlotTab): slot "Pl:<id>" / "Vl:<id>"."""
        g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.slot"})
        g.call("isp", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "Pl:", "SearchCase": "CaseSensitive"}); g.branch("bp", "@isp.ReturnValue")
        g.n("rp", "call_self", function="Pl Rename", inp={"id": id_of(g, "ip", "@s.ReturnValue"), "name": "@entry.name"})
        g.n("rv", "call_self", function="Vl Rename", inp={"id": id_of(g, "iv", "@s.ReturnValue"), "name": "@entry.name"})
        g.chain("entry", "bp", "rp"); g.chain("bp:else", "rv")
        return fn("Playlist Finish Rename", [param("slot", "name"), param("name", "string")], graph=g)

    def f_slot_context():
        """Right click on a sidebar entry (W_SlotTab -> Take Off Slot): a playlist's entry gets its menu. handled: it was one."""
        g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"})
        g.call("isp", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "Pl:", "SearchCase": "CaseSensitive"}); g.branch("bp", "@isp.ReturnValue")
        g.call("isv", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "Vl:", "SearchCase": "CaseSensitive"}); g.branch("bv", "@isv.ReturnValue")
        g.n("mp", "call_self", function="Pl Tab Menu", inp={"name": "@entry.name"}); g.n("mv", "call_self", function="Vl Tab Menu", inp={"name": "@entry.name"})
        g.call("isn", K_STR, "EndsWith", inp={"SourceString": "@s.ReturnValue", "InSuffix": "lNew", "SearchCase": "CaseSensitive"})   # "PlNew" / "VlNew": no menu, but nothing else either
        g.call("o1", K_MATH, "BooleanOR", inp={"A": "@isp.ReturnValue", "B": "@isv.ReturnValue"}); g.call("o2", K_MATH, "BooleanOR", inp={"A": "@o1.ReturnValue", "B": "@isn.ReturnValue"})
        g.link("o2.ReturnValue", "return.handled")
        g.chain("entry", "bp", "mp", "return"); g.chain("bp:else", "bv", "mv", "return"); g.chain("bv:else", "return")
        return fn("Playlist Slot Context", [param("name", "name")], [param("handled", "bool")], graph=g)

    def f_add_cats():
        """Poses sidebar, after "All": the heading "Playlists", an entry per playlist (slot "Pl:<id>", its count from Count Pose Cats),
        "+ New" (slot "PlNew"). PlTabs = id -> entry (rename)."""
        g = G(); hw = create_widget(g, "hh", ui.W_HEAD); set_manager(g, "hm", ui.W_HEAD, hw)
        g.call("hi", ui.W_HEAD, "Init", inp={"self": hw, "caption": tt(g, "hcap", "Lbl_Playlists")})
        g.get("gph", "Panel"); g.call("ah", ui.W_PANEL, "Add Pose Cat", inp={"self": "@gph.Panel", "widget": hw})
        g.get("gtm", "PlTabs"); g.call("ctm", K_MAP, "Map_Clear", inp={"TargetMap": "@gtm.PlTabs"}); g.n("ld", "call_self", function="Load Playlists")
        g.get("gpst", "PoseSearchText"); g.call("sne", K_STR, "IsEmpty", inp={"InString": "@gpst.PoseSearchText"})
        g.get("gpg", "PoseGroup"); g.call("gno", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.PoseGroup", "B": "None"})
        g.call("noact", K_MATH, "BooleanAND", inp={"A": "@sne.ReturnValue", "B": "@gno.ReturnValue"})
        g.foreach("fe", pl_arr(g, "ga", "PoseLists")); g.brk("b", S_PLAYLIST, "@fe.Array Element"); key = key_of(g, "k", "@b.Id")
        g.n("cnt", "call_self", function="Pose Cat Count", inp={"cat": key, "filtered": "false"}); g.n("cntf", "call_self", function="Pose Cat Count", inp={"cat": key, "filtered": "true"})
        g.call("fsel", K_MATH, "SelectInt", inp={"A": "-1", "B": "@cntf.n", "bPickA": "@noact.ReturnValue"})
        g.get("gpc", "PoseCat"); g.call("sel", K_MATH, "EqualEqual_NameName", inp={"A": "@gpc.PoseCat", "B": key}); g.call("cap", K_TXT, "Conv_StringToText", inp={"InString": "@b.Name"})
        tw = create_widget(g, "ct", ui.W_TAB); set_manager(g, "sm", ui.W_TAB, tw)
        g.call("ti", ui.W_TAB, "Init", inp={"self": tw, "slot": key, "caption": "@cap.ReturnValue", "count": "@cnt.n", "worn icon": "None",
                                            "selected": "@sel.ReturnValue", "has items": "true", "filtered": "@fsel.ReturnValue", "indent": "true"})
        g.get("gpp", "Panel"); g.call("at", ui.W_PANEL, "Add Pose Cat", inp={"self": "@gpp.Panel", "widget": tw})
        g.get("gtm2", "PlTabs"); g.call("mt", K_MAP, "Map_Add", inp={"TargetMap": "@gtm2.PlTabs", "Key": "@b.Id", "Value": tw})
        nw = create_widget(g, "cn", ui.W_TAB); set_manager(g, "sn", ui.W_TAB, nw)
        g.call("ni", ui.W_TAB, "Init", inp={"self": nw, "slot": "PlNew", "caption": tt(g, "ncap", "Playlist_New"), "count": "-1", "worn icon": "None",
                                            "selected": "false", "has items": "true", "filtered": "-1", "indent": "true"})
        g.call("nh", ui.W_TAB, "Hide Count", inp={"self": nw}); g.get("gpn", "Panel"); g.call("an", ui.W_PANEL, "Add Pose Cat", inp={"self": "@gpn.Panel", "widget": nw})
        g.chain("entry", "hh_cr", "hm", "hi", "ah", "ctm", "ld", "fe"); g.chain("fe", "cnt", "cntf", "ct_cr", "sm", "ti", "at", "mt"); g.chain("fe:Completed", "cn_cr", "sn", "ni", "nh", "an")
        return fn("Pl Add Cats", graph=g)

    def f_count_cats():
        """Counts of the playlists for the sidebar (after Count Pose Cats' pass, PoseRows is filled): per playlist the entries that
        exist as rows, and how many of them the search and the chip keep - under the key "Pl:<id>"."""
        g = G(); g.n("ld", "call_self", function="Load Playlists"); g.foreach("fe", pl_arr(g, "ga", "PoseLists")); g.brk("b", S_PLAYLIST, "@fe.Array Element")
        g.set("sk", "PlKeyTmp", inp={"PlKeyTmp": key_of(g, "k", "@b.Id")}); g.foreach("fi", "@b.Items")
        g.get("gr", "PoseRows"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gr.PoseRows", "ItemToFind": "@fi.Array Element"}); g.branch("bh", "@has.ReturnValue")
        g.n("sh", "call_self", function="Pose Row Shown", inp={"row": "@fi.Array Element"}); g.get("gk", "PlKeyTmp")
        g.n("bump", "call_self", function="Bump Pose Count", inp={"key": "@gk.PlKeyTmp", "shown": "@sh.yes"})
        g.chain("entry", "ld", "fe"); g.chain("fe", "sk", "fi"); g.chain("fi", "bh", "sh", "bump")
        return fn("Pl Count Cats", graph=g)

    def f_pick_cat():
        """A click on a sidebar entry of the Poses page: "PlNew" makes a playlist and stands for it. PoseList (saved) = the playlist
        chosen, 0 for any other entry. Returns the entry to select."""
        g = G(); g.call("isn", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.name", "B": "PlNew"}); g.branch("bn", "@isn.ReturnValue")
        g.n("nw", "call_self", function="Pl New", inp={"item": "None"}); g.set("s1", "PlKeyTmp", inp={"PlKeyTmp": key_of(g, "k", "@nw.id")})
        g.set("s0", "PlKeyTmp", inp={"PlKeyTmp": "@entry.name"})
        g.get("gk", "PlKeyTmp"); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@gk.PlKeyTmp"})
        g.call("isp", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "Pl:", "SearchCase": "CaseSensitive"})
        g.call("idv", K_MATH, "SelectInt", inp={"A": id_of(g, "id", "@s.ReturnValue"), "B": "0", "bPickA": "@isp.ReturnValue"})
        g.set("sl", "PoseList", inp={"PoseList": "@idv.ReturnValue"}); g.n("sv", "call_self", function="Save Settings")
        g.get("gk2", "PlKeyTmp"); g.link("gk2.PlKeyTmp", "return.cat")
        g.chain("entry", "bn", "nw", "s1", "sl"); g.chain("bn:else", "s0", "sl"); g.chain("sl", "sv", "return")
        return fn("Pl Pick Cat", [param("name", "name")], [param("cat", "name")], graph=g)

    def f_restore_cat():
        """Once per session, before the Poses page is drawn the first time: the playlist chosen last (PoseList) is chosen again."""
        g = G(); g.get("gr", "PlRestored"); g.branch("b", "@gr.PlRestored"); g.set("sr", "PlRestored", inp={"PlRestored": "true"})
        g.get("gl", "PoseList"); g.call("pos", K_MATH, "Greater_IntInt", inp={"A": "@gl.PoseList", "B": "0"}); g.branch("bp", "@pos.ReturnValue")
        g.n("ix", "call_self", function="Pl Index", inp={"id": "@gl.PoseList"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bok", "@ok.ReturnValue")
        g.set("sc", "PoseCat", inp={"PoseCat": key_of(g, "k", "@gl.PoseList")})
        g.chain("entry", "b"); g.chain("b:else", "sr", "bp", "ix", "bok", "sc")
        return fn("Pl Restore Cat", graph=g)

    def f_fill_shown():
        """PoseShow for Rebuild Poses (after Collect Pose Rows): every row, or - a playlist chosen (PlOn) - its entries that exist as
        rows, in the playlist's order."""
        g = G(); g.get("gc", "PoseCat"); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@gc.PoseCat"})
        g.call("isp", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "Pl:", "SearchCase": "CaseSensitive"}); g.set("so", "PlOn", inp={"PlOn": "@isp.ReturnValue"})
        g.get("go", "PlOn"); g.branch("b", "@go.PlOn"); g.get("gr0", "PoseRows"); g.set("sall", "PoseShow", inp={"PoseShow": "@gr0.PoseRows"})
        g.get("gs0", "PoseShow"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@gs0.PoseShow"})
        g.n("it", "call_self", function="Pl Items", inp={"id": id_of(g, "id", "@s.ReturnValue")}); g.foreach("fe", "@it.items")
        g.get("gr", "PoseRows"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gr.PoseRows", "ItemToFind": "@fe.Array Element"}); g.branch("bh", "@has.ReturnValue")
        g.get("gs1", "PoseShow"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@gs1.PoseShow", "NewItem": "@fe.Array Element"})
        g.chain("entry", "so", "b", "clr", "it", "fe"); g.chain("b:else", "sall"); g.chain("fe", "bh", "add")
        return fn("Pl Fill Shown", graph=g)

    def secs(g, p):
        """"Change after" in seconds (0 = never set) as a float pin."""
        g.get(p + "g", "PlaylistSecs"); g.call(p + "z", K_MATH, "Greater_FloatFloat", inp={"A": "@%sg.PlaylistSecs" % p, "B": "0.0"})
        g.call(p, K_MATH, "SelectFloat", inp={"A": "@%sg.PlaylistSecs" % p, "B": str(PLAYLIST_SECS), "bPickA": "@%sz.ReturnValue" % p}); return "@%s.ReturnValue" % p

    def f_play():
        """Play playlist `id`, beginning with `from` (None / not in it: its first entry). It goes round without end (Pl Play Tick)."""
        g = G(); g.set("sid", "ListPlayId", inp={"ListPlayId": "@entry.id"}); g.n("col", "call_self", function="Collect Pose Rows")
        g.n("it", "call_self", function="Pl Items", inp={"id": "@entry.id"}); g.call("fi", K_ARR, "Array_Find", inp={"TargetArray": "@it.items", "ItemToFind": "@entry.from"})
        g.call("mx", K_MATH, "Max", inp={"A": "@fi.ReturnValue", "B": "0"}); g.call("m1", K_MATH, "Subtract_IntInt", inp={"A": "@mx.ReturnValue", "B": "1"})
        g.set("six", "ListPlayIdx", inp={"ListPlayIdx": "@m1.ReturnValue"}); g.n("nx", "call_self", function="Pl Play Next"); g.n("rl", "call_self", function="Pl Refresh Links")
        g.chain("entry", "sid", "col", "it", "six", "nx", "rl")
        return fn("Pl Play", [param("id", "int"), param("from", "name")], graph=g)

    def f_pick_next():
        """ListPlayRow / ListPlayAt = the next entry after ListPlayIdx that exists as a row (round the end; with one entry that is the
        same again), None when the playlist has no such entry."""
        g = G(); g.get("gid", "ListPlayId"); g.n("it", "call_self", function="Pl Items", inp={"id": "@gid.ListPlayId"})
        g.call("n", K_ARR, "Array_Length", inp={"TargetArray": "@it.items"}); g.set("s0", "ListPlayRow", inp={"ListPlayRow": "None"})
        g.n("fl", "macro", name="ForLoop", inp={"First Index": "1", "Last Index": "@n.ReturnValue"})
        g.get("gix", "ListPlayIdx"); g.call("sum", K_MATH, "Add_IntInt", inp={"A": "@gix.ListPlayIdx", "B": "@fl.Index"}); g.call("cand", K_MATH, "Percent_IntInt", inp={"A": "@sum.ReturnValue", "B": "@n.ReturnValue"})
        g.call("row", K_ARR, "Array_Get", inp={"TargetArray": "@it.items", "Index": "@cand.ReturnValue"})
        g.get("gr", "PoseRows"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gr.PoseRows", "ItemToFind": "@row.Item"})
        g.get("glr", "ListPlayRow"); g.call("none", K_MATH, "EqualEqual_NameName", inp={"A": "@glr.ListPlayRow", "B": "None"}); g.call("take", K_MATH, "BooleanAND", inp={"A": "@has.ReturnValue", "B": "@none.ReturnValue"}); g.branch("bt", "@take.ReturnValue")
        g.set("sat", "ListPlayAt", inp={"ListPlayAt": "@cand.ReturnValue"}); g.set("sr", "ListPlayRow", inp={"ListPlayRow": "@row.Item"})
        g.chain("entry", "it", "s0", "fl"); g.chain("fl", "bt", "sat", "sr")
        return fn("Pl Pick Next", graph=g)

    def f_play_next():
        """The next entry (Pl Pick Next), started like a click on its tile; none: the playlist ends with the pose."""
        g = G(); g.n("pn", "call_self", function="Pl Pick Next")
        g.get("glr2", "ListPlayRow"); g.call("found", K_MATH, "NotEqual_NameName", inp={"A": "@glr2.ListPlayRow", "B": "None"}); g.branch("bf", "@found.ReturnValue")
        g.get("gat", "ListPlayAt"); g.set("six", "ListPlayIdx", inp={"ListPlayIdx": "@gat.ListPlayAt"}); g.set("st", "ListPlayTime", inp={"ListPlayTime": "0.0"})
        g.set("b1", "ListPlayBusy", inp={"ListPlayBusy": "true"}); g.n("sp", "call_self", function="Stop Pose Now")   # the running entry ends as the game would end it; Busy: that does not end the playlist
        g.get("glr3", "ListPlayRow"); g.n("pc", "call_self", function="Pose Clicked", inp={"name": "@glr3.ListPlayRow"}); g.set("b0", "ListPlayBusy", inp={"ListPlayBusy": "false"})
        g.n("stp", "call_self", function="Stop Pose Now")   # nothing left to play (not busy: ends the playlist with the pose)
        g.chain("entry", "pn", "bf", "six", "st", "b1", "sp", "pc", "b0"); g.chain("bf:else", "stp")
        return fn("Pl Play Next", graph=g)

    def f_stop_play():
        g = G(); g.get("gid", "ListPlayId"); g.call("on", K_MATH, "NotEqual_IntInt", inp={"A": "@gid.ListPlayId", "B": "0"}); g.branch("b", "@on.ReturnValue")
        g.set("s", "ListPlayId", inp={"ListPlayId": "0"}); g.n("rl", "call_self", function="Pl Refresh Links"); g.chain("entry", "b", "s", "rl")
        return fn("Pl Stop Play", graph=g)

    def f_stop_if_free():
        """Stop Pose calls this first: a pose stopped by anything but the playlist's own change ends the playlist."""
        g = G(); g.get("gb", "ListPlayBusy"); g.branch("b", "@gb.ListPlayBusy"); g.n("sp", "call_self", function="Pl Stop Play"); g.chain("entry", "b"); g.chain("b:else", "sp")
        return fn("Pl Stop If Free", graph=g)

    def f_click():
        """Pose Clicked asks first: a tile of a playlist -> that playlist plays from there and goes on. The playlist is the one shown
        (sidebar entry), else the running one (its tiles on another entry: it jumps there). Not for the pose the playlist runs right
        now (a click on it is the usual one) and not for the playlist's own change (Busy)."""
        g = G(); sid = shown_id(g, "sh"); g.get("gid", "ListPlayId"); g.call("sp", K_MATH, "Greater_IntInt", inp={"A": sid, "B": "0"})
        g.call("tid", K_MATH, "SelectInt", inp={"A": sid, "B": "@gid.ListPlayId", "bPickA": "@sp.ReturnValue"})
        g.call("on", K_MATH, "NotEqual_IntInt", inp={"A": "@tid.ReturnValue", "B": "0"}); g.get("gb", "ListPlayBusy"); g.call("free", K_MATH, "Not_PreBool", inp={"A": "@gb.ListPlayBusy"})
        g.call("named", K_MATH, "NotEqual_NameName", inp={"A": "@entry.name", "B": "None"})
        g.call("a1", K_MATH, "BooleanAND", inp={"A": "@on.ReturnValue", "B": "@free.ReturnValue"}); g.call("a3", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@named.ReturnValue"}); g.branch("b", "@a3.ReturnValue")
        g.n("it", "call_self", function="Pl Items", inp={"id": "@tid.ReturnValue"}); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@it.items", "ItemToFind": "@entry.name"})
        g.get("glr", "ListPlayRow"); g.call("same", K_MATH, "EqualEqual_NameName", inp={"A": "@glr.ListPlayRow", "B": "@entry.name"}); g.call("runs", K_MATH, "EqualEqual_IntInt", inp={"A": "@gid.ListPlayId", "B": "@tid.ReturnValue"})
        g.call("cur", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@runs.ReturnValue"}); g.call("ncur", K_MATH, "Not_PreBool", inp={"A": "@cur.ReturnValue"})
        g.call("go", K_MATH, "BooleanAND", inp={"A": "@has.ReturnValue", "B": "@ncur.ReturnValue"}); g.branch("bh", "@go.ReturnValue")
        g.set("sf", "TmpBool", inp={"TmpBool": "false"}); g.set("sf2", "TmpBool", inp={"TmpBool": "false"})
        g.n("pl", "call_self", function="Pl Play", inp={"id": "@tid.ReturnValue", "from": "@entry.name"}); g.set("st2", "TmpBool", inp={"TmpBool": "true"})   # Pl Play runs functions that use TmpBool
        g.get("gt", "TmpBool"); g.link("gt.TmpBool", "return.handled")
        g.chain("entry", "b", "it", "bh", "pl", "st2", "return"); g.chain("b:else", "sf", "return"); g.chain("bh:else", "sf2", "return")
        return fn("Pl Click", [param("name", "name")], [param("handled", "bool")], graph=g)

    def f_play_tick():
        """Each frame while a playlist plays (before Pose Loop Tick): it ends when Jodi walks, is gone or dead, a scan runs or another
        pose took over; the entry changes when its time is up, or when it ended by itself and "Repeat poses" is off (on: Pose Loop
        Tick starts it again until the time is up)."""
        g = G(); g.get("gid", "ListPlayId"); g.call("on", K_MATH, "NotEqual_IntInt", inp={"A": "@gid.ListPlayId", "B": "0"}); g.branch("b0", "@on.ReturnValue")
        g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bv", "@vp.ReturnValue")
        g.call("al", ui.P_JODI, "Is Alive ?", inp={"self": "@gpl.Player"})
        g.get("gpc", "PC"); g.get("imv", "Input Move Values", cls=ui.P_PC); g.link("gpc.PC", "imv.self"); g.call("ims", K_MATH, "VSize", inp={"A": "@imv.Input Move Values"}); g.call("still", K_MATH, "Less_FloatFloat", inp={"A": "@ims.ReturnValue", "B": "0.1"})
        g.get("gsc", "Scanning"); g.call("nsc", K_MATH, "Not_PreBool", inp={"A": "@gsc.Scanning"})
        g.get("gt", "ListPlayTime"); g.call("t", K_MATH, "Add_FloatFloat", inp={"A": "@gt.ListPlayTime", "B": "@entry.dt"}); g.set("st", "ListPlayTime", inp={"ListPlayTime": "@t.ReturnValue"})
        g.get("glr", "ListPlayRow"); g.get("gcu", "Action Animation Name Current", cls=ui.P_JODI); g.link("gpl.Player", "gcu.self"); g.get("gnx", "Action Animation Name Next", cls=ui.P_JODI); g.link("gpl.Player", "gnx.self")
        g.call("cr", K_MATH, "EqualEqual_NameName", inp={"A": "@gcu.Action Animation Name Current", "B": "@glr.ListPlayRow"}); g.call("nr", K_MATH, "EqualEqual_NameName", inp={"A": "@gnx.Action Animation Name Next", "B": "@glr.ListPlayRow"})
        g.call("ours", K_MATH, "BooleanOR", inp={"A": "@cr.ReturnValue", "B": "@nr.ReturnValue"}); g.get("gt2", "ListPlayTime"); g.call("young", K_MATH, "LessEqual_FloatFloat", inp={"A": "@gt2.ListPlayTime", "B": "0.5"})
        g.call("mine", K_MATH, "BooleanOR", inp={"A": "@ours.ReturnValue", "B": "@young.ReturnValue"})
        g.call("k1", K_MATH, "BooleanAND", inp={"A": "@al.yes", "B": "@still.ReturnValue"}); g.call("k2", K_MATH, "BooleanAND", inp={"A": "@nsc.ReturnValue", "B": "@mine.ReturnValue"})
        g.call("keep", K_MATH, "BooleanAND", inp={"A": "@k1.ReturnValue", "B": "@k2.ReturnValue"}); g.branch("bk", "@keep.ReturnValue")
        g.n("stop", "call_self", function="Pl Stop Play"); g.n("stop2", "call_self", function="Pl Stop Play")
        g.get("gt3", "ListPlayTime"); g.call("up", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@gt3.ListPlayTime", "B": secs(g, "sec")}); g.branch("bup", "@up.ReturnValue")
        g.n("nx", "call_self", function="Pl Play Next"); g.n("nx2", "call_self", function="Pl Play Next")
        g.call("nn", K_MATH, "EqualEqual_NameName", inp={"A": "@gnx.Action Animation Name Next", "B": "None"}); g.call("ended", K_MATH, "BooleanAND", inp={"A": "@cr.ReturnValue", "B": "@nn.ReturnValue"})
        g.get("glo", "PoseLoop"); g.call("nlo", K_MATH, "Not_PreBool", inp={"A": "@glo.PoseLoop"}); g.call("go", K_MATH, "BooleanAND", inp={"A": "@ended.ReturnValue", "B": "@nlo.ReturnValue"}); g.branch("bgo", "@go.ReturnValue")
        g.chain("entry", "b0", "bv", "st", "bk", "bup", "nx"); g.chain("bv:else", "stop"); g.chain("bk:else", "stop2"); g.chain("bup:else", "bgo", "nx2")
        return fn("Pl Play Tick", [param("dt", "float")], graph=g)

    def shown_id(g, p):
        g.get(p + "c", "PoseCat"); g.call(p + "s", K_STR, "Conv_NameToString", inp={"InName": "@%sc.PoseCat" % p})
        g.call(p + "is", K_STR, "StartsWith", inp={"SourceString": "@%ss.ReturnValue" % p, "InPrefix": "Pl:", "SearchCase": "CaseSensitive"})
        g.call(p, K_MATH, "SelectInt", inp={"A": id_of(g, p + "id", "@%ss.ReturnValue" % p), "B": "0", "bPickA": "@%sis.ReturnValue" % p}); return "@%s.ReturnValue" % p

    def f_play_shown():
        """"Play playlist" above the tiles: the playlist that is the sidebar entry, from its first entry."""
        g = G(); idp = shown_id(g, "id"); g.call("pos", K_MATH, "Greater_IntInt", inp={"A": idp, "B": "0"}); g.branch("b", "@pos.ReturnValue")
        g.n("pl", "call_self", function="Pl Play", inp={"id": idp, "from": "None"}); g.chain("entry", "b", "pl")
        return fn("Pl Play Shown", graph=g)

    def f_add_links():
        """Link row above the tiles of a chosen playlist: "Play playlist" / "Stop playlist" (this one plays), the slider "Change after"."""
        g = G(); idp = shown_id(g, "id"); g.call("pos", K_MATH, "Greater_IntInt", inp={"A": idp, "B": "0"}); g.branch("b", "@pos.ReturnValue")
        g.get("gpi", "ListPlayId"); g.call("run", K_MATH, "EqualEqual_IntInt", inp={"A": "@gpi.ListPlayId", "B": idp})
        lw = create_widget(g, "lw", ui.W_TXT); set_manager(g, "lsm", ui.W_TXT, lw)
        g.call("lac", K_MATH, "SelectString", inp={"A": "PlStop", "B": "PlPlay", "bPickA": "@run.ReturnValue"}); g.call("lan", K_STR, "Conv_StringToName", inp={"InString": "@lac.ReturnValue"})
        g.call("lcs", K_MATH, "SelectString", inp={"A": ts(g, "tst", "Btn_PlaylistStop"), "B": ts(g, "tpl", "Btn_PlaylistPlay"), "bPickA": "@run.ReturnValue"}); g.call("lct", K_TXT, "Conv_StringToText", inp={"InString": "@lcs.ReturnValue"})
        g.call("lin", ui.W_TXT, "Init", inp={"self": lw, "action": "@lan.ReturnValue", "caption": "@lct.ReturnValue"})
        g.get("gp", "Panel"); g.call("lad", ui.W_PANEL, "Add Pose Link", inp={"self": "@gp.Panel", "widget": lw}); pad = ui.hslot_pad(g, "lpd", lw, 18)
        sw = create_widget(g, "sw", W_LSLIDER); set_manager(g, "ssm", W_LSLIDER, sw)
        g.call("sin", W_LSLIDER, "Init", inp={"self": sw, "key": "PlaylistSecs", "caption": ts(g, "tsc", "Lbl_PlaylistSecs"), "value": secs(g, "sec"), "min": str(SECS_MIN), "max": str(SECS_MAX), "step": str(SECS_STEP)})
        g.get("gp2", "Panel"); g.call("sad", ui.W_PANEL, "Add Pose Link", inp={"self": "@gp2.Panel", "widget": sw})
        g.chain("entry", "b", "lw_cr", "lsm", "lin", "lad", pad, "sw_cr", "ssm", "sin", "sad")
        return fn("Pl Add Links", graph=g)

    def f_refresh_links():
        g = G(); g.get("gp", "Panel"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.Panel"}); g.get("gpg", "Page"); g.call("isp", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Poses"})
        g.call("open", K_MATH, "BooleanAND", inp={"A": "@vp.ReturnValue", "B": "@isp.ReturnValue"}); g.branch("bo", "@open.ReturnValue"); g.n("rl", "call_self", function="Rebuild Pose Links")
        g.chain("entry", "bo", "rl"); return fn("Pl Refresh Links", graph=g)

    def f_link_slider_changed():
        """W_LinkSlider moved: "PlaylistSecs" (Poses) / "TvVolume" (TV, percent) / "CPRecSecs" (recording length, Poses burger menu)."""
        g = G(); g.call("isp", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.key", "B": "PlaylistSecs"}); g.branch("bp", "@isp.ReturnValue")
        g.set("ss", "PlaylistSecs", inp={"PlaylistSecs": "@entry.v"}); g.n("sv", "call_self", function="Save Settings Soon")
        g.call("isv", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.key", "B": "TvVolume"}); g.branch("bv", "@isv.ReturnValue"); g.n("tv", "call_self", function="Tv Set Volume", inp={"pct": "@entry.v"})
        # the recording length (Poses burger menu, cposes.py; 2026-12-16)
        g.call("isr", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.key", "B": "CPRecSecs"}); g.branch("br", "@isr.ReturnValue")
        g.set("sr", "CPRecSecs", inp={"CPRecSecs": "@entry.v"}); g.n("sv2", "call_self", function="Save Settings Soon")
        g.chain("entry", "bp", "ss", "sv"); g.chain("bp:else", "bv", "tv"); g.chain("bv:else", "br", "sr", "sv2")
        return fn("Link Slider Changed", [param("key", "name"), param("v", "float")], graph=g)

    def f_changed():
        """A pose playlist changed (entries, name, place, gone): was the deleted one chosen, "All" is; does it play and has nothing left,
        it stops; the open Poses page follows."""
        g = G(); g.n("ix", "call_self", function="Pl Index", inp={"id": "@entry.id"}); g.call("gone", K_MATH, "Less_IntInt", inp={"A": "@ix.index", "B": "0"})
        g.n("pit", "call_self", function="Pl Items", inp={"id": "@entry.id"}); g.call("pln", K_ARR, "Array_Length", inp={"TargetArray": "@pit.items"}); g.call("pem", K_MATH, "EqualEqual_IntInt", inp={"A": "@pln.ReturnValue", "B": "0"})
        g.get("gpi", "ListPlayId"); g.call("ppl", K_MATH, "EqualEqual_IntInt", inp={"A": "@gpi.ListPlayId", "B": "@entry.id"}); g.call("pst", K_MATH, "BooleanAND", inp={"A": "@ppl.ReturnValue", "B": "@pem.ReturnValue"})
        g.branch("bpst", "@pst.ReturnValue"); g.n("psp", "call_self", function="Stop Pose Now")
        g.get("gc", "PoseCat"); g.call("sel", K_MATH, "EqualEqual_NameName", inp={"A": "@gc.PoseCat", "B": key_of(g, "k", "@entry.id")})
        g.call("both", K_MATH, "BooleanAND", inp={"A": "@gone.ReturnValue", "B": "@sel.ReturnValue"}); g.branch("bb", "@both.ReturnValue")
        g.set("s0", "PoseCat", inp={"PoseCat": "None"}); g.set("s1", "PoseList", inp={"PoseList": "0"}); g.n("sv", "call_self", function="Save Settings")
        g.get("gp", "Panel"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.Panel"}); g.get("gpg", "Page"); g.call("isp", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "Poses"})
        g.call("open", K_MATH, "BooleanAND", inp={"A": "@vp.ReturnValue", "B": "@isp.ReturnValue"}); g.branch("bo", "@open.ReturnValue")
        g.n("rc", "call_self", function="Rebuild Pose Cats"); g.n("rp", "call_self", function="Rebuild Poses")
        g.chain("entry", "ix", "pit", "bpst", "psp", "bb"); g.chain("bpst:else", "bb"); g.chain("bb", "s0", "s1", "sv", "bo"); g.chain("bb:else", "bo"); g.chain("bo", "rc", "rp")
        return fn("Pl Changed", [param("id", "int")], graph=g)

    def f_empty_hint():
        """An empty playlist chosen: one line after the default tile says how poses get in."""
        g = G(); g.get("go", "PlOn"); g.get("gs", "PoseShow"); g.call("ln", K_ARR, "Array_Length", inp={"TargetArray": "@gs.PoseShow"}); g.call("z", K_MATH, "EqualEqual_IntInt", inp={"A": "@ln.ReturnValue", "B": "0"})
        g.call("both", K_MATH, "BooleanAND", inp={"A": "@go.PlOn", "B": "@z.ReturnValue"}); g.branch("b", "@both.ReturnValue")
        hw = create_widget(g, "hh", ui.W_HEAD); set_manager(g, "hm", ui.W_HEAD, hw); g.call("hi", ui.W_HEAD, "Init", inp={"self": hw, "caption": tt(g, "hcap", "Playlist_Empty")})
        g.get("gp", "Panel"); g.call("ah", ui.W_PANEL, "Add Pose", inp={"self": "@gp.Panel", "widget": hw})
        g.chain("entry", "b", "hh_cr", "hm", "hi", "ah")
        return fn("Pl Empty Hint", graph=g)

    return [f_playlist_finish_rename(), f_slot_context(), f_add_cats(), f_count_cats(), f_pick_cat(), f_restore_cat(), f_fill_shown(), f_changed(), f_empty_hint(),
            f_play(), f_pick_next(), f_play_next(), f_stop_play(), f_stop_if_free(), f_click(), f_play_tick(), f_play_shown(), f_add_links(), f_refresh_links(), f_link_slider_changed()]


def mute_fns(ui):
    """The sound of single poses muted (PoseMuted, saved). The game starts a pose's sound itself (Jodi.Play Montage With Name ->
    TKA Game State.Play Background Music(row.Sound), kept in its Music component) - whoever started the pose; Pose Mute Tick stops
    that component while a muted pose runs, and only when it plays this row's sound."""

    def f_is_muted():
        g = G(); g.get("gm", "PoseMuted"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gm.PoseMuted", "ItemToFind": "@entry.row"}); g.link("has.ReturnValue", "return.yes")
        return fn("Is Pose Muted", [param("row", "name")], [param("yes", "bool")], graph=g, pure=True)

    def f_toggle():
        g = G(); g.get("gm", "PoseMuted"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gm.PoseMuted", "ItemToFind": "@entry.name"}); g.branch("b", "@has.ReturnValue")
        g.get("gm1", "PoseMuted"); g.call("rm", K_ARR, "Array_RemoveItem", inp={"TargetArray": "@gm1.PoseMuted", "Item": "@entry.name"})
        g.get("gm2", "PoseMuted"); g.call("ad", K_ARR, "Array_Add", inp={"TargetArray": "@gm2.PoseMuted", "NewItem": "@entry.name"})
        g.n("sv", "call_self", function="Save Settings"); g.n("rp", "call_self", function="Refresh Pose Marks")
        g.chain("entry", "b", "rm", "sv", "rp"); g.chain("b:else", "ad", "sv")
        return fn("Toggle Pose Muted", [param("name", "name")], graph=g)

    def f_tick():
        g = G(); g.get("gm", "PoseMuted"); g.call("ln", K_ARR, "Array_Length", inp={"TargetArray": "@gm.PoseMuted"}); g.call("any", K_MATH, "Greater_IntInt", inp={"A": "@ln.ReturnValue", "B": "0"}); g.branch("ba", "@any.ReturnValue")
        g.get("gpl", "Player"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gpl.Player"}); g.branch("bv", "@vp.ReturnValue")
        g.get("gcu", "Action Animation Name Current", cls=ui.P_JODI); g.link("gpl.Player", "gcu.self")
        g.get("gm2", "PoseMuted"); g.call("mut", K_ARR, "Array_Contains", inp={"TargetArray": "@gm2.PoseMuted", "ItemToFind": "@gcu.Action Animation Name Current"}); g.branch("bm", "@mut.ReturnValue")
        g.n("row", "get_row", table=ui.P_ANIM_T, inp={"RowName": "@gcu.Action Animation Name Current"}, miss="ignore"); g.brk("br", ui.P_ANIM_S, "@row.OutRow")
        g.call("gs", K_GS, "GetGameState"); g.cast("cgs", ui.P_GS2, "@gs.ReturnValue", pure=False, miss="ignore")
        g.get("mu", "Music", cls=ui.P_GS2); g.link("cgs.AsTKA Game State", "mu.self"); g.call("vm", K_SYS, "IsValid", inp={"Object": "@mu.Music"}); g.branch("bvm", "@vm.ReturnValue")
        g.get("ms", "Sound", cls="/Script/Engine.AudioComponent"); g.link("mu.Music", "ms.self")
        g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": "@ms.Sound", "B": "@br.Sound"}); g.call("vs", K_SYS, "IsValid", inp={"Object": "@br.Sound"})
        g.call("pl", "/Script/Engine.AudioComponent", "IsPlaying", inp={"self": "@mu.Music"})
        g.call("a1", K_MATH, "BooleanAND", inp={"A": "@same.ReturnValue", "B": "@vs.ReturnValue"}); g.call("a2", K_MATH, "BooleanAND", inp={"A": "@a1.ReturnValue", "B": "@pl.ReturnValue"}); g.branch("bs", "@a2.ReturnValue")
        g.call("stop", "/Script/Engine.AudioComponent", "Stop", inp={"self": "@mu.Music"})
        chain = ["entry", "ba", "bv", "bm", "row", "cgs", "bvm", "bs", "stop"]
        if ui.POSELOG:   # measuring build: "mute <row> stopped" each time the sound is stopped
            g.call("ls", K_STR, "Conv_NameToString", inp={"InName": "@gcu.Action Animation Name Current"}); g.call("l1", K_STR, "Concat_StrStr", inp={"A": "mute ", "B": "@ls.ReturnValue"})
            g.call("l2", K_STR, "Concat_StrStr", inp={"A": "@l1.ReturnValue", "B": " stopped"}); g.n("lg", "call_self", function="Log Line", inp={"text": "@l2.ReturnValue"}); chain.append("lg")
        g.chain(*chain)
        return fn("Pose Mute Tick", graph=g)

    return [f_is_muted(), f_toggle(), f_tick()]


def tv_fns(ts, tt, create_widget, set_manager, ui):
    """TV page: video playlists. The TV plays a playlist by itself - it gets the playlist's files as its Videos (Tv Set List), so its
    own "next video" (end of a video, the E key) stays inside the playlist; the places the videos were left at move along by file."""
    P_TV = ui.P_TV; TV = "@gta.TvActor"

    def tv(g, p, var_):
        """A variable of TvActor as a pin."""
        g.get(p + "a", "TvActor"); g.get(p, var_, cls=P_TV); g.link(p + "a.TvActor", p + ".self"); return "@%s.%s" % (p, var_)

    def f_sync_actor():
        """After Find TV (TvActor valid): another TV than last time (level loaded) -> no playlist active, lists forgotten; while no
        playlist is active the TV's Videos is the whole list."""
        g = G(); g.get("gta", "TvActor"); g.get("gla", "TvListActor"); g.call("same", K_MATH, "EqualEqual_ObjectObject", inp={"A": TV, "B": "@gla.TvListActor"}); g.branch("bs", "@same.ReturnValue")
        g.set("s0", "TvActiveList", inp={"TvActiveList": "0"}); g.get("gav", "TvAllVideos"); g.call("c1", K_ARR, "Array_Clear", inp={"TargetArray": "@gav.TvAllVideos"})
        g.get("gtt", "TvTimes"); g.call("c2", K_MAP, "Map_Clear", inp={"TargetMap": "@gtt.TvTimes"}); g.set("sla", "TvListActor", inp={"TvListActor": TV})
        g.get("gal", "TvActiveList"); g.call("none", K_MATH, "EqualEqual_IntInt", inp={"A": "@gal.TvActiveList", "B": "0"}); g.branch("bn", "@none.ReturnValue")
        g.set("sav", "TvAllVideos", inp={"TvAllVideos": tv(g, "vs", "Videos")})
        g.chain("entry", "bs", "bn", "sav"); g.chain("bs:else", "s0", "c1", "c2", "sla", "bn")
        return fn("Tv Sync Actor", graph=g)

    def f_cur_file():
        """TvCurFile = the file the TV has as its current video ("" before it read its list)."""
        g = G(); vids = tv(g, "vs", "Videos"); cur = tv(g, "ci", "current video index")
        g.call("ok", K_ARR, "Array_IsValidIndex", inp={"TargetArray": vids, "IndexToTest": cur}); g.branch("b", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": vids, "Index": cur}); g.set("s1", "TvCurFile", inp={"TvCurFile": "@gt.Item"}); g.set("s0", "TvCurFile", inp={"TvCurFile": ""})
        g.chain("entry", "b", "s1"); g.chain("b:else", "s0")
        return fn("Tv Cur File", graph=g)

    def f_rows_fill():
        """TvRowFiles for the list shown (TvShownList; a playlist that is gone -> all videos): the whole list, or the playlist's
        entries that exist as files, in its order. TvCurFile with it."""
        g = G(); g.get("gsl", "TvShownList"); g.n("ix", "call_self", function="Vl Index", inp={"id": "@gsl.TvShownList"}); g.call("gone", K_MATH, "Less_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("bg", "@gone.ReturnValue")
        g.set("s0", "TvShownList", inp={"TvShownList": "0"})
        g.get("gsl2", "TvShownList"); g.call("all", K_MATH, "EqualEqual_IntInt", inp={"A": "@gsl2.TvShownList", "B": "0"}); g.branch("ba", "@all.ReturnValue")
        g.get("gav", "TvAllVideos"); g.set("sall", "TvRowFiles", inp={"TvRowFiles": "@gav.TvAllVideos"})
        g.get("grf", "TvRowFiles"); g.call("clr", K_ARR, "Array_Clear", inp={"TargetArray": "@grf.TvRowFiles"}); g.n("it", "call_self", function="Vl Items", inp={"id": "@gsl2.TvShownList"}); g.foreach("fe", "@it.items")
        g.get("gav2", "TvAllVideos"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gav2.TvAllVideos", "ItemToFind": "@fe.Array Element"}); g.branch("bh", "@has.ReturnValue")
        g.get("grf2", "TvRowFiles"); g.call("add", K_ARR, "Array_Add", inp={"TargetArray": "@grf2.TvRowFiles", "NewItem": "@fe.Array Element"})
        g.n("cf", "call_self", function="Tv Cur File"); g.n("cf2", "call_self", function="Tv Cur File")
        g.chain("entry", "ix", "bg", "s0", "ba"); g.chain("bg:else", "ba"); g.chain("ba", "sall", "cf"); g.chain("ba:else", "clr", "it", "fe"); g.chain("fe", "bh", "add"); g.chain("fe:Completed", "cf2")
        return fn("Tv Rows Fill", graph=g)

    def f_set_list():
        """The TV (TvActor valid, its list read) runs through playlist `id` from now on (0 / a playlist without a file that exists: all
        videos). The playing video's place is noted first (the TV's own Restore Current Playback Time), every place goes into TvTimes
        by file, the TV gets the new Videos and each one's place; the video that was current stays current when the new list has
        it, else the first one is (and is played, the TV on). The TV's own code is untouched: its "next video" walks Videos."""
        g = G(); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue")
        g.n("sy", "call_self", function="Tv Sync Actor")
        g.call("ln0", K_ARR, "Array_Length", inp={"TargetArray": tv(g, "v0", "Videos")}); g.call("any", K_MATH, "Greater_IntInt", inp={"A": "@ln0.ReturnValue", "B": "0"}); g.branch("bany", "@any.ReturnValue")   # never switched on: nothing to give
        g.n("cf", "call_self", function="Tv Cur File"); g.get("gcf", "TvCurFile"); g.set("sk", "TvKeepFile", inp={"TvKeepFile": "@gcf.TvCurFile"}); g.set("nj", "TvLastDur", inp={"TvLastDur": "0.0"})   # Tv End Tick: no video end
        g.call("rst", P_TV, "Restore Current Playback Time", inp={"self": TV})
        # every place by file
        g.foreach("f1", tv(g, "v1", "Videos")); st1 = tv(g, "t1", "Video Start Time")
        g.call("okt", K_ARR, "Array_IsValidIndex", inp={"TargetArray": st1, "IndexToTest": "@f1.Array Index"}); g.branch("bt", "@okt.ReturnValue")
        g.call("gtm", K_ARR, "Array_Get", inp={"TargetArray": st1, "Index": "@f1.Array Index"}); g.get("gtt", "TvTimes"); g.call("mad", K_MAP, "Map_Add", inp={"TargetMap": "@gtt.TvTimes", "Key": "@f1.Array Element", "Value": "@gtm.Item"})
        # the new list
        g.get("gnv", "TvNewVideos"); g.call("cnv", K_ARR, "Array_Clear", inp={"TargetArray": "@gnv.TvNewVideos"}); g.n("it", "call_self", function="Vl Items", inp={"id": "@entry.id"}); g.foreach("f2", "@it.items")
        g.get("gav", "TvAllVideos"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gav.TvAllVideos", "ItemToFind": "@f2.Array Element"}); g.branch("bh", "@has.ReturnValue")
        g.get("gnv2", "TvNewVideos"); g.call("anv", K_ARR, "Array_Add", inp={"TargetArray": "@gnv2.TvNewVideos", "NewItem": "@f2.Array Element"})
        g.get("gnv3", "TvNewVideos"); g.call("ln", K_ARR, "Array_Length", inp={"TargetArray": "@gnv3.TvNewVideos"}); g.call("emp", K_MATH, "EqualEqual_IntInt", inp={"A": "@ln.ReturnValue", "B": "0"}); g.branch("be", "@emp.ReturnValue")
        g.get("gav2", "TvAllVideos"); g.set("sall", "TvNewVideos", inp={"TvNewVideos": "@gav2.TvAllVideos"}); g.set("id0", "TvIdTmp", inp={"TvIdTmp": "0"}); g.set("id1", "TvIdTmp", inp={"TvIdTmp": "@entry.id"})
        # to the TV: files, then each one's place
        g.get("gnv4", "TvNewVideos"); g.n("svd", "set", var="Videos", cls=P_TV, inp={"self": TV, "Videos": "@gnv4.TvNewVideos"})
        g.get("gnv5", "TvNewVideos"); g.call("ln2", K_ARR, "Array_Length", inp={"TargetArray": "@gnv5.TvNewVideos"}); g.call("rsz", K_ARR, "Array_Resize", inp={"TargetArray": tv(g, "t2", "Video Start Time"), "Size": "@ln2.ReturnValue"})
        g.get("gnv6", "TvNewVideos"); g.foreach("f3", "@gnv6.TvNewVideos"); g.get("gtt2", "TvTimes"); g.call("mf", K_MAP, "Map_Find", inp={"TargetMap": "@gtt2.TvTimes", "Key": "@f3.Array Element"})
        g.call("stt", K_ARR, "Array_Set", inp={"TargetArray": tv(g, "t3", "Video Start Time"), "Index": "@f3.Array Index", "Item": "@mf.Value", "bSizeToFit": "false"})
        # the current video
        g.get("gnv7", "TvNewVideos"); g.get("gk", "TvKeepFile"); g.call("at", K_ARR, "Array_Find", inp={"TargetArray": "@gnv7.TvNewVideos", "ItemToFind": "@gk.TvKeepFile"}); g.set("sat", "TvCntTmp", inp={"TvCntTmp": "@at.ReturnValue"})
        g.get("gat", "TvCntTmp"); g.call("kept", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gat.TvCntTmp", "B": "0"}); g.branch("bk", "@kept.ReturnValue")
        g.n("sci", "set", var="current video index", cls=P_TV, inp={"self": TV, "current video index": "@gat.TvCntTmp"})
        g.n("sc0", "set", var="current video index", cls=P_TV, inp={"self": TV, "current video index": "0"}); g.branch("bw", tv(g, "wk", "is working"))
        g.call("pv", P_TV, "Play Video", inp={"self": TV, "index": "0"})   # index = current: the TV opens the file without noting a place under it
        g.get("gid", "TvIdTmp"); g.set("sal", "TvActiveList", inp={"TvActiveList": "@gid.TvIdTmp"})
        g.chain("entry", "bv", "sy", "bany", "cf", "sk", "nj", "rst", "f1"); g.chain("f1", "bt", "mad"); g.chain("f1:Completed", "cnv", "it", "f2"); g.chain("f2", "bh", "anv")
        g.chain("f2:Completed", "be", "sall", "id0", "svd"); g.chain("be:else", "id1", "svd"); g.chain("svd", "rsz", "f3"); g.chain("f3", "stt")
        g.chain("f3:Completed", "sat", "bk", "sci", "sal"); g.chain("bk:else", "sc0", "bw", "pv", "sal"); g.chain("bw:else", "sal")
        return fn("Tv Set List", [param("id", "int")], graph=g)

    def f_play_file():
        """Play `file` as part of list `list` (0 = all videos): the TV gets that list when it runs another one, then the file is made
        current - on: its place noted, the TV's Play Video with that same index (with another index the TV would note the old
        video's place under the new one, bytecode 2026-11-22); off: switched on, its animation ends with Play Video(current)."""
        g = G(); g.n("ftv", "call_self", function="Find TV"); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue")
        g.n("sy", "call_self", function="Tv Sync Actor"); g.get("gal", "TvActiveList"); g.call("oth", K_MATH, "NotEqual_IntInt", inp={"A": "@gal.TvActiveList", "B": "@entry.list"}); g.branch("bo", "@oth.ReturnValue")
        g.n("sl", "call_self", function="Tv Set List", inp={"id": "@entry.list"})
        g.call("at", K_ARR, "Array_Find", inp={"TargetArray": tv(g, "vs", "Videos"), "ItemToFind": "@entry.file"}); g.set("sat", "TvCntTmp", inp={"TvCntTmp": "@at.ReturnValue"})
        g.get("gat", "TvCntTmp"); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@gat.TvCntTmp", "B": "0"}); g.branch("bf", "@ok.ReturnValue")
        g.branch("bw", tv(g, "wk", "is working")); g.call("rst", P_TV, "Restore Current Playback Time", inp={"self": TV})
        # "Play" begins the video at its start (play test 2026-11-22): its noted place is cleared - after the playing one's was noted
        g.call("zt", K_MATH, "FromSeconds", inp={"Seconds": "0.0"}); g.call("z0", K_ARR, "Array_Set", inp={"TargetArray": tv(g, "t0", "Video Start Time"), "Index": "@gat.TvCntTmp", "Item": "@zt.ReturnValue", "bSizeToFit": "false"})
        g.set("nj", "TvLastDur", inp={"TvLastDur": "0.0"}); g.set("nf", "TvForcePending", inp={"TvForcePending": "false"})   # Tv End Tick: this change is no video end, and no title to bring back
        g.n("sci", "set", var="current video index", cls=P_TV, inp={"self": TV, "current video index": "@gat.TvCntTmp"}); g.call("pv", P_TV, "Play Video", inp={"self": TV, "index": "@gat.TvCntTmp"})
        g.n("sci2", "set", var="current video index", cls=P_TV, inp={"self": TV, "current video index": "@gat.TvCntTmp"}); g.n("on", "call_self", function="Tv On")
        g.n("rb", "call_self", function="Rebuild Tv"); g.n("rb2", "call_self", function="Rebuild Tv")
        g.chain("entry", "ftv", "bv", "sy", "bo", "sl", "sat"); g.chain("bo:else", "sat"); g.chain("sat", "bf", "bw", "rst", "z0", "nj", "nf", "bw2"); g.chain("bw:else", "z0"); g.chain("sci", "pv", "rb"); g.chain("bf:else", "rb2")
        g.branch("bw2", tv(g, "wk2", "is working")); g.chain("bw2", "sci"); g.chain("bw2:else", "sci2", "on")
        return fn("Tv Play File", [param("file", "string"), param("list", "int")], graph=g)

    def f_select_list():
        """A click in the TV sidebar: "Vl:<id>" shows that list (0 = all videos), "VlNew" makes a playlist and shows it."""
        g = G(); g.call("isn", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.name", "B": "VlNew"}); g.branch("bn", "@isn.ReturnValue")
        g.n("nw", "call_self", function="Vl New", inp={"item": ""}); g.set("s1", "TvShownList", inp={"TvShownList": "@nw.id"})
        g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.name"}); g.set("s0", "TvShownList", inp={"TvShownList": id_of(g, "id", "@s.ReturnValue")})
        g.n("rb", "call_self", function="Rebuild Tv"); g.chain("entry", "bn", "nw", "s1", "rb"); g.chain("bn:else", "s0", "rb")
        return fn("Select Tv List", [param("name", "name")], graph=g)

    def f_open_page():
        """The TV page is opened: it shows the list the TV runs through."""
        g = G(); g.n("ftv", "call_self", function="Find TV"); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue")
        g.n("sy", "call_self", function="Tv Sync Actor"); g.get("gal", "TvActiveList"); g.set("s", "TvShownList", inp={"TvShownList": "@gal.TvActiveList"}); g.n("rb", "call_self", function="Rebuild Tv")
        g.chain("entry", "ftv", "bv", "sy", "s", "rb"); g.chain("bv:else", "rb")
        return fn("Tv Open Page", graph=g)

    def f_add_cats():
        """TV sidebar: "All videos" (slot "Vl:0"), the heading "Playlists", an entry per video playlist (slot "Vl:<id>", count = its
        entries that exist as files; before the TV read its list: all its entries), "+ New" (slot "VlNew"). VlTabs = id -> entry."""
        g = G(); g.get("gp", "Panel"); g.call("cl", ui.W_PANEL, "Clear Tv Cats", inp={"self": "@gp.Panel"})
        g.get("gtm", "VlTabs"); g.call("ctm", K_MAP, "Map_Clear", inp={"TargetMap": "@gtm.VlTabs"}); g.n("ld", "call_self", function="Load Playlists")
        g.get("gav", "TvAllVideos"); g.call("na", K_ARR, "Array_Length", inp={"TargetArray": "@gav.TvAllVideos"}); g.call("known", K_MATH, "Greater_IntInt", inp={"A": "@na.ReturnValue", "B": "0"})
        g.get("gsl", "TvShownList"); g.call("sela", K_MATH, "EqualEqual_IntInt", inp={"A": "@gsl.TvShownList", "B": "0"})
        aw = create_widget(g, "ca", ui.W_TAB); set_manager(g, "sma", ui.W_TAB, aw)
        g.call("ia", ui.W_TAB, "Init", inp={"self": aw, "slot": "Vl:0", "caption": tt(g, "capA", "Tv_All"), "count": "@na.ReturnValue", "worn icon": "None",
                                            "selected": "@sela.ReturnValue", "has items": "true", "filtered": "-1", "indent": "false"})
        g.get("gp1", "Panel"); g.call("aa", ui.W_PANEL, "Add Tv Cat", inp={"self": "@gp1.Panel", "widget": aw})
        hw = create_widget(g, "hh", ui.W_HEAD); set_manager(g, "hm", ui.W_HEAD, hw); g.call("hi", ui.W_HEAD, "Init", inp={"self": hw, "caption": tt(g, "hcap", "Lbl_Playlists")})
        g.get("gph", "Panel"); g.call("ah", ui.W_PANEL, "Add Tv Cat", inp={"self": "@gph.Panel", "widget": hw})
        g.foreach("fe", pl_arr(g, "ga", "VideoLists")); g.brk("b", S_VPLAYLIST, "@fe.Array Element"); key = key_of(g, "k", "@b.Id", "Vl:")
        g.set("c0", "TvCntTmp", inp={"TvCntTmp": "0"}); g.foreach("fi", "@b.Items")
        g.get("gav2", "TvAllVideos"); g.call("has", K_ARR, "Array_Contains", inp={"TargetArray": "@gav2.TvAllVideos", "ItemToFind": "@fi.Array Element"}); g.call("cnt1", K_MATH, "BooleanOR", inp={"A": "@has.ReturnValue", "B": "@nk.ReturnValue"})
        g.call("nk", K_MATH, "Not_PreBool", inp={"A": "@known.ReturnValue"}); g.branch("bc", "@cnt1.ReturnValue")
        g.get("gc", "TvCntTmp"); g.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gc.TvCntTmp", "B": "1"}); g.set("c1", "TvCntTmp", inp={"TvCntTmp": "@inc.ReturnValue"})
        g.get("gc2", "TvCntTmp"); g.call("sel", K_MATH, "EqualEqual_IntInt", inp={"A": "@gsl.TvShownList", "B": "@b.Id"}); g.call("cap", K_TXT, "Conv_StringToText", inp={"InString": "@b.Name"})
        tw = create_widget(g, "ct", ui.W_TAB); set_manager(g, "sm", ui.W_TAB, tw)
        g.call("ti", ui.W_TAB, "Init", inp={"self": tw, "slot": key, "caption": "@cap.ReturnValue", "count": "@gc2.TvCntTmp", "worn icon": "None",
                                            "selected": "@sel.ReturnValue", "has items": "true", "filtered": "-1", "indent": "true"})
        g.get("gpp", "Panel"); g.call("at", ui.W_PANEL, "Add Tv Cat", inp={"self": "@gpp.Panel", "widget": tw})
        g.get("gtm2", "VlTabs"); g.call("mt", K_MAP, "Map_Add", inp={"TargetMap": "@gtm2.VlTabs", "Key": "@b.Id", "Value": tw})
        nw = create_widget(g, "cn", ui.W_TAB); set_manager(g, "sn", ui.W_TAB, nw)
        g.call("ni", ui.W_TAB, "Init", inp={"self": nw, "slot": "VlNew", "caption": tt(g, "ncap", "Playlist_New"), "count": "-1", "worn icon": "None",
                                            "selected": "false", "has items": "true", "filtered": "-1", "indent": "true"})
        g.call("nh", ui.W_TAB, "Hide Count", inp={"self": nw}); g.get("gpn", "Panel"); g.call("an", ui.W_PANEL, "Add Tv Cat", inp={"self": "@gpn.Panel", "widget": nw})
        g.chain("entry", "cl", "ctm", "ld", "ca_cr", "sma", "ia", "aa", "hh_cr", "hm", "hi", "ah", "fe"); g.chain("fe", "c0", "fi"); g.chain("fi", "bc", "c1")
        g.chain("fi:Completed", "ct_cr", "sm", "ti", "at", "mt"); g.chain("fe:Completed", "cn_cr", "sn", "ni", "nh", "an")
        return fn("Tv Add Cats", graph=g)

    def f_vl_changed():
        """A video playlist changed: the TV runs through it -> it gets the new list at once (nothing left / gone: all videos); the
        open TV page follows."""
        g = G(); g.get("gal", "TvActiveList"); g.call("act", K_MATH, "EqualEqual_IntInt", inp={"A": "@gal.TvActiveList", "B": "@entry.id"})
        g.call("pos", K_MATH, "Greater_IntInt", inp={"A": "@entry.id", "B": "0"}); g.call("both", K_MATH, "BooleanAND", inp={"A": "@act.ReturnValue", "B": "@pos.ReturnValue"}); g.branch("ba", "@both.ReturnValue")
        g.n("sl", "call_self", function="Tv Set List", inp={"id": "@entry.id"})
        g.get("gp", "Panel"); g.call("vp", K_SYS, "IsValid", inp={"Object": "@gp.Panel"}); g.get("gpg", "Page"); g.call("isp", K_MATH, "EqualEqual_NameName", inp={"A": "@gpg.Page", "B": "TV"})
        g.call("open", K_MATH, "BooleanAND", inp={"A": "@vp.ReturnValue", "B": "@isp.ReturnValue"}); g.branch("bo", "@open.ReturnValue"); g.n("rb", "call_self", function="Rebuild Tv")
        g.chain("entry", "ba", "sl", "bo"); g.chain("ba:else", "bo"); g.chain("bo", "rb")
        return fn("Vl Changed", [param("id", "int")], graph=g)

    def f_vl_name():
        g = G(); g.n("ix", "call_self", function="Vl Index", inp={"id": "@entry.id"}); g.call("ok", K_MATH, "GreaterEqual_IntInt", inp={"A": "@ix.index", "B": "0"}); g.branch("b", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": pl_arr(g, "ga", "VideoLists"), "Index": "@ix.index"}); g.brk("bk", S_VPLAYLIST, "@gt.Item")
        g.set("s1", "TvKeepFile", inp={"TvKeepFile": "@bk.Name"}); g.set("s0", "TvKeepFile", inp={"TvKeepFile": ""}); g.get("gk", "TvKeepFile"); g.link("gk.TvKeepFile", "return.name")
        g.chain("entry", "ix", "b", "s1", "return"); g.chain("b:else", "s0", "return")
        return fn("Vl Name", [param("id", "int")], [param("name", "string")], graph=g)

    def f_nav_row_context():
        """Right click on a video row (W_NavRow with the key "TvPlay:<row>"): "Playlist ›", and in a playlist remove / earlier / later."""
        g = G(); g.call("s", K_STR, "Conv_NameToString", inp={"InName": "@entry.key"})
        g.call("isv", K_STR, "StartsWith", inp={"SourceString": "@s.ReturnValue", "InPrefix": "TvPlay:", "SearchCase": "CaseSensitive"}); g.branch("bv", "@isv.ReturnValue")
        g.get("grf", "TvRowFiles"); g.call("ok", K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@grf.TvRowFiles", "IndexToTest": id_of(g, "ri", "@s.ReturnValue", 7)}); g.branch("bok", "@ok.ReturnValue")
        g.call("gt", K_ARR, "Array_Get", inp={"TargetArray": "@grf.TvRowFiles", "Index": "@ri.ReturnValue"}); g.set("sf", "TvContextFile", inp={"TvContextFile": "@gt.Item"})
        head, tail = ui.fol_menu_open(g); r0 = ui.menu_row(g, 0, "Vl:Sub", tt(g, "t0", "Menu_Playlist"))
        g.get("gsl", "TvShownList"); g.call("inl", K_MATH, "NotEqual_IntInt", inp={"A": "@gsl.TvShownList", "B": "0"}); g.branch("bl", "@inl.ReturnValue")
        r1 = ui.menu_row(g, 1, "Vl:RemoveHere", tt(g, "t1", "Menu_PlaylistRemoveHere")) + ui.menu_row(g, 2, "Vl:Earlier", tt(g, "t2", "Menu_Earlier")) + ui.menu_row(g, 3, "Vl:Later", tt(g, "t3", "Menu_Later"))
        r4 = ui.menu_row(g, 4, "Cancel", tt(g, "t4", "Menu_Cancel")); show = ui.fol_menu_show(g)
        g.chain("entry", "bv", "bok", "sf", head); g.chain(tail, *r0, "bl", *r1, *r4, show); g.chain("bl:else", r4[0])
        return fn("Nav Row Context", [param("key", "name")], graph=g)

    # ---- controls: skip, repeat title, volume
    def lg(g, tag, parts):
        """TVLOG: a Log Line node from parts() (a function, so the nodes it makes exist only in a measuring build); returns its
        exec id in a list (empty without TVLOG)."""
        if not ui.TVLOG: return []
        ui.log(g, tag, parts()); return ["lg" + tag]

    def fstr(g, p, pin): g.call(p, K_STR, "Conv_FloatToString", inp={"InFloat": pin}); return "@%s.ReturnValue" % p

    def f_skip():
        """Skip `secs` in the playing video (negative: back), kept inside it: 0 .. its length - 1 s. Nothing while the TV is off or
        the video is not open yet (length 0)."""
        g = G(); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue"); g.branch("bw", tv(g, "wk", "is working"))
        vp = tv(g, "vp", "VideoPlayer"); g.call("vv", K_SYS, "IsValid", inp={"Object": vp}); g.branch("bp", "@vv.ReturnValue")
        g.call("gt", E_MEDIAPLAYER, "GetTime", inp={"self": vp}); g.call("now", K_MATH, "GetTotalSeconds", inp={"A": "@gt.ReturnValue"})
        g.call("gd", E_MEDIAPLAYER, "GetDuration", inp={"self": vp}); g.call("dur", K_MATH, "GetTotalSeconds", inp={"A": "@gd.ReturnValue"})
        g.call("has", K_MATH, "Greater_FloatFloat", inp={"A": "@dur.ReturnValue", "B": "0.0"}); g.branch("bd", "@has.ReturnValue")
        g.call("to", K_MATH, "Add_FloatFloat", inp={"A": "@now.ReturnValue", "B": "@entry.secs"}); g.call("end", K_MATH, "Subtract_FloatFloat", inp={"A": "@dur.ReturnValue", "B": "1.0"})
        g.call("endp", K_MATH, "FMax", inp={"A": "@end.ReturnValue", "B": "0.0"}); g.call("cl", K_MATH, "FClamp", inp={"Value": "@to.ReturnValue", "Min": "0.0", "Max": "@endp.ReturnValue"})
        g.call("ts", K_MATH, "FromSeconds", inp={"Seconds": "@cl.ReturnValue"}); g.call("seek", E_MEDIAPLAYER, "Seek", inp={"self": vp, "Time": "@ts.ReturnValue"})
        def parts():
            g.call("oks", K_MATH, "SelectString", inp={"A": "true", "B": "false", "bPickA": "@seek.ReturnValue"})
            return ["tv seek ", fstr(g, "f1", "@now.ReturnValue"), " -> ", fstr(g, "f2", "@cl.ReturnValue"), " of ", fstr(g, "f3", "@dur.ReturnValue"), " ok=", "@oks.ReturnValue"]
        g.set("nj", "TvLastDur", inp={"TvLastDur": "0.0"})   # Tv End Tick: a jump back from the end is no video end
        g.chain("entry", "bv", "bw", "bp", "bd", "seek", "nj", *lg(g, "sk", parts))
        return fn("Tv Skip", [param("secs", "float")], graph=g)

    def f_skip_fixed(n):
        g = G(); g.n("s", "call_self", function="Tv Skip", inp={"secs": str(float(n))}); g.chain("entry", "s")
        return fn("Tv Skip %s %d" % ("Back" if n < 0 else "On", abs(n)), graph=g)

    def f_apply_sound():
        """Every TV of the level: the saved volume on its sound component, "repeat title" on its player (the player is one asset for
        the whole game - it would keep the switch of the last level otherwise). At level start, after switching on, on every change."""
        g = G(); g.call("all", K_GS, "GetAllActorsOfClass", inp={"ActorClass": P_TV}); g.foreach("fe", "@all.OutActors"); g.cast("ct", P_TV, "@fe.Array Element")
        g.get("ms", "MediaSound", cls=P_TV); g.link("ct.AsTV Actor", "ms.self"); g.call("vm", K_SYS, "IsValid", inp={"Object": "@ms.MediaSound"}); g.branch("bm", "@vm.ReturnValue")
        g.get("gq", "TvQuiet"); g.call("vol", K_MATH, "Subtract_FloatFloat", inp={"A": "1.0", "B": "@gq.TvQuiet"}); g.call("vc", K_MATH, "FClamp", inp={"Value": "@vol.ReturnValue", "Min": "0.0", "Max": str(VOL_MAX / 100.0)})
        g.call("sv", E_SYNTH, "SetVolumeMultiplier", inp={"self": "@ms.MediaSound", "VolumeMultiplier": "@vc.ReturnValue"})
        g.get("mp", "VideoPlayer", cls=P_TV); g.link("ct.AsTV Actor", "mp.self"); g.call("vpv", K_SYS, "IsValid", inp={"Object": "@mp.VideoPlayer"}); g.branch("bp", "@vpv.ReturnValue")
        g.call("sl", E_MEDIAPLAYER, "SetLooping", inp={"self": "@mp.VideoPlayer", "Looping": "false"})   # never looping: the TV goes on at a video's end all the same (measured 2026-11-22); Tv End Tick repeats
        def parts():
            g.get("gr", "TvRepeat"); g.call("rs", K_MATH, "SelectString", inp={"A": "true", "B": "false", "bPickA": "@gr.TvRepeat"})
            return ["tv volume=", fstr(g, "f1", "@vc.ReturnValue"), " looping=", "@rs.ReturnValue"]
        l = lg(g, "as", parts)
        g.n("ftv", "call_self", function="Find TV")   # TvActor for Tv End Tick, also in a level whose TV page was never opened
        g.chain("entry", "ftv", "all", "fe"); g.chain("fe", "bm", "sv", "bp", "sl", *l); g.chain("bm:else", "bp")
        return fn("Tv Apply Sound", graph=g)

    def refresh(g, p):
        """Rebuild Tv when the TV page is open; returns the exec ids."""
        g.get(p + "p", "Panel"); g.call(p + "v", K_SYS, "IsValid", inp={"Object": "@%sp.Panel" % p}); g.get(p + "g", "Page"); g.call(p + "i", K_MATH, "EqualEqual_NameName", inp={"A": "@%sg.Page" % p, "B": "TV"})
        g.call(p + "o", K_MATH, "BooleanAND", inp={"A": "@%sv.ReturnValue" % p, "B": "@%si.ReturnValue" % p}); g.branch(p + "b", "@%so.ReturnValue" % p); g.n(p, "call_self", function="Rebuild Tv"); return [p + "b", p]

    def f_toggle_repeat():
        g = G(); g.get("gr", "TvRepeat"); g.call("n", K_MATH, "Not_PreBool", inp={"A": "@gr.TvRepeat"}); g.set("s", "TvRepeat", inp={"TvRepeat": "@n.ReturnValue"})
        g.n("sv", "call_self", function="Save Settings"); g.n("as", "call_self", function="Tv Apply Sound"); g.chain("entry", "s", "sv", "as", *refresh(g, "rb"))
        return fn("Tv Toggle Repeat", graph=g)

    def f_set_volume():
        """The volume slider: percent 0..VOL_MAX (100 = the game's own loudness). Saved as TvQuiet = 1 - volume (a float 0 in the settings means "never set" = full volume)."""
        g = G(); g.call("f", K_MATH, "Divide_FloatFloat", inp={"A": "@entry.pct", "B": "100.0"}); g.call("q", K_MATH, "Subtract_FloatFloat", inp={"A": "1.0", "B": "@f.ReturnValue"})
        g.call("c", K_MATH, "FClamp", inp={"Value": "@q.ReturnValue", "Min": str(1.0 - VOL_MAX / 100.0), "Max": "1.0"}); g.set("s", "TvQuiet", inp={"TvQuiet": "@c.ReturnValue"})
        g.n("sv", "call_self", function="Save Settings Soon"); g.n("as", "call_self", function="Tv Apply Sound"); g.chain("entry", "s", "sv", "as")
        return fn("Tv Set Volume", [param("pct", "float")], graph=g)

    def f_add_controls():
        """The TV page's second link row (TvActor valid): while the TV is on the skip links and "Repeat title: on / off"; always the
        volume slider."""
        g = G(); g.get("gp", "Panel"); g.call("cl", ui.W_PANEL, "Clear Tv Controls", inp={"self": "@gp.Panel"}); g.get("gta", "TvActor"); g.branch("bw", tv(g, "wk", "is working"))
        chain = []
        def link(p, action, caption_pin):
            lw = create_widget(g, p, ui.W_TXT); set_manager(g, p + "m", ui.W_TXT, lw); g.call(p + "i", ui.W_TXT, "Init", inp={"self": lw, "action": action, "caption": caption_pin})
            g.get(p + "g", "Panel"); g.call(p + "a", ui.W_PANEL, "Add Tv Control", inp={"self": "@%sg.Panel" % p, "widget": lw}); return [p + "_cr", p + "m", p + "i", p + "a", ui.hslot_pad(g, p + "pd", lw, 12)]
        for n in SKIPS:
            key = "Btn_Tv%s%d" % ("Back" if n < 0 else "Fwd", abs(n)); chain += link("k%s%d" % ("b" if n < 0 else "f", abs(n)), "TvSkip%s%d" % ("B" if n < 0 else "F", abs(n)), tt(g, "t%s%d" % ("b" if n < 0 else "f", abs(n)), key))
        g.get("gr", "TvRepeat"); g.call("rcs", K_MATH, "SelectString", inp={"A": ts(g, "tro", "Btn_TvRepeatOn"), "B": ts(g, "trf", "Btn_TvRepeatOff"), "bPickA": "@gr.TvRepeat"}); g.call("rct", K_TXT, "Conv_StringToText", inp={"InString": "@rcs.ReturnValue"})
        chain += link("rp", "TvRepeat", "@rct.ReturnValue")
        sw = create_widget(g, "sw", W_LSLIDER); set_manager(g, "ssm", W_LSLIDER, sw); g.get("gq", "TvQuiet"); g.call("vol", K_MATH, "Subtract_FloatFloat", inp={"A": "1.0", "B": "@gq.TvQuiet"}); g.call("pct", K_MATH, "Multiply_FloatFloat", inp={"A": "@vol.ReturnValue", "B": "100.0"})
        g.call("sin", W_LSLIDER, "Init", inp={"self": sw, "key": "TvVolume", "caption": ts(g, "tvc", "Lbl_TvVolume"), "value": "@pct.ReturnValue", "min": "0.0", "max": str(VOL_MAX), "step": "5.0"})
        g.get("gp2", "Panel"); g.call("sad", ui.W_PANEL, "Add Tv Control", inp={"self": "@gp2.Panel", "widget": sw})
        g.chain("entry", "cl", "bw", *chain, "sw_cr"); g.chain("bw:else", "sw_cr"); g.chain("sw_cr", "ssm", "sin", "sad")
        return fn("Tv Add Controls", graph=g)

    def f_end_tick():
        """Each frame, the TV on. "Repeat title": in the last REPEAT_LEAD s of the playing video it is sent back to its start (Seek 0),
        so the video never ends and the TV never calls its "next video" - the MediaPlayer's own looping does not keep the TV from
        going on (measured 2026-11-22), and opening the old file right after the TV opened the next one lost against that open
        (play-test video 2026-11-22: the next video played under the old index, the mark stayed).
        A video's end is still seen (a frame that took longer than the lead): open near its end (last second) the frame before and
        now closed, another one, or back at its start. Its noted place is cleared - it begins at its start next time. With "Repeat
        title" the TV gets it back as its current video once the file the TV opened meanwhile is open (TvForcePending: no second
        open while one runs). Seeks and AltUI's own changes set TvLastDur to 0 first (no end)."""
        g = G(); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue"); g.branch("bw", tv(g, "wk", "is working"))
        g.set("r0", "TvLastDur", inp={"TvLastDur": "0.0"}); g.set("r1", "TvForcePending", inp={"TvForcePending": "false"})
        vp = tv(g, "vp", "VideoPlayer"); g.call("vv", K_SYS, "IsValid", inp={"Object": vp}); g.branch("bp", "@vv.ReturnValue")
        g.call("gt", E_MEDIAPLAYER, "GetTime", inp={"self": vp}); g.call("now", K_MATH, "GetTotalSeconds", inp={"A": "@gt.ReturnValue"})
        g.call("gd", E_MEDIAPLAYER, "GetDuration", inp={"self": vp}); g.call("dur", K_MATH, "GetTotalSeconds", inp={"A": "@gd.ReturnValue"}); idx = tv(g, "ci", "current video index")
        g.call("open", K_MATH, "Greater_FloatFloat", inp={"A": "@dur.ReturnValue", "B": "0.0"}); g.get("gr", "TvRepeat"); g.call("zt", K_MATH, "FromSeconds", inp={"Seconds": "0.0"}); vst = tv(g, "t0", "Video Start Time")
        # 1. a title to bring back: wait for the open that runs, then make it current and open it
        g.get("gfp", "TvForcePending"); g.branch("bfp", "@gfp.TvForcePending"); g.branch("bfo", "@open.ReturnValue"); g.get("gfi", "TvForceIdx")
        g.set("fp0", "TvForcePending", inp={"TvForcePending": "false"}); g.call("fz", K_ARR, "Array_Set", inp={"TargetArray": vst, "Index": "@gfi.TvForceIdx", "Item": "@zt.ReturnValue", "bSizeToFit": "false"})
        g.n("fsc", "set", var="current video index", cls=P_TV, inp={"self": TV, "current video index": "@gfi.TvForceIdx"}); g.call("fpv", P_TV, "Play Video", inp={"self": TV, "index": "@gfi.TvForceIdx"})
        g.set("fnj", "TvLastDur", inp={"TvLastDur": "0.0"})
        # 2. repeat title: back to the start just before the end
        g.call("lead", K_MATH, "Subtract_FloatFloat", inp={"A": "@dur.ReturnValue", "B": str(REPEAT_LEAD)}); g.call("late", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@now.ReturnValue", "B": "@lead.ReturnValue"})
        g.call("long", K_MATH, "Greater_FloatFloat", inp={"A": "@dur.ReturnValue", "B": str(2 * REPEAT_LEAD)}); g.call("l1", K_MATH, "BooleanAND", inp={"A": "@late.ReturnValue", "B": "@long.ReturnValue"})
        g.call("l2", K_MATH, "BooleanAND", inp={"A": "@l1.ReturnValue", "B": "@gr.TvRepeat"}); g.branch("bl", "@l2.ReturnValue")
        g.call("sk", E_MEDIAPLAYER, "Seek", inp={"self": vp, "Time": "@zt.ReturnValue"}); g.set("lnj", "TvLastDur", inp={"TvLastDur": "0.0"})
        # 3. a video ended all the same
        g.get("glt", "TvLastTime"); g.get("gld", "TvLastDur"); g.get("gli", "TvLastIdx")
        g.call("had", K_MATH, "Greater_FloatFloat", inp={"A": "@gld.TvLastDur", "B": "0.0"}); g.call("endm", K_MATH, "Subtract_FloatFloat", inp={"A": "@gld.TvLastDur", "B": "1.0"})
        g.call("near", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@glt.TvLastTime", "B": "@endm.ReturnValue"})
        g.call("closed", K_MATH, "LessEqual_FloatFloat", inp={"A": "@dur.ReturnValue", "B": "0.0"}); g.call("moved", K_MATH, "NotEqual_IntInt", inp={"A": idx, "B": "@gli.TvLastIdx"})
        g.call("bk1", K_MATH, "Subtract_FloatFloat", inp={"A": "@glt.TvLastTime", "B": "1.0"}); g.call("back", K_MATH, "Less_FloatFloat", inp={"A": "@now.ReturnValue", "B": "@bk1.ReturnValue"})
        g.call("c1", K_MATH, "BooleanOR", inp={"A": "@closed.ReturnValue", "B": "@moved.ReturnValue"}); g.call("ch", K_MATH, "BooleanOR", inp={"A": "@c1.ReturnValue", "B": "@back.ReturnValue"})
        g.call("e1", K_MATH, "BooleanAND", inp={"A": "@had.ReturnValue", "B": "@near.ReturnValue"}); g.call("ended", K_MATH, "BooleanAND", inp={"A": "@e1.ReturnValue", "B": "@ch.ReturnValue"}); g.branch("be", "@ended.ReturnValue")
        g.call("ok", K_ARR, "Array_IsValidIndex", inp={"TargetArray": vst, "IndexToTest": "@gli.TvLastIdx"}); g.branch("bok", "@ok.ReturnValue")
        g.call("z0", K_ARR, "Array_Set", inp={"TargetArray": vst, "Index": "@gli.TvLastIdx", "Item": "@zt.ReturnValue", "bSizeToFit": "false"})
        g.branch("br", "@gr.TvRepeat"); g.set("sfi", "TvForceIdx", inp={"TvForceIdx": "@gli.TvLastIdx"}); g.set("sfp", "TvForcePending", inp={"TvForcePending": "true"})
        def parts():
            g.call("a", K_STR, "Conv_IntToString", inp={"InInt": "@gli.TvLastIdx"}); g.call("rs", K_MATH, "SelectString", inp={"A": "true", "B": "false", "bPickA": "@gr.TvRepeat"})
            return ["tv end idx ", "@a.ReturnValue", " at ", fstr(g, "f1", "@glt.TvLastTime"), " of ", fstr(g, "f2", "@gld.TvLastDur"), " repeat=", "@rs.ReturnValue"]
        l = lg(g, "en", parts)
        g.set("s1", "TvLastTime", inp={"TvLastTime": "@now.ReturnValue"}); g.set("s2", "TvLastDur", inp={"TvLastDur": "@dur.ReturnValue"}); g.set("s3", "TvLastIdx", inp={"TvLastIdx": idx})
        g.chain("entry", "bv", "bw", "bp", "bfp", "bfo", "fp0", "fz", "fsc", "fpv", "fnj"); g.chain("bw:else", "r0", "r1")
        g.chain("bfp:else", "bl", "sk", "lnj"); g.chain("bl:else", "be", *l, "bok", "z0", "br", "sfi", "sfp", "s1"); g.chain("be:else", "s1"); g.chain("bok:else", "s1"); g.chain("br:else", "s1")
        g.chain("s1", "s2", "s3")
        return fn("Tv End Tick", graph=g)

    def f_log_tick():
        """TVLOG: one line whenever the nearest TV's current video changes - "tv idx a -> b looping=<repeat title> holding=<E down>
        at <seconds played>"; tells whether a looping player still lets the TV go to its next video at the end."""
        g = G(); g.get("gta", "TvActor"); g.call("vt", K_SYS, "IsValid", inp={"Object": TV}); g.branch("bv", "@vt.ReturnValue")
        cur = tv(g, "ci", "current video index"); g.get("gl", "TvLogIdx"); g.call("ne", K_MATH, "NotEqual_IntInt", inp={"A": cur, "B": "@gl.TvLogIdx"}); g.branch("bn", "@ne.ReturnValue")
        def parts():
            g.call("a", K_STR, "Conv_IntToString", inp={"InInt": "@gl.TvLogIdx"}); g.call("b", K_STR, "Conv_IntToString", inp={"InInt": cur}); g.get("gr", "TvRepeat"); g.call("rs", K_MATH, "SelectString", inp={"A": "true", "B": "false", "bPickA": "@gr.TvRepeat"})
            g.call("hs", K_MATH, "SelectString", inp={"A": "true", "B": "false", "bPickA": tv(g, "hb", "holding button")})
            vp = tv(g, "vp", "VideoPlayer"); g.call("gt", E_MEDIAPLAYER, "GetTime", inp={"self": vp}); g.call("now", K_MATH, "GetTotalSeconds", inp={"A": "@gt.ReturnValue"})
            return ["tv idx ", "@a.ReturnValue", " -> ", "@b.ReturnValue", " looping=", "@rs.ReturnValue", " holding=", "@hs.ReturnValue", " at ", fstr(g, "f1", "@now.ReturnValue")]
        l = lg(g, "ix", parts)
        g.set("s", "TvLogIdx", inp={"TvLogIdx": cur}); g.chain("entry", "bv", "bn", *l, "s")
        return fn("Tv Log Tick", graph=g)

    return [f_sync_actor(), f_cur_file(), f_rows_fill(), f_set_list(), f_play_file(), f_select_list(), f_open_page(), f_add_cats(), f_vl_changed(), f_vl_name(), f_nav_row_context(),
            f_skip(), *[f_skip_fixed(n) for n in SKIPS], f_apply_sound(), f_toggle_repeat(), f_set_volume(), f_add_controls(), f_end_tick(), f_log_tick()]


def functions(ts, tt, create_widget, set_manager, ui):
    """Manager functions (gen_manager_ui passes its helpers as for navmap, and itself for its widget classes and menu helpers)."""
    out = [f_load_playlists(), f_save_playlists()]
    for P in KINDS: out += list_fns(P, ts) + menu_fns(P, ts, tt, create_widget, set_manager, ui)
    out += pose_fns(ts, tt, create_widget, set_manager, ui) + mute_fns(ui) + tv_fns(ts, tt, create_widget, set_manager, ui)
    return out


def test_hooks(g):
    """Custom events for tests/editor/test_playlists.py (in the manager's event graph, next to the drawer hooks). Python cannot read
    a user struct's fields: Test <P> Dump fills TmpDrawerIds / TmpDrawerNames / TmpDrawerItems (entries joined by "|" in order)."""
    g.custom("tpx0", "Test Playlists Reset"); g.call("tpx0_c", K_GS, "CreateSaveGameObject", inp={"SaveGameClass": SG_PLAYLISTS}); g.cast("tpx0_k", SG_PLAYLISTS, "@tpx0_c.ReturnValue")
    g.set("tpx0_s", "PlaylistSave", inp={"PlaylistSave": "@tpx0_k.AsSG_Playlists"}); g.chain("tpx0", "tpx0_c", "tpx0_s")
    g.custom("tpx1", "Test Playlists Reload"); g.set("tpx1_s", "PlaylistSave", inp={"PlaylistSave": "None"}); g.n("tpx1_l", "call_self", function="Load Playlists"); g.chain("tpx1", "tpx1_s", "tpx1_l")
    for P, (S, member, item_t) in KINDS.items():
        q = "tq" + P.lower()
        g.custom(q + "n", "Test %s New" % P, [param("item", item_t)]); g.n(q + "n_c", "call_self", function=P + " New", inp={"item": "@%sn.item" % q}); g.set(q + "n_s", "TmpDrawerId", inp={"TmpDrawerId": "@%sn_c.id" % q}); g.chain(q + "n", q + "n_c", q + "n_s")
        g.custom(q + "t", "Test %s Toggle" % P, [param("id", "int"), param("item", item_t)]); g.n(q + "t_c", "call_self", function=P + " Toggle Item", inp={"id": "@%st.id" % q, "item": "@%st.item" % q}); g.chain(q + "t", q + "t_c")
        g.custom(q + "mi", "Test %s Move Item" % P, [param("id", "int"), param("item", item_t), param("delta", "int")])
        g.n(q + "mi_c", "call_self", function=P + " Move Item", inp={"id": "@%smi.id" % q, "item": "@%smi.item" % q, "delta": "@%smi.delta" % q}); g.chain(q + "mi", q + "mi_c")
        g.custom(q + "r", "Test %s Rename" % P, [param("id", "int"), param("name", "string")]); g.n(q + "r_c", "call_self", function=P + " Rename", inp={"id": "@%sr.id" % q, "name": "@%sr.name" % q}); g.chain(q + "r", q + "r_c")
        g.custom(q + "m", "Test %s Move" % P, [param("id", "int"), param("delta", "int")]); g.n(q + "m_c", "call_self", function=P + " Move", inp={"id": "@%sm.id" % q, "delta": "@%sm.delta" % q}); g.chain(q + "m", q + "m_c")
        g.custom(q + "d", "Test %s Delete" % P, [param("id", "int")]); g.n(q + "d_c", "call_self", function=P + " Delete", inp={"id": "@%sd.id" % q}); g.chain(q + "d", q + "d_c")
        d = q + "u"; g.custom(d, "Test %s Dump" % P); clr = []
        for v_ in ("TmpDrawerIds", "TmpDrawerNames", "TmpDrawerItems"): g.get(d + "_g" + v_, v_); g.call(d + "_c" + v_, K_ARR, "Array_Clear", inp={"TargetArray": "@%s_g%s.%s" % (d, v_, v_)}); clr.append(d + "_c" + v_)
        g.n(d + "_ld", "call_self", function="Load Playlists"); g.foreach(d + "_fe", pl_arr(g, d + "_a", member)); g.brk(d + "_b", S, "@%s_fe.Array Element" % d)
        g.get(d + "_gi", "TmpDrawerIds"); g.call(d + "_ai", K_ARR, "Array_Add", inp={"TargetArray": "@%s_gi.TmpDrawerIds" % d, "NewItem": "@%s_b.Id" % d})
        g.get(d + "_gn", "TmpDrawerNames"); g.call(d + "_an", K_ARR, "Array_Add", inp={"TargetArray": "@%s_gn.TmpDrawerNames" % d, "NewItem": "@%s_b.Name" % d})
        g.set(d + "_j0", "TmpDrawerJoin", inp={"TmpDrawerJoin": ""}); g.foreach(d + "_fi", "@%s_b.Items" % d)
        if item_t == "name": g.call(d + "_is", K_STR, "Conv_NameToString", inp={"InName": "@%s_fi.Array Element" % d}); item = "@%s_is.ReturnValue" % d
        else: item = "@%s_fi.Array Element" % d
        g.get(d + "_gj", "TmpDrawerJoin"); g.call(d + "_c1", K_STR, "Concat_StrStr", inp={"A": "@%s_gj.TmpDrawerJoin" % d, "B": item}); g.call(d + "_c2", K_STR, "Concat_StrStr", inp={"A": "@%s_c1.ReturnValue" % d, "B": "|"})
        g.set(d + "_j1", "TmpDrawerJoin", inp={"TmpDrawerJoin": "@%s_c2.ReturnValue" % d})
        g.get(d + "_gt", "TmpDrawerItems"); g.get(d + "_gj2", "TmpDrawerJoin"); g.call(d + "_at", K_ARR, "Array_Add", inp={"TargetArray": "@%s_gt.TmpDrawerItems" % d, "NewItem": "@%s_gj2.TmpDrawerJoin" % d})
        g.chain(d, *clr, d + "_ld", d + "_fe"); g.chain(d + "_fe", d + "_ai", d + "_an", d + "_j0", d + "_fi"); g.chain(d + "_fi", d + "_j1"); g.chain(d + "_fi:Completed", d + "_at")
    # Poses page (no panel in the editor test: the data behind the sidebar and the tiles)
    g.custom("tpxp", "Test Pl Pick Cat", [param("name", "name")]); g.n("tpxp_c", "call_self", function="Pl Pick Cat", inp={"name": "@tpxp.name"}); g.set("tpxp_s", "PoseCat", inp={"PoseCat": "@tpxp_c.cat"}); g.chain("tpxp", "tpxp_c", "tpxp_s")
    g.custom("tpxs", "Test Pl Shown"); g.n("tpxs_c", "call_self", function="Collect Pose Rows"); g.n("tpxs_f", "call_self", function="Pl Fill Shown")
    g.get("tpxs_g", "PoseShow"); g.set("tpxs_s", "TmpNames", inp={"TmpNames": "@tpxs_g.PoseShow"}); g.get("tpxs_o", "PlOn"); g.set("tpxs_b", "TmpBool", inp={"TmpBool": "@tpxs_o.PlOn"}); g.chain("tpxs", "tpxs_c", "tpxs_f", "tpxs_s", "tpxs_b")
    g.custom("tpxc", "Test Pl Count", [param("id", "int")]); g.n("tpxc_c", "call_self", function="Count Pose Cats")
    g.n("tpxc_n", "call_self", function="Pose Cat Count", inp={"cat": key_of(g, "tpxc_k", "@tpxc.id"), "filtered": "false"}); g.set("tpxc_s", "TmpI", inp={"TmpI": "@tpxc_n.n"}); g.chain("tpxc", "tpxc_c", "tpxc_n", "tpxc_s")
    for P in KINDS:
        q = "tqa" + P.lower(); g.custom(q, "Test %s Action" % P, [param("name", "name")]); g.n(q + "_c", "call_self", function=P + " Menu Action", inp={"name": "@%s.name" % q}); g.chain(q, q + "_c")
    g.custom("tpxr", "Test Pl Restore"); g.set("tpxr_s", "PlRestored", inp={"PlRestored": "false"}); g.n("tpxr_c", "call_self", function="Pl Restore Cat"); g.chain("tpxr", "tpxr_s", "tpxr_c")
    g.custom("tpxf", "Test Playlist Finish Rename", [param("slot", "name"), param("name", "string")]); g.n("tpxf_c", "call_self", function="Playlist Finish Rename", inp={"slot": "@tpxf.slot", "name": "@tpxf.name"}); g.chain("tpxf", "tpxf_c")
    g.custom("tpxn", "Test Pl Pick Next", [param("id", "int"), param("idx", "int")]); g.set("tpxn_a", "ListPlayId", inp={"ListPlayId": "@tpxn.id"}); g.set("tpxn_b", "ListPlayIdx", inp={"ListPlayIdx": "@tpxn.idx"})
    g.n("tpxn_c", "call_self", function="Collect Pose Rows"); g.n("tpxn_p", "call_self", function="Pl Pick Next"); g.get("tpxn_r", "ListPlayRow"); g.set("tpxn_s", "TmpName", inp={"TmpName": "@tpxn_r.ListPlayRow"})
    g.get("tpxn_g", "ListPlayAt"); g.set("tpxn_i", "TmpI", inp={"TmpI": "@tpxn_g.ListPlayAt"}); g.set("tpxn_z", "ListPlayId", inp={"ListPlayId": "0"}); g.chain("tpxn", "tpxn_a", "tpxn_b", "tpxn_c", "tpxn_p", "tpxn_s", "tpxn_i", "tpxn_z")
    g.custom("tpxl", "Test Link Slider", [param("key", "name"), param("v", "float")]); g.n("tpxl_c", "call_self", function="Link Slider Changed", inp={"key": "@tpxl.key", "v": "@tpxl.v"}); g.chain("tpxl", "tpxl_c")
    g.custom("tpxm", "Test Pose Mute", [param("row", "name")]); g.n("tpxm_c", "call_self", function="Toggle Pose Muted", inp={"name": "@tpxm.row"}); g.n("tpxm_q", "call_self", function="Is Pose Muted", inp={"row": "@tpxm.row"})
    g.set("tpxm_s", "TmpBool", inp={"TmpBool": "@tpxm_q.yes"}); g.chain("tpxm", "tpxm_c", "tpxm_s")
    # TV playlists (tests/editor/test_tv_playlists.py sets TvActor to the stub TV's class default object)
    g.custom("tvx1", "Test Tv Set List", [param("id", "int")]); g.n("tvx1_c", "call_self", function="Tv Set List", inp={"id": "@tvx1.id"}); g.chain("tvx1", "tvx1_c")
    g.custom("tvx2", "Test Tv Rows", [param("shown", "int")]); g.set("tvx2_s", "TvShownList", inp={"TvShownList": "@tvx2.shown"}); g.n("tvx2_y", "call_self", function="Tv Sync Actor"); g.n("tvx2_f", "call_self", function="Tv Rows Fill")
    g.get("tvx2_g", "TvRowFiles"); g.set("tvx2_o", "TmpDrawerNames", inp={"TmpDrawerNames": "@tvx2_g.TvRowFiles"}); g.chain("tvx2", "tvx2_s", "tvx2_y", "tvx2_f", "tvx2_o")
    g.custom("tvx3", "Test Tv Reset"); g.set("tvx3_a", "TvListActor", inp={"TvListActor": "None"}); g.set("tvx3_b", "TvActiveList", inp={"TvActiveList": "0"}); g.set("tvx3_c", "TvShownList", inp={"TvShownList": "0"}); g.chain("tvx3", "tvx3_a", "tvx3_b", "tvx3_c")
    g.custom("tvx4", "Test Tv Menu File", [param("file", "string")]); g.set("tvx4_s", "TvContextFile", inp={"TvContextFile": "@tvx4.file"}); g.chain("tvx4", "tvx4_s")
    g.custom("tvx5", "Test Tv Actor", [param("tv", "object:/Script/Engine.Actor")]); g.cast("tvx5_k", "/Game/Project/Maps/JodisOffice/TV/TV_Actor", "@tvx5.tv"); g.set("tvx5_s", "TvActor", inp={"TvActor": "@tvx5_k.AsTV Actor"}); g.chain("tvx5", "tvx5_s")
