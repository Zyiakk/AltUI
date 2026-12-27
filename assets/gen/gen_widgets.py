"""Generates assets/40_widgets.json: panel and element widgets (thin; the logic lives in the manager)."""
import os, re, sys; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from bpdsl import *
import bodyscale_groups as bg
from bodyscale_ui import factor_text
import gen_move

MGR = M + "/BP_AltUIManager"
S_ITEM = M + "/S_ClothesItem"
T_ITEM = "struct:" + S_ITEM
W_PANEL = M + "/W_AltUI"
W_HEAD = M + "/W_GroupHeader"
W_TAB = M + "/W_SlotTab"
W_BTN = M + "/W_ClothesButton"
W_SUB = M + "/W_SubTab"
W_ROUND = M + "/W_RoundButton"; T_LIGHT = M + "/T_Light"; T_POWER = M + "/T_Power"; T_SWATCH = M + "/T_Swatch"; T_KEEP_OFF = M + "/T_KeepOff"; T_KEEP_ON = M + "/T_KeepOn"; T_PLUS = M + "/T_Plus"; T_MINUS = M + "/T_Minus"; T_CAM = M + "/T_Cam"; T_PHOTO = M + "/T_Photo"; T_COLORIZE = M + "/T_Colorize"
W_TOP = M + "/W_TopTab"
W_OUTFIT = M + "/W_OutfitButton"; W_LOOK = M + "/W_LookButton"; W_FACEBTN = M + "/W_FaceButton"; W_MODPRESETBTN = M + "/W_ModPresetButton"; W_BODYPRESETBTN = M + "/W_BodyPresetButton"; W_KODEXTILE = M + "/W_KodexTile"; W_RAGTILE = M + "/W_RagTile"; W_ENEMYTILE = M + "/W_EnemyTile"; W_LINKROW = M + "/W_LinkRow"; W_NAVROW = M + "/W_NavRow"; W_RAGPOSES = M + "/W_RagPoses"; W_TOOLTIP = M + "/W_Tooltip"; W_SECTION = M + "/W_ContentSection"; W_VALROW = M + "/W_ValueRow"
U_OVERLAY = "/Script/UMG.Overlay"; K_SLATE = "/Script/UMG.SlateBlueprintLibrary"
U_VBOX = "/Script/UMG.VerticalBox"; U_HBOX = "/Script/UMG.HorizontalBox"; U_SCROLL = "/Script/UMG.ScrollBox"
U_PROGRESS = "/Script/UMG.ProgressBar"; U_GRID = "/Script/UMG.GridPanel"; U_WRAP = "/Script/UMG.WrapBox"; U_SCALE = "/Script/UMG.ScaleBox"; U_SIZE = "/Script/UMG.SizeBox"; U_CANVAS = "/Script/UMG.CanvasPanel"; U_PANELW = "/Script/UMG.PanelWidget"

SC = 1.9   # global size factor (2560x1440)
def sz(v): return int(round(v * SC))
LIST_ROOM = sz(60)   # room below the last row of a virtual list: it can be scrolled up into the view
OUTFIT_GAP = sz(6) + 1   # space between outfit tiles (wrap box padding; the manager's row height adds it)
FULL = {"LayoutData": "(Anchors=(Minimum=(X=0,Y=0),Maximum=(X=1,Y=1)),Offsets=(Left=0,Top=0,Right=0,Bottom=0))"}
FILL = {"Size": "(SizeRule=Fill,Value=1)"}
COL_BG = "(R=0.02,G=0.02,B=0.03,A=0.88)"
# COL_* below are the widget-tree initial values only: at runtime every colour comes from the manager theme (Manager.Col*, theme.py)
# via Compute Colors / W_AltUI.Apply Theme; the defaults of theme.py mirror these values.
# tiles / chips: round box texture (white, tinted via BrushColor), 9-slice with 16px corners
T_ROUNDBOX = M + "/T_RoundBox"
T_CHECK_ON = M + "/T_CheckOn"; T_CHECK_OFF = M + "/T_CheckOff"
W_TXT = M + "/W_TextButton"; W_NAVMAP = M + "/W_NavMap"; W_MINIMAP = M + "/W_MiniMap"
W_NAMEROW = M + "/W_NameRow"; W_HSWATCH = M + "/W_HairSwatch"; W_CONFLICT = M + "/W_ConflictRow"; W_KODEXLOCK = M + "/W_KodexLockRow"; W_MANSEC = M + "/W_ManualSection"
SEARCH_FONT = 16; SEARCH_PAD = 7
CHECK_SIZE = int(round(sz(SEARCH_FONT) * 1.2 + 2 * sz(SEARCH_PAD) + 2 * sz(1)))   # = height of the search bar
COL_LINK = "(SpecifiedColor=(R=0.62,G=0.76,B=1.0,A=1))"
ROUNDBOX = "(ResourceObject=Texture2D'%s.T_RoundBox',ImageSize=(X=48,Y=48),DrawAs=Box,Margin=(Left=0.33,Top=0.33,Right=0.33,Bottom=0.33))" % T_ROUNDBOX
T_ROUNDFRAME = M + "/T_RoundFrame"
ROUNDFRAME = "(ResourceObject=Texture2D'%s.T_RoundFrame',ImageSize=(X=48,Y=48),DrawAs=Box,Margin=(Left=0.33,Top=0.33,Right=0.33,Bottom=0.33))" % T_ROUNDFRAME
COL_NONE = "(R=0,G=0,B=0,A=0)"
COL_ACCENT = "(R=0.75,G=0.10,B=0.10,A=1)"          # vanilla red (selection)
COL_FILL = "(R=0.02,G=0.02,B=0.03,A=0.80)"         # tile fill like vanilla
COL_FILL_HOVER = "(R=0.12,G=0.12,B=0.14,A=0.85)"
COL_FILL_WORN = "(R=0.04,G=0.14,B=0.06,A=0.85)"
COL_FILL_WORN_HOVER = "(R=0.10,G=0.24,B=0.12,A=0.90)"
COL_FRAME = "(R=1,G=1,B=1,A=0.35)"                 # thin light border
COL_FRAME_HOVER = "(R=1,G=1,B=1,A=0.90)"
COL_FRAME_WORN = "(R=0.20,G=0.80,B=0.30,A=0.90)"
COL_FRAME_LOCKED = "(R=1,G=1,B=1,A=0.12)"
COL_ROW = "(R=0,G=0,B=0,A=0.35)"                   # slot row
COL_ROW_HOVER = "(R=1,G=1,B=1,A=0.08)"
COL_ROW_SEL = "(R=1,G=1,B=1,A=0.10)"
COL_ROW_SEL_HOVER = "(R=1,G=1,B=1,A=0.16)"
COL_LINE = "(R=1,G=1,B=1,A=0.12)"                  # separator line
COL_CHIP = "(R=0,G=0,B=0,A=0.55)"                  # sub tab
COL_CHIP_HOVER = "(R=1,G=1,B=1,A=0.08)"
COL_CHIP_SEL = "(R=1,G=1,B=1,A=0.12)"
COL_CHIP_SEL_HOVER = "(R=1,G=1,B=1,A=0.18)"
COL_CHIP_FRAME = "(R=1,G=1,B=1,A=0.25)"
COL_CHIP_FRAME_HOVER = "(R=1,G=1,B=1,A=0.70)"
COL_MENU_HOVER = "(R=1,G=1,B=1,A=0.15)"
WHITE = "(SpecifiedColor=(R=1,G=1,B=1,A=1))"
GREY = "(SpecifiedColor=(R=0.6,G=0.6,B=0.6,A=1))"
HAND = {"bOverride_Cursor": "true", "Cursor": "Hand"}   # click cursor (CDO defaults of the element widgets)


def text(name, txt="", size=12, color=WHITE, wrap=False, slot=None, center=False, break_all=False, props_extra=None):
    p = {"Text": txt, "Font": "(Size=%d)" % sz(size), "ColorAndOpacity": color}
    if props_extra: p.update(props_extra)
    if wrap: p["AutoWrapText"] = True
    if break_all: p["WrappingPolicy"] = "AllowPerCharacterWrapping"   # like CSS word-break: break-all
    if center: p["Justification"] = "Center"
    return w(E_TEXT, name, props=p, slot=slot)


def obj_load_fns():
    """Objects "Load" box: Get Obj Load (the tick polls it like the looks filters), Set Obj Load (from ObjLoadIcons, no event)."""
    gg = G(); gg.get("g", "ObjLoadIcons"); gg.call("c", E_CHECK, "IsChecked", inp={"self": "@g.ObjLoadIcons"}); gg.link("c.ReturnValue", "return.yes")
    sg = G(); sg.get("g", "ObjLoadIcons"); sg.call("s", E_CHECK, "SetIsChecked", inp={"self": "@g.ObjLoadIcons", "InIsChecked": "@entry.yes"})
    # tooltip on box + label: what it does, and that it writes a picture file per object (Open Panel calls this once per new panel)
    sg.call("gop", E_USERWIDGET, "GetOwningPlayer"); sg.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); sg.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    sg.get("gmt", "Manager"); sg.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    sg.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": mt(sg, "tx", "Tip_ObjLoad")}); sg.get("gr", "ObjLoadRow"); sg.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gr.ObjLoadRow", "Widget": "@ctc.AsW_Tooltip"})
    sg.chain("entry", "s", "ctt", "stm", "tti", "stt")
    return [fn("Get Obj Load", outputs=[param("yes", "bool")], graph=gg, pure=True), fn("Set Obj Load", [param("yes", "bool")], graph=sg)]


def fit_image(name, wd, ht, slot=None, hidden=False):
    """SizeBox -> ScaleBox(ScaleToFit) -> Image: the icon keeps its aspect ratio (SetBrushFromTexture with bMatchSize=true)."""
    p = {"Visibility": "Hidden"} if hidden else None
    return sizebox(name + "Box", wd, ht, [w(U_SCALE, name + "Scale", props={"Stretch": "ScaleToFit"}, children=[w(E_IMAGE, name, props=p)])], slot=slot)


T_CHECK_FILL = M + "/T_CheckFill"; T_CHECK_INNER = M + "/T_CheckInner"; T_CHECK_ON_HOVER = M + "/T_CheckOnHover"


def check_style(size):
    """The check box draws only the tick (T_CheckOn, white: tinted by its style's ForegroundColor = ColCheck) and, under the mouse,
    a light glow; the box below it are two images of the overlay check_layers() puts around it (frame layer + fill layer like the
    search fields), so all three follow the theme (2026-10-19; before, one texture with fixed colours)."""
    def br(tex, tint="(R=1,G=1,B=1,A=1)"):
        return "(ResourceObject=Texture2D'%s.%s',ImageSize=(X=%d,Y=%d),DrawAs=Image,TintColor=(SpecifiedColor=%s))" % (tex, tex.rsplit("/", 1)[-1], size, size, tint)
    none = "(ImageSize=(X=%d,Y=%d),DrawAs=NoDrawType)" % (size, size)   # the size keeps the box from jumping between the states
    glow = br(T_CHECK_FILL, "(R=1,G=1,B=1,A=0.10)")
    return "(UncheckedImage=%s,UncheckedHoveredImage=%s,UncheckedPressedImage=%s,CheckedImage=%s,CheckedHoveredImage=%s,CheckedPressedImage=%s,Padding=(Left=0,Top=0,Right=0,Bottom=0),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (
        none, glow, glow, br(T_CHECK_ON), br(T_CHECK_ON_HOVER), br(T_CHECK_ON_HOVER))


def layer_image(name, tex, color, size=CHECK_SIZE):
    """Image of one check box layer, filling the overlay (HitTestInvisible: the clicks belong to the check box)."""
    return w(E_IMAGE, name, props={"Brush": "(ResourceObject=Texture2D'%s.%s',ImageSize=(X=%d,Y=%d),DrawAs=Image)" % (tex, tex.rsplit("/", 1)[-1], size, size),
                                   "ColorAndOpacity": color, "Visibility": "HitTestInvisible"}, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"})


def check_layers(tree):
    """Every CheckBox of a widget tree -> Overlay <name>Ov [<name>Under (frame layer), <name>Fill (fill layer), the check box] in its
    slot. Returns the check box names (Theme Check: colours them)."""
    names = []
    def walk(n):
        for i, c in enumerate(n.get("children") or []):
            if c.get("class") == E_CHECK:
                nm = c["name"]; names.append(nm); slot = c.pop("slot", None)
                c = dict(c, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"})
                n["children"][i] = w(U_OVERLAY, nm + "Ov", slot=slot, children=[layer_image(nm + "Under", T_CHECK_FILL, COL_CHIP_FRAME), layer_image(nm + "Fill", T_CHECK_INNER, COL_CHIP), c])
            else: walk(c)
    walk(tree); return names


def theme_check(g, name, tail, pre=""):
    """Compute Colors / Apply Theme part of a check box from check_layers(): its two layers and the tick (Manager.Theme Check Box)."""
    for lay, col in (("Under", "ColChipFrame"), ("Fill", "ColChip")):
        id = "%sck%s%s" % (pre, name, lay); g.get(id + "w", name + lay)
        g.call(id, E_IMAGE, "SetColorAndOpacity", inp={"self": "@%sw.%s%s" % (id, name, lay), "InColorAndOpacity": mcol(g, id + "c", col)}); tail.append(id)
    id = "%sck%s" % (pre, name); g.get(id + "w", name); g.get(id + "m", "Manager")
    g.call(id, MGR, "Theme Check Box", inp={"self": "@%sm.Manager" % id, "box": "@%sw.%s" % (id, name)}); tail.append(id)


def theme_edit(g, name, tail, bg=None, pre=""):
    """Compute Colors / Apply Theme part of a text field: Manager.Theme Edit Box (bg: a colour variable of the manager, None =
    transparent - the search fields sit in their own frame and fill)."""
    id = "%ste%s" % (pre, name); g.get(id + "w", name); g.get(id + "m", "Manager")
    g.call(id, MGR, "Theme Edit Box", inp={"self": "@%sm.Manager" % id, "box": "@%sw.%s" % (id, name), "bg": mcol(g, id + "c", bg) if bg else COL_NONE}); tail.append(id)


# scroll bars: AltUI's own thumb and track textures (white; gen_textures.scroll_thumb / scroll_track), tinted at runtime with ColScroll
# (Manager.Theme Scroll Box makes the brushes anew - the engine's own brushes carry their image as a file name a made brush loses)
T_SCROLL_THUMB = M + "/T_ScrollThumb"; T_SCROLL_TRACK_V = M + "/T_ScrollTrackV"; T_SCROLL_TRACK_H = M + "/T_ScrollTrackH"
def _bar_brush(tex, margin=None):
    return "(ResourceObject=Texture2D'%s.%s',ImageSize=(X=8,Y=8),DrawAs=%s%s)" % (tex, tex.rsplit("/", 1)[-1], "Box" if margin else "Image",
                                                                                 ",Margin=(Left=%g,Top=%g,Right=%g,Bottom=%g)" % ((margin,) * 4) if margin else "")
BAR_STYLE = "(VerticalTopSlotImage=%s,VerticalBottomSlotImage=%s,HorizontalTopSlotImage=%s,HorizontalBottomSlotImage=%s,NormalThumbImage=%s,HoveredThumbImage=%s,DraggedThumbImage=%s)" % (
    _bar_brush(T_SCROLL_TRACK_V), _bar_brush(T_SCROLL_TRACK_V), _bar_brush(T_SCROLL_TRACK_H), _bar_brush(T_SCROLL_TRACK_H),
    _bar_brush(T_SCROLL_THUMB, 0.25), _bar_brush(T_SCROLL_THUMB, 0.25), _bar_brush(T_SCROLL_THUMB, 0.25))


def bar_styles(tree):
    """Every ScrollBox of a widget tree gets BAR_STYLE; returns their names (Apply Theme: Manager.Theme Scroll Box)."""
    names = []
    def walk(n):
        if n.get("class") == U_SCROLL: names.append(n["name"]); n["props"] = dict(n.get("props") or {}, WidgetBarStyle=BAR_STYLE)
        for c in n.get("children") or []: walk(c)
    walk(tree); return names


def tile_scale(g, tail, boxes, scale_pin=None):
    """Multiply SizeBox sizes by Manager.TileScale, or by scale_pin (outfit / look tiles have sizes of their own) (init chain);
    ht None = width only (the height follows the content)."""
    if scale_pin is None:
        g.get("tsm", "Manager"); g.get("tsv", "TileScale", cls=MGR); g.link("tsm.Manager", "tsv.self"); scale_pin = "@tsv.TileScale"
    for name, wd, ht in boxes:
        g.call("tw_" + name, K_MATH, "Multiply_FloatFloat", inp={"A": str(float(sz(wd))), "B": scale_pin})
        g.get("tg_" + name, name); g.call("tsw_" + name, U_SIZE, "SetWidthOverride", inp={"self": "@tg_%s.%s" % (name, name), "InWidthOverride": "@tw_%s.ReturnValue" % name})
        tail.append("tsw_" + name)
        if ht is None: continue
        g.call("th_" + name, K_MATH, "Multiply_FloatFloat", inp={"A": str(float(sz(ht))), "B": scale_pin})
        g.get("tg2_" + name, name); g.call("tsh_" + name, U_SIZE, "SetHeightOverride", inp={"self": "@tg2_%s.%s" % (name, name), "InHeightOverride": "@th_%s.ReturnValue" % name})
        tail.append("tsh_" + name)


INV_AREA_TINT = "(R=1,G=1,B=1,A=0.05)"   # = the tinted rows of the slot conflicts
AREA_FRAME = "(R=1,G=1,B=1,A=0.16)"      # a slightly brighter white rim around those surfaces


def framed(name, content, pad):
    """Overlay: content (inner padding `pad` = (l, t, r, b) before sz) and on top the round outline (no hits) - the child of a
    see-through round surface whose own padding is 0, so the rim sits on its edge."""
    return w(U_OVERLAY, name, children=[
        dict(content, slot=dict(content.get("slot") or {}, HorizontalAlignment="HAlign_Fill", VerticalAlignment="VAlign_Fill",
                                Padding="(Left=%d,Top=%d,Right=%d,Bottom=%d)" % tuple(sz(v) for v in pad))),
        w(E_IMAGE, name + "Rim", props={"Brush": ROUNDFRAME, "ColorAndOpacity": AREA_FRAME, "Visibility": "HitTestInvisible"},
          slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"})])


def inv_area(area, scroll, lst, hidden=False):
    """Inventory list on a rounded light surface: inner padding left / bottom (the section headings bring their own top gap),
    little on the right so the scroll bar stays at the edge. hidden: collapsed until switched on (the catalogue)."""
    return roundbox(area, INV_AREA_TINT, 0, slot=FILL, props=dict({"Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, **({"Visibility": "Collapsed"} if hidden else {})),
                    children=[framed(area + "Ov", w(U_SCROLL, scroll, props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, lst, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)})]),
                                     (10, 0, 3, 10))])


def inv_head_btns(name):
    """Inventory list head: box for the fold ("...") and full-height chips the manager puts in (Inv Head Chips)."""
    return w(U_HBOX, name, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)})


def roundbox(name, color, pad, children, props=None, slot=None):
    """Border with the round box texture (frame or fill)."""
    p = {"Background": ROUNDBOX, "BrushColor": color, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(pad),) * 4)}
    if props: p.update(props)
    return w(E_BORDER, name, props=p, slot=slot, children=children)


IMAGE_TINT = 0.4   # button image: tinted this far towards the state colour (hover, selection show through)


def hover_parts(cls, frame, fill, image=False):
    """Hover mechanics: variables Base*/Hover*, function `Apply Colors(hover)` and event graph OnMouseEnter/Leave.
    frame/fill = name of the border widget (frame optional). image: with a button image (Options > Theme, Manager.ButtonOn) the fill
    draws Manager.ButtonBrush (M_ImageBox: the picture cut to the round box) tinted towards the state colour, at the tile opacity.
    Returns (variables, functions, event_graph)."""
    names = [n for n in (("Frame", frame), ("Fill", fill)) if n[1]]
    vars_ = [var(pre + part, S_LINCOLOR) for part, _ in names for pre in ("Base", "Hover")]
    g = G(); chain = ["entry"]
    for part, wn in names:
        g.get("gb" + part, "Base" + part); g.get("gh" + part, "Hover" + part)
        g.call("c" + part, K_MATH, "SelectColor", inp={"A": "@gh%s.Hover%s" % (part, part), "B": "@gb%s.Base%s" % (part, part), "bPickA": "@entry.hover"})
        g.get("gw" + part, wn); g.call("s" + part, E_BORDER, "SetBrushColor", inp={"self": "@gw%s.%s" % (part, wn), "InBrushColor": "@c%s.ReturnValue" % part})
        chain.append("s" + part)
    if image and fill:
        g.get("img_m", "Manager"); g.call("img_v", K_SYS, "IsValid", inp={"Object": "@img_m.Manager"})
        g.get("img_on", "ButtonOn", cls=MGR); g.link("img_m.Manager", "img_on.self"); g.call("img_a", K_MATH, "BooleanAND", inp={"A": "@img_v.ReturnValue", "B": "@img_on.ButtonOn"})
        g.branch("img_b", "@img_a.ReturnValue"); g.get("img_br", "ButtonBrush", cls=MGR); g.link("img_m.Manager", "img_br.self")
        g.get("img_w", fill); g.call("img_sb", E_BORDER, "SetBrush", inp={"self": "@img_w." + fill, "InBrush": "@img_br.ButtonBrush"})
        g.call("img_l", K_MATH, "LinearColorLerp", inp={"A": "(R=1,G=1,B=1,A=1)", "B": "@cFill.ReturnValue", "Alpha": str(IMAGE_TINT)}); g.call("img_k", K_MATH, "BreakColor", inp={"InColor": "@img_l.ReturnValue"})
        g.get("img_ta", "TileAlpha", cls=MGR); g.link("img_m.Manager", "img_ta.self")
        g.call("img_c", K_MATH, "MakeColor", inp={"R": "@img_k.R", "G": "@img_k.G", "B": "@img_k.B", "A": "@img_ta.TileAlpha"})
        g.get("img_w2", fill); g.call("img_sc", E_BORDER, "SetBrushColor", inp={"self": "@img_w2." + fill, "InBrushColor": "@img_c.ReturnValue"})
        chain += ["img_b", "img_sb", "img_sc"]
    g.chain(*chain)
    eg = G()
    eg.event("en", E_USERWIDGET, "OnMouseEnter"); eg.n("ae", "call_self", function="Apply Colors", inp={"hover": "true"}); eg.chain("en", "ae")
    eg.event("lv", E_USERWIDGET, "OnMouseLeave"); eg.n("al", "call_self", function="Apply Colors", inp={"hover": "false"}); eg.chain("lv", "al")
    return vars_, [fn("Apply Colors", [param("hover", "bool")], graph=g)], eg


def set_colors(g, part, base, hover, tail):
    """Init helper: set Base<part>/Hover<part> (values = colour literals or pin refs); appends the node ids to tail."""
    g.set("sb" + part, "Base" + part, inp={"Base" + part: base}); g.set("sh" + part, "Hover" + part, inp={"Hover" + part: hover})
    tail += ["sb" + part, "sh" + part]


def sizebox(name, wd, ht, children, slot=None):
    """ht None: width only - the height follows the content."""
    p = {"bOverride_WidthOverride": True, "WidthOverride": sz(wd)}
    if ht is not None: p.update({"bOverride_HeightOverride": True, "HeightOverride": sz(ht)})
    return w(U_SIZE, name, props=p, slot=slot, children=children)


# Tiles are a little wider than their centred content (icon / photo): TILE_SIDE is that slack per side, so the fill's padding
# above and below adds it too - the content sits at the same distance from all four edges. The height follows the content;
# a wrap box row stretches its tiles to the tallest one (tile lists add with VAlign_Fill).
TILE_PAD = 4; TILE_SIDE = 3
TILE_LISTS = {"OutfitList", "LooksList", "BagWorn", "BagList", "HairList", "HairFavList", "LookList", "LookFavList", "FaceTiles", "ModPresetTiles", "BodyPresetTiles", "PoseList", "PoseFavList",
              "WeaponModelList", "WeaponList", "WeaponFavList"}
TILE_FILL_PAD = "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(TILE_PAD), sz(TILE_PAD + TILE_SIDE), sz(TILE_PAD), sz(TILE_PAD + TILE_SIDE))


def mt(g, id, key):
    """Manager.T(key) (pure) -> text pin; widgets know the manager through the variable Manager."""
    g.get(id + "_m", "Manager"); g.call(id, MGR, "T", inp={"self": "@%s_m.Manager" % id, "key": key}); return "@%s.text" % id


def converted_only(g, p, widget, tip_on, tail, opacity_of=None, tip_enabled=None, tip_var=None):
    """Body support (2026-11-09): `widget` enabled (full opacity) on a converted body, else disabled and dimmed; the hint "only with converted
    bodies" as W_Tooltip on `tip_on` - a widget that stays enabled around it (an enabled ancestor shows the tooltip over the disabled part).
    Enabled: no tooltip, or the string key tip_enabled (what the row does and where it works). Uses the function's input `enabled`.
    tip_var: a text variable of the widget that holds the greyed-out hint instead (empty: Tip_ConvertedOnly as before)."""
    g.get(p + "gw", widget); g.call(p + "en", E_WIDGET, "SetIsEnabled", inp={"self": "@%sgw.%s" % (p, widget), "bInIsEnabled": "@entry.enabled"})
    g.call(p + "op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.4", "bPickA": "@entry.enabled"})
    g.get(p + "gw2", opacity_of or widget); g.call(p + "ro", E_WIDGET, "SetRenderOpacity", inp={"self": "@%sgw2.%s" % (p, opacity_of or widget), "InOpacity": "@%sop.ReturnValue" % p})
    if tip_on is None:   # dimmed only; another call puts the hint on the row
        g.chain(p + "en", p + "ro"); tail.append((p + "en", [p + "ro"])); return
    g.branch(p + "b", "@entry.enabled")
    if tip_enabled:
        g.call(p + "egop", E_USERWIDGET, "GetOwningPlayer"); g.call(p + "ectt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@%segop.ReturnValue" % p}); g.cast(p + "ectc", W_TOOLTIP, "@%sectt.ReturnValue" % p)
        g.get(p + "egmt", "Manager"); g.n(p + "estm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@%sectc.AsW_Tooltip" % p, "Manager": "@%segmt.Manager" % p})
        g.call(p + "etti", W_TOOLTIP, "Init", inp={"self": "@%sectc.AsW_Tooltip" % p, "text": mt(g, p + "etx", tip_enabled)})
        g.get(p + "gt", tip_on); g.call(p + "nt", E_WIDGET, "SetToolTip", inp={"self": "@%sgt.%s" % (p, tip_on), "Widget": "@%sectc.AsW_Tooltip" % p})
        g.chain(p + "b", p + "ectt", p + "estm", p + "etti", p + "nt")
    else:
        g.get(p + "gt", tip_on); g.call(p + "nt", E_WIDGET, "SetToolTip", inp={"self": "@%sgt.%s" % (p, tip_on), "Widget": "None"})
    g.call(p + "gop", E_USERWIDGET, "GetOwningPlayer"); g.call(p + "ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@%sgop.ReturnValue" % p}); g.cast(p + "ctc", W_TOOLTIP, "@%sctt.ReturnValue" % p)
    g.get(p + "gmt", "Manager"); g.n(p + "stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@%sctc.AsW_Tooltip" % p, "Manager": "@%sgmt.Manager" % p})
    if tip_var:   # the widget's own hint (W_FaceRow.SupportTip: face shape rows), empty = the usual one
        g.get(p + "gtv", tip_var); g.call(p + "tve", K_TXT, "TextIsEmpty", inp={"InText": "@%sgtv.%s" % (p, tip_var)})
        g.call(p + "tvs", K_TXT, "Conv_TextToString", inp={"InText": "@%sgtv.%s" % (p, tip_var)})
        g.call(p + "tvc", K_MATH, "SelectString", inp={"A": mts(g, p + "tx", "Tip_ConvertedOnly"), "B": "@%stvs.ReturnValue" % p, "bPickA": "@%stve.ReturnValue" % p})
        g.call(p + "tvt", K_TXT, "Conv_StringToText", inp={"InString": "@%stvc.ReturnValue" % p}); tip = "@%stvt.ReturnValue" % p
    elif not tip_enabled: tip = mt(g, p + "tx", "Tip_ConvertedOnly")
    else:   # not converted: the full text below the hint, so the limits are clear before switching bodies
        g.call(p + "dc1", K_STR, "Concat_StrStr", inp={"A": mts(g, p + "dco", "Tip_ConvertedOnly"), "B": "\n\n"})
        g.call(p + "dc2", K_STR, "Concat_StrStr", inp={"A": "@%sdc1.ReturnValue" % p, "B": mts(g, p + "dfu", tip_enabled)})
        g.call(p + "dct", K_TXT, "Conv_StringToText", inp={"InString": "@%sdc2.ReturnValue" % p}); tip = "@%sdct.ReturnValue" % p
    g.call(p + "tti", W_TOOLTIP, "Init", inp={"self": "@%sctc.AsW_Tooltip" % p, "text": tip})
    g.get(p + "gt2", tip_on); g.call(p + "st", E_WIDGET, "SetToolTip", inp={"self": "@%sgt2.%s" % (p, tip_on), "Widget": "@%sctc.AsW_Tooltip" % p})
    g.chain(p + "en", p + "ro", p + "b"); g.chain(p + "b:else", p + "ctt", p + "stm", p + "tti", p + "st")
    if not tip_enabled: g.chain(p + "b", p + "nt")
    tail.append((p + "en", [p + "nt", p + "st"]))


def chain_converted(g, tail):
    """Chain the entries of `tail`: plain node ids, or (head, [ends]) from converted_only - every end goes on to the next entry."""
    prev = []
    for t in tail:
        head, ends = (t, [t]) if isinstance(t, str) else t
        for e in prev: g.chain(e, head)
        prev = ends


def mts(g, id, key):
    """Manager.T(key) as a string pin."""
    g.call(id + "_2s", K_TXT, "Conv_TextToString", inp={"InText": mt(g, id, key)}); return "@%s_2s.ReturnValue" % id


def mouse_down_override(left_fn, right_fn, arg_var, pin="name", split=False):
    """OnMouseButtonDown: right mouse button -> right_fn, else left_fn (manager function with one argument `pin`). Remembers the widget as Manager.LastButton.
    split: a "+" tile split in two photo modes (SplitTile) - a left click in the lower half of the Split box sets Manager.PhotoView
    (photo along the current camera instead of from the front), everything else clears it."""
    g = G()
    g.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"})
    g.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"})
    g.branch("b", "@isr.ReturnValue")
    g.get("gm0", "Manager"); g.self_("me0"); g.n("slb", "set", var="LastButton", cls=MGR, inp={"self": "@gm0.Manager", "LastButton": "@me0.self"})
    g.get("gm", "Manager"); g.get("ga", arg_var)
    g.call("r", MGR, right_fn, inp={"self": "@gm.Manager", pin: "@ga." + arg_var})
    g.get("gm2", "Manager"); g.get("ga2", arg_var)
    g.call("l", MGR, left_fn, inp={"self": "@gm2.Manager", pin: "@ga2." + arg_var})
    g.call("h", K_WBL, "Handled"); g.link("h.ReturnValue", "return.ReturnValue")
    if split:
        g.call("ssp", K_IN, "PointerEvent_GetScreenSpacePosition", inp={"Input": "@entry.MouseEvent"})
        g.get("gst", "SplitTile"); g.call("pv", K_MATH, "BooleanAND", inp={"A": "@gst.SplitTile", "B": split_lower(g, "sl", "@ssp.ReturnValue")})
        g.get("gm3", "Manager"); g.n("spv", "set", var="PhotoView", cls=MGR, inp={"self": "@gm3.Manager", "PhotoView": "@pv.ReturnValue"})
        g.chain("entry", "slb", "b", "r", "return"); g.chain("b:else", "spv", "l", "return")
    else:
        g.chain("entry", "slb", "b", "r", "return"); g.chain("b:else", "l", "return")
    return fn("OnMouseButtonDown", override=True, graph=g)


SPLIT_SIDE = 1; SPLIT_GAP = 5; SPLIT_EDGE = 2   # split "+" tile: text to the sides, to the line between the halves, to the top / bottom edge


def photo_split():
    """The "+" tile of a photo: upper half "from the front", lower half "as seen" (the click side is decided in OnMouseButtonDown).
    It lies over the tile's whole content (overlay TileOv): the content stays in the layout but hidden, so the halves fill the tile
    also when its row is taller."""
    def half(name, label, top, bottom):   # a background of its own: Tick lights up the half under the mouse (split_tick)
        # sides: only SPLIT_SIDE (the Split box keeps TILE_SIDE) - with the tile content's full padding the text had a column of
        # a few letters and "front" ran into the line (play test 2026-10-29); top / bottom: room to the line between the halves
        return w(E_BORDER, name, props={"Background": ROUNDBOX, "BrushColor": "(R=0,G=0,B=0,A=0)", "HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center",
                                        "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(SPLIT_SIDE), sz(top), sz(SPLIT_SIDE), sz(bottom))},
                 slot={"Size": "(SizeRule=Fill,Value=1)", "HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"},
                 children=[text(label, "+", 10, WHITE, wrap=True, center=True)])
    # the fill pads the sides by TILE_PAD only (the content's own slack makes the rest): TILE_SIDE more, so the halves sit
    # as far from all four edges as the other tiles' content
    return w(U_VBOX, "Split", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill",
                                                                     "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(TILE_SIDE), sz(TILE_SIDE))}, children=[
        half("SplitFrontBg", "SplitFront", SPLIT_EDGE, SPLIT_GAP),
        w(U_SIZE, "SplitLineBox", props={"bOverride_HeightOverride": True, "HeightOverride": max(1, sz(1))}, slot={"HorizontalAlignment": "HAlign_Fill"},
          children=[w(E_BORDER, "SplitLine", props={"BrushColor": COL_FRAME})]),
        half("SplitViewBg", "SplitView", SPLIT_GAP, SPLIT_EDGE)])


def with_split(tree):
    """Put photo_split() over the tile's content: Fill -> TileOv [VB, Split]."""
    def walk(n):
        if n.get("name") == "Fill":
            n["children"] = [w(U_OVERLAY, "TileOv", children=[dict(n["children"][0], slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}), photo_split()])]
            return True
        return any(walk(c) for c in n.get("children", []))
    assert walk(tree); return tree


def split_lower(g, id, abs_pin):
    """Pure: is the absolute point `abs_pin` in the lower half of the Split box? -> bool pin."""
    g.get(id + "g", "Split"); g.call(id + "geo", E_WIDGET, "GetCachedGeometry", inp={"self": "@%sg.Split" % id})
    g.call(id + "loc", K_SLATE, "AbsoluteToLocal", inp={"Geometry": "@%sgeo.ReturnValue" % id, "AbsoluteCoordinate": abs_pin})
    g.call(id + "siz", K_SLATE, "GetLocalSize", inp={"Geometry": "@%sgeo.ReturnValue" % id})
    g.call(id + "bl", K_MATH, "BreakVector2D", inp={"InVec": "@%sloc.ReturnValue" % id}); g.call(id + "bs", K_MATH, "BreakVector2D", inp={"InVec": "@%ssiz.ReturnValue" % id})
    g.call(id + "h", K_MATH, "Multiply_FloatFloat", inp={"A": "@%sbs.Y" % id, "B": "0.5"})
    g.call(id + "lo", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@%sbl.Y" % id, "B": "@%sh.ReturnValue" % id}); return "@%slo.ReturnValue" % id


def split_tick(tk, start, cont):
    """Tick part of a split "+" tile: the half under the mouse gets the hover fill, the tile's own fill stays at its base colour
    (otherwise both halves would light up together). Runs from `start`, continues with `cont`; does nothing unless SplitTile."""
    tk.get("gst", "SplitTile"); tk.branch("bst", "@gst.SplitTile")
    tk.call("hov", E_WIDGET, "IsHovered"); tk.call("mp", "/Script/UMG.WidgetLayoutLibrary", "GetMousePositionOnPlatform")
    low = split_lower(tk, "sl", "@mp.ReturnValue"); tk.call("nlo", K_MATH, "Not_PreBool", inp={"A": low})
    tk.call("fon", K_MATH, "BooleanAND", inp={"A": "@hov.ReturnValue", "B": "@nlo.ReturnValue"}); tk.call("von", K_MATH, "BooleanAND", inp={"A": "@hov.ReturnValue", "B": low})
    hc = mcol(tk, "chv", "ColFillHover")
    tk.call("cf", K_MATH, "SelectColor", inp={"A": hc, "B": "(R=0,G=0,B=0,A=0)", "bPickA": "@fon.ReturnValue"})
    tk.call("cv", K_MATH, "SelectColor", inp={"A": hc, "B": "(R=0,G=0,B=0,A=0)", "bPickA": "@von.ReturnValue"})
    tk.get("gfb", "SplitFrontBg"); tk.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gfb.SplitFrontBg", "InBrushColor": "@cf.ReturnValue"})
    tk.get("gvb", "SplitViewBg"); tk.call("sv", E_BORDER, "SetBrushColor", inp={"self": "@gvb.SplitViewBg", "InBrushColor": "@cv.ReturnValue"})
    tk.get("gbf", "BaseFill"); tk.get("gfl", "Fill"); tk.call("sfl", E_BORDER, "SetBrushColor", inp={"self": "@gfl.Fill", "InBrushColor": "@gbf.BaseFill"})
    tk.chain(start, "bst", "mp", "sf", "sv", "sfl", cont); tk.chain("bst:else", cont)   # mp: impure, needs the exec


def split_init(g, id, on_pin, front_key=None, view_key=None):
    """Init part: SplitTile = on_pin; the split visible, each half with its full caption (string keys front_key / view_key), the plain
    plus and the bottom Label collapsed - or the other way round.
    Returns (first exec id, [the two exec ids to continue from]). While split, the content VB is hidden (keeps its size)."""
    g.set(id + "st", "SplitTile", inp={"SplitTile": on_pin}); g.branch(id + "b", on_pin)
    g.get(id + "g1", "Split"); g.call(id + "v1", E_WIDGET, "SetVisibility", inp={"self": "@%sg1.Split" % id, "InVisibility": "Visible"})
    g.get(id + "g2", "Plus"); g.call(id + "c2", E_WIDGET, "SetVisibility", inp={"self": "@%sg2.Plus" % id, "InVisibility": "Collapsed"})
    g.get(id + "g3", "SplitFront"); g.call(id + "t3", E_TEXT, "SetText", inp={"self": "@%sg3.SplitFront" % id, "InText": mt(g, id + "m3", front_key) if front_key else ""})
    g.get(id + "g4", "SplitView"); g.call(id + "t4", E_TEXT, "SetText", inp={"self": "@%sg4.SplitView" % id, "InText": mt(g, id + "m4", view_key) if view_key else ""})
    g.get(id + "g8", "VB"); g.call(id + "c8", E_WIDGET, "SetVisibility", inp={"self": "@%sg8.VB" % id, "InVisibility": "Hidden"})
    g.get(id + "g5", "Split"); g.call(id + "c5", E_WIDGET, "SetVisibility", inp={"self": "@%sg5.Split" % id, "InVisibility": "Collapsed"})
    g.get(id + "ga", "VB"); g.call(id + "va", E_WIDGET, "SetVisibility", inp={"self": "@%sga.VB" % id, "InVisibility": "Visible"})
    g.chain(id + "st", id + "b", id + "v1", id + "c2", id + "t3", id + "t4", id + "c8"); g.chain(id + "b:else", id + "c5", id + "va")
    return id + "st", [id + "c8", id + "va"]


# ---------------- Theme helpers ----------------
def mcol(g, id, name):
    """Manager.<name> (derived theme colour ColX, or any manager variable) -> pin."""
    g.get(id + "_m", "Manager"); g.get(id, name, cls=MGR); g.link(id + "_m.Manager", id + ".self"); return "@%s.%s" % (id, name)


def text_color(g, id, widget, color_pin, tail):
    """TextBlock.SetColorAndOpacity(SlateColor(colour))."""
    g.make(id + "_sc", "/Script/SlateCore.SlateColor", SpecifiedColor=color_pin)
    g.get(id + "_w", widget); g.call(id, E_TEXT, "SetColorAndOpacity", inp={"self": "@%s_w.%s" % (id, widget), "InColorAndOpacity": "@%s_sc.SlateColor" % id}); tail.append(id)


def brush(g, id, widget, color_pin, tail):
    g.get(id + "_w", widget); g.call(id, E_BORDER, "SetBrushColor", inp={"self": "@%s_w.%s" % (id, widget), "InBrushColor": color_pin}); tail.append(id)


def refresh_fn():
    """Refresh Theme: recompute the colours from Manager.Col* and apply them for the current hover state.
    Called by W_AltUI.Apply Theme for the elements that stay visible while the theme is edited (Options page); every other page is
    rebuilt when it is selected. Replaces the former per-widget Tick that compared ThemeSeen with Manager.ThemeVersion every frame."""
    g = G(); g.n("cc", "call_self", function="Compute Colors"); g.call("hov", E_WIDGET, "IsHovered")
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "@hov.ReturnValue"}); g.chain("entry", "cc", "ap")
    return fn("Refresh Theme", graph=g)


def compute_fn(g):
    return fn("Compute Colors", graph=g)


def reset_rename(g, tail, label):
    """Init of a renameable tile: a rename still open on it ends without a word (tiles of the virtual lists are reused for other
    entries); the keyboard focus stays where it is."""
    g.set("rr_se", "Editing", inp={"Editing": "false"}); g.get("rr_ge", "NameEdit"); g.call("rr_hv", E_WIDGET, "SetVisibility", inp={"self": "@rr_ge.NameEdit", "InVisibility": "Collapsed"})
    g.get("rr_gl", label); g.call("rr_sl", E_WIDGET, "SetVisibility", inp={"self": "@rr_gl.%s" % label, "InVisibility": "Visible"}); tail += ["rr_se", "rr_hv", "rr_sl"]


def rename_tick(split=False, pre=None):
    """Tick of the renameable tiles: Editing and the text field lost the keyboard focus -> End Rename. split: then the split_tick part.
    pre: a function of the tile called first."""
    tk = G(); start = "entry"
    # Blueprint boolean operators evaluate both inputs. Gate widget calls on the exec path.
    if pre:
        tk.get("pending", "VarsPending"); tk.branch("fit", "@pending.VarsPending")
        tk.n("pre", "call_self", function=pre); tk.chain("entry", "fit", "pre"); start = "pre"
    tk.get("ged", "Editing"); tk.branch("editing", "@ged.Editing")
    tk.get("ge", "NameEdit"); tk.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.NameEdit"})
    tk.branch("focused", "@hf.ReturnValue"); tk.n("er", "call_self", function="End Rename")
    if split: split_tick(tk, start, "editing")
    else: tk.chain(start, "editing")
    if pre: tk.chain("fit:else", "bst" if split else "editing")
    tk.chain("editing", "focused"); tk.chain("focused:else", "er")
    return tk


# ---------------- W_Tooltip (dark round box + text; the engine default tooltip is unreadably small at the panel scale) ----------------
TIP_WRAP = sz(640)   # lines wrap at about 80 characters: a long tip (the shared-name list of Manage) ran off the screen in one line, at sz(320) (~40) off the top
def w_tooltip():
    tree = roundbox("Frame", COL_FRAME, 1, [roundbox("Fill", "(R=0.05,G=0.05,B=0.06,A=0.96)", 6, [text("Tip", "", 12, WHITE, props_extra={"WrapTextAt": TIP_WRAP})])])
    g = G(); g.get("gt", "Tip"); g.call("st", E_TEXT, "SetText", inp={"self": "@gt.Tip", "InText": "@entry.text"}); g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "st", "cc")
    c = G(); tail = ["entry"]
    brush(c, "sf", "Frame", mcol(c, "cf", "ColFrame"), tail); brush(c, "sb", "Fill", mcol(c, "cb", "ColMenuBg"), tail); text_color(c, "tc", "Tip", mcol(c, "ct", "ColText"), tail); c.chain(*tail)
    return blueprint(W_TOOLTIP, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("text", "text")], graph=g), compute_fn(c)], widget_tree=tree)


# ---------------- W_GroupHeader ----------------
def w_group_header():
    tree = w(E_BORDER, "Bg", props={"BrushColor": "(R=0.0,G=0.0,B=0.0,A=0.0)", "Padding": "(Left=15,Top=19,Right=15,Bottom=8)"},
             children=[text("Label", "Gruppe", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))")])
    g = G(); g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "st", "cc")
    c = G(); tail = ["entry"]; text_color(c, "tc", "Label", mcol(c, "ch", "ColHead"), tail); c.chain(*tail)
    return blueprint(W_HEAD, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("caption", "text")], graph=g), compute_fn(c)], widget_tree=tree)


# ---------------- W_ContentSection (content view: heading + tiles + optional note line) ----------------
def w_content_section():
    tree = w(U_VBOX, "VB", children=[
        text("Header", "Section", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(12), sz(6))}),
        text("SmallHeader", "", 12, WHITE, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(5))}, props_extra={"Visibility": "Collapsed"}),
        w(U_WRAP, "Tiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}),
        w(U_VBOX, "Table", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Left", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}),
        w(E_TEXT, "Note", props={"Text": "", "Font": "(Size=%d)" % sz(12), "ColorAndOpacity": GREY, "Visibility": "Collapsed", "AutoWrapText": True}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)})])
    g = G(); g.get("gh", "Header"); g.call("st", E_TEXT, "SetText", inp={"self": "@gh.Header", "InText": "@entry.caption"}); g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "st", "cc")
    a = G(); a.get("gt", "Tiles"); a.call("ad", U_WRAP, "AddChildToWrapBox", inp={"self": "@gt.Tiles", "Content": "@entry.widget"})
    a.call("va", "/Script/UMG.WrapBoxSlot", "SetVerticalAlignment", inp={"self": "@ad.ReturnValue", "InVerticalAlignment": "VAlign_Fill"}); a.chain("entry", "ad", "va")
    n = G(); n.get("gn", "Note"); n.call("sn", E_TEXT, "SetText", inp={"self": "@gn.Note", "InText": "@entry.text"})
    n.get("gn2", "Note"); n.call("vn", E_WIDGET, "SetVisibility", inp={"self": "@gn2.Note", "InVisibility": "Visible"}); n.chain("entry", "sn", "vn")
    # table of text values (W_ValueRow): value rows striped alternately, a header row starts the count again
    r = G(); r.get("gt", "Table"); r.call("ad", U_VBOX, "AddChildToVerticalBox", inp={"self": "@gt.Table", "Content": "@entry.row"})
    r.get("gt2", "Table"); r.call("vt", E_WIDGET, "SetVisibility", inp={"self": "@gt2.Table", "InVisibility": "Visible"})
    r.get("gh", "Header", cls=W_VALROW); r.link("entry.row", "gh.self"); r.branch("bh", "@gh.Header")
    r.set("rc0", "RowCount", inp={"RowCount": "0"})
    r.get("grc", "RowCount"); r.call("odd", K_MATH, "Percent_IntInt", inp={"A": "@grc.RowCount", "B": "2"}); r.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@odd.ReturnValue", "B": "1"})
    r.call("ss", W_VALROW, "Set Stripe", inp={"self": "@entry.row", "on": "@is1.ReturnValue"})
    r.get("grc2", "RowCount"); r.call("inc", K_MATH, "Add_IntInt", inp={"A": "@grc2.RowCount", "B": "1"}); r.set("rc1", "RowCount", inp={"RowCount": "@inc.ReturnValue"})
    r.chain("entry", "ad", "vt", "bh", "rc0"); r.chain("bh:else", "ss", "rc1")
    c = G(); tail = ["entry"]; text_color(c, "th", "Header", mcol(c, "ch", "ColHead"), tail); text_color(c, "tn", "Note", mcol(c, "cn", "ColTextDim"), tail)
    text_color(c, "tsh", "SmallHeader", mcol(c, "csh", "ColText"), tail); c.chain(*tail)
    # Set Head Mode: 0 = heading as made, 1 = small heading, 2 = none (tiles / note take the top gap instead), 3 = see below
    hm = G(); hm.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": "1"}); hm.branch("b1", "@is1.ReturnValue")
    hm.get("gh", "Header"); hm.call("gt", E_TEXT, "GetText", inp={"self": "@gh.Header"}); hm.get("gs", "SmallHeader"); hm.call("st", E_TEXT, "SetText", inp={"self": "@gs.SmallHeader", "InText": "@gt.ReturnValue"})
    hm.get("gs2", "SmallHeader"); hm.call("vs", E_WIDGET, "SetVisibility", inp={"self": "@gs2.SmallHeader", "InVisibility": "HitTestInvisible"})
    hm.get("gh2", "Header"); hm.call("hh", E_WIDGET, "SetVisibility", inp={"self": "@gh2.Header", "InVisibility": "Collapsed"})
    hm.call("is2", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": "2"}); hm.branch("b2", "@is2.ReturnValue")
    hm.get("gh3", "Header"); hm.call("hh2", E_WIDGET, "SetVisibility", inp={"self": "@gh3.Header", "InVisibility": "Collapsed"})
    for wn in ("Tiles", "Note"):
        hm.get("g" + wn, wn); hm.call("s" + wn, "/Script/UMG.WidgetLayoutLibrary", "SlotAsVerticalBoxSlot", inp={"Widget": "@g%s.%s" % (wn, wn)})
        hm.call("p" + wn, "/Script/UMG.VerticalBoxSlot", "SetPadding", inp={"self": "@s%s.ReturnValue" % wn, "InPadding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)})
    # 3 = none and a wide table right under what stands above it (Manage > Share: its heading is a W_LinkRow with links)
    hm.call("is3", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": "3"}); hm.branch("b3", "@is3.ReturnValue")
    hm.get("gh4", "Header"); hm.call("hh3", E_WIDGET, "SetVisibility", inp={"self": "@gh4.Header", "InVisibility": "Collapsed"})
    hm.get("gt4", "Tiles"); hm.call("ht4", E_WIDGET, "SetVisibility", inp={"self": "@gt4.Tiles", "InVisibility": "Collapsed"})
    hm.get("gtb", "Table"); hm.call("stb", "/Script/UMG.WidgetLayoutLibrary", "SlotAsVerticalBoxSlot", inp={"Widget": "@gtb.Table"})
    hm.call("ptb", "/Script/UMG.VerticalBoxSlot", "SetPadding", inp={"self": "@stb.ReturnValue", "InPadding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(2)})
    hm.call("atb", "/Script/UMG.VerticalBoxSlot", "SetHorizontalAlignment", inp={"self": "@stb.ReturnValue", "InHorizontalAlignment": "HAlign_Fill"})
    hm.chain("entry", "b1", "st", "vs", "hh"); hm.chain("b1:else", "b3", "hh3", "ht4", "ptb", "atb"); hm.chain("b3:else", "b2", "hh2", "pTiles", "pNote")
    return blueprint(W_SECTION, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("RowCount", "int")],
                     functions=[fn("Init", [param("caption", "text")], graph=g), fn("Add Tile", [param("widget", "object:" + E_WIDGET)], graph=a),
                                fn("Add Row", [param("row", "object:" + W_VALROW)], graph=r),
                                fn("Set Note", [param("text", "text")], graph=n), fn("Set Head Mode", [param("mode", "int")], graph=hm), compute_fn(c)], widget_tree=tree)


# ---------------- W_ValueRow (one line of a content section's table: label | value, or a header line) ----------------
def w_value_row():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(2), sz(6), sz(2))}, children=[
        w(U_HBOX, "HB", children=[
            # check box of a mod preset's content view (Set Check; collapsed in every other table)
            sizebox("CheckBox", 20, 20, [w(U_OVERLAY, "CheckOv", children=[
                layer_image("CheckUnder", T_CHECK_FILL, COL_CHIP_FRAME), layer_image("CheckFill", T_CHECK_INNER, COL_CHIP), layer_image("Check", T_CHECK_ON, "(R=1,G=1,B=1,A=1)")])],
                    slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
            w(U_SIZE, "LabelBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(190)}, children=[text("Label", "", 12, WHITE)]),
            w(U_SIZE, "ValueBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(110)}, children=[text("Value", "", 12, WHITE, props_extra={"Justification": "Right"})])])])
    g = G(); g.set("sh", "Header", inp={"Header": "@entry.header"}); g.get("gcb", "CheckBox"); g.call("hcb", E_WIDGET, "SetVisibility", inp={"self": "@gcb.CheckBox", "InVisibility": "Collapsed"})
    g.get("gl", "Label"); g.call("sl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.label"})
    g.get("gv", "Value"); g.call("sv", E_TEXT, "SetText", inp={"self": "@gv.Value", "InText": "@entry.value"})
    g.branch("bh", "@entry.header")   # a header gets some air above it (not the first line of the table - it has the section's padding)
    g.get("gf", "Fill"); g.call("pd", E_BORDER, "SetPadding", inp={"self": "@gf.Fill", "InPadding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(8), sz(6), sz(2))})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sh", "hcb", "sl", "sv", "bh", "pd", "cc"); g.chain("bh:else", "cc")
    s = G(); s.set("ss", "Stripe", inp={"Stripe": "@entry.on"}); s.n("cc", "call_self", function="Compute Colors"); s.chain("entry", "ss", "cc")
    c = G(); tail = ["entry"]; c.get("ghd", "Header"); c.get("gst", "Stripe")
    c.call("lc", K_MATH, "SelectColor", inp={"A": mcol(c, "chd", "ColHead"), "B": mcol(c, "ctx", "ColText"), "bPickA": "@ghd.Header"}); text_color(c, "tl", "Label", "@lc.ReturnValue", tail)
    text_color(c, "tv", "Value", mcol(c, "ctv", "ColText"), tail)
    c.call("fc", K_MATH, "SelectColor", inp={"A": mcol(c, "crw", "ColRow"), "B": COL_NONE, "bPickA": "@gst.Stripe"})
    c.get("gf", "Fill"); c.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gf.Fill", "InBrushColor": "@fc.ReturnValue"}); tail.append("sf")
    for wn, col in (("CheckUnder", "ColChipFrame"), ("CheckFill", "ColChip"), ("Check", "ColCheck")):
        c.get("gl" + wn, wn); c.call("sl" + wn, E_IMAGE, "SetColorAndOpacity", inp={"self": "@gl%s.%s" % (wn, wn), "InColorAndOpacity": mcol(c, "cl" + wn, col)}); tail.append("sl" + wn)
    c.chain(*tail)
    # Set Check: shown -> a check box (ticked = checked) and a click sends `action` to the manager; not shown -> its place stays empty
    # (the labels line up). Unticked / not shown: label and value dimmed.
    k = G(); k.set("sa", "Action", inp={"Action": "@entry.action"}); k.set("ssh", "CheckShown", inp={"CheckShown": "@entry.shown"})
    k.branch("bsh", "@entry.shown"); k.self_("me")
    k.get("gcb", "CheckBox"); k.call("svb", E_WIDGET, "SetVisibility", inp={"self": "@gcb.CheckBox", "InVisibility": "Visible"}); k.call("scu", E_WIDGET, "SetCursor", inp={"self": "@me.self", "InCursor": "Hand"})
    k.get("gcb2", "CheckBox"); k.call("shb", E_WIDGET, "SetVisibility", inp={"self": "@gcb2.CheckBox", "InVisibility": "Hidden"}); k.call("scd", E_WIDGET, "SetCursor", inp={"self": "@me.self", "InCursor": "Default"})
    k.call("top", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@entry.checked"}); k.get("gc", "Check"); k.call("sto", E_WIDGET, "SetRenderOpacity", inp={"self": "@gc.Check", "InOpacity": "@top.ReturnValue"})
    k.call("lit", K_MATH, "BooleanAND", inp={"A": "@entry.checked", "B": "@entry.shown"}); k.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.45", "bPickA": "@lit.ReturnValue"})
    k.get("gl", "LabelBox"); k.call("sol", E_WIDGET, "SetRenderOpacity", inp={"self": "@gl.LabelBox", "InOpacity": "@op.ReturnValue"})
    k.get("gv", "ValueBox"); k.call("sov", E_WIDGET, "SetRenderOpacity", inp={"self": "@gv.ValueBox", "InOpacity": "@op.ReturnValue"})
    k.chain("entry", "sa", "ssh", "bsh", "svb", "scu", "sto"); k.chain("bsh:else", "shb", "scd", "sto"); k.chain("sto", "sol", "sov")
    # Set Wide: the row over the whole width of its table - the label takes what the value leaves (Manage > Share)
    wd = G(); wd.get("gl", "LabelBox"); wd.call("cl", U_SIZE, "ClearWidthOverride", inp={"self": "@gl.LabelBox"})
    wd.get("gl2", "LabelBox"); wd.call("sl", "/Script/UMG.WidgetLayoutLibrary", "SlotAsHorizontalBoxSlot", inp={"Widget": "@gl2.LabelBox"})
    wd.call("fl", "/Script/UMG.HorizontalBoxSlot", "SetSize", inp={"self": "@sl.ReturnValue", "InSize": "(SizeRule=Fill,Value=1.0)"})
    wd.get("gv", "ValueBox"); wd.call("cv", U_SIZE, "ClearWidthOverride", inp={"self": "@gv.ValueBox"})
    wd.get("gv2", "ValueBox"); wd.call("sv", "/Script/UMG.WidgetLayoutLibrary", "SlotAsHorizontalBoxSlot", inp={"Widget": "@gv2.ValueBox"})
    wd.call("pv", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@sv.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(16)})
    wd.chain("entry", "cl", "fl", "cv", "pv")
    md = G(); md.get("gsh", "CheckShown"); md.branch("b", "@gsh.CheckShown")
    md.get("gm", "Manager"); md.get("ga", "Action"); md.call("c", MGR, "On Menu Action", inp={"self": "@gm.Manager", "name": "@ga.Action"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue")
    md.chain("entry", "b", "c", "return"); md.chain("b:else", "r2")
    return blueprint(W_VALROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Header", "bool"), var("Stripe", "bool"), var("Action", "name"), var("CheckShown", "bool")],
                     functions=[fn("Init", [param("label", "text"), param("value", "text"), param("header", "bool")], graph=g), fn("Set Stripe", [param("on", "bool")], graph=s),
                                fn("Set Check", [param("action", "name"), param("checked", "bool"), param("shown", "bool")], graph=k), fn("Set Wide", graph=wd),
                                compute_fn(c), fn("OnMouseButtonDown", override=True, graph=md)], widget_tree=tree)



# ---------------- W_NavRow (Navigation tab: a bed - its name and distance, below it the room signs near it in the dim colour, the links right) ----------------
def w_nav_row():
    """One save bed of the Navigation tab (play test 2026-10-27): caption line, a dim second line ("near: ..."; collapsed when empty),
    the links (Teleport) at the right edge so they line up from row to row; more air than a W_LinkRow. Striped and heading colour as it."""
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(10), sz(7), sz(10), sz(7))}, children=[
        w(U_HBOX, "HB", children=[
            w(U_VBOX, "Texts", slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"}, children=[
                text("Label", "", 13, WHITE),
                text("Sub", "", 12, GREY, props_extra={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(2)})]),
            w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(16)})])])
    g = G(); g.set("sh", "Header", inp={"Header": "@entry.header"})
    g.get("gl", "Label"); g.call("sl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.get("gs", "Sub"); g.call("ss", E_TEXT, "SetText", inp={"self": "@gs.Sub", "InText": "@entry.sub"})
    g.call("emp", K_TXT, "TextIsEmpty", inp={"InText": "@entry.sub"}); g.branch("be", "@emp.ReturnValue")
    g.get("gs2", "Sub"); g.call("sh0", E_WIDGET, "SetVisibility", inp={"self": "@gs2.Sub", "InVisibility": "Collapsed"})
    g.get("gs3", "Sub"); g.call("sv1", E_WIDGET, "SetVisibility", inp={"self": "@gs3.Sub", "InVisibility": "HitTestInvisible"})
    g.get("gk", "Links"); g.call("ck", U_PANELW, "ClearChildren", inp={"self": "@gk.Links"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sh", "sl", "ss", "be", "sh0", "ck", "cc"); g.chain("be:else", "sv1", "ck")
    al = G(); al.get("gk", "Links"); al.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gk.Links", "Content": "@entry.widget"})
    al.call("pd", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}); al.chain("entry", "a", "pd")
    s = G(); s.set("ss", "Stripe", inp={"Stripe": "@entry.on"}); s.n("cc", "call_self", function="Compute Colors"); s.chain("entry", "ss", "cc")
    sh = G(); sh.set("sh", "Header", inp={"Header": "@entry.on"}); sh.n("cc", "call_self", function="Compute Colors"); sh.chain("entry", "sh", "cc")   # TV: the playing row moves on by itself
    c = G(); tail = ["entry"]; c.get("ghd", "Header"); c.get("gst", "Stripe")
    c.call("lc", K_MATH, "SelectColor", inp={"A": mcol(c, "chd", "ColHead"), "B": mcol(c, "ctx", "ColText"), "bPickA": "@ghd.Header"}); text_color(c, "tl", "Label", "@lc.ReturnValue", tail)
    text_color(c, "tsb", "Sub", mcol(c, "cdm", "ColTextDim"), tail)
    c.call("fc", K_MATH, "SelectColor", inp={"A": mcol(c, "car", "ColArea"), "B": COL_NONE, "bPickA": "@gst.Stripe"})
    c.get("gf", "Fill"); c.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gf.Fill", "InBrushColor": "@fc.ReturnValue"}); tail.append("sf"); c.chain(*tail)
    # a row with a menu (TV videos, Set Key): the right mouse button -> Manager.Nav Row Context(Key); rows without a key pass every click on
    sk = G(); sk.set("s", "Key", inp={"Key": "@entry.key"}); sk.chain("entry", "s")
    md = G(); md.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"}); md.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"})
    md.get("gk", "Key"); md.call("hk", K_MATH, "NotEqual_NameName", inp={"A": "@gk.Key", "B": "None"}); md.call("ok", K_MATH, "BooleanAND", inp={"A": "@isr.ReturnValue", "B": "@hk.ReturnValue"}); md.branch("b", "@ok.ReturnValue")
    md.get("gm", "Manager"); md.call("r", MGR, "Nav Row Context", inp={"self": "@gm.Manager", "key": "@gk.Key"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue")
    md.chain("entry", "b", "r", "return"); md.chain("b:else", "r2")
    return blueprint(W_NAVROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Header", "bool"), var("Stripe", "bool"), var("Key", "name")],
                     functions=[fn("Init", [param("caption", "text"), param("sub", "text"), param("header", "bool")], graph=g), fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=al),
                                fn("Set Stripe", [param("on", "bool")], graph=s), fn("Set Header", [param("on", "bool")], graph=sh), fn("Set Key", [param("key", "name")], graph=sk),
                                fn("OnMouseButtonDown", override=True, graph=md), compute_fn(c)], widget_tree=tree)


# ---------------- W_NavMap (Navigation tab map, navmap.py: the manager computes and draws, this is the canvas) ----------------
def w_nav_map():
    """The map area: a dark ground and pools of images on a canvas - nm.TILE_POOL tiles (M_MapTile: the capture opaque, Shade for the
    "surfaces" style), nm.MARK_POOL markers, the click target, Jodi's arrow; all collapsed until the manager places them (Place / Set
    Tile / Set Mark / Hide Range by pool index). Left button, move, release and the wheel go to the manager with the point in map
    units (Map Press / Move / Release / Wheel); the button holds the mouse until released, so a drag may leave the area."""
    import navmap as nm
    tile = "(ResourceObject=Material'%s.M_MapTile',ImageSize=(X=64,Y=64),DrawAs=Image)" % nm.M_MAPTILE
    mark = "(ResourceObject=Texture2D'%s.T_MapDot',ImageSize=(X=16,Y=16),DrawAs=Image)" % M
    slot = {"LayoutData": "(Anchors=(Minimum=(X=0,Y=0),Maximum=(X=0,Y=0)),Offsets=(Left=0,Top=0,Right=64,Bottom=64),Alignment=(X=0,Y=0))", "bAutoSize": False}
    pool = [w(E_IMAGE, "Tile%d" % i, props={"Brush": tile, "Visibility": "Collapsed"}, slot=slot) for i in range(nm.TILE_POOL)] + \
           [w(E_IMAGE, "Mark%d" % i, props={"Brush": mark, "Visibility": "Collapsed"}, slot=slot) for i in range(nm.MARK_POOL + 2)]   # + target, arrow
    # no fixed size: the panel gives it its whole width and half the page height (NavBox); the manager reads the size (Map Read Size)
    # the ground: the panel's background colour (Set Ground: Manager.ColBg, opaque), over it fine hatching in the text colour where
    # nothing is recorded (spec 2026-11-19: unexplored, not the same dark as what lies lower; play test 2026-11-19: theme colour)
    hatch = "(ResourceObject=Texture2D'%s.%s',ImageSize=(X=%d,Y=%d),DrawAs=Image,Tiling=Both)" % (nm.T_HATCH, nm.T_HATCH.rsplit("/", 1)[-1], sz(16), sz(16))
    fill = {"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}
    tree = w(E_BORDER, "Bg", props={"BrushColor": "(R=0.012,G=0.012,B=0.016,A=1)", "Padding": "(Left=0,Top=0,Right=0,Bottom=0)", "Clipping": "ClipToBounds", "Visibility": "Visible"}, children=[
            w(U_OVERLAY, "Ov", props={"Visibility": "HitTestInvisible"}, children=[
                w(E_IMAGE, "Hatch", props={"Brush": hatch, "ColorAndOpacity": "(R=1,G=1,B=1,A=0.08)", "Visibility": "HitTestInvisible"}, slot=fill),
                w(U_CANVAS, "Cv", props={"Visibility": "HitTestInvisible", "Clipping": "ClipToBounds"}, slot=fill, children=pool)])])
    def child(g, p, idx):
        g.get(p + "g", "Cv"); g.call(p, U_PANELW, "GetChildAt", inp={"self": "@%sg.Cv" % p, "Index": idx}); return "@%s.ReturnValue" % p
    pl = G(); c = child(pl, "ch", "@entry.index"); pl.branch("bs", "@entry.shown")
    pl.call("sl", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": c})
    pl.call("pv", K_MATH, "MakeVector2D", inp={"X": "@entry.x", "Y": "@entry.y"}); pl.call("sp", "/Script/UMG.CanvasPanelSlot", "SetPosition", inp={"self": "@sl.ReturnValue", "InPosition": "@pv.ReturnValue"})
    pl.call("sv", K_MATH, "MakeVector2D", inp={"X": "@entry.w", "Y": "@entry.h"}); pl.call("ss", "/Script/UMG.CanvasPanelSlot", "SetSize", inp={"self": "@sl.ReturnValue", "InSize": "@sv.ReturnValue"})
    pl.call("ra", E_WIDGET, "SetRenderTransformAngle", inp={"self": c, "Angle": "@entry.angle"})
    pl.call("vis", E_WIDGET, "SetVisibility", inp={"self": c, "InVisibility": "HitTestInvisible"}); pl.call("hid", E_WIDGET, "SetVisibility", inp={"self": c, "InVisibility": "Collapsed"})
    pl.chain("entry", "bs", "sp", "ss", "ra", "vis"); pl.chain("bs:else", "hid")
    st = G(); c = child(st, "ch", "@entry.index"); st.cast("ci", E_IMAGE, c)
    st.call("dm", E_IMAGE, "GetDynamicMaterial", inp={"self": "@ci.AsImage"})
    st.call("tx", MID, "SetTextureParameterValue", inp={"self": "@dm.ReturnValue", "ParameterName": "Tex", "Value": "@entry.tex"})
    st.call("sh", MID, "SetScalarParameterValue", inp={"self": "@dm.ReturnValue", "ParameterName": "Shade", "Value": "@entry.shade"})
    st.chain("entry", "dm", "tx", "sh")
    sm = G(); c = child(sm, "ch", "@entry.index"); sm.cast("ci", E_IMAGE, c)
    sm.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@ci.AsImage", "Texture": "@entry.tex", "bMatchSize": "false"})
    sm.call("sc", E_IMAGE, "SetColorAndOpacity", inp={"self": "@ci.AsImage", "InColorAndOpacity": "@entry.color"}); sm.chain("entry", "sb", "sc")
    hr = G(); hr.n("lp", "macro", name="ForLoop", inp={"First Index": "@entry.first", "Last Index": "@entry.last"}); c = child(hr, "ch", "@lp.Index")
    hr.call("hid", E_WIDGET, "SetVisibility", inp={"self": c, "InVisibility": "Collapsed"}); hr.chain("entry", "lp", "hid")
    def local(g):
        g.call("sp", K_IN, "PointerEvent_GetScreenSpacePosition", inp={"Input": "@entry.MouseEvent"})
        g.call("lo", K_SLATE, "AbsoluteToLocal", inp={"Geometry": "@entry.MyGeometry", "AbsoluteCoordinate": "@sp.ReturnValue"}); g.call("lb", K_MATH, "BreakVector2D", inp={"InVec": "@lo.ReturnValue"})
    md = G(); md.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"}); md.call("isl", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "LeftMouseButton"})
    md.branch("bl", "@isl.ReturnValue"); local(md); md.get("gm", "Manager"); md.call("mp", MGR, "Map Press", inp={"self": "@gm.Manager", "x": "@lb.X", "y": "@lb.Y"})
    md.call("h", K_WBL, "Handled"); md.self_("me"); md.call("cap", K_WBL, "CaptureMouse", inp={"Reply": "@h.ReturnValue", "CapturingWidget": "@me.self"}); md.link("cap.ReturnValue", "return.ReturnValue")
    md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue"); md.chain("entry", "bl", "mp", "return"); md.chain("bl:else", "r2")
    mm = G(); local(mm); mm.get("gm", "Manager"); mm.call("mv", MGR, "Map Move", inp={"self": "@gm.Manager", "x": "@lb.X", "y": "@lb.Y"})
    mm.call("h", K_WBL, "Handled"); mm.link("h.ReturnValue", "return.ReturnValue"); mm.chain("entry", "mv", "return")
    mu = G(); mu.self_("me"); mu.call("hc", E_WIDGET, "HasMouseCapture", inp={"self": "@me.self"}); mu.branch("bc", "@hc.ReturnValue")
    local(mu); mu.get("gm", "Manager"); mu.call("mr", MGR, "Map Release", inp={"self": "@gm.Manager", "x": "@lb.X", "y": "@lb.Y"})
    mu.call("h", K_WBL, "Handled"); mu.call("rel", K_WBL, "ReleaseMouseCapture", inp={"Reply": "@h.ReturnValue"}); mu.link("rel.ReturnValue", "return.ReturnValue")
    mu.n("r2", "return_new"); mu.call("u", K_WBL, "Unhandled"); mu.link("u.ReturnValue", "r2.ReturnValue"); mu.chain("entry", "bc", "mr", "return"); mu.chain("bc:else", "r2")
    mw = G(); local(mw); mw.call("wd", K_IN, "PointerEvent_GetWheelDelta", inp={"Input": "@entry.MouseEvent"})
    mw.get("gm", "Manager"); mw.call("mz", MGR, "Map Wheel", inp={"self": "@gm.Manager", "notches": "@wd.ReturnValue", "x": "@lb.X", "y": "@lb.Y"})
    mw.call("h", K_WBL, "Handled"); mw.link("h.ReturnValue", "return.ReturnValue"); mw.chain("entry", "mz", "return")
    gr = G(); gr.get("gb", "Bg"); gr.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gb.Bg", "InBrushColor": "@entry.ground"})
    gr.get("gh", "Hatch"); gr.call("sh", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gh.Hatch", "InColorAndOpacity": "@entry.lines"}); gr.chain("entry", "sb", "sh")
    T2D = "object:" + E_TEX2D
    return blueprint(W_NAVMAP, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Place", [param("index", "int"), param("x", "float"), param("y", "float"), param("w", "float"), param("h", "float"), param("angle", "float"), param("shown", "bool")], graph=pl),
                                fn("Set Tile", [param("index", "int"), param("tex", T2D), param("shade", "float")], graph=st),
                                fn("Set Mark", [param("index", "int"), param("tex", T2D), param("color", S_LINCOLOR)], graph=sm),
                                fn("Hide Range", [param("first", "int"), param("last", "int")], graph=hr),
                                fn("Set Ground", [param("ground", S_LINCOLOR), param("lines", S_LINCOLOR)], graph=gr),
                                fn("OnMouseButtonDown", override=True, graph=md), fn("OnMouseMove", override=True, graph=mm),
                                fn("OnMouseButtonUp", override=True, graph=mu), fn("OnMouseWheel", override=True, graph=mw)], widget_tree=tree)


# ---------------- W_MiniMap (the minimap in a screen corner, navmap.py: Mini Tick places, turns and draws it) ----------------
def w_mini_map():
    """A frame with a W_NavMap ("Inner") turned around its middle so the camera's view points up: the inner map is the frame's
    diagonal wide (its corners never show when turned), the frame clips it. Not hit-testable (the game keeps the mouse)."""
    import navmap as nm
    slot = {"LayoutData": "(Anchors=(Minimum=(X=0,Y=0),Maximum=(X=0,Y=0)),Offsets=(Left=0,Top=0,Right=100,Bottom=100),Alignment=(X=0,Y=0))", "bAutoSize": False}
    pad = nm.MINI_PAD
    # the turning map inside a RetainerBox: its effect material M_MapCircle cuts the picture to a circle when Round is 1 (Set Round;
    # spec 2026-11-19 round minimap) - square, it draws as before
    tree = w(E_BORDER, "Frame", props={"BrushColor": "(R=0.6,G=0.6,B=0.6,A=0.55)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (pad, pad, pad, pad), "Clipping": "ClipToBounds", "Visibility": "HitTestInvisible"}, children=[
        w("/Script/UMG.RetainerBox", "Ret", props={"EffectMaterial": "Material'%s.M_MapCircle'" % nm.M_MAPCIRCLE, "TextureParameter": "Texture"}, children=[
            w(U_CANVAS, "Cv", props={"Clipping": "ClipToBounds"}, children=[w(W_NAVMAP, "Inner", slot=slot)])])])
    lg = G(); lg.call("s", K_MATH, "Subtract_FloatFloat", inp={"A": "@entry.size", "B": str(2.0 * pad)}); lg.call("d", K_MATH, "Multiply_FloatFloat", inp={"A": "@s.ReturnValue", "B": str(nm.MINI_DIAG)})
    lg.call("o0", K_MATH, "Subtract_FloatFloat", inp={"A": "@s.ReturnValue", "B": "@d.ReturnValue"}); lg.call("o", K_MATH, "Multiply_FloatFloat", inp={"A": "@o0.ReturnValue", "B": "0.5"})
    lg.get("gi", "Inner"); lg.call("sl", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@gi.Inner"})
    lg.call("pv", K_MATH, "MakeVector2D", inp={"X": "@o.ReturnValue", "Y": "@o.ReturnValue"}); lg.call("sp", "/Script/UMG.CanvasPanelSlot", "SetPosition", inp={"self": "@sl.ReturnValue", "InPosition": "@pv.ReturnValue"})
    lg.call("sv", K_MATH, "MakeVector2D", inp={"X": "@d.ReturnValue", "Y": "@d.ReturnValue"}); lg.call("ss", "/Script/UMG.CanvasPanelSlot", "SetSize", inp={"self": "@sl.ReturnValue", "InSize": "@sv.ReturnValue"})
    lg.chain("entry", "sp", "ss")
    tn = G(); tn.get("gi", "Inner"); tn.call("ra", E_WIDGET, "SetRenderTransformAngle", inp={"self": "@gi.Inner", "Angle": "@entry.angle"}); tn.chain("entry", "ra")
    gi = G(); gi.get("gi", "Inner"); gi.link("gi.Inner", "return.map")
    # Set Round: the circle cut (effect material) and the frame - a ring texture round, the plain square box otherwise
    rd = G(); rd.get("gr", "Ret"); rd.call("em", "/Script/UMG.RetainerBox", "GetEffectMaterial", inp={"self": "@gr.Ret"})
    rd.call("v", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@entry.round"})
    rd.call("sp", MID, "SetScalarParameterValue", inp={"self": "@em.ReturnValue", "ParameterName": "Round", "Value": "@v.ReturnValue"})
    rd.branch("b", "@entry.round"); rd.get("gf", "Frame"); rd.call("rt", E_BORDER, "SetBrushFromTexture", inp={"self": "@gf.Frame", "Texture": nm.T_RINGFRAME})
    rd.get("gf2", "Frame"); rd.call("sq", E_BORDER, "SetBrushFromTexture", inp={"self": "@gf2.Frame", "Texture": "None"})
    rd.chain("entry", "sp", "b", "rt"); rd.chain("b:else", "sq")
    return blueprint(W_MINIMAP, E_USERWIDGET, functions=[fn("Layout", [param("size", "float")], graph=lg), fn("Turn", [param("angle", "float")], graph=tn), fn("Set Round", [param("round", "bool")], graph=rd),
                                                       fn("Inner Map", outputs=[param("map", "object:" + W_NAVMAP)], graph=gi, pure=True)], widget_tree=tree)



# ---------------- W_MapLegItem (a legend entry under / beside the map, navmap.py: Map Rebuild Legend) ----------------
W_MAPLEG = M + "/W_MapLegItem"


def w_map_leg_item():
    """Symbol in its marker colour + a short word. Clickable entries (the kinds) are chips like the option chips - background, hover,
    hand cursor - and hide / show their kind (Manager.Map Legend Toggle), a hidden one is dimmed; the others (Jodi, the grounds) are
    plain dim text without a background (play test 2026-11-19: clickable and not clickable looked alike)."""
    tree = roundbox("Fill", COL_NONE, 0, props={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(2), sz(8), sz(2))}, children=[
        w(U_HBOX, "HB", children=[
            sizebox("IconBox", 14, 14, [w(E_IMAGE, "Icon")], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(5)}),
            text("Label", "", 12, slot={"VerticalAlignment": "VAlign_Center"})])])
    hv, hf, eg = hover_parts(W_MAPLEG, None, "Fill")
    g = G(); tail = ["entry"]
    g.set("sk", "Key", inp={"Key": "@entry.key"}); g.set("sc", "Clickable", inp={"Clickable": "@entry.clickable"}); tail += ["sk", "sc"]
    g.get("gi", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.tex", "bMatchSize": "false"}); tail.append("sb")
    g.get("gi2", "Icon"); g.call("sic", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gi2.Icon", "InColorAndOpacity": "@entry.color"}); tail.append("sic")
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.call("tcs", K_MATH, "SelectColor", inp={"A": mcol(g, "ctx", "ColText"), "B": mcol(g, "ctd", "ColTextDim"), "bPickA": "@entry.clickable"})
    text_color(g, "tc", "Label", "@tcs.ReturnValue", tail)
    g.call("cb", K_MATH, "SelectColor", inp={"A": mcol(g, "cch", "ColChip"), "B": COL_NONE, "bPickA": "@entry.clickable"})
    g.call("ch", K_MATH, "SelectColor", inp={"A": mcol(g, "cchh", "ColChipHover"), "B": COL_NONE, "bPickA": "@entry.clickable"})
    set_colors(g, "Fill", "@cb.ReturnValue", "@ch.ReturnValue", tail)
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); tail.append("ap")
    g.call("op", K_MATH, "SelectFloat", inp={"A": "0.35", "B": "1.0", "bPickA": "@entry.hidden"}); g.self_("me")
    g.call("ro", E_WIDGET, "SetRenderOpacity", inp={"self": "@me.self", "InOpacity": "@op.ReturnValue"}); tail.append("ro")
    g.branch("bc", "@entry.clickable"); tail.append("bc"); g.self_("me2")
    g.call("tt", E_WIDGET, "SetToolTipText", inp={"self": "@me2.self", "InToolTipText": "@entry.tip"})
    g.call("cuh", E_WIDGET, "SetCursor", inp={"self": "@me2.self", "InCursor": "Hand"}); g.chain(*tail, "tt", "cuh")
    g.self_("me3"); g.call("cud", E_WIDGET, "SetCursor", inp={"self": "@me3.self", "InCursor": "Default"}); g.chain("bc:else", "cud")
    md = G(); md.get("gc", "Clickable"); md.branch("bc", "@gc.Clickable")
    md.get("gm", "Manager"); md.get("gk", "Key"); md.call("t", MGR, "Map Legend Toggle", inp={"self": "@gm.Manager", "key": "@gk.Key"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue")
    md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue")
    md.chain("entry", "bc", "t", "return"); md.chain("bc:else", "r2")
    return blueprint(W_MAPLEG, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Key", "name"), var("Clickable", "bool")] + hv,
                     functions=[fn("Init", [param("key", "name"), param("tex", "object:" + E_TEX2D), param("color", S_LINCOLOR), param("caption", "text"), param("hidden", "bool"),
                                            param("clickable", "bool"), param("tip", "text")], graph=g),
                                fn("OnMouseButtonDown", override=True, graph=md)] + hf, event_graph=eg, widget_tree=tree)

# ---------------- W_LinkRow (Ragdolls tab: a caption, indented on demand, and a row of W_TextButton links) ----------------
def w_link_row():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(3), sz(6), sz(3))}, children=[
        w(U_HBOX, "HB", children=[
            w(U_SIZE, "Indent", props={"bOverride_WidthOverride": True, "WidthOverride": 0}),
            w(U_SIZE, "LabelBox", props={"bOverride_MinDesiredWidth": True, "MinDesiredWidth": sz(220)}, slot={"VerticalAlignment": "VAlign_Center"}, children=[text("Label", "", 13, WHITE)]),
            # the links wrap onto a second line when the row is too narrow (a long object name pushed "Positions" out of the Objects list, ui-test-253)
            w(U_WRAP, "Links", props={"InnerSlotPadding": "(X=0,Y=%d)" % (sz(2) + 1)}, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12)})])])
    g = G(); g.set("sh", "Header", inp={"Header": "@entry.header"})
    g.get("gl", "Label"); g.call("sl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.call("iw", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.indent"}); g.call("iws", K_MATH, "Multiply_FloatFloat", inp={"A": "@iw.ReturnValue", "B": str(float(sz(1)))})
    g.get("gi", "Indent"); g.call("si", U_SIZE, "SetWidthOverride", inp={"self": "@gi.Indent", "InWidthOverride": "@iws.ReturnValue"})
    g.get("gk", "Links"); g.call("ck", U_PANELW, "ClearChildren", inp={"self": "@gk.Links"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sh", "sl", "si", "ck", "cc")
    al = G(); al.get("gk", "Links"); al.call("a", U_WRAP, "AddChildToWrapBox", inp={"self": "@gk.Links", "Content": "@entry.widget"})
    al.call("pd", "/Script/UMG.WrapBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}); al.chain("entry", "a", "pd")
    s = G(); s.set("ss", "Stripe", inp={"Stripe": "@entry.on"}); s.n("cc", "call_self", function="Compute Colors"); s.chain("entry", "ss", "cc")
    # Set Gap: air above / below (a heading over a table: more above, little below - it belongs to what follows)
    gp = G(); gp.call("t", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.top"}); gp.call("b", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.bottom"})
    gp.call("ts", K_MATH, "Multiply_FloatFloat", inp={"A": "@t.ReturnValue", "B": str(float(sz(1)))}); gp.call("bs", K_MATH, "Multiply_FloatFloat", inp={"A": "@b.ReturnValue", "B": str(float(sz(1)))})
    gp.make("m", "/Script/SlateCore.Margin", Left=str(float(sz(6))), Top="@ts.ReturnValue", Right=str(float(sz(6))), Bottom="@bs.ReturnValue")
    gp.get("gf", "Fill"); gp.call("sp", E_BORDER, "SetPadding", inp={"self": "@gf.Fill", "InPadding": "@m.Margin"}); gp.chain("entry", "sp")
    c = G(); tail = ["entry"]; c.get("ghd", "Header"); c.get("gst", "Stripe")
    c.call("lc", K_MATH, "SelectColor", inp={"A": mcol(c, "chd", "ColHead"), "B": mcol(c, "ctx", "ColText"), "bPickA": "@ghd.Header"}); text_color(c, "tl", "Label", "@lc.ReturnValue", tail)
    c.call("fc", K_MATH, "SelectColor", inp={"A": mcol(c, "car", "ColArea"), "B": COL_NONE, "bPickA": "@gst.Stripe"})   # zebra of the joint / hand / eye rows in a figure's card
    c.get("gf", "Fill"); c.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gf.Fill", "InBrushColor": "@fc.ReturnValue"}); tail.append("sf"); c.chain(*tail)
    return blueprint(W_LINKROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Header", "bool"), var("Stripe", "bool")],
                     functions=[fn("Init", [param("caption", "text"), param("indent", "int"), param("header", "bool")], graph=g), fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=al),
                                fn("Set Stripe", [param("on", "bool")], graph=s), fn("Set Gap", [param("top", "int"), param("bottom", "int")], graph=gp), compute_fn(c)], widget_tree=tree)



# ---------------- W_RagCard (Ragdolls tab: one tile per figure in the world - its head row, joints, hands, eyes, poses) ----------------
W_RAGCARD = M + "/W_RagCard"
RAG_CARD_GAP = 8   # between the tiles


def w_rag_card():
    """The tile is the theme's row colour with the area rim, like the usage tiles of Manage; rows are added in order (Add Row)."""
    tree = w(E_BORDER, "Outer", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(RAG_CARD_GAP)}, children=[
      w(E_BORDER, "Bg", props={"Background": ROUNDBOX, "BrushColor": COL_ROW, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[framed("BgOv",
        w(U_VBOX, "Rows"), (6, 6, 6, 6))])])
    r = G(); r.get("gr", "Rows"); r.call("ad", U_VBOX, "AddChildToVerticalBox", inp={"self": "@gr.Rows", "Content": "@entry.row"}); r.chain("entry", "ad")
    c = G(); tail = ["entry"]; brush(c, "sbg", "Bg", mcol(c, "crw", "ColRow"), tail)
    c.get("grim", "BgOvRim"); c.call("srim", E_IMAGE, "SetColorAndOpacity", inp={"self": "@grim.BgOvRim", "InColorAndOpacity": mcol(c, "crim", "ColAreaFrame")}); tail.append("srim"); c.chain(*tail)
    return blueprint(W_RAGCARD, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Add Row", [param("row", "object:" + E_WIDGET)], graph=r), compute_fn(c)], widget_tree=tree)


# ---------------- W_UsageCard / W_UsageRow (Manage > Usage: a tile per mod - name, pak file, count, links - with a table of rows) ----------------
W_USAGECARD = M + "/W_UsageCard"; W_USAGEROW = M + "/W_UsageRow"
USAGE_GAP = 6   # between the tiles


def w_usage_row():
    """One table line of a usage tile: A | B in fixed widths (set by Init, B collapsed at width 0, A shares the rest with C at width 0),
    C takes the rest; all three wrap
    inside their column, also inside a word (pak file names and many piece names have no spaces; UE breaks a word only when it
    does not fit the line). Links at the right end."""
    cell = lambda name, size, slot, ba=True: text(name, "", size, WHITE, wrap=True, break_all=ba, slot=slot)
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(5), sz(2), sz(5), sz(2))}, children=[
        w(U_HBOX, "HB", children=[
            w(U_SIZE, "ABox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(150)}, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}, children=[cell("A", 10, None)]),
            w(U_SIZE, "BBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(60)}, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}, children=[cell("B", 9, None, True)]),
            cell("C", 10, {"Size": "(SizeRule=Fill,Value=1)"}),
            w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Center"})])])
    g = G(); g.set("sd", "Dim", inp={"Dim": "@entry.dim"}); tail = ["entry", "sd"]
    for k in "ABC":
        g.get("g" + k, k); g.call("s" + k, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (k, k), "InText": "@entry." + k.lower()}); tail.append("s" + k)
    for k in "AB":
        g.call("w%s0" % k, K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.w" + k.lower()}); g.call("w%s1" % k, K_MATH, "Multiply_FloatFloat", inp={"A": "@w%s0.ReturnValue" % k, "B": str(SC)})
        g.get("gb" + k, k + "Box"); g.call("sw" + k, U_SIZE, "SetWidthOverride", inp={"self": "@gb%s.%sBox" % (k, k), "InWidthOverride": "@w%s1.ReturnValue" % k}); tail.append("sw" + k)
    g.call("az", K_MATH, "LessEqual_IntInt", inp={"A": "@entry.wa", "B": "0"}); g.branch("ba", "@az.ReturnValue")
    g.get("gxa", "ABox"); g.call("ca", U_SIZE, "ClearWidthOverride", inp={"self": "@gxa.ABox"})
    g.get("gxa2", "ABox"); g.call("sla", "/Script/UMG.WidgetLayoutLibrary", "SlotAsHorizontalBoxSlot", inp={"Widget": "@gxa2.ABox"})
    g.call("fa", "/Script/UMG.HorizontalBoxSlot", "SetSize", inp={"self": "@sla.ReturnValue", "InSize": "(SizeRule=Fill,Value=1.0)"})
    g.call("bz", K_MATH, "LessEqual_IntInt", inp={"A": "@entry.wb", "B": "0"}); g.branch("bb", "@bz.ReturnValue")
    g.get("gbh", "BBox"); g.call("hb", E_WIDGET, "SetVisibility", inp={"self": "@gbh.BBox", "InVisibility": "Collapsed"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain(*tail, "ba", "ca", "fa", "bb", "hb", "cc"); g.chain("ba:else", "bb"); g.chain("bb:else", "cc")
    al = G(); al.get("gk", "Links"); al.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gk.Links", "Content": "@entry.widget"})
    al.call("pd", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)}); al.chain("entry", "a", "pd")
    s = G(); s.set("ss", "Stripe", inp={"Stripe": "@entry.on"}); s.n("cc", "call_self", function="Compute Colors"); s.chain("entry", "ss", "cc")
    c = G(); tail = ["entry"]; c.get("gdm", "Dim"); c.get("gst", "Stripe")
    c.call("ac", K_MATH, "SelectColor", inp={"A": mcol(c, "cad", "ColTextDim"), "B": mcol(c, "cat", "ColText"), "bPickA": "@gdm.Dim"}); text_color(c, "ta", "A", "@ac.ReturnValue", tail)
    text_color(c, "tb", "B", mcol(c, "cbd", "ColTextDim"), tail); text_color(c, "tc", "C", mcol(c, "ccd", "ColTextDim"), tail)
    c.call("fc", K_MATH, "SelectColor", inp={"A": mcol(c, "car", "ColArea"), "B": COL_NONE, "bPickA": "@gst.Stripe"})
    c.get("gf", "Fill"); c.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gf.Fill", "InBrushColor": "@fc.ReturnValue"}); tail.append("sf"); c.chain(*tail)
    return blueprint(W_USAGEROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Dim", "bool"), var("Stripe", "bool")],
                     functions=[fn("Init", [param("a", "text"), param("b", "text"), param("c", "text"), param("wa", "int"), param("wb", "int"), param("dim", "bool")], graph=g),
                                fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=al), fn("Set Stripe", [param("on", "bool")], graph=s), compute_fn(c)], widget_tree=tree)


def w_usage_card():
    """Head: title over the pak file name (collapsed while empty), the count and the links on the right; below it the rows
    (W_UsageRow, every second one striped). The tile is the theme's row colour with the area rim, like the follower rows."""
    tree = w(E_BORDER, "Outer", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(USAGE_GAP)}, children=[
      w(E_BORDER, "Bg", props={"Background": ROUNDBOX, "BrushColor": COL_ROW, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[framed("BgOv",
        w(U_VBOX, "VB", children=[
            w(U_HBOX, "Head", children=[
                w(U_VBOX, "TitleVB", slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"}, children=[
                    text("Title", "", 12, WHITE, wrap=True, break_all=True), text("Pak", "", 9, GREY, wrap=True, break_all=True, props_extra={"Visibility": "Collapsed"})]),
                text("Count", "", 10, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}),
                w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Center"})]),
            w(U_VBOX, "Rows", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)})]),
        (8, 5, 8, 6))])])
    g = G(); g.set("sd", "Dim", inp={"Dim": "@entry.dim"}); g.set("rc", "RowCount", inp={"RowCount": "0"}); tail = ["entry", "sd", "rc"]
    for k, pin in (("Title", "title"), ("Pak", "pak"), ("Count", "count")):
        g.get("g" + k, k); g.call("s" + k, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (k, k), "InText": "@entry." + pin}); tail.append("s" + k)
    g.call("pe", K_TXT, "TextIsEmpty", inp={"InText": "@entry.pak"}); g.call("pv", K_MATH, "Not_PreBool", inp={"A": "@pe.ReturnValue"}); g.branch("bp", "@pv.ReturnValue")
    g.get("gp2", "Pak"); g.call("vp", E_WIDGET, "SetVisibility", inp={"self": "@gp2.Pak", "InVisibility": "HitTestInvisible"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain(*tail, "bp", "vp", "cc"); g.chain("bp:else", "cc")
    al = G(); al.get("gk", "Links"); al.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gk.Links", "Content": "@entry.widget"})
    al.call("pd", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)}); al.chain("entry", "a", "pd")
    sc = G(); sc.get("gc", "Count"); sc.call("st", E_TEXT, "SetText", inp={"self": "@gc.Count", "InText": "@entry.count"}); sc.chain("entry", "st")
    r = G(); r.get("gr", "Rows"); r.call("ad", U_VBOX, "AddChildToVerticalBox", inp={"self": "@gr.Rows", "Content": "@entry.row"})
    r.get("gr2", "Rows"); r.call("vr", E_WIDGET, "SetVisibility", inp={"self": "@gr2.Rows", "InVisibility": "Visible"})
    r.get("grc", "RowCount"); r.call("odd", K_MATH, "Percent_IntInt", inp={"A": "@grc.RowCount", "B": "2"}); r.call("is0", K_MATH, "EqualEqual_IntInt", inp={"A": "@odd.ReturnValue", "B": "0"})
    r.call("ss", W_USAGEROW, "Set Stripe", inp={"self": "@entry.row", "on": "@is0.ReturnValue"})
    r.get("grc2", "RowCount"); r.call("inc", K_MATH, "Add_IntInt", inp={"A": "@grc2.RowCount", "B": "1"}); r.set("rc1", "RowCount", inp={"RowCount": "@inc.ReturnValue"})
    r.chain("entry", "ad", "vr", "ss", "rc1")
    c = G(); tail = ["entry"]; c.get("gdm", "Dim")
    c.call("tc", K_MATH, "SelectColor", inp={"A": mcol(c, "ctd", "ColTextDim"), "B": mcol(c, "cth", "ColHead"), "bPickA": "@gdm.Dim"}); text_color(c, "tt", "Title", "@tc.ReturnValue", tail)
    text_color(c, "tp", "Pak", mcol(c, "cpd", "ColTextDim"), tail); text_color(c, "tn", "Count", mcol(c, "cnd", "ColTextDim"), tail)
    brush(c, "sbg", "Bg", mcol(c, "crw", "ColRow"), tail)
    c.get("grim", "BgOvRim"); c.call("srim", E_IMAGE, "SetColorAndOpacity", inp={"self": "@grim.BgOvRim", "InColorAndOpacity": mcol(c, "crim", "ColAreaFrame")}); tail.append("srim"); c.chain(*tail)
    return blueprint(W_USAGECARD, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Dim", "bool"), var("RowCount", "int")],
                     functions=[fn("Init", [param("title", "text"), param("pak", "text"), param("count", "text"), param("dim", "bool")], graph=g),
                                fn("Set Count", [param("count", "text")], graph=sc), fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=al),
                                fn("Add Row", [param("row", "object:" + W_USAGEROW)], graph=r), compute_fn(c)], widget_tree=tree)


def keep_typing_fn(edit):
    """OnKeyUp of a widget with a text field of its own: while <edit> (a name, or a list of names) has keyboard focus every
    key but Esc is handled here, so the panel's key-up never sees the panel key (B) typed into the field and does not close."""
    edits = [edit] if isinstance(edit, str) else list(edit)
    g = G(); g.get("ge", edits[0]); g.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge." + edits[0]})
    for i, e in enumerate(edits[1:]):
        g.get("ge%d" % i, e); g.call("hf%d" % i, E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge%d.%s" % (i, e)})
        g.call("hfo%d" % i, K_MATH, "BooleanOR", inp={"A": "@hf.ReturnValue" if i == 0 else "@hfo%d.ReturnValue" % (i - 1), "B": "@hf%d.ReturnValue" % i})
    focus = "@hf.ReturnValue" if len(edits) == 1 else "@hfo%d.ReturnValue" % (len(edits) - 2)
    g.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"}); g.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"})
    g.call("ne", K_MATH, "Not_PreBool", inp={"A": "@esc.ReturnValue"}); g.call("ok", K_MATH, "BooleanAND", inp={"A": focus, "B": "@ne.ReturnValue"}); g.branch("b", "@ok.ReturnValue")
    g.call("h", K_WBL, "Handled"); g.link("h.ReturnValue", "return.ReturnValue"); g.n("r2", "return_new"); g.call("u", K_WBL, "Unhandled"); g.link("u.ReturnValue", "r2.ReturnValue")
    g.chain("entry", "b", "return"); g.chain("b:else", "r2")
    return fn("OnKeyUp", override=True, graph=g)


# ---------------- W_FolRow (Followers tab: one figure - name, status, chips; its bag tiles below; rename in place) ----------------
# A table row: name and status in fixed widths, then one fixed-width column per chip (followers.FOL_COLS) - a chip the figure's
# state does not have leaves its column empty, so the chips of all rows line up.
from followers import W_FOLROW, FOL_COLS, FOL_NAME_W, FOL_ROW_GAP, column_widths, state_width


def w_fol_row():
    # outer border: transparent, only the gap below the row (between rows; the gap between the top columns and the first row is
    # the scroll box's own padding, outside the scrolled area - 2026-10-10: inside, the scroll bar began above the first row)
    gap = "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(FOL_ROW_GAP)
    tree = w(E_BORDER, "Outer", props={"BrushColor": COL_NONE, "Padding": gap}, children=[
      w(E_BORDER, "Bg", props={"Background": ROUNDBOX, "BrushColor": INV_AREA_TINT, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[framed("BgOv",
        w(U_VBOX, "VB", children=[
            w(U_HBOX, "Head", children=[
                # name over its status, one fixed-width cell
                w(U_SIZE, "NameBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(max(FOL_NAME_W, state_width())), "Clipping": "ClipToBounds"},
                  slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}, children=[
                    w(U_VBOX, "NameVB", children=[
                        w(U_HBOX, "NameHB", children=[
                            text("Name", "Name", 14, WHITE, slot={"VerticalAlignment": "VAlign_Center"}),
                            w(E_EDIT, "NameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False, "Visibility": "Collapsed"},
                              slot={"VerticalAlignment": "VAlign_Center", "Size": "(SizeRule=Fill,Value=1)"})]),
                        text("State", "", 11, GREY)])]),
                # chip columns: fixed widths in a wrap box - a narrow tab breaks them into the next line the same way in every row
                w(U_WRAP, "Cols", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"},
                  children=[sizebox("Col" + k, max(column_widths(k, keys)), None, []) for k, keys in FOL_COLS])]),
            # a note under the head (an old follower: its clothes are part of its look), collapsed unless Set Note gives it a text
            text("Note", "", 11, GREY, wrap=True, props_extra={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}),
            w(U_WRAP, "Tiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)})]),
        (10, 6, 10, 8))])])
    g = G(); g.set("si", "Id", inp={"Id": "@entry.id"}); g.set("ss", "Selected", inp={"Selected": "@entry.selected"}); g.set("st", "Tinted", inp={"Tinted": "@entry.tinted"})
    g.get("gn", "Name"); g.call("sn", E_TEXT, "SetText", inp={"self": "@gn.Name", "InText": "@entry.caption"})
    g.get("gs", "State"); g.call("sst", E_TEXT, "SetText", inp={"self": "@gs.State", "InText": "@entry.state"})
    g.n("cc", "call_self", function="Compute Colors"); tail = ["entry", "si", "ss", "st", "sn", "sst", "cc"]
    # each chip column as wide as its longest caption in the panel's language (the default width is that of all languages)
    for k, keys in FOL_COLS:
        g.n("cw" + k, "make_array", count=len(column_widths(k, keys)), type="float", inp={"[%d]" % i: str(float(sz(v))) for i, v in enumerate(column_widths(k, keys))})
        g.call("cg" + k, K_ARR, "Array_Get", inp={"TargetArray": "@cw%s.Array" % k, "Index": "@entry.lang"})
        g.get("gc" + k, "Col" + k); g.call("cs" + k, U_SIZE, "SetWidthOverride", inp={"self": "@gc%s.Col%s" % (k, k), "InWidthOverride": "@cg%s.Item" % k}); tail.append("cs" + k)
    g.chain(*tail)
    init = fn("Init", [param("id", "name"), param("caption", "text"), param("state", "text"), param("tinted", "bool"), param("selected", "bool"), param("lang", "int")], graph=g)
    def set_chip(k):
        sc = G(); sc.get("g", "Col" + k); sc.call("a", "/Script/UMG.ContentWidget", "SetContent", inp={"self": "@g.Col" + k, "Content": "@entry.widget"})
        # the chip keeps its own width, at the column's left edge (filling the column left empty space right of the caption)
        sc.cast("cs", "/Script/UMG.SizeBoxSlot", "@a.ReturnValue"); sc.call("ha", "/Script/UMG.SizeBoxSlot", "SetHorizontalAlignment", inp={"self": "@cs.AsSizeBoxSlot", "InHorizontalAlignment": "HAlign_Left"})
        sc.chain("entry", "a", "ha")
        return fn("Set Chip " + k, [param("widget", "object:" + E_WIDGET)], graph=sc)
    at = G(); at.get("g", "Tiles"); at.call("a", U_WRAP, "AddChildToWrapBox", inp={"self": "@g.Tiles", "Content": "@entry.widget"})
    at.call("va", "/Script/UMG.WrapBoxSlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Fill"}); at.chain("entry", "a", "va")
    # background: every row a tile of its own like the backpack / box surfaces (no zebra since 2026-10-10); selected = the theme's selected row colour
    c = G(); tail = ["entry"]; c.get("gse", "Selected")
    c.call("t2", K_MATH, "SelectColor", inp={"A": mcol(c, "csel", "ColRowSel"), "B": INV_AREA_TINT, "bPickA": "@gse.Selected"})
    c.get("gbg", "Bg"); c.call("sbg", E_BORDER, "SetBrushColor", inp={"self": "@gbg.Bg", "InBrushColor": "@t2.ReturnValue"}); tail.append("sbg")
    text_color(c, "tn", "Name", mcol(c, "ch", "ColHead"), tail); text_color(c, "ts", "State", mcol(c, "cd", "ColTextDim"), tail)
    text_color(c, "tno", "Note", mcol(c, "cdn", "ColTextDim"), tail)
    theme_edit(c, "NameEdit", tail, bg="ColInput"); c.get("grim", "BgOvRim")
    c.call("srim", E_IMAGE, "SetColorAndOpacity", inp={"self": "@grim.BgOvRim", "InColorAndOpacity": mcol(c, "crim", "ColAreaFrame")}); tail.append("srim"); c.chain(*tail)
    # folded (the row's "..."): the tile box goes, with its top padding (an empty box left the row taller below, game test 2026-10-19)
    ft = G(); ft.get("g", "Tiles"); ft.call("c", E_WIDGET, "SetVisibility", inp={"self": "@g.Tiles", "InVisibility": "Collapsed"}); ft.chain("entry", "c")
    sn = G(); sn.get("g", "Note"); sn.call("st", E_TEXT, "SetText", inp={"self": "@g.Note", "InText": "@entry.text"})
    sn.get("g2", "Note"); sn.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@g2.Note", "InVisibility": "HitTestInvisible"}); sn.chain("entry", "st", "sv")
    # rename: label -> field (Begin Rename), Enter -> Manager.Fol Finish Rename, Esc -> back; other keys stay in the field (panel key)
    br = G(); br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"}); br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Name"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "Collapsed"})
    br.get("ge2", "NameEdit"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@ge2.NameEdit", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"}); br.chain("entry", "stx", "hl", "sv", "kf")
    er = G(); er.get("ge", "NameEdit"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@ge.NameEdit", "InVisibility": "Collapsed"})
    er.get("gl", "Name"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "HitTestInvisible"}); er.chain("entry", "hv", "sl")
    ku = G(); ku.get("ge", "NameEdit"); ku.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.NameEdit"}); ku.branch("bf", "@hf.ReturnValue")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge2", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge2.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gi", "Id"); ku.n("er", "call_self", function="End Rename"); ku.n("er2", "call_self", function="End Rename")
    ku.call("fr", MGR, "Fol Finish Rename", inp={"self": "@gm.Manager", "id": "@gi.Id", "name": "@t2s.ReturnValue"})   # End Rename first: the manager rebuilds the rows
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue"); ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "bf", "ben", "er", "fr", "return"); ku.chain("ben:else", "bes", "er2", "return"); ku.chain("bes:else", "return"); ku.chain("bf:else", "r2")   # Esc ends the rename only (as on the tiles)
    return blueprint(W_FOLROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Id", "name"), var("Selected", "bool"), var("Tinted", "bool")],
                     functions=[init] + [set_chip(k) for k, _ in FOL_COLS] + [fn("Add Tile", [param("widget", "object:" + E_WIDGET)], graph=at), fn("Set Note", [param("text", "text")], graph=sn), fn("Fold Tiles", graph=ft),
                                compute_fn(c), fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er), fn("OnKeyUp", override=True, graph=ku),
                                mouse_down_override("Fol Row Clicked", "Fol Row Context", "Id", pin="id")],
                     widget_tree=tree, defaults=HAND)


# ---------------- W_RagPoses (Ragdolls tab, an opened figure: its poses - a name + "save pose", one chip per pose of its type, a hint) ----------------
def w_rag_poses():
    pad = "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(24)
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(6), sz(6), sz(6))}, children=[
        w(U_VBOX, "VB", children=[
            w(U_HBOX, "Row", slot={"Padding": pad}, children=[
                w(U_SIZE, "LabelBox", props={"bOverride_MinDesiredWidth": True, "MinDesiredWidth": sz(196)}, slot={"VerticalAlignment": "VAlign_Center"}, children=[text("Label", "", 13, WHITE)]),
                sizebox("NameBox", 220, None, [w(E_EDIT, "NameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True})], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12)}),
                w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Center"})]),
            w(U_WRAP, "Chips", props=OPT_CHIP_WRAP, slot={"Padding": "(Left=%d,Top=%d,Right=0,Bottom=0)" % (sz(24), sz(6))}),
            text("Hint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=0)" % (sz(24), sz(4), sz(12))})])])
    g = G(); g.get("gl", "Label"); g.call("sl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.get("gk", "Links"); g.call("ck", U_PANELW, "ClearChildren", inp={"self": "@gk.Links"}); g.get("gc", "Chips"); g.call("cc", U_PANELW, "ClearChildren", inp={"self": "@gc.Chips"})
    g.n("col", "call_self", function="Compute Colors"); g.chain("entry", "sl", "ck", "cc", "col")
    h = G(); h.get("g", "Hint"); h.call("t", E_TEXT, "SetText", inp={"self": "@g.Hint", "InText": "@entry.text"}); h.call("e", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"})
    h.branch("b", "@e.ReturnValue")
    h.get("g2", "Hint"); h.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@g2.Hint", "InVisibility": "Collapsed"}); h.get("g3", "Hint"); h.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@g3.Hint", "InVisibility": "Visible"})
    h.chain("entry", "t", "b", "hc"); h.chain("b:else", "hv")
    al = G(); al.get("gk", "Links"); al.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gk.Links", "Content": "@entry.widget"})
    al.call("pd", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}); al.chain("entry", "a", "pd")
    ac = G(); ac.get("gc", "Chips"); ac.call("a", U_WRAP, "AddChildToWrapBox", inp={"self": "@gc.Chips", "Content": "@entry.widget"}); ac.chain("entry", "a")
    gn = G(); gn.get("g", "NameEdit"); gn.call("t", E_EDIT, "GetText", inp={"self": "@g.NameEdit"}); gn.link("t.ReturnValue", "return.text")
    c = G(); tail = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ctx", "ColText"), tail); text_color(c, "th", "Hint", mcol(c, "cdm", "ColTextDim"), tail)
    theme_edit(c, "NameEdit", tail, bg="ColInput"); c.chain(*tail)
    return blueprint(W_RAGPOSES, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("caption", "text")], graph=g), fn("Set Hint", [param("text", "text")], graph=h),
                                fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=al), fn("Add Chip", [param("widget", "object:" + E_WIDGET)], graph=ac),
                                fn("Get Name", outputs=[param("text", "text")], graph=gn, pure=True), compute_fn(c), keep_typing_fn("NameEdit")], widget_tree=tree)

# ---------------- W_SlotTab ----------------
def w_slot_tab():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_ROW, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[
        w(U_VBOX, "Col", children=[
            w(U_HBOX, "HB", children=[
                w(U_SIZE, "Indent", props={"bOverride_WidthOverride": True, "WidthOverride": 0}),   # Manage sub items (Init indent)
                w(U_SIZE, "AccentBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(2)}, slot={"VerticalAlignment": "VAlign_Fill"},
                  children=[w(E_BORDER, "Accent", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"})]),
                fit_image("Thumb", 44, 44, hidden=True, slot={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(9), sz(4), sz(8), sz(4)), "VerticalAlignment": "VAlign_Center"}),
                w(U_VBOX, "VB", slot={**FILL, "VerticalAlignment": "VAlign_Center"}, children=[text("Name", "Slot", 13),
                    # a playlist entry being renamed (Begin Rename, spec 2026-11-22-playlists-tv-controls-design): the caption becomes this field
                    w(U_SIZE, "NameBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(200), "Visibility": "Collapsed"}, children=[
                        w(E_EDIT, "NameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False})]),
                    text("Count", "0", 10, GREY)]),
            ]),
            # 2 units, not 1: at 1440p one unit is ~0.65 px, and a line below a pixel is drawn only where it happens to cover one -
            # in the left lists every second or third line was missing (game test 2026-10-03)
            w(U_SIZE, "LineBox", props={"bOverride_HeightOverride": True, "HeightOverride": max(2, sz(1))},
              children=[w(E_BORDER, "Line", props={"BrushColor": COL_LINE, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"})]),
        ])])
    hv, hf, eg = hover_parts(W_TAB, None, "Fill", image=True)
    g = G(); tail = ["entry"]
    g.set("ss", "SlotName", inp={"SlotName": "@entry.slot"}); tail.append("ss")
    g.set("ssl", "Selected", inp={"Selected": "@entry.selected"}); tail.append("ssl")
    g.get("gn", "Name"); g.call("stn", E_TEXT, "SetText", inp={"self": "@gn.Name", "InText": "@entry.caption"}); tail.append("stn")
    # count: "N", or "N (M)" with M = pieces passing the current filters (filtered < 0: no filter active); count < 0: none shown
    g.call("cs", K_STR, "Conv_IntToString", inp={"InInt": "@entry.count"}); g.call("fs", K_STR, "Conv_IntToString", inp={"InInt": "@entry.filtered"})
    g.call("c1", K_STR, "Concat_StrStr", inp={"A": "@cs.ReturnValue", "B": " ("}); g.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "@fs.ReturnValue"})
    g.call("c3", K_STR, "Concat_StrStr", inp={"A": "@c2.ReturnValue", "B": ")"})
    g.call("hasf", K_MATH, "GreaterEqual_IntInt", inp={"A": "@entry.filtered", "B": "0"})
    g.call("csel", K_MATH, "SelectString", inp={"A": "@c3.ReturnValue", "B": "@cs.ReturnValue", "bPickA": "@hasf.ReturnValue"})
    g.call("cneg", K_MATH, "Less_IntInt", inp={"A": "@entry.count", "B": "0"}); g.call("csel2", K_MATH, "SelectString", inp={"A": "", "B": "@csel.ReturnValue", "bPickA": "@cneg.ReturnValue"})
    g.call("cnt", K_TXT, "Conv_StringToText", inp={"InString": "@csel2.ReturnValue"})
    g.get("gc", "Count"); g.call("stc", E_TEXT, "SetText", inp={"self": "@gc.Count", "InText": "@cnt.ReturnValue"}); tail.append("stc")
    # empty slots: dimmed text instead of a grey area
    g.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.45", "bPickA": "@entry.has items"})
    g.get("gn2", "Name"); g.call("so", E_TEXT, "SetOpacity", inp={"self": "@gn2.Name", "InOpacity": "@op.ReturnValue"}); tail.append("so")
    g.call("iw", K_MATH, "SelectFloat", inp={"A": str(float(sz(18))), "B": "0.0", "bPickA": "@entry.indent"})
    g.get("gin", "Indent"); g.call("siw", U_SIZE, "SetWidthOverride", inp={"self": "@gin.Indent", "InWidthOverride": "@iw.ReturnValue"}); tail.append("siw")
    g.n("cc", "call_self", function="Compute Colors"); tail.append("cc")
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); tail.append("ap")
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.worn icon"})
    g.branch("b", "@iv.ReturnValue"); tail.append("b")
    g.get("gt", "Thumb"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gt.Thumb", "Texture": "@entry.worn icon", "bMatchSize": "true"})
    g.get("gt2", "Thumb"); g.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gt2.Thumb", "InVisibility": "Visible"})
    g.get("gt3", "Thumb"); g.call("sh", E_WIDGET, "SetVisibility", inp={"self": "@gt3.Thumb", "InVisibility": "Hidden"})
    g.chain(*tail, "sb", "sv"); g.chain("b:else", "sh")
    init = fn("Init", [param("slot", "name"), param("caption", "text"), param("count", "int"), param("worn icon", "object:" + E_TEX2D),
                       param("selected", "bool"), param("has items", "bool"), param("filtered", "int"), param("indent", "bool")], graph=g)
    # lists without pictures (Objects): no room kept for the worn-piece picture, the text a normal padding from the left (ui-test-150)
    nt = G(); nt.get("gt", "ThumbBox"); nt.call("w0", U_SIZE, "SetWidthOverride", inp={"self": "@gt.ThumbBox", "InWidthOverride": "0.0"}); nt.chain("entry", "w0")   # its padding stays: the usual gap after the accent bar
    no_thumb = fn("No Thumb", graph=nt)
    # colours from the manager theme: red accent bar + lighter row when selected; line, text
    c = G(); tail = ["entry"]; c.get("gsl", "Selected")
    c.call("ac", K_MATH, "SelectColor", inp={"A": mcol(c, "ca", "ColAccent"), "B": COL_NONE, "bPickA": "@gsl.Selected"}); brush(c, "sac", "Accent", "@ac.ReturnValue", tail)
    brush(c, "sln", "Line", mcol(c, "cl", "ColLine"), tail)
    c.call("c1", K_MATH, "SelectColor", inp={"A": mcol(c, "crs", "ColRowSel"), "B": mcol(c, "cr", "ColRow"), "bPickA": "@gsl.Selected"})
    c.call("c2", K_MATH, "SelectColor", inp={"A": mcol(c, "crsh", "ColRowSelHover"), "B": mcol(c, "crh", "ColRowHover"), "bPickA": "@gsl.Selected"})
    set_colors(c, "Fill", "@c1.ReturnValue", "@c2.ReturnValue", tail)
    text_color(c, "tn", "Name", mcol(c, "ct", "ColText"), tail); text_color(c, "tcn", "Count", mcol(c, "ctd", "ColTextDim"), tail)
    theme_edit(c, "NameEdit", tail, bg="ColInput"); c.chain(*tail)
    # rename (playlists in the Poses and TV sidebars): caption -> field, Enter -> Manager.Playlist Finish Rename(SlotName, text), Esc -> back
    br = G(); br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"}); br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Name"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "Collapsed"})
    br.get("gb", "NameBox"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gb.NameBox", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"}); br.chain("entry", "stx", "hl", "sv", "kf")
    er = G(); er.get("gb", "NameBox"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@gb.NameBox", "InVisibility": "Collapsed"})
    er.get("gl", "Name"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "HitTestInvisible"}); er.chain("entry", "hv", "sl")
    ku = G(); ku.get("ge", "NameEdit"); ku.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.NameEdit"}); ku.branch("bf", "@hf.ReturnValue")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge2", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge2.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gg", "SlotName"); ku.n("er", "call_self", function="End Rename"); ku.n("er2", "call_self", function="End Rename")
    ku.call("fr", MGR, "Playlist Finish Rename", inp={"self": "@gm.Manager", "slot": "@gg.SlotName", "name": "@t2s.ReturnValue"})   # End Rename first: the manager rebuilds the sidebar
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue"); ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "bf", "ben", "er", "fr", "return"); ku.chain("ben:else", "bes", "er2", "return"); ku.chain("bes:else", "return"); ku.chain("bf:else", "r2")
    rename_fns = [fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er), fn("OnKeyUp", override=True, graph=ku)]
    return blueprint(W_TAB, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("SlotName", "name"), var("Selected", "bool")] + hv,
                     functions=[init, no_thumb, compute_fn(c), mouse_down_override("Select Slot", "Take Off Slot", "SlotName"), hide_count_fn(), count_text_fn()] + rename_fns + hf, event_graph=eg, widget_tree=tree, defaults=HAND)


def hide_count_fn():
    """Hide Count: rows without a number (Options categories)."""
    g = G(); g.get("gc", "Count"); g.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@gc.Count", "InVisibility": "Collapsed"}); g.chain("entry", "hc")
    return fn("Hide Count", graph=g)


def count_text_fn():
    """Set Count Text: a line of its own instead of the number (weapons: "4 models, 6 skins")."""
    g = G(); g.get("gc", "Count"); g.call("st", E_TEXT, "SetText", inp={"self": "@gc.Count", "InText": "@entry.text"}); g.chain("entry", "st")
    return fn("Set Count Text", [param("text", "text")], graph=g)


def sound_mark_graph():
    """W_ClothesButton.Set Sound Mark(on): the speaker in the lower right corner (pose tiles with a sound)."""
    g = G(); g.get("gs", "SoundMark"); g.branch("b", "@entry.on")
    g.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gs.SoundMark", "InVisibility": "HitTestInvisible"})
    g.get("gs2", "SoundMark"); g.call("sc", E_WIDGET, "SetVisibility", inp={"self": "@gs2.SoundMark", "InVisibility": "Collapsed"})
    g.chain("entry", "b", "sv"); g.chain("b:else", "sc"); return g


def anim_mark_graph():
    """W_ClothesButton.Set Anim Mark(on): the loop arrows in the upper right corner (custom pose tiles of an animated pose)."""
    g = G(); g.get("ga", "AnimMark"); g.branch("b", "@entry.on")
    g.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@ga.AnimMark", "InVisibility": "HitTestInvisible"})
    g.get("ga2", "AnimMark"); g.call("sc", E_WIDGET, "SetVisibility", inp={"self": "@ga2.AnimMark", "InVisibility": "Collapsed"})
    g.chain("entry", "b", "sv"); g.chain("b:else", "sc"); return g


def sound_muted_graph():
    """W_ClothesButton.Set Sound Muted(muted): the mark's picture - the speaker, or the crossed one of a pose whose sound is muted."""
    g = G(); g.branch("b", "@entry.muted")
    for k, tex in (("m", "T_SoundOff"), ("s", "T_Sound")):
        g.get("g" + k, "SoundMark"); g.call("sb" + k, E_IMAGE, "SetBrushFromTexture", inp={"self": "@g%s.SoundMark" % k, "Texture": "%s/%s" % (M, tex), "bMatchSize": "false"})
    g.chain("entry", "b", "sbm"); g.chain("b:else", "sbs"); return g


# ---------------- W_VersionWarning (game fingerprint differs: before AltUI calls anything of the game) ----------------
W_VERWARN = M + "/W_VersionWarning"


def w_version_warning():
    """Dimmed screen, a box in the middle: title, text, the two choices (W_TextButton links -> Manager.On Menu Action)."""
    box = roundbox("Frame", COL_CHIP_FRAME, 1, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}, children=[
        roundbox("Bg", "(R=0.05,G=0.05,B=0.06,A=0.98)", sz(18), children=[sizebox("TextBox", 560, None, [w(U_VBOX, "VB", children=[
            text("Title", "AltUI", 16, "(SpecifiedColor=(R=1,G=0.6,B=0.3,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
            text("Body", "", 12, WHITE, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(16)}),
            w(U_HBOX, "Links")])])])])
    tree = w(E_BORDER, "Dim", props={"BrushColor": "(R=0,G=0,B=0,A=0.6)", "HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}, children=[box])
    g = G(); g.get("gt", "Title"); g.call("st", E_TEXT, "SetText", inp={"self": "@gt.Title", "InText": "@entry.title"})
    g.get("gb", "Body"); g.call("sb", E_TEXT, "SetText", inp={"self": "@gb.Body", "InText": "@entry.body"})
    # theme colours - only once a theme has been applied (the version warning can come before AltUI starts: Col* still empty)
    g.get("gm", "Manager"); g.call("iv", K_SYS, "IsValid", inp={"Object": "@gm.Manager"}); g.branch("bm", "@iv.ReturnValue")
    g.get("gtv", "ThemeVersion", cls=MGR); g.link("gm.Manager", "gtv.self"); g.call("tv", K_MATH, "Greater_IntInt", inp={"A": "@gtv.ThemeVersion", "B": "0"}); g.branch("bt", "@tv.ReturnValue")
    tail = ["bt"]
    for wn, col in (("Dim", "ColDim"), ("Frame", "ColChipFrame"), ("Bg", "ColMenuBg")): brush(g, "b" + wn, wn, mcol(g, "c" + wn, col), tail)
    text_color(g, "tTitle", "Title", mcol(g, "cTitle", "ColWarn"), tail); text_color(g, "tBody", "Body", mcol(g, "cBody", "ColText"), tail)
    g.chain("entry", "st", "sb", "bm"); g.chain("bm", *tail)
    a = G(); a.get("gl", "Links"); a.call("ad", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gl.Links", "Content": "@entry.widget"})
    a.call("pad", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@ad.ReturnValue", "InPadding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(24)}); a.chain("entry", "ad", "pad")
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")   # nothing reaches the menu below
    return blueprint(W_VERWARN, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("title", "text"), param("body", "text")], graph=g), fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=a),
                                fn("OnMouseButtonDown", override=True, graph=md)], widget_tree=tree)


# ---------------- W_ClothesButton ----------------
def w_clothes_button():
    tree = sizebox("Box", 104, None, [   # 88 icon + 2 x (frame 1 + fill 4 + TILE_SIDE 3)
        roundbox("Frame", COL_FRAME, 1, props={"Clipping": "ClipToBounds"}, children=[
            roundbox("Fill", COL_FILL, TILE_PAD, props={"Padding": TILE_FILL_PAD}, children=[
                w(U_VBOX, "VB", children=[
                    # icon + "colour adjustable" subscript (vanilla ItemButton.Image_subscript) in the lower right corner
                    w(U_OVERLAY, "IconOv", slot={"HorizontalAlignment": "HAlign_Center"}, children=[
                        fit_image("Icon", 88, 88),
                        sizebox("ColorizeBox", 20, 20, [w(E_IMAGE, "Colorize", props={"Brush": "(ResourceObject=Texture2D'%s.T_Colorize',ImageSize=(X=48,Y=48),DrawAs=Image)" % T_COLORIZE, "Visibility": "Collapsed"})],
                                slot={"HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Bottom"}),
                        # pose rows with a sound (AnimationTable.Sound): speaker in the same corner (poses never show the colour symbol)
                        # "always auto-equip" (inventory, AutoItems): a gold loop arrow top left, the frame in the heading colour
                        sizebox("AutoBox", 20, 20, [w(E_IMAGE, "AutoMark", props={"Brush": "(ResourceObject=Texture2D'%s/T_AutoItem.T_AutoItem',ImageSize=(X=48,Y=48),DrawAs=Image)" % M, "Visibility": "Collapsed"})],
                                slot={"HorizontalAlignment": "HAlign_Left", "VerticalAlignment": "VAlign_Top"}),
                        # animated custom pose (Frames > 1): two loop arrows top right
                        sizebox("AnimBox", 20, 20, [w(E_IMAGE, "AnimMark", props={"Brush": "(ResourceObject=Texture2D'%s/T_AnimPose.T_AnimPose',ImageSize=(X=48,Y=48),DrawAs=Image)" % M, "Visibility": "Collapsed"})],
                                slot={"HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Top"}),
                        sizebox("SoundBox", 20, 20, [w(E_IMAGE, "SoundMark", props={"Brush": "(ResourceObject=Texture2D'%s/T_Sound.T_Sound',ImageSize=(X=48,Y=48),DrawAs=Image)" % M, "Visibility": "Collapsed"})],
                                slot={"HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Bottom"}),
                        # stored colour of a piece in the content view (replaces the "colour adjustable" symbol there)
                        w(U_SIZE, "SwatchBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(20), "bOverride_HeightOverride": True, "HeightOverride": sz(20), "Visibility": "Collapsed"},
                          slot={"HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Bottom"},
                          children=[roundbox("SwatchFrame", COL_FRAME, 1, [roundbox("Swatch", "(R=1,G=1,B=1,A=1)", 0, [])])])]),
                    text("Name", "Name", 11, WHITE, wrap=True, center=True, break_all=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(E_EDIT, "NameEdit", props={"HintText": "display name", "ClearKeyboardFocusOnCommit": False, "WidgetStyle": EDIT_STYLE, "Visibility": "Collapsed"},   # context menu "Rename…"
                      slot={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=0)" % (sz(4), sz(3), sz(4))}),
                    text("Badge", "", 9, "(SpecifiedColor=(R=1,G=0.6,B=0.3,A=1))", center=True, props_extra={"Visibility": "Collapsed"}),
                ])])])])
    hv, hf, eg = hover_parts(W_BTN, "Frame", "Fill", image=True)
    g = G(); tail = ["entry"]; reset_rename(g, tail, "Name")
    tile_scale(g, tail, [("Box", 104, None), ("IconBox", 88, 88), ("ColorizeBox", 20, 20), ("SwatchBox", 20, 20), ("SoundBox", 20, 20), ("AutoBox", 20, 20), ("AnimBox", 20, 20)])
    g.brk("bi", S_ITEM, "@entry.item")
    g.set("sn", "ItemName", inp={"ItemName": "@bi.Name"}); tail.append("sn")
    g.get("gsm0", "SoundMark"); g.call("csm0", E_WIDGET, "SetVisibility", inp={"self": "@gsm0.SoundMark", "InVisibility": "Collapsed"}); tail.append("csm0")   # a reused tile: only Set Sound Mark shows it
    g.get("gan0", "AnimMark"); g.call("can0", E_WIDGET, "SetVisibility", inp={"self": "@gan0.AnimMark", "InVisibility": "Collapsed"}); tail.append("can0")   # ... and Set Anim Mark
    g.get("gam0", "AutoMark"); g.call("cam0", E_WIDGET, "SetVisibility", inp={"self": "@gam0.AutoMark", "InVisibility": "Collapsed"}); g.set("sam0", "AutoMarked", inp={"AutoMarked": "false"}); tail += ["cam0", "sam0"]   # ... and Set Auto Mark
    g.branch("bca", "@bi.ColorAdjustable"); tail.append("bca")
    g.get("gcz", "Colorize"); g.call("vcz", E_WIDGET, "SetVisibility", inp={"self": "@gcz.Colorize", "InVisibility": "Visible"})
    g.get("gcz2", "Colorize"); g.call("ccz", E_WIDGET, "SetVisibility", inp={"self": "@gcz2.Colorize", "InVisibility": "Collapsed"})
    g.set("sw", "Worn", inp={"Worn": "@entry.worn"}); g.set("sow", "Owned", inp={"Owned": "@entry.owned"}); tail += ["sw", "sow"]
    # origin slot (content view: Hair / Skin / <makeup type> / Body / clothes slot) + highlight of a "Show in tab" jump
    g.set("sis", "ItemSlot", inp={"ItemSlot": "@bi.Slot"}); tail.append("sis")
    g.call("hle", K_MATH, "EqualEqual_NameName", inp={"A": "@bi.Name", "B": mcol(g, "hl", "HighlightItem")})
    g.call("hln", K_MATH, "NotEqual_NameName", inp={"A": "@bi.Name", "B": "None"}); g.call("hla", K_MATH, "BooleanAND", inp={"A": "@hle.ReturnValue", "B": "@hln.ReturnValue"})
    g.set("shl", "Highlight", inp={"Highlight": "@hla.ReturnValue"}); tail.append("shl")
    g.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@bi.DisplayName"})
    g.get("gn", "Name"); g.call("stn", E_TEXT, "SetText", inp={"self": "@gn.Name", "InText": "@t.ReturnValue"}); tail.append("stn")
    g.call("gop", E_USERWIDGET, "GetOwningPlayer"); g.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); g.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    g.get("gmt", "Manager"); g.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    g.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@entry.tip"}); g.get("gbx", "Box"); g.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gbx.Box", "Widget": "@ctc.AsW_Tooltip"})
    tail += ["ctt", "stm", "tti", "stt"]
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@bi.Icon"}); g.branch("b", "@iv.ReturnValue"); tail.append("b")
    g.get("gi", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@bi.Icon", "bMatchSize": "true"})
    # no icon: hidden, not left alone - a reused tile (virtual lists) would keep its previous piece's picture
    g.get("giv", "Icon"); g.call("siv", E_WIDGET, "SetVisibility", inp={"self": "@giv.Icon", "InVisibility": "Visible"})
    g.get("gih", "Icon"); g.call("sih", E_WIDGET, "SetVisibility", inp={"self": "@gih.Icon", "InVisibility": "Hidden"})
    tail2 = []
    g.n("cc", "call_self", function="Compute Colors"); tail2.append("cc")
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); tail2.append("ap")
    # dim: like "not owned", but without its badge - used where an entry exists yet cannot do anything (a skin on a model
    # whose materials know no skin parameters). Ownership keeps its own badge below, so the two never get mixed up.
    g.call("ndim", K_MATH, "Not_PreBool", inp={"A": "@entry.dim"}); g.call("brite", K_MATH, "BooleanAND", inp={"A": "@entry.owned", "B": "@ndim.ReturnValue"})
    g.call("ic", K_MATH, "SelectColor", inp={"A": "(R=1,G=1,B=1,A=1)", "B": "(R=0.5,G=0.5,B=0.5,A=0.6)", "bPickA": "@brite.ReturnValue"})
    g.get("gi2", "Icon"); g.call("sic", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gi2.Icon", "InColorAndOpacity": "@ic.ReturnValue"}); tail2.append("sic")
    g.call("bs", K_MATH, "SelectString", inp={"A": "", "B": mts(g, "sno", "State_NotOwned"), "bPickA": "@entry.owned"})
    g.call("fs", K_MATH, "SelectString", inp={"A": mts(g, "sfv", "State_Fav"), "B": "@bs.ReturnValue", "bPickA": "@entry.fav"})
    g.get("gkp", "Kept")   # set by the clothes list before Init (keep through looks, keepitems.py); other tiles leave it false
    g.call("ks", K_MATH, "SelectString", inp={"A": mts(g, "skp", "State_Kept"), "B": "@fs.ReturnValue", "bPickA": "@gkp.Kept"})
    g.call("ds", K_MATH, "SelectString", inp={"A": mts(g, "sdm", "State_Damaged"), "B": "@ks.ReturnValue", "bPickA": "@entry.damaged"})
    g.call("bt", K_TXT, "Conv_StringToText", inp={"InString": "@ds.ReturnValue"})
    g.get("gbd", "Badge"); g.call("stb", E_TEXT, "SetText", inp={"self": "@gbd.Badge", "InText": "@bt.ReturnValue"}); tail2.append("stb")
    # an empty badge takes no line (the tile height follows the content)
    g.call("bde", K_TXT, "TextIsEmpty", inp={"InText": "@bt.ReturnValue"}); g.branch("bbe", "@bde.ReturnValue"); tail2.append("bbe")
    g.get("gbd2", "Badge"); g.call("cbd", E_WIDGET, "SetVisibility", inp={"self": "@gbd2.Badge", "InVisibility": "Collapsed"})
    g.get("gbd3", "Badge"); g.call("vbd", E_WIDGET, "SetVisibility", inp={"self": "@gbd3.Badge", "InVisibility": "Visible"}); g.chain("bbe", "cbd"); g.chain("bbe:else", "vbd")
    # tail: ... "sn", "bca" | "vcz"/"ccz" -> rest
    i = tail.index("bca"); rest = tail[i + 1:]; tail = tail[:i + 1]
    g.chain(*tail, "vcz", *rest, "sb", "siv", *tail2); g.chain("bca:else", "ccz", rest[0]); g.chain("b:else", "sih", tail2[0])
    init = fn("Init", [param("item", T_ITEM), param("worn", "bool"), param("owned", "bool"), param("fav", "bool"), param("damaged", "bool"), param("tip", "text"), param("dim", "bool")], graph=g)
    # border: normally light, "worn" colour when worn, dimmed when not owned; fill: dark, tinted when worn
    c = G(); tail = ["entry"]; c.get("gw", "Worn"); c.get("go", "Owned")
    c.call("f1", K_MATH, "SelectColor", inp={"A": mcol(c, "cf", "ColFrame"), "B": mcol(c, "cfl", "ColFrameLocked"), "bPickA": "@go.Owned"})
    c.call("f2", K_MATH, "SelectColor", inp={"A": mcol(c, "cfw", "ColFrameWorn"), "B": "@f1.ReturnValue", "bPickA": "@gw.Worn"})
    c.call("c1", K_MATH, "SelectColor", inp={"A": mcol(c, "cw", "ColFillWorn"), "B": mcol(c, "cfi", "ColFill"), "bPickA": "@gw.Worn"})
    c.call("c2", K_MATH, "SelectColor", inp={"A": mcol(c, "cwh", "ColFillWornHover"), "B": mcol(c, "cfh", "ColFillHover"), "bPickA": "@gw.Worn"})
    c.get("gam", "AutoMarked"); c.call("f2a", K_MATH, "SelectColor", inp={"A": mcol(c, "chd", "ColHead"), "B": "@f2.ReturnValue", "bPickA": "@gam.AutoMarked"})   # always auto-equip: heading colour
    c.get("ghl", "Highlight")   # "Show in tab" target: accent frame
    c.call("f3", K_MATH, "SelectColor", inp={"A": mcol(c, "cac", "ColAccent"), "B": "@f2a.ReturnValue", "bPickA": "@ghl.Highlight"})
    c.call("f4", K_MATH, "SelectColor", inp={"A": mcol(c, "cac2", "ColAccent"), "B": mcol(c, "cfrh", "ColFrameHover"), "bPickA": "@ghl.Highlight"})
    set_colors(c, "Frame", "@f3.ReturnValue", "@f4.ReturnValue", tail)
    set_colors(c, "Fill", "@c1.ReturnValue", "@c2.ReturnValue", tail)
    text_color(c, "tn", "Name", mcol(c, "ct", "ColText"), tail); text_color(c, "tbg", "Badge", mcol(c, "cbg", "ColWarn"), tail)
    brush(c, "bsf", "SwatchFrame", mcol(c, "csf", "ColFrame"), tail); theme_edit(c, "NameEdit", tail, bg="ColInput"); c.chain(*tail)
    # Set Color Swatch(color): show the stored colour bottom right instead of the "colour adjustable" symbol (content view only)
    sc = G(); sc.get("gsw", "Swatch"); sc.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gsw.Swatch", "InBrushColor": "@entry.color"})
    sc.get("gsb", "SwatchBox"); sc.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gsb.SwatchBox", "InVisibility": "Visible"})
    sc.get("gcb", "ColorizeBox"); sc.call("cv", E_WIDGET, "SetVisibility", inp={"self": "@gcb.ColorizeBox", "InVisibility": "Collapsed"}); sc.chain("entry", "sb", "sv", "cv")
    # rename (context menu): label -> text field (Begin Rename), back (End Rename); Enter -> Manager.Finish Item Rename, Esc -> cancel;
    # focus loss is polled by the manager (Poll Rename) - no per-tile Tick (up to 2600 tiles with "unlimited")
    br = G(); br.set("se", "Editing", inp={"Editing": "true"}); br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"})
    br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Name"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "Collapsed"})
    br.get("ge2", "NameEdit"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@ge2.NameEdit", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"}); br.chain("entry", "se", "stx", "hl", "sv", "kf")
    er = G(); er.set("se", "Editing", inp={"Editing": "false"})
    er.get("ge", "NameEdit"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@ge.NameEdit", "InVisibility": "Collapsed"})
    er.get("gl", "Name"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Name", "InVisibility": "Visible"}); er.chain("entry", "se", "hv", "sl")
    ku = G(); ku.get("ged", "Editing"); ku.branch("be", "@ged.Editing"); ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gi", "ItemName"); ku.call("fr", MGR, "Finish Item Rename", inp={"self": "@gm.Manager", "name": "@gi.ItemName", "text": "@t2s.ReturnValue"})
    ku.n("er", "call_self", function="End Rename"); ku.n("er2", "call_self", function="End Rename")   # End Rename first: Finish rebuilds the list and drops this tile
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue"); ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "be", "ben", "er", "fr", "return"); ku.chain("ben:else", "bes", "er2", "return"); ku.chain("bes:else", "return"); ku.chain("be:else", "r2")
    pr = G(); pr.get("ged", "Editing"); pr.get("ge", "NameEdit"); pr.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.NameEdit"})
    pr.call("nf", K_MATH, "Not_PreBool", inp={"A": "@hf.ReturnValue"}); pr.call("lost", K_MATH, "BooleanAND", inp={"A": "@ged.Editing", "B": "@nf.ReturnValue"}); pr.branch("b", "@lost.ReturnValue")
    pr.n("er", "call_self", function="End Rename"); pr.get("ged2", "Editing"); pr.link("ged2.Editing", "return.active"); pr.chain("entry", "b", "er", "return"); pr.chain("b:else", "return")
    # Set Worn(worn): only the marking of a tile that stays in the list (poses tab: the running pose) - no new tiles per click
    swn = G(); swn.set("sw", "Worn", inp={"Worn": "@entry.worn"}); swn.n("cc", "call_self", function="Compute Colors"); swn.call("hov", E_WIDGET, "IsHovered")
    swn.n("ap", "call_self", function="Apply Colors", inp={"hover": "@hov.ReturnValue"}); swn.chain("entry", "sw", "cc", "ap")
    # Set Scale(scale): the sizes of Init with a factor of the caller's (inventory tiles have a size of their own, Options > Tiles)
    ssc = G(); tail = ["entry"]; tile_scale(ssc, tail, [("Box", 104, None), ("IconBox", 88, 88), ("ColorizeBox", 20, 20), ("SwatchBox", 20, 20), ("AutoBox", 20, 20), ("AnimBox", 20, 20)], scale_pin="@entry.scale"); ssc.chain(*tail)
    # Set Auto Mark(on): inventory item AltUI puts into Jodi's backpack after each level load - the loop arrow and the frame colour
    sam = G(); sam.set("sa", "AutoMarked", inp={"AutoMarked": "@entry.on"}); sam.branch("b", "@entry.on")
    sam.get("ga1", "AutoMark"); sam.call("v", E_WIDGET, "SetVisibility", inp={"self": "@ga1.AutoMark", "InVisibility": "HitTestInvisible"})
    sam.get("ga2", "AutoMark"); sam.call("c", E_WIDGET, "SetVisibility", inp={"self": "@ga2.AutoMark", "InVisibility": "Collapsed"})
    sam.n("cc", "call_self", function="Compute Colors"); sam.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    sam.chain("entry", "sa", "b", "v", "cc", "ap"); sam.chain("b:else", "c", "cc")
    return blueprint(W_BTN, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("ItemName", "name"), var("ItemSlot", "name"), var("Worn", "bool"), var("Owned", "bool"), var("Highlight", "bool"), var("Editing", "bool"), var("Kept", "bool"), var("AutoMarked", "bool")] + hv,
                     functions=[fn("Set Tile Size", [param("width", "float"), param("height", "float")], graph=tile_size_graph()), init, fn("Set Scale", [param("scale", "float")], graph=ssc), compute_fn(c), mouse_down_override("On Item Clicked", "On Item Context", "ItemName"), fn("Set Color Swatch", [param("color", S_LINCOLOR)], graph=sc),
                                fn("Set Sound Mark", [param("on", "bool")], graph=sound_mark_graph()), fn("Set Sound Muted", [param("muted", "bool")], graph=sound_muted_graph()), fn("Set Anim Mark", [param("on", "bool")], graph=anim_mark_graph()), fn("Set Auto Mark", [param("on", "bool")], graph=sam), fn("Set Worn", [param("worn", "bool")], graph=swn), fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er), fn("OnKeyUp", override=True, graph=ku), fn("Poll Rename", outputs=[param("active", "bool")], graph=pr)] + hf,
                     event_graph=eg, widget_tree=tree, defaults=HAND)


# ---------------- W_SubTab ----------------
def w_sub_tab():
    tree = roundbox("Frame", COL_CHIP_FRAME, 1, children=[
        roundbox("Fill", COL_CHIP, 0, props={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(10), sz(4), sz(10), sz(4))}, children=[
            w(U_SIZE, "MinBox", children=[w(U_HBOX, "Row", slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}, children=[
                w(U_SIZE, "ThumbBox", props={"Visibility": "Collapsed"}, children=[w(E_IMAGE, "Thumb")]),
                w(U_SIZE, "IconBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(SUB_ICON), "bOverride_HeightOverride": True, "HeightOverride": sz(SUB_ICON), "Visibility": "Collapsed"},
                  slot={"VerticalAlignment": "VAlign_Center"}, children=[w(E_IMAGE, "Icon")]),   # Set Icon: instead of the caption
                text("Label", "Alle", 12, slot={"VerticalAlignment": "VAlign_Center"}),
                # a drawer chip being renamed (Begin Rename): the caption becomes this field
                w(U_SIZE, "NameBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(160), "Visibility": "Collapsed"}, slot={"VerticalAlignment": "VAlign_Center"}, children=[
                    w(E_EDIT, "NameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False})])])])])])
    hv, hf, eg = hover_parts(W_SUB, "Frame", "Fill")
    g = G(); tail = ["entry"]
    g.set("sg", "Group", inp={"Group": "@entry.group"}); tail.append("sg")
    g.set("ssl", "Selected", inp={"Selected": "@entry.selected"}); tail.append("ssl")
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.n("cc", "call_self", function="Compute Colors"); tail.append("cc")
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); tail.append("ap")
    g.chain(*tail)
    init = fn("Init", [param("group", "name"), param("caption", "text"), param("selected", "bool")], graph=g)
    c = G(); tail = ["entry"]; c.get("gsl", "Selected")
    c.call("f1", K_MATH, "SelectColor", inp={"A": mcol(c, "ca", "ColAccent"), "B": mcol(c, "ccf", "ColChipFrame"), "bPickA": "@gsl.Selected"})
    c.call("f2", K_MATH, "SelectColor", inp={"A": mcol(c, "ca2", "ColAccent"), "B": mcol(c, "ccfh", "ColChipFrameHover"), "bPickA": "@gsl.Selected"})
    c.call("c1", K_MATH, "SelectColor", inp={"A": mcol(c, "ccs", "ColChipSel"), "B": mcol(c, "cch", "ColChip"), "bPickA": "@gsl.Selected"})
    c.call("c2", K_MATH, "SelectColor", inp={"A": mcol(c, "ccsh", "ColChipSelHover"), "B": mcol(c, "cchh", "ColChipHover"), "bPickA": "@gsl.Selected"})
    set_colors(c, "Frame", "@f1.ReturnValue", "@f2.ReturnValue", tail)
    set_colors(c, "Fill", "@c1.ReturnValue", "@c2.ReturnValue", tail)
    text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), tail)
    c.get("gic", "Icon"); c.call("sic", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gic.Icon", "InColorAndOpacity": mcol(c, "cti", "ColText")}); tail.append("sic")
    theme_edit(c, "NameEdit", tail, bg="ColInput"); c.chain(*tail)
    # rename (drawer chips, spec 2026-10-20-drawers-design): caption -> field, Enter -> Manager.Drawer Finish Rename(Group, text), Esc -> back
    br = G(); br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"}); br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Label"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Collapsed"})
    br.get("gb", "NameBox"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gb.NameBox", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"}); br.chain("entry", "stx", "hl", "sv", "kf")
    er = G(); er.get("gb", "NameBox"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@gb.NameBox", "InVisibility": "Collapsed"})
    er.get("gl", "Label"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "HitTestInvisible"}); er.chain("entry", "hv", "sl")
    ku = G(); ku.get("ge", "NameEdit"); ku.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.NameEdit"}); ku.branch("bf", "@hf.ReturnValue")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge2", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge2.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gg", "Group"); ku.n("er", "call_self", function="End Rename"); ku.n("er2", "call_self", function="End Rename")
    ku.call("fr", MGR, "Drawer Finish Rename", inp={"self": "@gm.Manager", "chip": "@gg.Group", "name": "@t2s.ReturnValue"})   # End Rename first: the manager rebuilds the bar
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue"); ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "bf", "ben", "er", "fr", "return"); ku.chain("ben:else", "bes", "er2", "return"); ku.chain("bes:else", "return"); ku.chain("bf:else", "r2")
    rename_fns = [fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er), fn("OnKeyUp", override=True, graph=ku)]
    # Set Icon (the Followers tab's menu chip: a gear - "..." chips fold): the texture instead of the caption
    si = G(); si.get("gi", "Icon"); si.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "false"})
    si.get("gb", "IconBox"); si.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gb.IconBox", "InVisibility": "HitTestInvisible"})
    si.get("gl", "Label"); si.call("lc", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Collapsed"}); si.chain("entry", "sb", "sv", "lc")
    # Set Wide Icon: the same with a symbol twice as wide as high (followers: infinity + heart / cartridges)
    sw = G(); sw.n("si", "call_self", function="Set Icon", inp={"icon": "@entry.icon"})
    sw.get("gb", "IconBox"); sw.call("sw", U_SIZE, "SetWidthOverride", inp={"self": "@gb.IconBox", "InWidthOverride": str(float(sz(2 * SUB_ICON)))}); sw.chain("entry", "si", "sw")
    tp = G(); tp.call("gop", E_USERWIDGET, "GetOwningPlayer"); tp.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); tp.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    tp.get("gmt", "Manager"); tp.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    tp.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@entry.tip"}); tp.get("gfr", "Frame"); tp.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gfr.Frame", "Widget": "@ctc.AsW_Tooltip"})
    tp.chain("entry", "ctt", "stm", "tti", "stt")
    # Set Thumb (Options > Theme, "Show previews"): the picture instead of the caption, through its own M_ImageBox instance (rounded
    # corners, the filters of the picture); width / height in pixels of the layout (sz), radius in screen pixels
    th = G(); th.call("cr", "/Script/Engine.KismetMaterialLibrary", "CreateDynamicMaterialInstance", inp={"Parent": M + "/Mat/M_ImageBox"}); th.set("sm", "ThumbMID", inp={"ThumbMID": "@cr.ReturnValue"})
    tail = ["entry", "cr", "sm"]
    th.get("gm0", "ThumbMID"); th.call("stx", "/Script/Engine.MaterialInstanceDynamic", "SetTextureParameterValue", inp={"self": "@gm0.ThumbMID", "ParameterName": "Tex", "Value": "@entry.tex"}); tail.append("stx")
    th.get("gm1", "ThumbMID"); th.call("srd", "/Script/Engine.MaterialInstanceDynamic", "SetScalarParameterValue", inp={"self": "@gm1.ThumbMID", "ParameterName": "Radius", "Value": "@entry.radius"}); tail.append("srd")
    th.n("flt", "call_self", function="Set Thumb Filters", inp={"hue": "@entry.hue", "sepia": "@entry.sepia", "invert": "@entry.invert"}); tail.append("flt")
    th.get("gi", "Thumb"); th.get("gm2", "ThumbMID"); th.call("sbm", E_IMAGE, "SetBrushFromMaterial", inp={"self": "@gi.Thumb", "Material": "@gm2.ThumbMID"}); tail.append("sbm")
    th.get("gb1", "ThumbBox"); th.call("sw", U_SIZE, "SetWidthOverride", inp={"self": "@gb1.ThumbBox", "InWidthOverride": "@entry.width"}); tail.append("sw")
    th.get("gb2", "ThumbBox"); th.call("sh", U_SIZE, "SetHeightOverride", inp={"self": "@gb2.ThumbBox", "InHeightOverride": "@entry.height"}); tail.append("sh")
    th.get("gb3", "ThumbBox"); th.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gb3.ThumbBox", "InVisibility": "Visible"}); tail.append("sv")
    th.get("gl", "Label"); th.call("lc", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Collapsed"}); tail.append("lc")
    th.get("gf", "Fill"); th.call("pd", E_BORDER, "SetPadding", inp={"self": "@gf.Fill", "InPadding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(THUMB_PAD),) * 4)}); tail.append("pd")
    th.chain(*tail)
    tf = G(); tf.get("gm", "ThumbMID"); tf.call("vm", K_SYS, "IsValid", inp={"Object": "@gm.ThumbMID"}); tf.branch("bm", "@vm.ReturnValue"); tail = ["entry", "bm"]
    for par, pin in (("Hue", "hue"), ("Sepia", "sepia"), ("Invert", "invert")):
        tf.get("g" + par, "ThumbMID"); tf.call("s" + par, "/Script/Engine.MaterialInstanceDynamic", "SetScalarParameterValue", inp={"self": "@g%s.ThumbMID" % par, "ParameterName": par, "Value": "@entry." + pin}); tail.append("s" + par)
    tf.chain(*tail)
    # Set Thumb Size: a chip without a picture in a row of previews ("none", a picture that cannot be read) - as large as the previews
    # (MinBox around the row: at least width x height), the caption in the middle
    tg = G(); tail = ["entry"]
    tg.get("gb1", "MinBox"); tg.call("sw", U_SIZE, "SetMinDesiredWidth", inp={"self": "@gb1.MinBox", "InMinDesiredWidth": "@entry.width"}); tail.append("sw")
    tg.get("gb2", "MinBox"); tg.call("sh", U_SIZE, "SetMinDesiredHeight", inp={"self": "@gb2.MinBox", "InMinDesiredHeight": "@entry.height"}); tail.append("sh")
    tg.get("gf", "Fill"); tg.call("pd", E_BORDER, "SetPadding", inp={"self": "@gf.Fill", "InPadding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(THUMB_PAD),) * 4)}); tail.append("pd")
    tg.chain(*tail)
    thumb_fns = [fn("Set Thumb Size", [param("width", "float"), param("height", "float")], graph=tg), fn("Set Thumb", [param("tex", "object:/Script/Engine.Texture"), param("width", "float"), param("height", "float"), param("radius", "float"),
                                  param("hue", "float"), param("sepia", "float"), param("invert", "float")], graph=th),
                 fn("Set Thumb Filters", [param("hue", "float"), param("sepia", "float"), param("invert", "float")], graph=tf)]
    return blueprint(W_SUB, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Group", "name"), var("Selected", "bool"), var("ThumbMID", "object:/Script/Engine.MaterialInstanceDynamic")] + hv,
                     functions=[init, fn("Set Tip", [param("tip", "text")], graph=tp), fn("Set Icon", [param("icon", "object:" + E_TEX2D)], graph=si), fn("Set Wide Icon", [param("icon", "object:" + E_TEX2D)], graph=sw), compute_fn(c), refresh_fn(), mouse_down_override("Select SubTab", "SubTab Context", "Group")] + thumb_fns + rename_fns + hf, event_graph=eg, widget_tree=tree, defaults=HAND)


SUB_ICON = 18   # chip with an icon (Set Icon): edge of the icon (15 looked small next to the captions, game test 2026-10-19)
THUMB_PAD = 3   # chip with a preview: the picture this far inside the chip's frame


# ---------------- W_TopTab (tab bar at the top: text and / or icon (left or right of the text) + red underline) ----------------
TOP_ICON = 18   # icon edge in the tab bar (text 14)
# one-row tab bar: font sizes 14 down to 10, then at 10 the captions cut to 16 .. 4 characters - encoded size * 100 + characters (0 = all)
TOP_FIT_STEPS = sorted({sz(v) * 100 for v in range(14, 9, -1)}, reverse=True) + [sz(10) * 100 + n for n in (16, 14, 12, 10, 8, 6, 4)]


def w_top_tab():
    # 10 to the sides (was 14): with the Face tab the thirteen tabs no longer fitted one row at the "one third" layout
    def icon(n): return sizebox(n + "Box", TOP_ICON, TOP_ICON, [w(E_IMAGE, n)], slot={"VerticalAlignment": "VAlign_Center"})
    def gap(n): return sizebox(n, 5, 1, [])
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(10), sz(4), sz(10), sz(0))}, children=[
        w(U_VBOX, "VB", children=[
            w(U_HBOX, "Row", slot={"HorizontalAlignment": "HAlign_Center", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(5)}, children=[
                icon("IconL"), gap("GapL"), text("Label", "Reiter", 14, slot={"VerticalAlignment": "VAlign_Center"}), gap("GapR"), icon("IconR")]),
            w(U_SIZE, "LineBox", props={"bOverride_HeightOverride": True, "HeightOverride": sz(1.5)},
              children=[w(E_BORDER, "Accent", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"})]),
        ])])
    hv, hf, eg = hover_parts(W_TOP, None, "Fill", image=True)
    g = G(); tail = ["entry"]
    g.set("sp", "Page", inp={"Page": "@entry.page"}); tail.append("sp")
    g.set("ssl", "Selected", inp={"Selected": "@entry.selected"}); tail.append("ssl")
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.call("cts", K_TXT, "Conv_TextToString", inp={"InText": "@entry.caption"}); g.set("scp", "Caption", inp={"Caption": "@cts.ReturnValue"}); tail.append("scp")   # Set Fit cuts from the full one
    # style 0 = text, 1 = icon, 2 = icon + text; the icon left or right of the text (right); no icon texture -> text
    g.call("hasi", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.call("s0", K_MATH, "Greater_IntInt", inp={"A": "@entry.style", "B": "0"})
    g.call("ico", K_MATH, "BooleanAND", inp={"A": "@s0.ReturnValue", "B": "@hasi.ReturnValue"})
    g.call("s1", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.style", "B": "1"}); g.call("only", K_MATH, "BooleanAND", inp={"A": "@s1.ReturnValue", "B": "@hasi.ReturnValue"})
    g.call("txt", K_MATH, "Not_PreBool", inp={"A": "@only.ReturnValue"}); g.call("both", K_MATH, "BooleanAND", inp={"A": "@ico.ReturnValue", "B": "@txt.ReturnValue"})
    g.call("nr", K_MATH, "Not_PreBool", inp={"A": "@entry.right"})
    g.call("il", K_MATH, "BooleanAND", inp={"A": "@ico.ReturnValue", "B": "@nr.ReturnValue"}); g.call("ir", K_MATH, "BooleanAND", inp={"A": "@ico.ReturnValue", "B": "@entry.right"})
    g.call("gl_", K_MATH, "BooleanAND", inp={"A": "@both.ReturnValue", "B": "@nr.ReturnValue"}); g.call("gr_", K_MATH, "BooleanAND", inp={"A": "@both.ReturnValue", "B": "@entry.right"})
    # next to text the icon moves up onto the caps' centre (the text box keeps room for descenders below them; game test: 2.5 px low at
    # 1440p) - a render translation, so the row keeps the height of the text-only bar; icons only: no shift
    g.call("ty", K_MATH, "SelectFloat", inp={"A": str(float(-sz(2))), "B": "0.0", "bPickA": "@both.ReturnValue"}); g.call("tv", K_MATH, "MakeVector2D", inp={"X": "0.0", "Y": "@ty.ReturnValue"})
    for wn in ("IconLBox", "IconRBox"):
        g.get("gt" + wn, wn); g.call("t" + wn, E_WIDGET, "SetRenderTranslation", inp={"self": "@gt%s.%s" % (wn, wn), "Translation": "@tv.ReturnValue"}); tail.append("t" + wn)
    for wn in ("IconL", "IconR"):
        g.get("g" + wn, wn); g.call("b" + wn, E_IMAGE, "SetBrushFromTexture", inp={"self": "@g%s.%s" % (wn, wn), "Texture": "@entry.icon", "bMatchSize": "false"}); tail.append("b" + wn)
    g.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.7", "bPickA": "@entry.selected"})
    g.get("gr2", "Row"); g.call("so", E_WIDGET, "SetRenderOpacity", inp={"self": "@gr2.Row", "InOpacity": "@op.ReturnValue"}); tail.append("so")
    g.chain(*tail); exits = [tail[-1]]
    # SetVisibility expects ESlateVisibility: two branch paths per widget (Visible / Collapsed)
    for wn, cond in (("IconLBox", "@il.ReturnValue"), ("IconRBox", "@ir.ReturnValue"), ("GapL", "@gl_.ReturnValue"), ("GapR", "@gr_.ReturnValue"), ("Label", "@txt.ReturnValue")):
        g.branch("bv" + wn, cond)
        g.get("gv" + wn, wn); g.call("sv" + wn, E_WIDGET, "SetVisibility", inp={"self": "@gv%s.%s" % (wn, wn), "InVisibility": "Visible"})
        g.get("gc" + wn, wn); g.call("sc" + wn, E_WIDGET, "SetVisibility", inp={"self": "@gc%s.%s" % (wn, wn), "InVisibility": "Collapsed"})
        for e in exits: g.chain(e, "bv" + wn)
        g.chain("bv" + wn, "sv" + wn); g.chain("bv%s:else" % wn, "sc" + wn); exits = ["sv" + wn, "sc" + wn]
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    for e in exits: g.chain(e, "cc")
    g.chain("cc", "ap")
    init = fn("Init", [param("page", "name"), param("caption", "text"), param("selected", "bool"), param("icon", "object:" + E_TEX2D), param("style", "int"), param("right", "bool")], graph=g)
    # Set Fit (one-row tab bar, W_Panel.Fit Top Tabs): font size of the caption, and at most maxc characters ("…" at the end; 0 = all)
    sf = G(); sf.get("gl", "Label"); sf.get("gf", "Font", cls=E_TEXT); sf.link("gl.Label", "gf.self"); SFI = "/Script/SlateCore.SlateFontInfo"; sf.brk("bf", SFI, "@gf.Font")
    sf.make("mf", SFI, FontObject="@bf.FontObject", FontMaterial="@bf.FontMaterial", OutlineSettings="@bf.OutlineSettings", TypefaceFontName="@bf.TypefaceFontName",
            Size="@entry.size", LetterSpacing="@bf.LetterSpacing")
    sf.get("gl2", "Label"); sf.call("sfn", E_TEXT, "SetFont", inp={"self": "@gl2.Label", "InFontInfo": "@mf.SlateFontInfo"})
    sf.get("gc", "Caption"); sf.call("ln", K_STR, "Len", inp={"S": "@gc.Caption"}); sf.call("pos", K_MATH, "Greater_IntInt", inp={"A": "@entry.maxc", "B": "0"})
    sf.call("lng", K_MATH, "Greater_IntInt", inp={"A": "@ln.ReturnValue", "B": "@entry.maxc"}); sf.call("cut", K_MATH, "BooleanAND", inp={"A": "@pos.ReturnValue", "B": "@lng.ReturnValue"})
    sf.call("m1", K_MATH, "Subtract_IntInt", inp={"A": "@entry.maxc", "B": "1"}); sf.call("lf", K_STR, "Left", inp={"SourceString": "@gc.Caption", "Count": "@m1.ReturnValue"})
    sf.call("tr", K_STR, "TrimTrailing", inp={"SourceString": "@lf.ReturnValue"}); sf.call("el", K_STR, "Concat_StrStr", inp={"A": "@tr.ReturnValue", "B": "\u2026"})
    sf.call("sel", K_MATH, "SelectString", inp={"A": "@el.ReturnValue", "B": "@gc.Caption", "bPickA": "@cut.ReturnValue"}); sf.call("tx", K_TXT, "Conv_StringToText", inp={"InString": "@sel.ReturnValue"})
    sf.get("gl3", "Label"); sf.call("stx", E_TEXT, "SetText", inp={"self": "@gl3.Label", "InText": "@tx.ReturnValue"}); sf.chain("entry", "sfn", "stx")
    set_fit = fn("Set Fit", [param("size", "int"), param("maxc", "int")], graph=sf)
    c = G(); tail = ["entry"]; c.get("gsl", "Selected")
    c.call("ac", K_MATH, "SelectColor", inp={"A": mcol(c, "ca", "ColAccent"), "B": COL_NONE, "bPickA": "@gsl.Selected"}); brush(c, "sac", "Accent", "@ac.ReturnValue", tail)
    set_colors(c, "Fill", COL_NONE, mcol(c, "cth", "ColTopHover"), tail)
    text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), tail)
    for wn in ("IconL", "IconR"):
        c.get("g" + wn, wn); c.call("c" + wn, E_IMAGE, "SetColorAndOpacity", inp={"self": "@g%s.%s" % (wn, wn), "InColorAndOpacity": mcol(c, "ci" + wn, "ColText")}); tail.append("c" + wn)
    c.chain(*tail)
    return blueprint(W_TOP, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Page", "name"), var("Selected", "bool"), var("Caption", "string")] + hv,
                     functions=[init, set_fit, compute_fn(c), refresh_fn(), mouse_down_override("Select Page", "Tab Context", "Page")] + hf, event_graph=eg, widget_tree=tree, defaults=HAND)


def tile_colors(*texts):
    """Compute Colors of a plain tile (frame/fill without state) + text colours [(widget, ColX), ...]; the photo tiles' rename field
    (NameEdit) and the line between the halves of a split "+" tile (SplitLine)."""
    c = G(); tail = ["entry"]
    set_colors(c, "Frame", mcol(c, "cf", "ColFrame"), mcol(c, "cfh", "ColFrameHover"), tail); set_colors(c, "Fill", mcol(c, "cfi", "ColFill"), mcol(c, "cfih", "ColFillHover"), tail)
    for i, (wn, col) in enumerate(texts): text_color(c, "tc%d" % i, wn, mcol(c, "cc%d" % i, col), tail)
    brush(c, "bsl", "SplitLine", mcol(c, "csl", "ColFrame"), tail); theme_edit(c, "NameEdit", tail, bg="ColInput")
    c.chain(*tail); return compute_fn(c)


# ---------------- W_OutfitButton (cols x rows piece icons + label; index -1 = "+ save") ----------------
OUTFIT_MAX = 6            # the grid holds up to OUTFIT_MAX x OUTFIT_MAX icons; Init shows cols x rows of them (Options > Tiles, default 3 x 3)
OUTFIT_ICONS = OUTFIT_MAX * OUTFIT_MAX


W_VROW = M + "/W_VRow"


def w_vrow():
    """One row of tiles of a virtual list (vlist.py): exactly the tiles the list gives it, left to right, as high as Set Tile Size says."""
    tree = w(U_SIZE, "Box", children=[w(E_BORDER, "Pad", props={"BrushColor": "(R=0,G=0,B=0,A=0)", "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[w(U_HBOX, "Row")])])
    # Set Fit (lists whose rows grow with their content): no fixed height, at least min, the gap below as padding
    f = G(); f.get("g", "Box"); f.call("ch", U_SIZE, "ClearHeightOverride", inp={"self": "@g.Box"}); f.get("g2", "Box"); f.call("mh", U_SIZE, "SetMinDesiredHeight", inp={"self": "@g2.Box", "InMinDesiredHeight": "@entry.min"})
    f.make("m", "/Script/SlateCore.Margin", Left="0.0", Top="0.0", Right="0.0", Bottom="@entry.gap"); f.get("gp", "Pad"); f.call("pp", E_BORDER, "SetPadding", inp={"self": "@gp.Pad", "InPadding": "@m.Margin"})
    f.chain("entry", "ch", "mh", "pp")
    # Set Gap (growing rows, fixed height RowH + gap): the gap as padding below, so tiles that fill the row end above it
    gp = G(); gp.make("m", "/Script/SlateCore.Margin", Left="0.0", Top="0.0", Right="0.0", Bottom="@entry.gap"); gp.get("g", "Pad")
    gp.call("pp", E_BORDER, "SetPadding", inp={"self": "@g.Pad", "InPadding": "@m.Margin"}); gp.chain("entry", "pp")
    # Content Height: the highest tile wants (desired sizes are bottom-up: the row's own fixed height does not change them)
    ch = G(); ch.get("g", "Row"); ch.call("ac", U_PANELW, "GetAllChildren", inp={"self": "@g.Row"}); ch.set("s0", "MaxH", inp={"MaxH": "0.0"}); ch.foreach("fc", "@ac.ReturnValue")
    ch.call("ds", E_WIDGET, "GetDesiredSize", inp={"self": "@fc.Array Element"}); ch.call("bd", K_MATH, "BreakVector2D", inp={"InVec": "@ds.ReturnValue"}); ch.get("gm", "MaxH")
    ch.call("mx", K_MATH, "FMax", inp={"A": "@gm.MaxH", "B": "@bd.Y"}); ch.set("sm", "MaxH", inp={"MaxH": "@mx.ReturnValue"}); ch.get("gm2", "MaxH"); ch.link("gm2.MaxH", "return.h")
    ch.chain("entry", "s0", "fc"); ch.chain("fc", "sm"); ch.chain("fc:Completed", "return")
    c = G(); c.get("g", "Row"); c.call("c", U_PANELW, "ClearChildren", inp={"self": "@g.Row"}); c.chain("entry", "c")
    a = G(); a.get("g", "Row"); a.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g.Row", "Content": "@entry.widget"})
    a.make("m", "/Script/SlateCore.Margin", Left="@entry.left", Top="0.0", Right="0.0", Bottom="0.0")
    a.call("p", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "@m.Margin"})
    a.branch("bf", "@entry.fill")   # fill: the tiles of a growing row all as high as its highest
    a.call("v", "/Script/UMG.HorizontalBoxSlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Top"})
    a.call("vf", "/Script/UMG.HorizontalBoxSlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Fill"})
    a.chain("entry", "a", "p", "bf", "vf"); a.chain("bf:else", "v")
    return blueprint(W_VROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("MaxH", "float")],
                     functions=[fn("Clear", graph=c), fn("Add", [param("widget", "object:" + E_WIDGET), param("left", "float"), param("fill", "bool")], graph=a),
                                fn("Set Tile Size", [param("width", "float"), param("height", "float")], graph=tile_size_graph()),
                                fn("Set Fit", [param("min", "float"), param("gap", "float")], graph=f), fn("Set Gap", [param("gap", "float")], graph=gp), fn("Content Height", outputs=[param("h", "float")], graph=ch)], widget_tree=tree)


def vlist_panel_fns(L, scroll, vb, top, wrap, bottom):
    """Panel side of the virtual list L (vlist.py): "<L> View" = the part of the list box (vb) inside the scroll box's viewport, in the
    list's own coordinates (top / bottom) and its width - wherever the list sits in the scrolled content; "<L> Spacers" (heights of the
    rows above / below the window), "<L> Clear" / "<L> Add" (the wrap box with the window's widgets)."""
    v = G(); v.get("gs", scroll); v.call("geos", E_WIDGET, "GetCachedGeometry", inp={"self": "@gs." + scroll}); v.call("szs", K_SLATE, "GetLocalSize", inp={"Geometry": "@geos.ReturnValue"})
    v.get("gv", vb); v.call("geov", E_WIDGET, "GetCachedGeometry", inp={"self": "@gv." + vb}); v.call("szv", K_SLATE, "GetLocalSize", inp={"Geometry": "@geov.ReturnValue"})
    v.call("abs", K_SLATE, "LocalToAbsolute", inp={"Geometry": "@geov.ReturnValue", "LocalCoordinate": "(X=0,Y=0)"})
    v.call("loc", K_SLATE, "AbsoluteToLocal", inp={"Geometry": "@geos.ReturnValue", "AbsoluteCoordinate": "@abs.ReturnValue"})
    v.call("bl", K_MATH, "BreakVector2D", inp={"InVec": "@loc.ReturnValue"}); v.call("bs", K_MATH, "BreakVector2D", inp={"InVec": "@szs.ReturnValue"}); v.call("bv", K_MATH, "BreakVector2D", inp={"InVec": "@szv.ReturnValue"})
    v.call("t", K_MATH, "Multiply_FloatFloat", inp={"A": "@bl.Y", "B": "-1.0"}); v.call("b", K_MATH, "Subtract_FloatFloat", inp={"A": "@bs.Y", "B": "@bl.Y"})
    v.link("t.ReturnValue", "return.top"); v.link("b.ReturnValue", "return.bottom"); v.link("bv.X", "return.width"); v.chain("entry", "return")
    s = G(); s.get("g", top); s.call("t", U_SIZE, "SetHeightOverride", inp={"self": "@g." + top, "InHeightOverride": "@entry.top"})
    s.get("g2", bottom); s.call("b", U_SIZE, "SetHeightOverride", inp={"self": "@g2." + bottom, "InHeightOverride": "@entry.bottom"}); s.chain("entry", "t", "b")
    a = G(); a.get("g", wrap); a.call("a", U_VBOX, "AddChildToVerticalBox", inp={"self": "@g." + wrap, "Content": "@entry.widget"}); a.chain("entry", "a")
    c = G(); c.get("g", wrap); c.call("c", U_PANELW, "ClearChildren", inp={"self": "@g." + wrap}); c.chain("entry", "c")
    y = G(); y.get("g", scroll); y.call("o", U_SCROLL, "GetScrollOffset", inp={"self": "@g." + scroll}); y.call("n", K_MATH, "Add_FloatFloat", inp={"A": "@o.ReturnValue", "B": "@entry.delta"})
    y.call("n0", K_MATH, "FMax", inp={"A": "@n.ReturnValue", "B": "0.0"}); y.get("g2", scroll); y.call("s", U_SCROLL, "SetScrollOffset", inp={"self": "@g2." + scroll, "NewScrollOffset": "@n0.ReturnValue"}); y.chain("entry", "s")
    return [fn(L + " Scroll By", [param("delta", "float")], graph=y), fn(L + " View", outputs=[param("top", "float"), param("bottom", "float"), param("width", "float")], graph=v),
            fn(L + " Spacers", [param("top", "float"), param("bottom", "float")], graph=s),
            fn(L + " Add", [param("widget", "object:" + E_WIDGET)], graph=a), fn(L + " Clear", graph=c)]


def tile_size_graph(box="Box"):
    """Set Tile Size(width, height) of a virtual-list widget: the SizeBox overrides; 0 or less keeps that side as it is."""
    g = G(); g.call("pw", K_MATH, "Greater_FloatFloat", inp={"A": "@entry.width", "B": "0.0"}); g.branch("bw", "@pw.ReturnValue")
    g.get("g1", box); g.call("sw", U_SIZE, "SetWidthOverride", inp={"self": "@g1." + box, "InWidthOverride": "@entry.width"})
    g.call("ph", K_MATH, "Greater_FloatFloat", inp={"A": "@entry.height", "B": "0.0"}); g.branch("bh", "@ph.ReturnValue")
    g.get("g2", box); g.call("sh", U_SIZE, "SetHeightOverride", inp={"self": "@g2." + box, "InHeightOverride": "@entry.height"})
    g.chain("entry", "bw", "sw", "bh", "sh"); g.chain("bw:else", "bh"); return g


W_LISTHEAD = M + "/W_ListHead"


def w_list_head():
    """Heading row of a virtual list (vlist.py): full width (Set Tile Size), the text in the heading or the dim text colour."""
    tree = w(U_SIZE, "Box", props={"bOverride_HeightOverride": True, "HeightOverride": sz(30)}, children=[
        text("Label", "", 13, slot={"VerticalAlignment": "VAlign_Bottom", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)})])
    g = G(); g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.text"})
    g.call("col", K_MATH, "SelectColor", inp={"A": mcol(g, "cd", "ColTextDim"), "B": mcol(g, "ch", "ColHead"), "bPickA": "@entry.dim"})
    tail = ["entry", "st"]; text_color(g, "tc", "Label", "@col.ReturnValue", tail); g.chain(*tail)
    return blueprint(W_LISTHEAD, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("text", "text"), param("dim", "bool")], graph=g),
                                fn("Set Tile Size", [param("width", "float"), param("height", "float")], graph=tile_size_graph())], widget_tree=tree)


def w_outfit_button():
    def icon(i): return fit_image("Icon%d" % i, 46, 46, hidden=True, slot={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(1), sz(1), sz(1), sz(1))})
    tree = sizebox("Box", 160, None, [   # cols x 48 icons + 2 x (frame 1 + fill 4 + TILE_SIDE 3); set in Init
        roundbox("Frame", COL_FRAME, 1, props={"Clipping": "ClipToBounds"}, children=[
            roundbox("Fill", COL_FILL, TILE_PAD, props={"Padding": TILE_FILL_PAD}, children=[
                w(U_VBOX, "VB", children=[
                    *[w(U_HBOX, "Row%d" % r, slot={"HorizontalAlignment": "HAlign_Center"}, children=[icon(r * OUTFIT_MAX + c) for c in range(OUTFIT_MAX)]) for r in range(OUTFIT_MAX)],
                    sizebox("PlusBox", 144, 144, [
                        text("Plus", "+", 44, WHITE, center=True, slot={"VerticalAlignment": "VAlign_Center", "HorizontalAlignment": "HAlign_Fill"})],
                            slot={"HorizontalAlignment": "HAlign_Center"}),
                    text("Label", "Outfit", 11, WHITE, wrap=True, center=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(E_EDIT, "NameEdit", props={"Visibility": "Collapsed", "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False,   # otherwise focus is lost on the Enter key-down -> Tick ends editing before the Enter key-up
                                                "WidgetStyle": "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0.1,G=0.1,B=0.12,A=1)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(11), sz(4), sz(2), sz(4), sz(2))},
                      slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                ])])])])
    tree = with_split(tree)
    hv, hf, eg = hover_parts(W_OUTFIT, "Frame", "Fill", image=True)
    g = G(); tail = ["entry"]; reset_rename(g, tail, "Label")
    # sizes: icons by the caller's scale; the tile as wide as cols icons, the "+" box cols x rows icons
    tile_scale(g, tail, [("Icon%dBox" % i, 46, 46) for i in range(OUTFIT_ICONS)], "@entry.scale")
    g.call("colf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.cols"}); g.call("rowf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.rows"})
    g.call("bw0", K_MATH, "Multiply_FloatFloat", inp={"A": "@colf.ReturnValue", "B": str(float(sz(48)))}); g.call("bw1", K_MATH, "Add_FloatFloat", inp={"A": "@bw0.ReturnValue", "B": str(float(sz(16)))})
    g.call("bw", K_MATH, "Multiply_FloatFloat", inp={"A": "@bw1.ReturnValue", "B": "@entry.scale"}); g.get("gbx", "Box"); g.call("sbw", U_SIZE, "SetWidthOverride", inp={"self": "@gbx.Box", "InWidthOverride": "@bw.ReturnValue"})
    g.call("pw0", K_MATH, "Multiply_FloatFloat", inp={"A": "@bw0.ReturnValue", "B": "@entry.scale"}); g.get("gpbx", "PlusBox"); g.call("spw", U_SIZE, "SetWidthOverride", inp={"self": "@gpbx.PlusBox", "InWidthOverride": "@pw0.ReturnValue"})
    g.call("ph0", K_MATH, "Multiply_FloatFloat", inp={"A": "@rowf.ReturnValue", "B": str(float(sz(48)))}); g.call("ph", K_MATH, "Multiply_FloatFloat", inp={"A": "@ph0.ReturnValue", "B": "@entry.scale"})
    g.get("gpbx2", "PlusBox"); g.call("sph", U_SIZE, "SetHeightOverride", inp={"self": "@gpbx2.PlusBox", "InHeightOverride": "@ph.ReturnValue"})
    tail += ["sbw", "spw", "sph"]
    g.set("si", "Index", inp={"Index": "@entry.index"}); tail.append("si")
    g.call("neg", K_MATH, "Less_IntInt", inp={"A": "@entry.index", "B": "0"})
    # visibility: the "+" tile shows only the plus (rows hidden below, in the icon pass), otherwise no plus
    for wn, when_add in (("PlusBox", "Visible"),):
        other = "Visible" if when_add == "Collapsed" else "Collapsed"
        g.get("g" + wn, wn); g.call("v" + wn, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (wn, wn), "InVisibility": when_add})
        g.get("h" + wn, wn); g.call("c" + wn, E_WIDGET, "SetVisibility", inp={"self": "@h%s.%s" % (wn, wn), "InVisibility": other})
    g.branch("badd", "@neg.ReturnValue"); tail.append("badd")
    # label
    g.call("i1", K_MATH, "Add_IntInt", inp={"A": "@entry.index", "B": "1"}); g.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@i1.ReturnValue"})
    g.call("cs", K_STR, "Conv_IntToString", inp={"InInt": "@entry.count"})
    g.call("l0", K_STR, "Concat_StrStr", inp={"A": mts(g, "lo", "Lbl_Outfit"), "B": " "})
    g.call("l1", K_STR, "Concat_StrStr", inp={"A": "@l0.ReturnValue", "B": "@is.ReturnValue"})
    g.call("ct", K_TXT, "Conv_TextToString", inp={"InText": "@entry.caption"}); g.call("ce", K_TXT, "TextIsEmpty", inp={"InText": "@entry.caption"})
    g.call("head", K_MATH, "SelectString", inp={"A": "@l1.ReturnValue", "B": "@ct.ReturnValue", "bPickA": "@ce.ReturnValue"})   # "Outfit N" or the assigned name
    g.call("l2", K_STR, "Concat_StrStr", inp={"A": "@head.ReturnValue", "B": " \u00b7 "})
    g.call("l3", K_STR, "Concat_StrStr", inp={"A": "@l2.ReturnValue", "B": "@cs.ReturnValue"}); g.call("l3b", K_STR, "Concat_StrStr", inp={"A": "@l3.ReturnValue", "B": " "})
    g.call("l4", K_STR, "Concat_StrStr", inp={"A": "@l3b.ReturnValue", "B": mts(g, "lpc", "Lbl_Pieces")})
    # "+" tile: the caller's caption (presets page: "Save current appearance"), default "Save current outfit"
    g.call("sadd", K_MATH, "SelectString", inp={"A": mts(g, "sso", "Btn_SaveOutfit"), "B": "@ct.ReturnValue", "bPickA": "@ce.ReturnValue"})
    g.call("ls", K_MATH, "SelectString", inp={"A": "@sadd.ReturnValue", "B": "@l4.ReturnValue", "bPickA": "@neg.ReturnValue"})
    g.call("lt", K_TXT, "Conv_StringToText", inp={"InString": "@ls.ReturnValue"})
    g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@lt.ReturnValue"})
    # rows: the first `rows` shown (none on the "+" tile); icon (r, c): its box only for c < cols, picture r * cols + c of the icons
    # when there is one (hidden otherwise, the grid keeps its shape)
    g.call("nadd", K_MATH, "Not_PreBool", inp={"A": "@neg.ReturnValue"})
    for r in range(OUTFIT_MAX):
        g.call("rin%d" % r, K_MATH, "Greater_IntInt", inp={"A": "@entry.rows", "B": str(r)}); g.call("ron%d" % r, K_MATH, "BooleanAND", inp={"A": "@rin%d.ReturnValue" % r, "B": "@nadd.ReturnValue"})
        g.branch("br%d" % r, "@ron%d.ReturnValue" % r)
        g.get("grv%d" % r, "Row%d" % r); g.call("rv%d" % r, E_WIDGET, "SetVisibility", inp={"self": "@grv%d.Row%d" % (r, r), "InVisibility": "Visible"})
        g.get("grc%d" % r, "Row%d" % r); g.call("rc%d" % r, E_WIDGET, "SetVisibility", inp={"self": "@grc%d.Row%d" % (r, r), "InVisibility": "Collapsed"})
    for c in range(OUTFIT_MAX):
        g.call("cin%d" % c, K_MATH, "Greater_IntInt", inp={"A": "@entry.cols", "B": str(c)})
    for i in range(OUTFIT_ICONS):
        r, c = divmod(i, OUTFIT_MAX)
        g.branch("bc%d" % i, "@cin%d.ReturnValue" % c)
        g.get("gbv%d" % i, "Icon%dBox" % i); g.call("bv%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gbv%d.Icon%dBox" % (i, i), "InVisibility": "Visible"})
        g.get("gbc%d" % i, "Icon%dBox" % i); g.call("bcl%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gbc%d.Icon%dBox" % (i, i), "InVisibility": "Collapsed"})
        g.call("ix%d" % i, K_MATH, "Multiply_IntInt", inp={"A": str(r), "B": "@entry.cols"}); g.call("ixc%d" % i, K_MATH, "Add_IntInt", inp={"A": "@ix%d.ReturnValue" % i, "B": str(c)})
        g.call("vi%d" % i, K_ARR, "Array_IsValidIndex", inp={"TargetArray": "@entry.icons", "IndexToTest": "@ixc%d.ReturnValue" % i}); g.branch("bi%d" % i, "@vi%d.ReturnValue" % i)
        g.call("gt%d" % i, K_ARR, "Array_Get", inp={"TargetArray": "@entry.icons", "Index": "@ixc%d.ReturnValue" % i})
        g.get("gi%d" % i, "Icon%d" % i); g.call("sb%d" % i, E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi%d.Icon%d" % (i, i), "Texture": "@gt%d.Item" % i, "bMatchSize": "true"})
        g.get("gv%d" % i, "Icon%d" % i); g.call("sv%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gv%d.Icon%d" % (i, i), "InVisibility": "Visible"})
        g.get("gh%d" % i, "Icon%d" % i); g.call("sh%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gh%d.Icon%d" % (i, i), "InVisibility": "Hidden"})
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    # the presets' "+" tile (photo) is split in two photo modes; the outfits' one (no photo) keeps the plain plus
    g.get("gpv", "Plus"); g.call("vpls", E_WIDGET, "SetVisibility", inp={"self": "@gpv.Plus", "InVisibility": "Visible"})
    s_on, s_on_ends = split_init(g, "spn", "@entry.photo", "Btn_SavePresetFront", "Btn_SavePresetView")   # only the presets' "+" is a photo tile
    s_off, s_off_ends = split_init(g, "spf", "false")
    # the presets' "+" stands among preset tiles (W_ClothesButton, 104 wide, 88 picture): as wide as they are, and the hidden
    # plus box no taller than their picture, so the row keeps its height
    g.call("pbw", K_MATH, "Multiply_FloatFloat", inp={"A": str(float(sz(104))), "B": "@entry.scale"}); g.call("ppw", K_MATH, "Multiply_FloatFloat", inp={"A": str(float(sz(88))), "B": "@entry.scale"})
    g.get("pgb", "Box"); g.call("pbx", U_SIZE, "SetWidthOverride", inp={"self": "@pgb.Box", "InWidthOverride": "@pbw.ReturnValue"})
    g.get("pgp", "PlusBox"); g.call("ppx", U_SIZE, "SetWidthOverride", inp={"self": "@pgp.PlusBox", "InWidthOverride": "@ppw.ReturnValue"})
    g.get("pgp2", "PlusBox"); g.call("ppy", U_SIZE, "SetHeightOverride", inp={"self": "@pgp2.PlusBox", "InHeightOverride": "@ppw.ReturnValue"})
    g.branch("bph", "@entry.photo")
    g.chain(*tail); g.chain("badd", "vPlusBox", "vpls", "bph", "pbx", "ppx", "ppy", s_on); g.chain("bph:else", s_on); g.chain("badd:else", "cPlusBox", s_off)
    for e in s_on_ends + s_off_ends: g.chain(e, "stl")
    prev = ["stl"]
    for r in range(OUTFIT_MAX):
        for p_ in prev: g.chain(p_, "br%d" % r)
        g.chain("br%d" % r, "rv%d" % r); g.chain("br%d:else" % r, "rc%d" % r); prev = ["rv%d" % r, "rc%d" % r]
    for i in range(OUTFIT_ICONS):
        for p_ in prev: g.chain(p_, "bc%d" % i)
        g.chain("bc%d" % i, "bv%d" % i, "bi%d" % i); g.chain("bc%d:else" % i, "bcl%d" % i)
        g.chain("bi%d" % i, "sb%d" % i, "sv%d" % i); g.chain("bi%d:else" % i, "sh%d" % i)
        prev = ["sv%d" % i, "sh%d" % i, "bcl%d" % i]
    for p_ in prev: g.chain(p_, "cc")
    g.chain("cc", "ap")
    init = fn("Init", [param("index", "int"), param("icons", "object:" + E_TEX2D, "array"), param("count", "int"), param("caption", "text"), param("photo", "bool"),
                       param("scale", "float"), param("cols", "int"), param("rows", "int")], graph=g)
    # rename: label -> text field (Begin Rename), and back (End Rename)
    br = G(); br.set("se", "Editing", inp={"Editing": "true"})
    br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"})
    br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Label"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Collapsed"})
    br.get("ge2", "NameEdit"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@ge2.NameEdit", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"})
    br.chain("entry", "se", "stx", "hl", "sv", "kf")
    er = G(); er.set("se", "Editing", inp={"Editing": "false"})
    er.get("ge", "NameEdit"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@ge.NameEdit", "InVisibility": "Collapsed"})
    er.get("gl", "Label"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Visible"})
    er.get("gm", "Manager"); er.call("kf", MGR, "Focus Panel", inp={"self": "@gm.Manager"})   # typing goes nowhere else
    er.chain("entry", "se", "hv", "sl", "kf")
    # OnKeyUp: only responsible while editing (key-ups bubble up from the text field; BPGen cannot bind OnTextCommitted).
    # Enter -> Manager.Set Outfit Name, Esc -> cancel; always Handled while editing (the panel never sees Esc or the panel key), otherwise Unhandled
    ku = G(); ku.get("ged", "Editing"); ku.branch("be", "@ged.Editing")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gi", "Index"); ku.call("sn", MGR, "Set Outfit Name", inp={"self": "@gm.Manager", "index": "@gi.Index", "name": "@t2s.ReturnValue"})
    ku.n("er", "call_self", function="End Rename"); ku.n("er_e", "call_self", function="End Rename")   # Enter: close the field first (a tile of a virtual list stays)
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "be", "ben", "er_e", "sn", "return"); ku.chain("ben:else", "bes", "er", "return"); ku.chain("bes:else", "return"); ku.chain("be:else", "r2")
    # Tick: focus lost while renaming (click elsewhere) -> cancel (BPGen cannot bind OnTextCommitted)
    tk = rename_tick(split=True)
    return blueprint(W_OUTFIT, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Index", "int"), var("Editing", "bool"), var("SplitTile", "bool")] + hv,
                     functions=[init, tile_colors(("Label", "ColText"), ("Plus", "ColText"), ("SplitFront", "ColText"), ("SplitView", "ColText")),
                                mouse_down_override("On Outfit Clicked", "On Outfit Context", "Index", pin="index", split=True),
                                fn("Set Tile Size", [param("width", "float"), param("height", "float")], graph=tile_size_graph()),   # virtual outfit list: every tile as high as a row
                                fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er),
                                fn("OnKeyUp", override=True, graph=ku), fn("Tick", override=True, graph=tk)] + hf, event_graph=eg, widget_tree=tree, defaults=HAND)


# ---------------- W_LookButton (portrait photo + name; index -1 = "+ save"; inline rename like W_OutfitButton) ----------------
RAG_LABEL_H, RAG_LINKS_H = 30, 44   # Ragdolls tiles: caption 2 lines, variant links 2 lines (Squirter: blue red yellow did not fit one) - fixed, so every tile of a row is equally high


def w_look_button(path=W_LOOK, clicked="On Look Clicked", context="On Look Context", rename="Set Look Name", add_key="Btn_SaveLook", box=(104, 236), photo=(88, 176), scale_fn=None, links=False):
    """Tile with a photo and a renameable caption; the "+" tile (index < 0) saves. Looks (portrait photo) and saved faces
    (W_FaceButton: square photo, face functions) share it."""
    tree = sizebox("Box", box[0], None, [   # photo + 2 x (frame 1 + fill 4 + TILE_SIDE 3); height from the content
        roundbox("Frame", COL_FRAME, 1, props={"Clipping": "ClipToBounds"}, children=[
            roundbox("Fill", COL_FILL, TILE_PAD, props={"Padding": TILE_FILL_PAD}, children=[
                w(U_VBOX, "VB", children=[
                    sizebox("PhotoBox", photo[0], photo[1], [w(U_OVERLAY, "PhotoOv", children=[
                        w(E_IMAGE, "Photo", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}),
                        text("NoPhoto", "", 10, GREY, center=True, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}),
                        text("Plus", "+", 44, WHITE, center=True, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"})])],
                            slot={"HorizontalAlignment": "HAlign_Center"}),
                    *([w(U_SIZE, "LabelBox", props={"bOverride_HeightOverride": True, "HeightOverride": sz(RAG_LABEL_H)}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)},
                         children=[text("Label", "Look", 11, WHITE, wrap=True, center=True, slot={"VerticalAlignment": "VAlign_Center"})]),
                       w(U_SIZE, "VarsBox", props={"bOverride_HeightOverride": True, "HeightOverride": sz(RAG_LINKS_H)},
                         children=[w(U_VBOX, "VarsV", slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Center"}, children=[
                             w(U_HBOX, "Vars", slot={"HorizontalAlignment": "HAlign_Center"}), w(U_HBOX, "Vars2", slot={"HorizontalAlignment": "HAlign_Center"})])])] if links else
                      [text("Label", "Look", 11, WHITE, wrap=True, center=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)})]),
                    w(E_EDIT, "NameEdit", props={"Visibility": "Collapsed", "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False,
                                                "WidgetStyle": "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0.1,G=0.1,B=0.12,A=1)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(11), sz(4), sz(2), sz(4), sz(2))},
                      slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                ])])])])
    tree = with_split(tree)
    hv, hf, eg = hover_parts(path, "Frame", "Fill", image=True)
    g = G(); tail = ["entry"]
    scale_pin = None
    if scale_fn:   # Looks: a size of their own (Options > Tiles)
        g.get("lsm", "Manager"); g.call("lsv", MGR, scale_fn, inp={"self": "@lsm.Manager"}); scale_pin = "@lsv.scale"
    tile_scale(g, tail, [("Box", box[0], None), ("PhotoBox", photo[0], photo[1])], scale_pin)
    g.set("si", "Index", inp={"Index": "@entry.index"}); tail.append("si")
    g.call("neg", K_MATH, "Less_IntInt", inp={"A": "@entry.index", "B": "0"}); g.branch("badd", "@neg.ReturnValue"); tail.append("badd")
    # "+" tile: plus only; look tile: photo (or "no photo" text) + name
    g.get("gpl", "Plus"); g.call("vpl", E_WIDGET, "SetVisibility", inp={"self": "@gpl.Plus", "InVisibility": "Visible"})
    g.get("gph", "Photo"); g.call("cph", E_WIDGET, "SetVisibility", inp={"self": "@gph.Photo", "InVisibility": "Collapsed"})
    g.get("gnp", "NoPhoto"); g.call("cnp", E_WIDGET, "SetVisibility", inp={"self": "@gnp.NoPhoto", "InVisibility": "Collapsed"})
    g.get("gl1", "Label"); g.call("sl1", E_TEXT, "SetText", inp={"self": "@gl1.Label", "InText": mt(g, "mtsv", add_key)})
    g.get("gpl2", "Plus"); g.call("cpl", E_WIDGET, "SetVisibility", inp={"self": "@gpl2.Plus", "InVisibility": "Collapsed"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.branch("biv", "@iv.ReturnValue")
    g.get("gph2", "Photo"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gph2.Photo", "Texture": "@entry.icon", "bMatchSize": "false"})
    g.get("gph3", "Photo"); g.call("vph", E_WIDGET, "SetVisibility", inp={"self": "@gph3.Photo", "InVisibility": "Visible"})
    g.get("gnp2", "NoPhoto"); g.call("cnp2", E_WIDGET, "SetVisibility", inp={"self": "@gnp2.NoPhoto", "InVisibility": "Collapsed"})
    g.get("gnp3", "NoPhoto"); g.call("snp", E_TEXT, "SetText", inp={"self": "@gnp3.NoPhoto", "InText": mt(g, "mtnp", "Lbl_NoPhoto")})
    g.get("gnp4", "NoPhoto"); g.call("vnp", E_WIDGET, "SetVisibility", inp={"self": "@gnp4.NoPhoto", "InVisibility": "Visible"})
    g.get("gph4", "Photo"); g.call("cph2", E_WIDGET, "SetVisibility", inp={"self": "@gph4.Photo", "InVisibility": "Collapsed"})
    g.get("gl2", "Label"); g.call("sl2", E_TEXT, "SetText", inp={"self": "@gl2.Label", "InText": "@entry.caption"})
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    s_on, s_on_ends = split_init(g, "spn", "true", add_key + "Front", add_key + "View"); s_off, s_off_ends = split_init(g, "spf", "false")
    g.chain(*tail); g.chain("badd", "vpl", "cph", "cnp", "sl1", s_on); g.chain("badd:else", "cpl", "biv", "sb", "vph", "cnp2", "sl2"); g.chain("biv:else", "snp", "vnp", "cph2", "sl2")
    g.chain("sl2", s_off)
    for e in s_on_ends + s_off_ends: g.chain(e, "cc")
    g.chain("cc", "ap")
    init = fn("Init", [param("index", "int"), param("icon", "object:" + E_TEX2D), param("caption", "text")], graph=g)
    # rename: label -> text field (Begin Rename), and back (End Rename); keys via OnKeyUp, focus loss via Tick (see W_OutfitButton)
    br = G(); br.set("se", "Editing", inp={"Editing": "true"})
    br.call("txt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.current"})
    br.get("ge", "NameEdit"); br.call("stx", E_EDIT, "SetText", inp={"self": "@ge.NameEdit", "InText": "@txt.ReturnValue"})
    br.get("gl", "Label"); br.call("hl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Collapsed"})
    br.get("ge2", "NameEdit"); br.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@ge2.NameEdit", "InVisibility": "Visible"})
    br.get("ge3", "NameEdit"); br.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.NameEdit"})
    br.chain("entry", "se", "stx", "hl", "sv", "kf")
    er = G(); er.set("se", "Editing", inp={"Editing": "false"})
    er.get("ge", "NameEdit"); er.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@ge.NameEdit", "InVisibility": "Collapsed"})
    er.get("gl", "Label"); er.call("sl", E_WIDGET, "SetVisibility", inp={"self": "@gl.Label", "InVisibility": "Visible"})
    er.get("gm", "Manager"); er.call("kf", MGR, "Focus Panel", inp={"self": "@gm.Manager"})   # typing goes nowhere else
    er.chain("entry", "se", "hv", "sl", "kf")
    ku = G(); ku.get("ged", "Editing"); ku.branch("be", "@ged.Editing")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.get("ge", "NameEdit"); ku.call("gt", E_EDIT, "GetText", inp={"self": "@ge.NameEdit"}); ku.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    ku.get("gm", "Manager"); ku.get("gi", "Index"); ku.call("sn", MGR, rename, inp={"self": "@gm.Manager", "index": "@gi.Index", "name": "@t2s.ReturnValue"})
    ku.n("er", "call_self", function="End Rename"); ku.n("er_e", "call_self", function="End Rename")   # Enter: close the field first (a tile of a virtual list stays)
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "be", "ben", "er_e", "sn", "return"); ku.chain("ben:else", "bes", "er", "return"); ku.chain("bes:else", "return"); ku.chain("be:else", "r2")
    tk = rename_tick(split=True, pre="Fit Vars" if links else None)
    # Set Tip: empty text = no tooltip (the tile has none of its own); else a W_Tooltip on the frame (looks: created / changed date)
    tp = G(); tp.call("em", K_TXT, "TextIsEmpty", inp={"InText": "@entry.tip"}); tp.branch("be", "@em.ReturnValue")
    tp.call("gop", E_USERWIDGET, "GetOwningPlayer"); tp.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); tp.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    tp.get("gmt", "Manager"); tp.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    tp.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@entry.tip"}); tp.get("gfr", "Frame"); tp.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gfr.Frame", "Widget": "@ctc.AsW_Tooltip"})
    tp.chain("entry", "be"); tp.chain("be:else", "ctt", "stm", "tti", "stt")
    return blueprint(path, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Index", "int"), var("Editing", "bool"), var("SplitTile", "bool")] + hv
                     + ([var("VarsAll", "object:" + E_WIDGET, "array"), var("VarsMoved", "int"), var("VarsPending", "bool")] if links else []),
                     functions=[init, tile_colors(("Label", "ColText"), ("Plus", "ColText"), ("NoPhoto", "ColTextDim"), ("SplitFront", "ColText"), ("SplitView", "ColText")),
                                mouse_down_override(clicked, context, "Index", pin="index", split=True),
                                fn("Set Tip", [param("tip", "text")], graph=tp), fn("Begin Rename", [param("current", "string")], graph=br), fn("End Rename", graph=er),
                                fn("OnKeyUp", override=True, graph=ku), fn("Tick", override=True, graph=tk)] + hf + (add_var_fn() if links else []), event_graph=eg, widget_tree=tree, defaults=HAND)


def add_var_fn():
    """Ragdolls tile: a variant link under the caption (its own click handling keeps the tile's click away). The links stand
    centred in one line; Fit Vars (Tick) moves the last ones into a second centred line while the first is wider than the
    tile (Squirter: blue red yellow; German, Polish: two already). 4.27's WrapBox wraps, but cannot centre its lines."""
    av = G(); av.get("ga", "VarsAll"); av.call("aa", K_ARR, "Array_Add", inp={"TargetArray": "@ga.VarsAll", "NewItem": "@entry.widget"})
    av.set("sp", "VarsPending", inp={"VarsPending": "true"}); av.n("rd", "call_self", function="Lay Out Vars"); av.chain("entry", "aa", "sp", "rd")
    lo = G()
    for i, box in enumerate(("Vars", "Vars2")): lo.get("gb%d" % i, box); lo.call("cl%d" % i, U_PANELW, "ClearChildren", inp={"self": "@gb%d.%s" % (i, box)})
    lo.get("ga", "VarsAll"); lo.call("len", K_ARR, "Array_Length", inp={"TargetArray": "@ga.VarsAll"}); lo.get("gm", "VarsMoved")
    lo.call("cut", K_MATH, "Subtract_IntInt", inp={"A": "@len.ReturnValue", "B": "@gm.VarsMoved"})
    lo.get("ga2", "VarsAll"); lo.foreach("fe", "@ga2.VarsAll")
    lo.call("one", K_MATH, "Less_IntInt", inp={"A": "@fe.Array Index", "B": "@cut.ReturnValue"}); lo.branch("b", "@one.ReturnValue")
    pad = "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(3), sz(3))
    for i, box in enumerate(("Vars", "Vars2")):
        lo.get("gv%d" % i, box); lo.call("a%d" % i, U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gv%d.%s" % (i, box), "Content": "@fe.Array Element"})
        lo.call("pd%d" % i, "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a%d.ReturnValue" % i, "InPadding": pad})
    lo.chain("entry", "cl0", "cl1", "fe"); lo.chain("fe", "b", "a0", "pd0"); lo.chain("b:else", "a1", "pd1")
    fv = G(); fv.get("gp", "VarsPending"); fv.branch("bp", "@gp.VarsPending")
    fv.get("gbx", "VarsBox"); fv.call("geo", E_WIDGET, "GetCachedGeometry", inp={"self": "@gbx.VarsBox"}); fv.call("ls", K_SLATE, "GetLocalSize", inp={"Geometry": "@geo.ReturnValue"})
    fv.call("bl", K_MATH, "BreakVector2D", inp={"InVec": "@ls.ReturnValue"}); fv.call("laid", K_MATH, "Greater_FloatFloat", inp={"A": "@bl.X", "B": "1.0"}); fv.branch("bl2", "@laid.ReturnValue")
    fv.get("gv", "Vars"); fv.call("fl", E_WIDGET, "ForceLayoutPrepass", inp={"self": "@gv.Vars"}); fv.call("ds", E_WIDGET, "GetDesiredSize", inp={"self": "@gv.Vars"})
    fv.call("bd", K_MATH, "BreakVector2D", inp={"InVec": "@ds.ReturnValue"}); fv.call("wide", K_MATH, "Greater_FloatFloat", inp={"A": "@bd.X", "B": "@bl.X"})
    fv.get("ga", "VarsAll"); fv.call("len", K_ARR, "Array_Length", inp={"TargetArray": "@ga.VarsAll"}); fv.get("gm", "VarsMoved")
    fv.call("left", K_MATH, "Subtract_IntInt", inp={"A": "@len.ReturnValue", "B": "@gm.VarsMoved"}); fv.call("more", K_MATH, "Greater_IntInt", inp={"A": "@left.ReturnValue", "B": "1"})
    fv.call("go", K_MATH, "BooleanAND", inp={"A": "@wide.ReturnValue", "B": "@more.ReturnValue"}); fv.branch("bgo", "@go.ReturnValue")
    fv.get("gm2", "VarsMoved"); fv.call("inc", K_MATH, "Add_IntInt", inp={"A": "@gm2.VarsMoved", "B": "1"}); fv.set("sm", "VarsMoved", inp={"VarsMoved": "@inc.ReturnValue"})
    fv.n("rd", "call_self", function="Lay Out Vars"); fv.set("done", "VarsPending", inp={"VarsPending": "false"})
    fv.chain("entry", "bp", "bl2", "fl", "bgo", "sm", "rd"); fv.chain("bgo:else", "done")
    return [fn("Add Var", [param("widget", "object:" + E_WIDGET)], graph=av), fn("Lay Out Vars", graph=lo), fn("Fit Vars", graph=fv)]


# ---------------- W_MapSlot (a place as wide as its widest caption: the map's links whose text changes) ----------------
W_MAPSLOT = M + "/W_MapSlot"


def w_map_slot():
    """Holds one link (W_TextButton) and up to three hidden captions of the link's size and padding, stacked in a box 1 unit high: the
    slot is as wide as the widest of them in every language, so the links behind it stay where they are when the caption changes
    ("Recording: on" / "off", "Style: ...", "Outside" / "Inside"; play test 2026-11-21: the head line moved on every click)."""
    ghost = lambda i: text("Ghost%d" % i, "", 12, props_extra={"Visibility": "Hidden"}, slot={"Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))})
    tree = w(U_OVERLAY, "Root", children=[
        w(U_SIZE, "GhostBox", props={"bOverride_HeightOverride": True, "HeightOverride": 1, "Visibility": "HitTestInvisible"}, slot={"HorizontalAlignment": "HAlign_Left", "VerticalAlignment": "VAlign_Top"},
          children=[w(U_VBOX, "Ghosts", children=[ghost(0), ghost(1), ghost(2)])]),
        w(U_HBOX, "Box", slot={"HorizontalAlignment": "HAlign_Left", "VerticalAlignment": "VAlign_Center"})])
    g = G(); tail = ["entry"]
    for i, pin in enumerate(("a", "b", "c")):
        g.get("g%d" % i, "Ghost%d" % i); g.call("s%d" % i, E_TEXT, "SetText", inp={"self": "@g%d.Ghost%d" % (i, i), "InText": "@entry.%s" % pin}); tail.append("s%d" % i)
    g.get("gb", "Box"); g.call("ad", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gb.Box", "Content": "@entry.widget"}); tail.append("ad"); g.chain(*tail)
    return blueprint(W_MAPSLOT, E_USERWIDGET, functions=[fn("Init", [param("widget", "object:" + E_WIDGET), param("a", "text"), param("b", "text"), param("c", "text")], graph=g)], widget_tree=tree)


# ---------------- W_TextButton (text link: click -> Manager.On Menu Action(action)) ----------------
def w_text_button():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(2), sz(6), sz(2))},
             children=[w(U_HBOX, "HB", children=[
                 w(U_SIZE, "IconBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(20), "bOverride_HeightOverride": True, "HeightOverride": sz(20), "Visibility": "Collapsed"},
                   slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(5)}, children=[w(E_IMAGE, "Icon", props={"ColorAndOpacity": "(R=0.62,G=0.76,B=1.0,A=1)"})]),
                 # the text takes the rest of the link and is centred in it: an ordinary link is as wide as its text (no change), a link
                 # stretched wider (the quick key) shows its text in the middle - set at design time, like the lamp's key field: in
                 # 4.27 a border's content alignment set at runtime before the widget is built is lost (BorderSlot.cpp)
                 # Ghost: hidden, but it takes its room - a link that toggles between two captions (Set Other Caption: a joint's
                 # free / locked) is as wide as the wider one in every language, so what stands right of it stays in line
                 w(U_OVERLAY, "LabelO", slot={"VerticalAlignment": "VAlign_Center", "Size": "(SizeRule=Fill,Value=1)"}, children=[
                     text("Ghost", "", 12, COL_LINK, props_extra={"Visibility": "Hidden"}),
                     text("Label", "Link", 12, COL_LINK, center=True, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Center"})])])])   # an overlay slot is left / top by default: filled, the text stays centred in a link stretched wider
    hv, hf, eg = hover_parts(W_TXT, None, "Fill")
    oc = G(); oc.get("gg", "Ghost"); oc.call("st", E_TEXT, "SetText", inp={"self": "@gg.Ghost", "InText": "@entry.caption"})
    oc.get("gl", "Label"); oc.call("sj", "/Script/UMG.TextLayoutWidget", "SetJustification", inp={"self": "@gl.Label", "InJustification": "Left"}); oc.chain("entry", "st", "sj")   # a column of them reads from one left edge
    g = G(); tail = ["entry"]
    g.set("sa", "Action", inp={"Action": "@entry.action"}); tail.append("sa")
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.branch("bi", "@iv.ReturnValue"); tail.append("bi")
    g.get("gi", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "false"})
    g.get("gi2", "Icon"); g.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@gi2.Icon", "InVisibility": "Visible"})
    g.get("gib", "IconBox"); g.call("sbx", E_WIDGET, "SetVisibility", inp={"self": "@gib.IconBox", "InVisibility": "Visible"})
    g.get("gib2", "IconBox"); g.call("cbx", E_WIDGET, "SetVisibility", inp={"self": "@gib2.IconBox", "InVisibility": "Collapsed"})
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    g.chain(*tail, "sb", "sv", "sbx", "cc"); g.chain("bi:else", "cbx", "cc"); g.chain("cc", "ap")
    c = G(); ctail = ["entry"]; set_colors(c, "Fill", COL_NONE, mcol(c, "clh", "ColLinkHover"), ctail)
    text_color(c, "tl", "Label", mcol(c, "cl", "ColLink"), ctail)
    c.get("gic", "Icon"); c.call("sic", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gic.Icon", "InColorAndOpacity": mcol(c, "cl2", "ColLink")}); ctail.append("sic"); c.chain(*ctail)
    # Set Font Size (Manage > Usage: the smaller links of its tiles), in design units like text()
    sf = G(); sf.get("gl", "Label"); sf.get("gf", "Font", cls=E_TEXT); sf.link("gl.Label", "gf.self"); SFI = "/Script/SlateCore.SlateFontInfo"; sf.brk("bf", SFI, "@gf.Font")
    sf.call("sz0", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.size"}); sf.call("sz1", K_MATH, "Multiply_FloatFloat", inp={"A": "@sz0.ReturnValue", "B": str(SC)})
    sf.call("sz2", K_MATH, "Round", inp={"A": "@sz1.ReturnValue"})
    sf.make("mf", SFI, FontObject="@bf.FontObject", FontMaterial="@bf.FontMaterial", OutlineSettings="@bf.OutlineSettings", TypefaceFontName="@bf.TypefaceFontName",
            Size="@sz2.ReturnValue", LetterSpacing="@bf.LetterSpacing")
    sf.get("gl2", "Label"); sf.call("sfn", E_TEXT, "SetFont", inp={"self": "@gl2.Label", "InFontInfo": "@mf.SlateFontInfo"}); sf.chain("entry", "sfn")
    md = G(); md.get("gm0", "Manager"); md.self_("me0"); md.n("slb", "set", var="LastButton", cls=MGR, inp={"self": "@gm0.Manager", "LastButton": "@me0.self"})
    md.get("gm", "Manager"); md.get("ga", "Action")
    md.call("c", MGR, "On Menu Action", inp={"self": "@gm.Manager", "name": "@ga.Action"})
    # right click: Manager.On Link Context (a link with a menu of its own opens it, every other one acts as on a left click)
    md.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"}); md.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"}); md.branch("br", "@isr.ReturnValue")
    md.get("gm2", "Manager"); md.get("ga2", "Action"); md.call("lc", MGR, "On Link Context", inp={"self": "@gm2.Manager", "name": "@ga2.Action"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "slb", "br", "lc", "return"); md.chain("br:else", "c", "return")
    return blueprint(W_TXT, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Action", "name")] + hv,
                     functions=[fn("Init", [param("action", "name"), param("caption", "text"), param("icon", "object:" + E_TEX2D)], graph=g), compute_fn(c), refresh_fn(), fn("Set Font Size", [param("size", "int")], graph=sf), fn("Set Other Caption", [param("caption", "text")], graph=oc), fn("OnMouseButtonDown", override=True, graph=md)] + hf,
                     event_graph=eg, widget_tree=tree, defaults=HAND)


# ---------------- W_RoundButton (round button with icon in the Jodi view: click -> Manager.On Menu Action(action)) ----------------
BTN_R = sz(42)   # ~80 px


def w_round_button():
    tree = w(U_SIZE, "Box", props={"bOverride_WidthOverride": True, "WidthOverride": BTN_R, "bOverride_HeightOverride": True, "HeightOverride": BTN_R},
             children=[w(E_IMAGE, "Icon", props={"ColorAndOpacity": "(R=1,G=1,B=1,A=0.75)"})])
    g = G(); g.set("sa", "Action", inp={"Action": "@entry.action"})
    g.get("gi", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "false"})
    # tooltip (W_Tooltip like the tiles; empty text -> none)
    g.call("te", K_TXT, "TextIsEmpty", inp={"InText": "@entry.tip"}); g.branch("bt", "@te.ReturnValue")
    g.call("gop", E_USERWIDGET, "GetOwningPlayer"); g.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); g.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    g.get("gmt", "Manager"); g.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    g.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@entry.tip"}); g.get("gbx", "Box"); g.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gbx.Box", "Widget": "@ctc.AsW_Tooltip"})
    g.n("ai", "call_self", function="Apply Icon", inp={"hover": "false"})
    g.chain("entry", "sa", "sb", "ai", "bt"); g.chain("bt:else", "ctt", "stm", "tti", "stt")
    # icon: ColIcon at rest, ColText under the mouse (2026-10-19, before fixed white 75 % / 100 %); W_AltUI.Apply Theme calls it again.
    # Lit (camera light on): ColHead. HasTint: always Tint (the light-colour button shows the light's colour)
    ai = G(); ai.get("gm", "Manager"); ai.call("iv", K_SYS, "IsValid", inp={"Object": "@gm.Manager"}); ai.branch("b", "@iv.ReturnValue")
    ai.call("col", K_MATH, "SelectColor", inp={"A": mcol(ai, "ch", "ColText"), "B": mcol(ai, "cr", "ColIcon"), "bPickA": "@entry.hover"})
    ai.get("gl", "Lit"); ai.call("col2", K_MATH, "SelectColor", inp={"A": mcol(ai, "chd", "ColHead"), "B": "@col.ReturnValue", "bPickA": "@gl.Lit"})
    ai.get("ght", "HasTint"); ai.get("gt", "Tint"); ai.call("col3", K_MATH, "SelectColor", inp={"A": "@gt.Tint", "B": "@col2.ReturnValue", "bPickA": "@ght.HasTint"})
    ai.get("gi", "Icon"); ai.call("sc", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gi.Icon", "InColorAndOpacity": "@col3.ReturnValue"}); ai.chain("entry", "b", "sc")
    sl = G(); sl.set("s", "Lit", inp={"Lit": "@entry.lit"}); sl.n("ai", "call_self", function="Apply Icon", inp={"hover": "false"}); sl.chain("entry", "s", "ai")
    sic = G(); sic.get("gi", "Icon"); sic.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "false"})
    sic.n("ai", "call_self", function="Apply Icon", inp={"hover": "false"}); sic.chain("entry", "sb", "ai")   # icon swap (keep light: ring / ring with tick)
    st = G(); st.set("s", "Tint", inp={"Tint": "@entry.color"}); st.set("sh", "HasTint", inp={"HasTint": "true"}); st.n("ai", "call_self", function="Apply Icon", inp={"hover": "false"}); st.chain("entry", "s", "sh", "ai")
    eg = G()
    eg.event("en", E_USERWIDGET, "OnMouseEnter"); eg.n("c1", "call_self", function="Apply Icon", inp={"hover": "true"}); eg.chain("en", "c1")
    eg.event("lv", E_USERWIDGET, "OnMouseLeave"); eg.n("c2", "call_self", function="Apply Icon", inp={"hover": "false"}); eg.chain("lv", "c2")
    md = G(); md.get("gm", "Manager"); md.get("ga", "Action")
    md.call("c", MGR, "On Menu Action", inp={"self": "@gm.Manager", "name": "@ga.Action"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "c", "return")
    return blueprint(W_ROUND, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Action", "name"), var("Lit", "bool"), var("Tint", S_LINCOLOR), var("HasTint", "bool")],
                     functions=[fn("Init", [param("action", "name"), param("icon", "object:" + E_TEX2D), param("tip", "text")], graph=g), fn("OnMouseButtonDown", override=True, graph=md),
                                fn("Apply Icon", [param("hover", "bool")], graph=ai), fn("Set Lit", [param("lit", "bool")], graph=sl), fn("Set Tint", [param("color", S_LINCOLOR)], graph=st),
                                fn("Set Icon", [param("icon", "object:" + E_TEX2D)], graph=sic)],
                     event_graph=eg, widget_tree=tree, defaults=HAND)


# ---------------- W_MenuRow / W_ContextMenu ----------------
W_ROW = M + "/W_MenuRow"; W_MENU = M + "/W_ContextMenu"


def w_menu_row():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=23,Top=11,Right=23,Bottom=11)"}, children=[text("Label", "Aktion", 12)])
    hv, hf, eg = hover_parts(W_ROW, None, "Fill")
    g = G(); tail = ["entry"]
    g.set("sa", "Action", inp={"Action": "@entry.action"}); tail.append("sa")
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.n("cc", "call_self", function="Compute Colors"); tail.append("cc")
    g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); tail.append("ap")
    g.chain(*tail)
    c = G(); ctail = ["entry"]; set_colors(c, "Fill", COL_NONE, mcol(c, "cmh", "ColMenuHover"), ctail); text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ctail); c.chain(*ctail)
    md = G(); md.get("gm", "Manager"); md.get("ga", "Action")
    md.call("c", MGR, "On Menu Action", inp={"self": "@gm.Manager", "name": "@ga.Action"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "c", "return")
    return blueprint(W_ROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Action", "name")] + hv,
                     functions=[fn("Init", [param("action", "name"), param("caption", "text")], graph=g), compute_fn(c), fn("OnMouseButtonDown", override=True, graph=md)] + hf,
                     event_graph=eg, widget_tree=tree, defaults=HAND)



# ---------------- W_MenuSlider (context menu row with a slider: clothes damage 0..100 %; Tick -> Manager.Set Item Damage) ----------------
W_MSLIDER = M + "/W_MenuSlider"


def w_menu_slider():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=23,Top=11,Right=23,Bottom=11)"}, children=[w(U_HBOX, "HB", children=[
        text("Label", "Damage", 12, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}),
        sizebox("SldBox", 130, 24, [w(E_SLIDER, "Sld", props={"Value": 0.0, "StepSize": 0.01, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                                "WidgetStyle": "(BarThickness=5.0)"})], slot={"VerticalAlignment": "VAlign_Center"}),
        sizebox("ValBox", 52, 24, [text("Val", "0 %", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "HorizontalAlignment": "HAlign_Right"})],
                slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)})])])
    ut = G(); ut.get("gl", "Last"); ut.call("x", K_MATH, "Multiply_FloatFloat", inp={"A": "@gl.Last", "B": "100"}); ut.call("r", K_MATH, "Round", inp={"A": "@x.ReturnValue"})
    ut.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@r.ReturnValue"}); ut.call("c", K_STR, "Concat_StrStr", inp={"A": "@is.ReturnValue", "B": " %"})
    ut.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@c.ReturnValue"}); ut.get("gv", "Val"); ut.call("st", E_TEXT, "SetText", inp={"self": "@gv.Val", "InText": "@t.ReturnValue"}); ut.chain("entry", "st")
    g = G(); g.set("si", "Item", inp={"Item": "@entry.item"}); g.set("sl", "Last", inp={"Last": "@entry.value"})
    g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.get("gs", "Sld"); g.call("ssv", E_SLIDER, "SetValue", inp={"self": "@gs.Sld", "InValue": "@entry.value"}); g.n("ut", "call_self", function="Update Text")
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "si", "sl", "stl", "ssv", "ut", "cc")
    # Tick: the slider as the player drags it -> the piece (live), the number beside it
    tk = G(); tk.get("gs", "Sld"); tk.call("gv", E_SLIDER, "GetValue", inp={"self": "@gs.Sld"}); tk.get("gl", "Last")
    tk.call("ne", K_MATH, "NotEqual_FloatFloat", inp={"A": "@gv.ReturnValue", "B": "@gl.Last"}); tk.branch("b", "@ne.ReturnValue")
    tk.set("sl", "Last", inp={"Last": "@gv.ReturnValue"}); tk.n("ut", "call_self", function="Update Text")
    tk.get("gm", "Manager"); tk.get("gi", "Item"); tk.get("gl2", "Last"); tk.call("sd", MGR, "Set Item Damage", inp={"self": "@gm.Manager", "name": "@gi.Item", "v": "@gl2.Last"})
    tk.chain("entry", "b", "sl", "ut", "sd")
    c = G(); ctail = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ctail); text_color(c, "tv", "Val", mcol(c, "ctd", "ColTextDim"), ctail)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ctail.append("sbc"); c.chain(*ctail)
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")   # a click beside the slider stays in the menu
    return blueprint(W_MSLIDER, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Item", "name"), var("Last", "float")],
                     functions=[fn("Init", [param("item", "name"), param("caption", "text"), param("value", "float")], graph=g), fn("Update Text", graph=ut), compute_fn(c),
                                fn("Tick", override=True, graph=tk), fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree)

# ---------------- W_SheerRow (see-through clothes, sheer.py: tick "See-through", slider 0..95 %, tick "Keep pattern opaque") ----------------
# In the clothes context menu (key <piece>#*) and the material picker's bar (<piece>#<slot>). Tick polls the three controls like W_FaceRow and
# tells Manager.Sheer Row Changed(key, on, amount, keep, push): push = a tick flipped or the first slider move since Init (one undo step).
W_SHEERROW = M + "/W_SheerRow"


def w_sheer_row():
    vc = {"VerticalAlignment": "VAlign_Center"}
    def chk(name):
        return sizebox(name + "Wrap", 28, 28, [w(U_SCALE, name + "Scale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, name, props={"WidgetStyle": check_style(CHECK_SIZE)})])], slot=vc)
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=23,Top=9,Right=23,Bottom=9)"}, children=[w(U_VBOX, "VB", children=[
        w(U_HBOX, "Row1", children=[
            chk("OnCheck"),
            text("OnLabel", "See-through", 12, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(10))}),
            sizebox("SldBox", 130, 24, [w(E_SLIDER, "Sld", props={"Value": 0.5, "MaxValue": 0.95, "StepSize": 0.05, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)",
                                                                    "SliderHandleColor": "(R=1,G=1,B=1,A=1)", "WidgetStyle": "(BarThickness=5.0)"})], slot=vc),
            sizebox("ValBox", 52, 24, [text("Val", "50 %", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "HorizontalAlignment": "HAlign_Right"})],
                    slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)})]),
        w(U_HBOX, "Row2", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}, children=[
            chk("KeepCheck"),
            text("KeepLabel", "Keep pattern opaque", 12, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(6)})])])])
    check_layers(tree)
    def tip(g, p, widget, text_pin):
        g.call(p + "gop", E_USERWIDGET, "GetOwningPlayer"); g.call(p + "ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@%sgop.ReturnValue" % p}); g.cast(p + "ctc", W_TOOLTIP, "@%sctt.ReturnValue" % p)
        g.get(p + "gmt", "Manager"); g.n(p + "stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@%sctc.AsW_Tooltip" % p, "Manager": "@%sgmt.Manager" % p})
        g.call(p + "tti", W_TOOLTIP, "Init", inp={"self": "@%sctc.AsW_Tooltip" % p, "text": text_pin}); g.get(p + "gw", widget)
        g.call(p + "tt", E_WIDGET, "SetToolTip", inp={"self": "@%sgw.%s" % (p, widget), "Widget": "@%sctc.AsW_Tooltip" % p})
        return [p + "ctt", p + "stm", p + "tti", p + "tt"]   # GetOwningPlayer and the cast are pure
    # Init: state, captions, tooltips (not ok: the hint why on the whole row)
    g = G(); tail = ["entry"]
    for v in ("key", "on", "amount", "keep", "ok", "orm"):
        g.set("s" + v, v.capitalize(), inp={v.capitalize(): "@entry." + v}); tail.append("s" + v)
    g.get("gol", "OnLabel"); g.call("sol", E_TEXT, "SetText", inp={"self": "@gol.OnLabel", "InText": "@entry.cap_on"}); tail.append("sol")
    g.get("gkl", "KeepLabel"); g.call("skl", E_TEXT, "SetText", inp={"self": "@gkl.KeepLabel", "InText": "@entry.cap_keep"}); tail.append("skl")
    g.get("goc", "OnCheck"); g.call("soc", E_CHECK, "SetIsChecked", inp={"self": "@goc.OnCheck", "InIsChecked": "@entry.on"}); tail.append("soc")
    g.get("gkc", "KeepCheck"); g.call("skc", E_CHECK, "SetIsChecked", inp={"self": "@gkc.KeepCheck", "InIsChecked": "@entry.keep"}); tail.append("skc")
    g.get("gsl", "Sld"); g.call("ssl", E_SLIDER, "SetValue", inp={"self": "@gsl.Sld", "InValue": "@entry.amount"}); tail.append("ssl")
    g.call("t1", K_TXT, "Conv_TextToString", inp={"InText": "@entry.tip_on"}); g.call("t2", K_TXT, "Conv_TextToString", inp={"InText": "@entry.tip_na"})
    g.call("t3", K_MATH, "SelectString", inp={"A": "@t1.ReturnValue", "B": "@t2.ReturnValue", "bPickA": "@entry.ok"}); g.call("t4", K_TXT, "Conv_StringToText", inp={"InString": "@t3.ReturnValue"})
    tail += tip(g, "tr1", "Row1", "@t4.ReturnValue"); tail += tip(g, "tr2", "Row2", "@entry.tip_keep")
    g.n("ue", "call_self", function="Update State"); g.n("cc", "call_self", function="Compute Colors"); tail += ["ue", "cc"]; g.chain(*tail)
    # Update State: number, enabled parts (dimmed like converted_only)
    us = G(); ut = ["entry"]
    us.get("ga", "Amount"); us.call("x", K_MATH, "Multiply_FloatFloat", inp={"A": "@ga.Amount", "B": "100"}); us.call("r", K_MATH, "Round", inp={"A": "@x.ReturnValue"})
    us.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@r.ReturnValue"}); us.call("c", K_STR, "Concat_StrStr", inp={"A": "@is.ReturnValue", "B": " %"})
    us.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@c.ReturnValue"}); us.get("gv", "Val"); us.call("st", E_TEXT, "SetText", inp={"self": "@gv.Val", "InText": "@t.ReturnValue"}); ut.append("st")
    us.get("gok", "Ok"); us.get("gon", "On"); us.get("gorm", "Orm")
    us.call("e2", K_MATH, "BooleanAND", inp={"A": "@gok.Ok", "B": "@gon.On"}); us.call("e3", K_MATH, "BooleanAND", inp={"A": "@e2.ReturnValue", "B": "@gorm.Orm"})
    for i, (wd, en) in enumerate((("OnCheckWrap", "@gok.Ok"), ("OnLabel", "@gok.Ok"), ("SldBox", "@e2.ReturnValue"), ("ValBox", "@e2.ReturnValue"), ("Row2", "@e3.ReturnValue"))):
        us.get("w%d" % i, wd); us.call("en%d" % i, E_WIDGET, "SetIsEnabled", inp={"self": "@w%d.%s" % (i, wd), "bInIsEnabled": en})
        us.call("op%d" % i, K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.4", "bPickA": en}); us.get("wo%d" % i, wd)
        us.call("ro%d" % i, E_WIDGET, "SetRenderOpacity", inp={"self": "@wo%d.%s" % (i, wd), "InOpacity": "@op%d.ReturnValue" % i}); ut += ["en%d" % i, "ro%d" % i]
    us.chain(*ut)
    # Tick: a change of the player's -> Manager
    tk = G()
    tk.get("gs", "Sld"); tk.call("sv", E_SLIDER, "GetValue", inp={"self": "@gs.Sld"}); tk.get("ga", "Amount")
    tk.call("same", K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@sv.ReturnValue", "B": "@ga.Amount", "ErrorTolerance": "0.004"}); tk.call("mv", K_MATH, "Not_PreBool", inp={"A": "@same.ReturnValue"})
    tk.get("goc", "OnCheck"); tk.call("ic", E_CHECK, "IsChecked", inp={"self": "@goc.OnCheck"}); tk.get("gon", "On"); tk.call("f1", K_MATH, "NotEqual_BoolBool", inp={"A": "@ic.ReturnValue", "B": "@gon.On"})
    tk.get("gkc", "KeepCheck"); tk.call("ik", E_CHECK, "IsChecked", inp={"self": "@gkc.KeepCheck"}); tk.get("gkp", "Keep"); tk.call("f2", K_MATH, "NotEqual_BoolBool", inp={"A": "@ik.ReturnValue", "B": "@gkp.Keep"})
    tk.call("fl", K_MATH, "BooleanOR", inp={"A": "@f1.ReturnValue", "B": "@f2.ReturnValue"}); tk.call("any", K_MATH, "BooleanOR", inp={"A": "@fl.ReturnValue", "B": "@mv.ReturnValue"}); tk.branch("b", "@any.ReturnValue")
    tk.get("gmd", "Moved"); tk.call("nmd", K_MATH, "Not_PreBool", inp={"A": "@gmd.Moved"}); tk.call("first", K_MATH, "BooleanAND", inp={"A": "@mv.ReturnValue", "B": "@nmd.ReturnValue"})
    tk.call("push", K_MATH, "BooleanOR", inp={"A": "@fl.ReturnValue", "B": "@first.ReturnValue"}); tk.set("spu", "Push", inp={"Push": "@push.ReturnValue"})
    tk.get("gmd2", "Moved"); tk.call("md", K_MATH, "BooleanOR", inp={"A": "@gmd2.Moved", "B": "@mv.ReturnValue"}); tk.set("smd", "Moved", inp={"Moved": "@md.ReturnValue"})
    tk.set("sa", "Amount", inp={"Amount": "@sv.ReturnValue"}); tk.set("so", "On", inp={"On": "@ic.ReturnValue"}); tk.set("sk", "Keep", inp={"Keep": "@ik.ReturnValue"})
    tk.n("ue", "call_self", function="Update State")
    tk.get("gm", "Manager"); tk.get("gk", "Key"); tk.get("go2", "On"); tk.get("ga2", "Amount"); tk.get("gk2", "Keep"); tk.get("gp", "Push")
    tk.call("rep", MGR, "Sheer Row Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "on": "@go2.On", "amount": "@ga2.Amount", "keep": "@gk2.Keep", "push": "@gp.Push"})
    tk.chain("entry", "b", "spu", "smd", "sa", "so", "sk", "ue", "rep")
    c = G(); ct = ["entry"]; text_color(c, "tl", "OnLabel", mcol(c, "ct", "ColText"), ct); text_color(c, "tk", "KeepLabel", mcol(c, "ck", "ColText"), ct)
    text_color(c, "tv", "Val", mcol(c, "ctd", "ColTextDim"), ct)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ct.append("sbc")
    theme_check(c, "OnCheck", ct); theme_check(c, "KeepCheck", ct); c.chain(*ct)
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")   # a click beside the controls stays in the menu
    return blueprint(W_SHEERROW, E_USERWIDGET,
                     variables=[var("Manager", "object:" + MGR), var("Key", "name"), var("On", "bool"), var("Amount", "float"), var("Keep", "bool"), var("Ok", "bool"), var("Orm", "bool"),
                                var("Moved", "bool"), var("Push", "bool")],
                     functions=[fn("Init", [param("key", "name"), param("on", "bool"), param("amount", "float"), param("keep", "bool"), param("ok", "bool"), param("orm", "bool"),
                                            param("cap_on", "text"), param("cap_keep", "text"), param("tip_on", "text"), param("tip_keep", "text"), param("tip_na", "text")], graph=g),
                                fn("Update State", graph=us), compute_fn(c), fn("Tick", override=True, graph=tk), fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree)


# ---------------- W_LinkSlider (a slider in a row of links: "Change after: 60 s" above a pose playlist, the TV's volume) ----------------
# Init(key, caption with %s, value, min, max, step): the slider runs min..max in steps; Tick polls it like W_MenuSlider and tells
# Manager.Link Slider Changed(key, value) - the stepped value, so the manager needs no range.
W_LSLIDER = M + "/W_LinkSlider"


def w_link_slider():
    tree = w(U_HBOX, "HB", children=[
        text("Label", "Value: 0", 12, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
        sizebox("SldBox", 150, 24, [w(E_SLIDER, "Sld", props={"Value": 0.0, "StepSize": 0.01, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                                "WidgetStyle": "(BarThickness=5.0)"})], slot={"VerticalAlignment": "VAlign_Center"})])
    def stepped(g, p, v01):
        """min + v01 * (max - min), rounded to the step -> float pin."""
        g.get(p + "mn", "Min"); g.get(p + "mx", "Max"); g.get(p + "st", "Step")
        g.call(p + "d", K_MATH, "Subtract_FloatFloat", inp={"A": "@%smx.Max" % p, "B": "@%smn.Min" % p}); g.call(p + "m", K_MATH, "Multiply_FloatFloat", inp={"A": v01, "B": "@%sd.ReturnValue" % p})
        g.call(p + "a", K_MATH, "Add_FloatFloat", inp={"A": "@%smn.Min" % p, "B": "@%sm.ReturnValue" % p}); g.call(p + "q", K_MATH, "Divide_FloatFloat", inp={"A": "@%sa.ReturnValue" % p, "B": "@%sst.Step" % p})
        g.call(p + "r", K_MATH, "Round", inp={"A": "@%sq.ReturnValue" % p}); g.call(p + "f", K_MATH, "Conv_IntToFloat", inp={"InInt": "@%sr.ReturnValue" % p})
        g.call(p, K_MATH, "Multiply_FloatFloat", inp={"A": "@%sf.ReturnValue" % p, "B": "@%sst.Step" % p}); return "@%s.ReturnValue" % p
    ut = G(); ut.get("gl", "Last"); v = stepped(ut, "v", "@gl.Last"); ut.call("r", K_MATH, "Round", inp={"A": v}); ut.call("is", K_STR, "Conv_IntToString", inp={"InInt": "@r.ReturnValue"})
    ut.get("gc", "Cap"); ut.call("c", K_STR, "Replace", inp={"SourceString": "@gc.Cap", "From": "%s", "To": "@is.ReturnValue", "SearchCase": "CaseSensitive"})
    ut.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@c.ReturnValue"}); ut.get("gv", "Label"); ut.call("st", E_TEXT, "SetText", inp={"self": "@gv.Label", "InText": "@t.ReturnValue"}); ut.chain("entry", "st")
    g = G(); g.set("sk", "Key", inp={"Key": "@entry.key"}); g.set("sc", "Cap", inp={"Cap": "@entry.caption"}); g.set("smn", "Min", inp={"Min": "@entry.min"}); g.set("smx", "Max", inp={"Max": "@entry.max"}); g.set("sst", "Step", inp={"Step": "@entry.step"})
    g.call("d", K_MATH, "Subtract_FloatFloat", inp={"A": "@entry.max", "B": "@entry.min"}); g.call("o", K_MATH, "Subtract_FloatFloat", inp={"A": "@entry.value", "B": "@entry.min"})
    g.call("v01", K_MATH, "Divide_FloatFloat", inp={"A": "@o.ReturnValue", "B": "@d.ReturnValue"}); g.call("cl", K_MATH, "FClamp", inp={"Value": "@v01.ReturnValue", "Min": "0.0", "Max": "1.0"})
    g.set("sl", "Last", inp={"Last": "@cl.ReturnValue"}); g.get("gs", "Sld"); g.get("gl", "Last"); g.call("ssv", E_SLIDER, "SetValue", inp={"self": "@gs.Sld", "InValue": "@gl.Last"})
    g.n("ut", "call_self", function="Update Text"); g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sk", "sc", "smn", "smx", "sst", "sl", "ssv", "ut", "cc")
    tk = G(); tk.get("gs", "Sld"); tk.call("gv", E_SLIDER, "GetValue", inp={"self": "@gs.Sld"}); tk.get("gl", "Last")
    tk.call("ne", K_MATH, "NotEqual_FloatFloat", inp={"A": "@gv.ReturnValue", "B": "@gl.Last"}); tk.branch("b", "@ne.ReturnValue")
    tk.set("sl", "Last", inp={"Last": "@gv.ReturnValue"}); tk.n("ut", "call_self", function="Update Text")
    tk.get("gm", "Manager"); tk.get("gk", "Key"); tk.get("gl2", "Last"); tk.call("sd", MGR, "Link Slider Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "v": stepped(tk, "sv", "@gl2.Last")})
    tk.chain("entry", "b", "sl", "ut", "sd")
    c = G(); ctail = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ctail)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ctail.append("sbc"); c.chain(*ctail)
    return blueprint(W_LSLIDER, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Key", "name"), var("Cap", "string"), var("Last", "float"), var("Min", "float"), var("Max", "float"), var("Step", "float", default="1.0")],
                     functions=[fn("Init", [param("key", "name"), param("caption", "string"), param("value", "float"), param("min", "float"), param("max", "float"), param("step", "float")], graph=g),
                                fn("Update Text", graph=ut), compute_fn(c), fn("Tick", override=True, graph=tk)],
                     widget_tree=tree)

# ---------------- W_MenuRandRow (context menu of "Random outfit": slot | Undress | Dress; the head row has the two captions) ----------------
# Check boxes polled in Tick like W_FaceRow: a flip goes to Manager.Random Slot Changed(slot, undress, on). Zebra like W_ConflictRow.
W_RANDROW = M + "/W_MenuRandRow"
RAND_COL_W = 90   # width of the Undress / Dress column (x SC)


def w_menu_rand_row():
    vc = {"VerticalAlignment": "VAlign_Center"}
    def cell(k):
        return sizebox(k + "Cell", RAND_COL_W, 26, [w(U_OVERLAY, k + "Ov2", children=[
            text(k + "Head", "", 12, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}),
            sizebox(k + "Wrap", 24, 24, [w(U_SCALE, k + "Scale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, k, props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                    slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"})])], slot=vc)
    tree = w(E_BORDER, "Bg", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(23), sz(3), sz(17), sz(3))}, children=[
        w(U_HBOX, "Row", children=[sizebox("LabelBox", 150, None, [text("Label", "", 12, slot=vc)], slot=vc), cell("ChkU"), cell("ChkD")])])
    check_layers(tree)
    g = G(); g.set("ss", "RandSlot", inp={"RandSlot": "@entry.slot"}); g.set("su", "LastU", inp={"LastU": "@entry.undress"}); g.set("sd", "LastD", inp={"LastD": "@entry.dress"})
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.get("gu", "ChkU"); g.call("scu", E_CHECK, "SetIsChecked", inp={"self": "@gu.ChkU", "InIsChecked": "@entry.undress"})
    g.get("gd", "ChkD"); g.call("scd", E_CHECK, "SetIsChecked", inp={"self": "@gd.ChkD", "InIsChecked": "@entry.dress"})
    g.call("bc", K_MATH, "SelectColor", inp={"A": mcol(g, "car", "ColArea"), "B": COL_NONE, "bPickA": "@entry.tinted"})
    g.get("gb", "Bg"); g.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gb.Bg", "InBrushColor": "@bc.ReturnValue"})
    g.n("cc", "call_self", function="Compute Colors"); g.branch("bh", "@entry.head"); tail = ["entry", "ss", "su", "sd", "st", "scu", "scd", "sb", "cc", "bh"]
    # head row: the captions instead of the boxes
    for i, (k, key) in enumerate((("ChkU", "Rand_Undress"), ("ChkD", "Rand_Dress"))):
        g.get("gh%d" % i, k + "Head"); g.call("sh%d" % i, E_TEXT, "SetText", inp={"self": "@gh%d.%sHead" % (i, k), "InText": mt(g, "ht%d" % i, key)})
        g.get("gw%d" % i, k + "Ov"); g.call("hw%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gw%d.%sOv" % (i, k), "InVisibility": "Collapsed"})
        tail += ["sh%d" % i, "hw%d" % i]
    g.chain(*tail)
    tk = G()
    for k, last, undress in (("ChkU", "LastU", "true"), ("ChkD", "LastD", "false")):
        tk.get("g" + k, k); tk.call("ic" + k, E_CHECK, "IsChecked", inp={"self": "@g%s.%s" % (k, k)}); tk.get("gl" + k, last)
        tk.call("ne" + k, K_MATH, "NotEqual_BoolBool", inp={"A": "@ic%s.ReturnValue" % k, "B": "@gl%s.%s" % (k, last)}); tk.branch("b" + k, "@ne%s.ReturnValue" % k)
        tk.set("s" + k, last, inp={last: "@ic%s.ReturnValue" % k}); tk.get("gm" + k, "Manager"); tk.get("gs" + k, "RandSlot")
        tk.call("r" + k, MGR, "Random Slot Changed", inp={"self": "@gm%s.Manager" % k, "slot": "@gs%s.RandSlot" % k, "undress": undress, "on": "@ic%s.ReturnValue" % k})
    tk.chain("entry", "bChkU", "sChkU", "rChkU", "bChkD", "sChkD", "rChkD"); tk.chain("bChkU:else", "bChkD")
    c = G(); ct = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ct)
    for k in ("ChkU", "ChkD"): text_color(c, "th" + k, k + "Head", mcol(c, "ch" + k, "ColHead"), ct); theme_check(c, k, ct)
    c.chain(*ct)
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")   # a click beside the boxes stays in the menu
    return blueprint(W_RANDROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("RandSlot", "name"), var("LastU", "bool"), var("LastD", "bool")],
                     functions=[fn("Init", [param("slot", "name"), param("caption", "text"), param("head", "bool"), param("undress", "bool"), param("dress", "bool"), param("tinted", "bool")], graph=g),
                                compute_fn(c), fn("Tick", override=True, graph=tk), fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree)


# ---------------- W_MenuAmount (context menu row: slider + number field for a chosen amount of a stack; Manager.Menu Amount Set) ----------------
# internal design notes The slider covers Lo..Hi, the field Lo..FMax (the catalogue's field goes beyond
# the slider). Dragging writes the field, typing moves the slider; every change goes to the manager, which renames the action
# rows ("<action> n"). Enter runs the first action row (First), Esc closes the menu; both and all typing stay here.
W_MAMOUNT = M + "/W_MenuAmount"
AMOUNT_EDIT_W = 64   # x SC


def w_menu_amount():
    tree = w(E_BORDER, "Fill", props={"BrushColor": COL_NONE, "Padding": "(Left=23,Top=11,Right=23,Bottom=11)"}, children=[w(U_HBOX, "HB", children=[
        text("Label", "Amount", 12, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}),
        sizebox("SldBox", 130, 24, [w(E_SLIDER, "Sld", props={"Value": 0.0, "StepSize": 0.001, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                                "WidgetStyle": "(BarThickness=5.0)"})], slot={"VerticalAlignment": "VAlign_Center"}),
        w(U_SIZE, "EditBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(AMOUNT_EDIT_W)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)},
          children=[w(E_EDIT, "Edit", props={"SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False, "Justification": "Right", "WidgetStyle": EDIT_STYLE})])])])

    def slider_of(g, p, n_pin):
        """n -> slider value (n - Lo) / max(Hi - Lo, 1), 0..1."""
        g.get(p + "lo", "Lo"); g.get(p + "hi", "Hi"); g.call(p + "d", K_MATH, "Subtract_IntInt", inp={"A": n_pin, "B": "@%slo.Lo" % p})
        g.call(p + "r", K_MATH, "Subtract_IntInt", inp={"A": "@%shi.Hi" % p, "B": "@%slo.Lo" % p}); g.call(p + "rm", K_MATH, "Max", inp={"A": "@%sr.ReturnValue" % p, "B": "1"})
        g.call(p + "df", K_MATH, "Conv_IntToFloat", inp={"InInt": "@%sd.ReturnValue" % p}); g.call(p + "rf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@%srm.ReturnValue" % p})
        g.call(p + "q", K_MATH, "Divide_FloatFloat", inp={"A": "@%sdf.ReturnValue" % p, "B": "@%srf.ReturnValue" % p})
        g.call(p + "c", K_MATH, "FClamp", inp={"Value": "@%sq.ReturnValue" % p, "Min": "0", "Max": "1"}); return "@%sc.ReturnValue" % p

    def int_text(g, p, n_pin):
        g.call(p + "s", K_STR, "Conv_IntToString", inp={"InInt": n_pin}); g.call(p + "t", K_TXT, "Conv_StringToText", inp={"InString": "@%ss.ReturnValue" % p}); return "@%st.ReturnValue" % p

    g = G(); g.set("slo", "Lo", inp={"Lo": "@entry.lo"}); g.set("shi", "Hi", inp={"Hi": "@entry.hi"}); g.set("sfm", "FMax", inp={"FMax": "@entry.fmax"}); g.set("sfi", "First", inp={"First": "@entry.first"})
    g.set("sla", "Last", inp={"Last": "@entry.start"})
    g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    v0 = slider_of(g, "v0", "@entry.start"); g.set("slv", "LastV", inp={"LastV": v0}); g.get("gs", "Sld"); g.call("ssv", E_SLIDER, "SetValue", inp={"self": "@gs.Sld", "InValue": v0})
    g.get("ge", "Edit"); g.call("set", E_EDIT, "SetText", inp={"self": "@ge.Edit", "InText": int_text(g, "t0", "@entry.start")})
    g.get("gm", "Manager"); g.call("mas", MGR, "Menu Amount Set", inp={"self": "@gm.Manager", "n": "@entry.start"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "slo", "shi", "sfm", "sfi", "sla", "stl", "slv", "ssv", "set", "mas", "cc")
    # Tick: typing (field focused) -> number clamped to Lo..FMax -> slider + manager; else a dragged slider (its value moved away
    # from the one set last) -> number -> field + manager; an unfocused field always shows the number
    tk = G(); tk.get("ge", "Edit"); tk.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"}); tk.branch("bf", "@hf.ReturnValue")
    tk.get("ge2", "Edit"); tk.call("gt", E_EDIT, "GetText", inp={"self": "@ge2.Edit"}); tk.call("ts", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    tk.call("ti", K_STR, "Conv_StringToInt", inp={"InString": "@ts.ReturnValue"}); tk.get("glo", "Lo"); tk.get("gfm", "FMax")
    tk.call("tc", K_MATH, "Clamp", inp={"Value": "@ti.ReturnValue", "Min": "@glo.Lo", "Max": "@gfm.FMax"}); tk.get("gla", "Last")
    tk.call("tne", K_MATH, "NotEqual_IntInt", inp={"A": "@tc.ReturnValue", "B": "@gla.Last"}); tk.branch("btn", "@tne.ReturnValue")
    tk.set("tsl", "Last", inp={"Last": "@tc.ReturnValue"}); tv = slider_of(tk, "tv", "@tc.ReturnValue"); tk.set("tlv", "LastV", inp={"LastV": tv})
    tk.get("gs", "Sld"); tk.call("tss", E_SLIDER, "SetValue", inp={"self": "@gs.Sld", "InValue": tv})
    tk.get("gm", "Manager"); tk.call("tms", MGR, "Menu Amount Set", inp={"self": "@gm.Manager", "n": "@tc.ReturnValue"})
    tk.get("gs2", "Sld"); tk.call("sv", E_SLIDER, "GetValue", inp={"self": "@gs2.Sld"}); tk.get("glv", "LastV")
    tk.call("sne", K_MATH, "NotEqual_FloatFloat", inp={"A": "@sv.ReturnValue", "B": "@glv.LastV"}); tk.branch("bsn", "@sne.ReturnValue")
    tk.get("glo2", "Lo"); tk.get("ghi2", "Hi"); tk.call("sr", K_MATH, "Subtract_IntInt", inp={"A": "@ghi2.Hi", "B": "@glo2.Lo"}); tk.call("srf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@sr.ReturnValue"})
    tk.call("sm", K_MATH, "Multiply_FloatFloat", inp={"A": "@sv.ReturnValue", "B": "@srf.ReturnValue"}); tk.call("srd", K_MATH, "Round", inp={"A": "@sm.ReturnValue"})
    tk.call("sn", K_MATH, "Add_IntInt", inp={"A": "@srd.ReturnValue", "B": "@glo2.Lo"})
    tk.set("ssl", "Last", inp={"Last": "@sn.ReturnValue"}); tk.set("ssv", "LastV", inp={"LastV": "@sv.ReturnValue"})
    tk.get("gm2", "Manager"); tk.call("sms", MGR, "Menu Amount Set", inp={"self": "@gm2.Manager", "n": "@sn.ReturnValue"})
    tk.get("ge3", "Edit"); tk.call("cur", E_EDIT, "GetText", inp={"self": "@ge3.Edit"}); tk.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@cur.ReturnValue"})
    tk.get("gla2", "Last"); tk.call("ls", K_STR, "Conv_IntToString", inp={"InInt": "@gla2.Last"}); tk.call("fne", K_STR, "NotEqual_StrStr", inp={"A": "@cs.ReturnValue", "B": "@ls.ReturnValue"}); tk.branch("bfn", "@fne.ReturnValue")
    tk.call("lt", K_TXT, "Conv_StringToText", inp={"InString": "@ls.ReturnValue"}); tk.get("ge4", "Edit"); tk.call("fst", E_EDIT, "SetText", inp={"self": "@ge4.Edit", "InText": "@lt.ReturnValue"})
    tk.chain("entry", "bf", "btn", "tsl", "tlv", "tss", "tms"); tk.chain("bf:else", "bsn", "ssl", "ssv", "sms", "bfn"); tk.chain("bsn:else", "bfn"); tk.chain("bfn", "fst")
    # keys: Esc and Enter always stay here (an Esc that reached the game would open its pause menu); typed keys while the field has focus
    def keys(up):
        k = G(); k.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
        k.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); k.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"})
        k.get("ge", "Edit"); k.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"})
        k.call("o1", K_MATH, "BooleanOR", inp={"A": "@esc.ReturnValue", "B": "@ent.ReturnValue"}); k.call("o2", K_MATH, "BooleanOR", inp={"A": "@o1.ReturnValue", "B": "@hf.ReturnValue"}); k.branch("b", "@o2.ReturnValue")
        k.call("h", K_WBL, "Handled"); k.link("h.ReturnValue", "return.ReturnValue")
        k.n("r2", "return_new"); k.call("u", K_WBL, "Unhandled"); k.link("u.ReturnValue", "r2.ReturnValue")
        if not up:
            k.chain("entry", "b", "return"); k.chain("b:else", "r2"); return k
        k.branch("be", "@ent.ReturnValue"); k.get("gm", "Manager"); k.get("gf", "First"); k.call("ma", MGR, "On Menu Action", inp={"self": "@gm.Manager", "name": "@gf.First"})
        k.branch("bx", "@esc.ReturnValue"); k.get("gm2", "Manager"); k.call("cm", MGR, "Close Menu", inp={"self": "@gm2.Manager"})
        k.chain("entry", "b", "be", "ma", "return"); k.chain("be:else", "bx", "cm", "return"); k.chain("bx:else", "return"); k.chain("b:else", "r2"); return k
    c = G(); ctail = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ctail)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ctail.append("sbc")
    theme_edit(c, "Edit", ctail, bg="ColInput"); c.chain(*ctail)
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")   # a click beside slider / field stays in the menu
    return blueprint(W_MAMOUNT, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Lo", "int"), var("Hi", "int"), var("FMax", "int"), var("Last", "int"), var("LastV", "float"), var("First", "name")],
                     functions=[fn("Init", [param("caption", "text"), param("lo", "int"), param("hi", "int"), param("start", "int"), param("fmax", "int"), param("first", "name")], graph=g), compute_fn(c),
                                fn("Tick", override=True, graph=tk), fn("OnKeyDown", override=True, graph=keys(False)), fn("OnKeyUp", override=True, graph=keys(True)),
                                fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree)


def w_context_menu():
    # Rows in a ScrollBox under a SizeBox: Place At caps the height at the viewport's, a menu taller than the screen scrolls (2026-11-09:
    # the drawer submenu with many drawers ran off the bottom)
    tree = roundbox("Frame", COL_CHIP_FRAME, 1, children=[roundbox("Bg", "(R=0.05,G=0.05,B=0.06,A=0.98)", 3, children=[
        w(U_SIZE, "RowsBox", children=[w(U_SCROLL, "RowsScroll", children=[w(U_VBOX, "Rows")])])])])
    scrolls = bar_styles(tree)
    c = G(); c.get("g", "Rows"); c.call("cl", U_PANELW, "ClearChildren", inp={"self": "@g.Rows"}); c.chain("entry", "cl")
    a = G(); a.get("g", "Rows"); a.call("ad", U_VBOX, "AddChildToVerticalBox", inp={"self": "@g.Rows", "Content": "@entry.widget"}); a.chain("entry", "ad")
    cc = G(); tail = ["entry"]; brush(cc, "sf", "Frame", mcol(cc, "cf", "ColChipFrame"), tail); brush(cc, "sb", "Bg", mcol(cc, "cb", "ColMenuBg"), tail)
    for k in scrolls:
        cc.get("tsw" + k, k); cc.get("tsm" + k, "Manager"); cc.call("ts" + k, MGR, "Theme Scroll Box", inp={"self": "@tsm%s.Manager" % k, "box": "@tsw%s.%s" % (k, k)}); tail.append("ts" + k)
    cc.chain(*tail)
    # Place At: at `pos` (viewport-local, as GetMousePositionOnViewport gives it), pushed back inside the viewport when the menu would
    # stick out right / below (desired size after a layout prepass; viewport size in the same local units, not pixels). First the rows'
    # height is capped at the viewport's less the frame, so a long menu scrolls instead of running off the screen
    pl = G(); pl.self_("me"); pl.call("fl", E_WIDGET, "ForceLayoutPrepass", inp={"self": "@me.self"}); pl.call("ds", E_WIDGET, "GetDesiredSize", inp={"self": "@me.self"})
    pl.call("bd", K_MATH, "BreakVector2D", inp={"InVec": "@ds.ReturnValue"}); pl.call("vg", "/Script/UMG.WidgetLayoutLibrary", "GetViewportWidgetGeometry")
    pl.call("vs", "/Script/UMG.SlateBlueprintLibrary", "GetLocalSize", inp={"Geometry": "@vg.ReturnValue"}); pl.call("bv", K_MATH, "BreakVector2D", inp={"InVec": "@vs.ReturnValue"})
    pl.call("mh", K_MATH, "Subtract_FloatFloat", inp={"A": "@bv.Y", "B": "16.0"}); pl.call("mh0", K_MATH, "FMax", inp={"A": "@mh.ReturnValue", "B": "100.0"})
    pl.get("grb", "RowsBox"); pl.call("smh", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@grb.RowsBox", "InMaxDesiredHeight": "@mh0.ReturnValue"})
    pl.call("bp", K_MATH, "BreakVector2D", inp={"InVec": "@entry.pos"})
    for ax in ("X", "Y"):
        pl.call("rm" + ax, K_MATH, "Subtract_FloatFloat", inp={"A": "@bv.%s" % ax, "B": "@bd.%s" % ax}); pl.call("mx" + ax, K_MATH, "FMax", inp={"A": "@rm%s.ReturnValue" % ax, "B": "0"})
        pl.call("c" + ax, K_MATH, "FClamp", inp={"Value": "@bp.%s" % ax, "Min": "0", "Max": "@mx%s.ReturnValue" % ax})
    pl.call("np", K_MATH, "MakeVector2D", inp={"X": "@cX.ReturnValue", "Y": "@cY.ReturnValue"})
    pl.call("sp", E_USERWIDGET, "SetPositionInViewport", inp={"self": "@me.self", "Position": "@np.ReturnValue", "bRemoveDPIScale": "false"})
    pl.chain("entry", "vg", "smh", "fl", "sp")
    return blueprint(W_MENU, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Clear Rows", graph=c), fn("Add Row", [param("widget", "object:" + E_WIDGET)], graph=a), compute_fn(cc),
                                fn("Place At", [param("pos", "struct:/Script/CoreUObject.Vector2D")], graph=pl)], widget_tree=tree)


# ---------------- W_ColorSwatch (options: caption + colour box; click -> Manager.Open Theme Color(key)) ----------------
W_SWATCH = M + "/W_ColorSwatch"


def w_color_swatch():
    tree = roundbox("Bg", COL_CHIP, 0, props={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(8), sz(8), sz(8), sz(8))}, children=[w(U_HBOX, "HB", children=[
        sizebox("LblBox", 170, 24, [text("Label", "Colour", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Center"}),
        sizebox("SwBox", 60, 24, [roundbox("Frame", COL_FRAME, 1, children=[roundbox("Fill", "(R=1,G=1,B=1,A=1)", 0, None)])], slot={"VerticalAlignment": "VAlign_Center"})])])
    hv, hf, eg = hover_parts(W_SWATCH, "Frame", "Bg")
    g = G(); g.set("sk", "Key", inp={"Key": "@entry.key"}); g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"}); g.chain("entry", "sk", "st", "cc", "ap")
    c = G(); tail = ["entry"]; set_colors(c, "Frame", mcol(c, "cf", "ColFrame"), mcol(c, "cfh", "ColFrameHover"), tail)
    set_colors(c, "Fill", mcol(c, "cch", "ColChip"), mcol(c, "cchh", "ColChipHover"), tail)   # "Fill" of the hover mechanics = the entry background (Bg)
    c.get("gm", "Manager"); c.get("gk", "Key"); c.call("tc", MGR, "Theme Color", inp={"self": "@gm.Manager", "key": "@gk.Key"}); tail.append("tc")
    brush(c, "sfl", "Fill", "@tc.color", tail); text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), tail); c.chain(*tail)
    md = G(); md.get("gm0", "Manager"); md.self_("me0"); md.n("slb", "set", var="LastButton", cls=MGR, inp={"self": "@gm0.Manager", "LastButton": "@me0.self"})
    md.get("gm", "Manager"); md.get("gk", "Key"); md.call("oc", MGR, "Open Theme Color", inp={"self": "@gm.Manager", "key": "@gk.Key"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "slb", "oc", "return")
    return blueprint(W_SWATCH, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Key", "name")] + hv,
                     functions=[fn("Init", [param("key", "name"), param("caption", "text")], graph=g), compute_fn(c), refresh_fn(), fn("OnMouseButtonDown", override=True, graph=md)] + hf,
                     event_graph=eg, widget_tree=tree, defaults=HAND)


# ---------------- W_HexBar (beside the game's palette: the colour as #RRGGBB, copy / paste between pieces) ----------------
# The palette (PaletteUI) is the game's, a window in the middle of the screen; the bar is a viewport widget of its own above
# it, right-aligned under the window (Manager.Place Hex Bar on every tick). While the field has no focus it follows the palette live; Enter or
# leaving the field puts a valid code into the palette (Manager.Hex Commit), anything else falls back to the current colour.
# Ctrl+C / Ctrl+V work in the field itself; "Remember" / "Use" keep a colour inside AltUI across palettes (named so because
# they do not touch the clipboard - "Copy" would promise that).
W_HEX = M + "/W_HexBar"
HEX_EDIT_W = 110   # x SC


def w_hex_bar():
    tree = roundbox("Frame", COL_CHIP_FRAME, 1, children=[roundbox("Bg", "(R=0.05,G=0.05,B=0.06,A=0.98)", sz(6), children=[w(U_VBOX, "VB", children=[
        w(U_SIZE, "EditBox", props={"bOverride_WidthOverride": True, "WidthOverride": sz(HEX_EDIT_W)}, children=[
            w(E_EDIT, "Edit", props={"HintText": "#RRGGBB", "SelectAllTextWhenFocused": True, "ClearKeyboardFocusOnCommit": False, "WidgetStyle": EDIT_STYLE})]),
        w(U_HBOX, "Links", slot={"Padding": "(Left=%d,Top=%d,Right=0,Bottom=0)" % (sz(2), sz(5))}, children=[
            text("LinkCopy", "Remember", 12, COL_LINK, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(14)}),
            text("LinkPaste", "Use", 12, COL_LINK)])])])])
    g = G(); g.set("se", "Editing", inp={"Editing": "false"})
    g.get("gc", "LinkCopy"); g.call("stc", E_TEXT, "SetText", inp={"self": "@gc.LinkCopy", "InText": mt(g, "tc", "Hex_Copy")})
    g.get("gp", "LinkPaste"); g.call("stp", E_TEXT, "SetText", inp={"self": "@gp.LinkPaste", "InText": mt(g, "tp", "Hex_Paste")})
    tail = ["entry", "se", "stc", "stp"]; brush(g, "sf", "Frame", mcol(g, "cf", "ColChipFrame"), tail); brush(g, "sb", "Bg", mcol(g, "cb", "ColMenuBg"), tail)
    theme_edit(g, "Edit", tail, bg="ColInput"); g.chain(*tail)
    # Commit: the field -> Manager.Hex Commit (an invalid code changes nothing; the next Tick shows the current colour again)
    cm = G(); cm.set("se", "Editing", inp={"Editing": "false"}); cm.get("ge", "Edit"); cm.call("gt", E_EDIT, "GetText", inp={"self": "@ge.Edit"})
    cm.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"}); cm.get("gm", "Manager"); cm.call("hc", MGR, "Hex Commit", inp={"self": "@gm.Manager", "s": "@t2s.ReturnValue"})
    cm.chain("entry", "se", "hc")
    # Tick: focus gained -> Editing; focus lost while editing -> Commit; without focus the field shows the palette's colour;
    # link colours (hover; "Paste" dim while AltUI holds no colour)
    tk = G(); tk.get("ged", "Editing"); tk.get("ge", "Edit"); tk.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"})
    tk.call("nf", K_MATH, "Not_PreBool", inp={"A": "@hf.ReturnValue"}); tk.call("ne", K_MATH, "Not_PreBool", inp={"A": "@ged.Editing"})
    tk.call("lost", K_MATH, "BooleanAND", inp={"A": "@ged.Editing", "B": "@nf.ReturnValue"}); tk.call("got", K_MATH, "BooleanAND", inp={"A": "@ne.ReturnValue", "B": "@hf.ReturnValue"})
    tk.branch("bl", "@lost.ReturnValue"); tk.branch("bg", "@got.ReturnValue"); tk.n("cm", "call_self", function="Commit"); tk.set("sed", "Editing", inp={"Editing": "true"})
    tk.get("ge2", "Edit"); tk.call("hf2", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge2.Edit"}); tk.branch("bf", "@hf2.ReturnValue")
    tk.get("gm", "Manager"); tk.call("ch", MGR, "Color Hex", inp={"self": "@gm.Manager"})
    tk.get("ge3", "Edit"); tk.call("cur", E_EDIT, "GetText", inp={"self": "@ge3.Edit"}); tk.call("cs", K_TXT, "Conv_TextToString", inp={"InText": "@cur.ReturnValue"})
    tk.call("neq", K_STR, "NotEqual_StrStr", inp={"A": "@cs.ReturnValue", "B": "@ch.s"}); tk.branch("bn", "@neq.ReturnValue")
    tk.call("ht", K_TXT, "Conv_StringToText", inp={"InString": "@ch.s"}); tk.get("ge4", "Edit"); tk.call("st", E_EDIT, "SetText", inp={"self": "@ge4.Edit", "InText": "@ht.ReturnValue"})
    ttail = []
    tk.get("ghc", "LinkCopy"); tk.call("ihc", E_WIDGET, "IsHovered", inp={"self": "@ghc.LinkCopy"})
    tk.call("lcc", K_MATH, "SelectColor", inp={"A": mcol(tk, "cthc", "ColText"), "B": mcol(tk, "clc", "ColLink"), "bPickA": "@ihc.ReturnValue"}); text_color(tk, "scc", "LinkCopy", "@lcc.ReturnValue", ttail)
    tk.get("ghp", "LinkPaste"); tk.call("ihp", E_WIDGET, "IsHovered", inp={"self": "@ghp.LinkPaste"}); tk.get("gm2", "Manager"); tk.call("hcl", MGR, "Has Color Clip", inp={"self": "@gm2.Manager"})
    tk.call("lcp", K_MATH, "SelectColor", inp={"A": mcol(tk, "cthp", "ColText"), "B": mcol(tk, "clp", "ColLink"), "bPickA": "@ihp.ReturnValue"})
    tk.call("lcp2", K_MATH, "SelectColor", inp={"A": "@lcp.ReturnValue", "B": mcol(tk, "ctd", "ColTextDim"), "bPickA": "@hcl.yes"}); text_color(tk, "scp", "LinkPaste", "@lcp2.ReturnValue", ttail)
    tk.get("gmp", "Manager"); tk.call("plc", MGR, "Place Hex Bar", inp={"self": "@gmp.Manager"})   # the palette window moves with nothing we know of: follow it
    tk.chain("entry", "plc", "bl", "cm", "bf"); tk.chain("bl:else", "bg", "sed", "bf"); tk.chain("bg:else", "bf")
    tk.chain("bf:else", "bn", "st", ttail[0]); tk.chain("bf", ttail[0]); tk.chain("bn:else", ttail[0]); tk.chain(*ttail)
    # keys while the field has focus: all handled here (the game must not see typing); Enter -> Commit, Esc -> back to the
    # palette's colour; both return the focus to the panel, whose Esc closes the palette (Focus Color Keys)
    ku = G(); ku.get("ge", "Edit"); ku.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"}); ku.branch("b", "@hf.ReturnValue")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.n("cm", "call_self", function="Commit"); ku.set("sne", "Editing", inp={"Editing": "false"})
    ku.get("gm", "Manager"); ku.call("fp", MGR, "Focus Color Keys", inp={"self": "@gm.Manager"})
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "b", "ben", "cm", "fp", "return"); ku.chain("ben:else", "bes", "sne", "fp"); ku.chain("bes:else", "return"); ku.chain("b:else", "r2")
    kd = G(); kd.get("ge", "Edit"); kd.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"}); kd.branch("b", "@hf.ReturnValue")
    kd.call("h", K_WBL, "Handled"); kd.link("h.ReturnValue", "return.ReturnValue")
    kd.n("r2", "return_new"); kd.call("u", K_WBL, "Unhandled"); kd.link("u.ReturnValue", "r2.ReturnValue"); kd.chain("entry", "b", "return"); kd.chain("b:else", "r2")
    # click: Copy -> Manager.Color Clip Copy, Paste -> Color Clip Paste; anywhere else on the bar: into the field. Always handled,
    # so nothing reaches the palette below
    md = G(); md.get("glc", "LinkCopy"); md.call("hc", E_WIDGET, "IsHovered", inp={"self": "@glc.LinkCopy"}); md.branch("bc", "@hc.ReturnValue")
    md.get("gm", "Manager"); md.call("cc", MGR, "Color Clip Copy", inp={"self": "@gm.Manager"})
    md.get("glp", "LinkPaste"); md.call("hp", E_WIDGET, "IsHovered", inp={"self": "@glp.LinkPaste"}); md.branch("bp", "@hp.ReturnValue")
    md.get("gm2", "Manager"); md.call("cp", MGR, "Color Clip Paste", inp={"self": "@gm2.Manager"})
    md.get("ge", "Edit"); md.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge.Edit"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue")
    md.get("gec", "Edit"); md.call("kfc", E_WIDGET, "SetKeyboardFocus", inp={"self": "@gec.Edit"})   # Copy also selects the code: Ctrl+C puts it on the clipboard (Blueprint has no clipboard node)
    md.chain("entry", "bc", "cc", "kfc", "return"); md.chain("bc:else", "bp", "cp", "return"); md.chain("bp:else", "kf", "return")
    return blueprint(W_HEX, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Editing", "bool")],
                     functions=[fn("Init", graph=g), fn("Commit", graph=cm), fn("Tick", override=True, graph=tk), fn("OnKeyUp", override=True, graph=ku), fn("OnKeyDown", override=True, graph=kd),
                                fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree, defaults=HAND)


# ---------------- W_NameRow (Manage tab: fixed columns - name (icon, indent) · editable display name (+ search / like pak / like g links in the Mods category) · identifiers · content link) ----------------
EDIT_STYLE = "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0.1,G=0.1,B=0.12,A=1)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(11), sz(6), sz(3), sz(6), sz(3))
ROW_PAD = 10                  # inner left/right padding of the row
FILL1 = {"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"}   # the three text columns share the width equally (the panel can be half the screen)


def w_name_row():
    tree = w(U_VBOX, "Outer", children=[
        w(U_SIZE, "Gap", props={"bOverride_HeightOverride": True, "HeightOverride": 0}),
        roundbox("Frame", COL_FRAME, 1, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}, children=[roundbox("Fill", COL_FILL, 4, [
            w(U_HBOX, "Line", children=[
                w(U_HBOX, "NameHB", slot=FILL1, children=[
                    w(U_SIZE, "Indent", props={"bOverride_WidthOverride": True, "WidthOverride": sz(ROW_PAD)}, slot={"VerticalAlignment": "VAlign_Center"}),
                    fit_image("Icon", 78, 78, hidden=True, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("Label", "", 12, WHITE, wrap=True, break_all=True, slot=dict(FILL1, Padding="(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)))]),
                w(U_VBOX, "EditCol", slot=dict(FILL1, Padding="(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)), children=[
                    w(E_EDIT, "Edit", props={"HintText": "display name", "ClearKeyboardFocusOnCommit": False, "WidgetStyle": EDIT_STYLE}),
                    w(U_HBOX, "Links", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=%d,Top=%d,Right=0,Bottom=0)" % (sz(6), sz(3))}, children=[   # Mods category only: search · like pak
                        text("LinkSearch", "search", 11, COL_LINK, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(14)}),
                        text("LinkLike", "like pak", 11, COL_LINK)])]),   # "like pak" (mod) / "like g" (group): the identifier as display name
                text("Revert", "\u21ba", 14, COL_LINK, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(12)}),
                w(U_VBOX, "OriginCol", slot=dict(FILL1, Padding="(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)), children=[
                    text("Origin", "", 10, GREY, wrap=True, break_all=True),
                    text("PakLink", "", 10, COL_LINK, wrap=True, break_all=True, props_extra={"Visibility": "Collapsed"}),   # "pak: <mod>" -> Manager.Open Mod Content
                    text("Rest", "", 10, GREY, wrap=True, break_all=True, props_extra={"Visibility": "Collapsed"})]),
                text("Content", "View content", 11, COL_LINK, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(ROW_PAD)}),
            ])])])])
    hv, hf, eg = hover_parts(W_NAMEROW, "Frame", "Fill")
    g = G(); tail = ["entry"]
    for v, pin in (("Kind", "kind"), ("Row", "row"), ("Default", "default")):
        g.set("s" + v, v, inp={v: "@entry." + pin}); tail.append("s" + v)
    g.set("sed", "Editing", inp={"Editing": "false"}); tail.append("sed")
    # label: "Mod: <default>" / "Group: <default>" in the Mods category, the default name elsewhere
    g.call("ism", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "mod"}); g.call("isg", K_MATH, "EqualEqual_NameName", inp={"A": "@entry.kind", "B": "group"})
    g.call("pm", K_STR, "Concat_StrStr", inp={"A": mts(g, "km", "Lbl_KindMod"), "B": ": "}); g.call("pg", K_STR, "Concat_StrStr", inp={"A": mts(g, "kg", "Lbl_KindGroup"), "B": ": "})
    g.call("p1", K_MATH, "SelectString", inp={"A": "@pg.ReturnValue", "B": "", "bPickA": "@isg.ReturnValue"}); g.call("p2", K_MATH, "SelectString", inp={"A": "@pm.ReturnValue", "B": "@p1.ReturnValue", "bPickA": "@ism.ReturnValue"})
    g.call("lab", K_STR, "Concat_StrStr", inp={"A": "@p2.ReturnValue", "B": "@entry.default"})
    g.call("dt", K_TXT, "Conv_StringToText", inp={"InString": "@lab.ReturnValue"}); g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@dt.ReturnValue"}); tail.append("stl")
    g.get("ge", "Edit"); g.call("sh", E_EDIT, "SetHintText", inp={"self": "@ge.Edit", "InText": mt(g, "hn", "Hint_Name")}); tail.append("sh")
    g.get("go", "Origin"); g.call("sto", E_TEXT, "SetText", inp={"self": "@go.Origin", "InText": "@entry.origin"}); tail.append("sto")
    g.set("smod", "Mod", inp={"Mod": "@entry.mod"}); tail.append("smod")
    # pak link line (pieces from a mod): "pak: <mod>"; rest line (group / makeup type) when not empty
    g.call("hasm", K_MATH, "NotEqual_NameName", inp={"A": "@entry.mod", "B": "None"}); g.branch("bpm", "@hasm.ReturnValue")
    g.call("mds", K_STR, "Conv_NameToString", inp={"InName": "@entry.mod"}); g.call("pkt", K_STR, "Concat_StrStr", inp={"A": mts(g, "tpk", "Tip_Pak"), "B": "@mds.ReturnValue"}); g.call("pktt", K_TXT, "Conv_StringToText", inp={"InString": "@pkt.ReturnValue"})
    g.get("gpl", "PakLink"); g.call("stpl", E_TEXT, "SetText", inp={"self": "@gpl.PakLink", "InText": "@pktt.ReturnValue"})
    g.get("gpl2", "PakLink"); g.call("splv", E_WIDGET, "SetVisibility", inp={"self": "@gpl2.PakLink", "InVisibility": "Visible"})
    g.get("gpl3", "PakLink"); g.call("splc", E_WIDGET, "SetVisibility", inp={"self": "@gpl3.PakLink", "InVisibility": "Collapsed"})
    g.call("rem", K_TXT, "TextIsEmpty", inp={"InText": "@entry.rest"}); g.branch("bre", "@rem.ReturnValue")
    g.get("grs", "Rest"); g.call("srsc", E_WIDGET, "SetVisibility", inp={"self": "@grs.Rest", "InVisibility": "Collapsed"})
    g.get("grs2", "Rest"); g.call("strs", E_TEXT, "SetText", inp={"self": "@grs2.Rest", "InText": "@entry.rest"}); g.get("grs3", "Rest"); g.call("srsv", E_WIDGET, "SetVisibility", inp={"self": "@grs3.Rest", "InVisibility": "Visible"})
    g.chain("bpm", "stpl", "splv", "bre"); g.chain("bpm:else", "splc", "bre"); g.chain("bre", "srsc"); g.chain("bre:else", "strs", "srsv")
    tail += ["bpm"]; tail_join = ["srsc", "srsv"]
    g.get("gc", "Content"); g.call("stc", E_TEXT, "SetText", inp={"self": "@gc.Content", "InText": mt(g, "ct", "Btn_ModContent")})
    g.chain(*tail); [g.chain(j, "stc") for j in tail_join]; tail = ["stc"]
    g.get("gls", "LinkSearch"); g.call("stls", E_TEXT, "SetText", inp={"self": "@gls.LinkSearch", "InText": mt(g, "tsn", "Btn_SearchName")}); tail.append("stls")
    g.call("lks", K_MATH, "SelectString", inp={"A": mts(g, "tlp", "Btn_LikePak"), "B": mts(g, "tlg", "Btn_LikeGroup"), "bPickA": "@ism.ReturnValue"}); g.call("lkt", K_TXT, "Conv_StringToText", inp={"InString": "@lks.ReturnValue"})
    g.get("glp", "LinkLike"); g.call("stlp", E_TEXT, "SetText", inp={"self": "@glp.LinkLike", "InText": "@lkt.ReturnValue"}); tail.append("stlp")
    # links only in the Mods category (mod + group rows): 'search' and 'like pak' / 'like g'
    g.call("mg", K_MATH, "BooleanOR", inp={"A": "@ism.ReturnValue", "B": "@isg.ReturnValue"}); g.branch("bl", "@mg.ReturnValue")
    g.get("glk", "Links"); g.call("slv", E_WIDGET, "SetVisibility", inp={"self": "@glk.Links", "InVisibility": "Visible"})
    g.get("glk2", "Links"); g.call("slc", E_WIDGET, "SetVisibility", inp={"self": "@glk2.Links", "InVisibility": "Collapsed"})
    g.call("gop", E_USERWIDGET, "GetOwningPlayer"); g.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); g.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    g.get("gmt", "Manager"); g.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    g.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": mt(g, "rt", "Tip_Revert")}); g.get("gr", "Revert"); g.call("str", E_WIDGET, "SetToolTip", inp={"self": "@gr.Revert", "Widget": "@ctc.AsW_Tooltip"})
    tail += ["ctt", "stm", "tti", "str"]
    # indent (group rows) inside the name column; gap above a mod header that follows other rows
    g.call("sel", K_MATH, "SelectInt", inp={"A": str(sz(ROW_PAD + 24)), "B": str(sz(ROW_PAD)), "bPickA": "@entry.indent"}); g.call("self", K_MATH, "Conv_IntToFloat", inp={"InInt": "@sel.ReturnValue"})
    g.get("gi", "Indent"); g.call("swo", U_SIZE, "SetWidthOverride", inp={"self": "@gi.Indent", "InWidthOverride": "@self.ReturnValue"}); tail.append("swo")
    g.call("gsel", K_MATH, "SelectInt", inp={"A": str(sz(12)), "B": "0", "bPickA": "@entry.gap"}); g.call("gself", K_MATH, "Conv_IntToFloat", inp={"InInt": "@gsel.ReturnValue"})
    g.get("gg", "Gap"); g.call("sho", U_SIZE, "SetHeightOverride", inp={"self": "@gg.Gap", "InHeightOverride": "@gself.ReturnValue"}); tail.append("sho")
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.branch("bi", "@iv.ReturnValue"); tail.append("bi")
    g.get("gic", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gic.Icon", "Texture": "@entry.icon", "bMatchSize": "true"})
    g.get("gic2", "Icon"); g.call("siv0", E_WIDGET, "SetVisibility", inp={"self": "@gic2.Icon", "InVisibility": "Visible"})   # fit_image(hidden=True) starts the image itself hidden
    g.get("gib", "IconBox"); g.call("siv", E_WIDGET, "SetVisibility", inp={"self": "@gib.IconBox", "InVisibility": "Visible"})
    g.get("gib2", "IconBox"); g.call("sic", E_WIDGET, "SetVisibility", inp={"self": "@gib2.IconBox", "InVisibility": "Collapsed"})
    g.branch("bc", "@entry.content")
    g.get("gc2", "Content"); g.call("scv", E_WIDGET, "SetVisibility", inp={"self": "@gc2.Content", "InVisibility": "Visible"})
    g.get("gc3", "Content"); g.call("scc", E_WIDGET, "SetVisibility", inp={"self": "@gc3.Content", "InVisibility": "Hidden"})   # keeps its width: G: rows line up with PAK: rows
    g.get("gc4", "Content"); g.call("sccc", E_WIDGET, "SetVisibility", inp={"self": "@gc4.Content", "InVisibility": "Collapsed"})   # no link in the whole category: the identifiers take the width
    g.branch("bcs", "@entry.content space")
    g.n("sc", "call_self", function="Show Custom", inp={"custom": "@entry.custom"})
    g.n("cc", "call_self", function="Compute Colors"); g.n("ap", "call_self", function="Apply Colors", inp={"hover": "false"})
    g.chain(*tail, "sb", "siv0", "siv", "bl"); g.chain("bi:else", "sic", "bl"); g.chain("bl", "slv", "bc"); g.chain("bl:else", "slc", "bc")
    g.chain("bc", "scv", "sc"); g.chain("bc:else", "bcs", "scc", "sc"); g.chain("bcs:else", "sccc", "sc"); g.chain("sc", "cc", "ap")
    # Set Name Warning(tip): the default name is not certain (another group / mod shows the same one, Manager.Name Dupe Tip): " (?)"
    # behind it and the tip on hover
    nw = G(); nw.get("gl", "Label"); nw.call("gt", E_TEXT, "GetText", inp={"self": "@gl.Label"}); nw.call("gts", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    nw.call("cat", K_STR, "Concat_StrStr", inp={"A": "@gts.ReturnValue", "B": " (?)"}); nw.call("ctx", K_TXT, "Conv_StringToText", inp={"InString": "@cat.ReturnValue"})
    nw.get("gl2", "Label"); nw.call("st", E_TEXT, "SetText", inp={"self": "@gl2.Label", "InText": "@ctx.ReturnValue"})
    nw.call("gop", E_USERWIDGET, "GetOwningPlayer"); nw.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); nw.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    nw.get("gmt", "Manager"); nw.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    nw.call("tt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.tip"}); nw.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@tt.ReturnValue"})
    nw.get("gl3", "Label"); nw.call("stt", E_WIDGET, "SetToolTip", inp={"self": "@gl3.Label", "Widget": "@ctc.AsW_Tooltip"})
    nw.get("gl4", "Label"); nw.call("vis", E_WIDGET, "SetVisibility", inp={"self": "@gl4.Label", "InVisibility": "Visible"})   # hit-testable for the tooltip
    nw.chain("entry", "st", "ctt", "stm", "tti", "stt", "vis")
    init = fn("Init", [param("kind", "name"), param("row", "name"), param("default", "string"), param("custom", "string"), param("origin", "text"), param("icon", "object:" + E_TEX2D),
                       param("indent", "bool"), param("content", "bool"), param("gap", "bool"), param("mod", "name"), param("rest", "text"), param("content space", "bool")], graph=g)
    # Show Custom(custom): the field shows the name in effect (custom, else the default); the revert link only when a custom name is stored
    sc = G(); sc.call("em", K_STR, "IsEmpty", inp={"InString": "@entry.custom"}); sc.get("gd", "Default")
    sc.call("shown", K_MATH, "SelectString", inp={"A": "@gd.Default", "B": "@entry.custom", "bPickA": "@em.ReturnValue"}); sc.call("ct", K_TXT, "Conv_StringToText", inp={"InString": "@shown.ReturnValue"})
    sc.get("ge", "Edit"); sc.call("st", E_EDIT, "SetText", inp={"self": "@ge.Edit", "InText": "@ct.ReturnValue"}); sc.branch("b", "@em.ReturnValue")
    sc.get("gr", "Revert"); sc.call("hr", E_WIDGET, "SetVisibility", inp={"self": "@gr.Revert", "InVisibility": "Hidden"})
    sc.get("gr2", "Revert"); sc.call("vr", E_WIDGET, "SetVisibility", inp={"self": "@gr2.Revert", "InVisibility": "Visible"})
    sc.chain("entry", "st", "b", "hr"); sc.chain("b:else", "vr")
    # Commit: text field -> Manager.Set Custom Name (a text equal to the default stores nothing), then show what is stored
    cm = G(); cm.set("se", "Editing", inp={"Editing": "false"})
    cm.get("ge", "Edit"); cm.call("gt", E_EDIT, "GetText", inp={"self": "@ge.Edit"}); cm.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    cm.call("tr", K_STR, "Trim", inp={"SourceString": "@t2s.ReturnValue"}); cm.call("tr2", K_STR, "TrimTrailing", inp={"SourceString": "@tr.ReturnValue"})
    cm.get("gd", "Default"); cm.call("same", K_STR, "EqualEqual_StrStr", inp={"A": "@tr2.ReturnValue", "B": "@gd.Default"})
    cm.call("val", K_MATH, "SelectString", inp={"A": "", "B": "@tr2.ReturnValue", "bPickA": "@same.ReturnValue"})
    cm.get("gm", "Manager"); cm.get("gk", "Kind"); cm.get("gr", "Row"); cm.call("sn", MGR, "Set Custom Name", inp={"self": "@gm.Manager", "kind": "@gk.Kind", "row": "@gr.Row", "name": "@val.ReturnValue"})
    cm.get("gm2", "Manager"); cm.get("gk2", "Kind"); cm.get("gr2", "Row"); cm.call("cn", MGR, "Custom Name", inp={"self": "@gm2.Manager", "kind": "@gk2.Kind", "row": "@gr2.Row"})
    cm.n("sc", "call_self", function="Show Custom", inp={"custom": "@cn.name"})
    cm.get("gm3", "Manager"); cm.call("rr", MGR, "Refresh Manage Rows", inp={"self": "@gm3.Manager"}); cm.chain("entry", "se", "sn", "sc", "rr")   # other rows showing this name
    # Cancel: back to the stored name
    ca = G(); ca.set("se", "Editing", inp={"Editing": "false"})
    ca.get("gm", "Manager"); ca.get("gk", "Kind"); ca.get("gr", "Row"); ca.call("cn", MGR, "Custom Name", inp={"self": "@gm.Manager", "kind": "@gk.Kind", "row": "@gr.Row"})
    ca.n("sc", "call_self", function="Show Custom", inp={"custom": "@cn.name"}); ca.chain("entry", "se", "sc")
    # Refresh (Manager.Refresh Manage Rows after a name change elsewhere): new identifiers + stored name, never while this row is being edited
    rf = G(); rf.get("ged", "Editing"); rf.branch("be", "@ged.Editing")
    rf.get("go", "Origin"); rf.call("sto", E_TEXT, "SetText", inp={"self": "@go.Origin", "InText": "@entry.origin"})
    rf.n("sc", "call_self", function="Show Custom", inp={"custom": "@entry.custom"}); rf.chain("entry", "be"); rf.chain("be:else", "sto", "sc")
    # Focus Edit: keyboard focus into the text field (Tab navigation, see OnKeyDown)
    fe = G(); fe.get("ge", "Edit"); fe.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge.Edit"}); fe.chain("entry", "kf")
    # OnKeyDown: Tab / Shift+Tab while editing -> Manager.Focus Name Row(self, backwards) (the panel swallows every other key-down anyway)
    kd = G(); kd.get("ged", "Editing"); kd.branch("be", "@ged.Editing")
    kd.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"}); kd.call("tab", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Tab"}); kd.branch("bt", "@tab.ReturnValue")
    kd.call("sh", K_IN, "InputEvent_IsShiftDown", inp={"Input": "@entry.InKeyEvent"})
    kd.get("gm", "Manager"); kd.self_("me"); kd.call("fn", MGR, "Focus Name Row", inp={"self": "@gm.Manager", "row": "@me.self", "backwards": "@sh.ReturnValue"})
    kd.call("h", K_WBL, "Handled"); kd.link("h.ReturnValue", "return.ReturnValue")
    kd.n("r2", "return_new"); kd.call("u", K_WBL, "Unhandled"); kd.link("u.ReturnValue", "r2.ReturnValue")
    kd.chain("entry", "be", "bt", "fn", "return"); kd.chain("bt:else", "r2"); kd.chain("be:else", "r2")
    # OnKeyUp while editing: Enter -> Commit, Escape -> Cancel (Handled); otherwise Unhandled
    ku = G(); ku.get("ged", "Editing"); ku.branch("be", "@ged.Editing")
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("ent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.branch("ben", "@ent.ReturnValue")
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("bes", "@esc.ReturnValue")
    ku.call("tab", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Tab"}); ku.branch("btb", "@tab.ReturnValue")   # Tab moved the focus on key-down: swallow the key-up
    ku.n("cm", "call_self", function="Commit"); ku.n("ca", "call_self", function="Cancel")
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.chain("entry", "be", "ben", "cm", "return"); ku.chain("ben:else", "bes", "ca", "return"); ku.chain("bes:else", "btb", "return"); ku.chain("btb:else", "return"); ku.chain("be:else", "r2")
    # Tick: focus gained -> Editing; focus lost while editing -> Commit; hover colours of the two links
    tk = G(); tk.get("ged", "Editing"); tk.get("ge", "Edit"); tk.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"})
    tk.branch("editing", "@ged.Editing"); tk.branch("focus", "@hf.ReturnValue")
    tk.n("cm", "call_self", function="Commit"); tk.set("se", "Editing", inp={"Editing": "true"})
    tk.branch("already", "@ged.Editing")
    ttail = []
    for wn in ("Content", "Revert", "LinkSearch", "LinkLike", "PakLink"):
        tk.get("gh" + wn, wn); tk.call("ih" + wn, E_WIDGET, "IsHovered", inp={"self": "@gh%s.%s" % (wn, wn)})
        tk.call("lc" + wn, K_MATH, "SelectColor", inp={"A": mcol(tk, "clh" + wn, "ColText"), "B": mcol(tk, "cl" + wn, "ColLink"), "bPickA": "@ih%s.ReturnValue" % wn})   # ColLinkHover is a fill colour (alpha 0.1)
        text_color(tk, "sc" + wn, wn, "@lc%s.ReturnValue" % wn, ttail)
    tk.chain("entry", "focus", "already", ttail[0]); tk.chain("already:else", "se", ttail[0])
    tk.chain("focus:else", "editing", "cm", ttail[0]); tk.chain("editing:else", ttail[0]); tk.chain(*ttail)
    # click: revert -> Manager.Set Custom Name(kind, row, "") + Show Custom("") + Refresh Manage Rows; content -> Manager.Open Mod Content(row);
    # search -> Manager.Manage Search For(field text); like pak / like g -> field = identifier (Row) + Commit; pak link -> Open Mod Content(Mod);
    # icon -> Manage Go To(kind, row) (the piece on its own page); elsewhere: focus the text field
    md = G(); md.get("gr", "Revert"); md.call("hr", E_WIDGET, "IsHovered", inp={"self": "@gr.Revert"}); md.branch("br", "@hr.ReturnValue")
    md.get("gm", "Manager"); md.get("gk", "Kind"); md.get("grw", "Row"); md.call("sn", MGR, "Set Custom Name", inp={"self": "@gm.Manager", "kind": "@gk.Kind", "row": "@grw.Row", "name": ""})
    md.n("sc", "call_self", function="Show Custom", inp={"custom": ""}); md.get("gm4", "Manager"); md.call("rr", MGR, "Refresh Manage Rows", inp={"self": "@gm4.Manager"})
    md.get("gc", "Content"); md.call("hc", E_WIDGET, "IsHovered", inp={"self": "@gc.Content"}); md.branch("bc", "@hc.ReturnValue")
    md.get("gm2", "Manager"); md.get("grw2", "Row"); md.call("oc", MGR, "Open Mod Content", inp={"self": "@gm2.Manager", "mod": "@grw2.Row"})
    md.get("gls", "LinkSearch"); md.call("hs", E_WIDGET, "IsHovered", inp={"self": "@gls.LinkSearch"}); md.branch("bs", "@hs.ReturnValue")
    md.get("ge2", "Edit"); md.call("gt", E_EDIT, "GetText", inp={"self": "@ge2.Edit"}); md.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    md.get("gm3", "Manager"); md.call("sf", MGR, "Manage Search For", inp={"self": "@gm3.Manager", "s": "@t2s.ReturnValue"})
    md.get("gpk", "PakLink"); md.call("hpk", E_WIDGET, "IsHovered", inp={"self": "@gpk.PakLink"}); md.branch("bpk", "@hpk.ReturnValue")
    md.get("gm5", "Manager"); md.get("gmod", "Mod"); md.call("omc", MGR, "Open Mod Content", inp={"self": "@gm5.Manager", "mod": "@gmod.Mod"})
    md.get("gib", "IconBox"); md.call("hib", E_WIDGET, "IsHovered", inp={"self": "@gib.IconBox"}); md.branch("bib", "@hib.ReturnValue")
    md.get("gm6", "Manager"); md.get("gk6", "Kind"); md.get("grw6", "Row"); md.call("mgt", MGR, "Manage Go To", inp={"self": "@gm6.Manager", "kind": "@gk6.Kind", "row": "@grw6.Row"})
    md.get("glp", "LinkLike"); md.call("hp", E_WIDGET, "IsHovered", inp={"self": "@glp.LinkLike"}); md.branch("bp", "@hp.ReturnValue")
    md.get("grw3", "Row"); md.call("r2s", K_STR, "Conv_NameToString", inp={"InName": "@grw3.Row"}); md.call("r2t", K_TXT, "Conv_StringToText", inp={"InString": "@r2s.ReturnValue"})
    md.get("ge3", "Edit"); md.call("stp", E_EDIT, "SetText", inp={"self": "@ge3.Edit", "InText": "@r2t.ReturnValue"}); md.n("cmp", "call_self", function="Commit")
    md.get("ge", "Edit"); md.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge.Edit"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue")
    md.chain("entry", "br", "sn", "sc", "rr", "return"); md.chain("br:else", "bc", "oc", "return"); md.chain("bc:else", "bs", "sf", "return")
    md.chain("bs:else", "bp", "stp", "cmp", "return"); md.chain("bp:else", "bpk", "omc", "return"); md.chain("bpk:else", "bib", "mgt", "return"); md.chain("bib:else", "kf", "return")
    c = G(); ctail = ["entry"]
    set_colors(c, "Frame", mcol(c, "cf", "ColFrame"), mcol(c, "cfh", "ColFrameHover"), ctail); set_colors(c, "Fill", mcol(c, "cfi", "ColFill"), mcol(c, "cfih", "ColFillHover"), ctail)
    text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), ctail); text_color(c, "to", "Origin", mcol(c, "ctd", "ColTextDim"), ctail)
    text_color(c, "tre", "Rest", mcol(c, "ctr", "ColTextDim"), ctail); theme_edit(c, "Edit", ctail, bg="ColInput"); c.chain(*ctail)
    return blueprint(W_NAMEROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Kind", "name"), var("Row", "name"), var("Default", "string"), var("Editing", "bool"), var("Mod", "name")] + hv,
                     functions=[init, fn("Show Custom", [param("custom", "string")], graph=sc), fn("Commit", graph=cm), fn("Cancel", graph=ca), fn("Refresh", [param("custom", "string"), param("origin", "text")], graph=rf), fn("Focus Edit", graph=fe), fn("Set Name Warning", [param("tip", "string")], graph=nw), compute_fn(c),
                                fn("OnKeyDown", override=True, graph=kd), fn("OnKeyUp", override=True, graph=ku), fn("Tick", override=True, graph=tk), fn("OnMouseButtonDown", override=True, graph=md)] + hf,
                     event_graph=eg, widget_tree=tree)


# ---------------- W_KodexLockRow (Codex > Passwords: one code lock as a table row - lock · place · state · code link) ----------------
def w_kodex_lock_row():
    # zebra stripe as W_ConflictRow; fixed columns so the rows line up, the place takes the rest; the code link (W_TextButton, "show code" /
    # "code: 1234") is added into CodeBox by the manager
    cell = {"VerticalAlignment": "VAlign_Center"}
    tree = w(E_BORDER, "Bg", props={"BrushColor": "(R=1,G=1,B=1,A=0)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(8), sz(4), sz(8), sz(4))}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % CONFLICT_GAP}, children=[
        w(U_HBOX, "Row", children=[
            sizebox("LockBox", 90, None, [text("Lock", "Lock 1", 13, slot=cell)], slot=cell),
            w(U_HBOX, "PlaceBox", slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"}, children=[text("Place", "3 m", 13, slot=cell)]),
            sizebox("StateBox", 110, None, [text("State", "open", 13, slot=cell)], slot=cell),
            sizebox("CodeSize", 150, None, [w(U_HBOX, "CodeBox")], slot=cell)])])
    g = G()
    for n in ("Lock", "Place", "State"):
        g.get("g" + n, n); g.call("s" + n, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (n, n), "InText": "@entry.%s" % n.lower()})
    g.call("bc", K_MATH, "SelectColor", inp={"A": mcol(g, "car", "ColArea"), "B": COL_NONE, "bPickA": "@entry.tinted"})
    g.get("gb", "Bg"); g.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gb.Bg", "InBrushColor": "@bc.ReturnValue"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sLock", "sPlace", "sState", "sb", "cc")
    l = G(); l.get("g", "CodeBox"); l.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g.CodeBox", "Content": "@entry.widget"}); l.chain("entry", "a")
    c = G(); tail = ["entry"]
    for n in ("Lock", "Place", "State"): text_color(c, "t" + n, n, mcol(c, "c" + n, "ColText"), tail)
    c.chain(*tail)
    return blueprint(W_KODEXLOCK, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("lock", "text"), param("place", "text"), param("state", "text"), param("tinted", "bool")], graph=g),
                                fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=l), compute_fn(c)],
                     widget_tree=tree)


# ---------------- W_ManualSection (Codex > AltUI manual: one '### ' section of a chapter - heading in ColHead, its text below) ----------------
def w_manual_section():
    # the text as KodexBody (13, wrapped, line height 1.5); the heading a little larger, more air above than below (it belongs to its text)
    tree = w(U_VBOX, "Box", children=[
        text("Head", "", 15, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(4))}),
        text("Body", "", 13, wrap=True, props_extra={"LineHeightPercentage": 1.5}, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(12), sz(4))})])
    g = G()
    for n in ("Head", "Body"):
        g.get("g" + n, n); g.call("s" + n, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (n, n), "InText": "@entry.%s" % n.lower()})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sHead", "sBody", "cc")
    c = G(); tail = ["entry"]
    text_color(c, "tHead", "Head", mcol(c, "cHead", "ColHead"), tail); text_color(c, "tBody", "Body", mcol(c, "cBody", "ColText"), tail)
    c.chain(*tail)
    return blueprint(W_MANSEC, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("head", "text"), param("body", "text")], graph=g), compute_fn(c)], widget_tree=tree)


# ---------------- W_ConflictRow (options: slot caption · one W_SubTab chip per conflicting slot · links "all free" / "Vanilla") ----------------
CONFLICT_GAP = sz(4) + 1   # chip gap = gap below a row


def w_conflict_row():
    # Bg: zebra stripe (tinted rows a light rgba tint, first row tinted), padded; the gap below a row equals the gap between chips
    tree = w(E_BORDER, "Bg", props={"BrushColor": "(R=1,G=1,B=1,A=0)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(4), sz(6), sz(4))}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % CONFLICT_GAP}, children=[
        w(U_HBOX, "Row", children=[
            sizebox("LabelBox", 180, 24, [text("Label", "Slot", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}),
            w(U_WRAP, "Chips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (CONFLICT_GAP, CONFLICT_GAP)}, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Top"}),
            w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=%d,Top=%d,Right=0,Bottom=0)" % (sz(12), sz(4))})])])
    g = G(); g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.call("bc", K_MATH, "SelectColor", inp={"A": mcol(g, "car", "ColArea"), "B": COL_NONE, "bPickA": "@entry.tinted"})
    g.get("gb", "Bg"); g.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gb.Bg", "InBrushColor": "@bc.ReturnValue"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "st", "sb", "cc")
    a = G(); a.get("g", "Chips"); a.call("a", U_WRAP, "AddChildToWrapBox", inp={"self": "@g.Chips", "Content": "@entry.widget"}); a.chain("entry", "a")
    l = G(); l.get("g", "Links"); l.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g.Links", "Content": "@entry.widget"}); l.chain("entry", "a")
    c = G(); tail = ["entry"]; text_color(c, "tl", "Label", mcol(c, "ct", "ColText"), tail); c.chain(*tail)
    return blueprint(W_CONFLICT, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("caption", "text"), param("tinted", "bool")], graph=g), fn("Add Chip", [param("widget", "object:" + E_WIDGET)], graph=a), fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=l), compute_fn(c)],
                     widget_tree=tree)


# ---------------- W_ModField (one field of the Mods tab: label + toggle / slider / choice / button; reports to Manager.Mod Field Changed) ----------------
W_MODSECTION = M + "/W_ModSection"


def w_mod_section():
    """A surface of the Mods page (internal design notes, addendum 2026-11-02): a section's header in Head and
    its fields in Body, or (no head) the fields of the chosen tab. ColArea / ColAreaFrame like the inventory areas."""
    tree = w(E_BORDER, "Gap", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
        roundbox("Area", INV_AREA_TINT, 0, children=[framed("AreaOv", w(U_VBOX, "VB", children=[w(U_VBOX, "Head"), w(U_VBOX, "Body")]), (10, 6, 10, 6))])])
    i = G(); i.n("cc", "call_self", function="Compute Colors"); i.branch("bh", "@entry.head")
    i.get("gh", "Head"); i.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@gh.Head", "InVisibility": "Collapsed"})
    i.chain("entry", "cc", "bh"); i.chain("bh:else", "hc")

    def add(name, box):
        g = G(); g.get("g", box); g.call("a", U_VBOX, "AddChildToVerticalBox", inp={"self": "@g." + box, "Content": "@entry.widget"}); g.chain("entry", "a")
        return fn(name, [param("widget", "object:" + E_WIDGET)], graph=g)
    f = G(); f.branch("b", "@entry.yes")
    f.get("g1", "Body"); f.call("c", E_WIDGET, "SetVisibility", inp={"self": "@g1.Body", "InVisibility": "Collapsed"})
    f.get("g2", "Body"); f.call("v", E_WIDGET, "SetVisibility", inp={"self": "@g2.Body", "InVisibility": "Visible"})
    f.chain("entry", "b", "c"); f.chain("b:else", "v")
    c = G(); tail = ["entry"]; brush(c, "sar", "Area", mcol(c, "car", "ColArea"), tail)
    c.get("grm", "AreaOvRim"); c.call("srm", E_IMAGE, "SetColorAndOpacity", inp={"self": "@grm.AreaOvRim", "InColorAndOpacity": mcol(c, "crm", "ColAreaFrame")}); tail.append("srm")
    c.chain(*tail)
    return blueprint(W_MODSECTION, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init", [param("head", "bool")], graph=i), add("Add Head", "Head"), add("Add Body", "Body"),
                                fn("Set Folded", [param("yes", "bool")], graph=f), compute_fn(c)], widget_tree=tree)


W_MODFIELD = M + "/W_ModField"
NUM_STYLE = "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0,G=0,B=0,A=0)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(13), sz(4), sz(2), sz(4), sz(2))
import modui as mu


# clickable parts of a mod field: (border, colour, colour under the mouse); dark while pressed (COL_PRESS), acting on release
# (theme colour names of the manager; None = transparent) - 2026-10-19, before fixed white / black tints
MODFIELD_PRESS = [("Act", "ColBtn", "ColBtnHover"), ("KeyBg", "ColBtn", "ColBtnHover"),
                  ("Prev", None, "ColLinkHover"), ("Next", None, "ColLinkHover"), ("Minus", None, "ColLinkHover"), ("Plus", None, "ColLinkHover"),
                  ("HeadBtn", None, "ColLinkHover")]   # a header folds its section (internal design notes)
PRESS_TYPES = [("Button", "Act"), ("Key", "KeyBg"), ("Choice", "Prev"), ("Choice", "Next"), ("Number", "Minus"), ("Number", "Plus"), ("Header", "HeadBtn")]


def fold_img(name, tex):
    """A fold triangle of a mod page heading, 12 px, centred; coloured with ColLink (Compute Colors)."""
    return w(E_IMAGE, name, props={"Brush": "(ResourceObject=Texture2D'%s/%s.%s',ImageSize=(X=%d,Y=%d),DrawAs=Image)" % (M, tex, tex, sz(12), sz(12)),
                                   "ColorAndOpacity": "(R=0.62,G=0.76,B=1.0,A=1)"}, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"})


def MOD_TEXT_BOX(wd):
    """A text column of a mod field: fixed width, at least one row (24) high, taller when the text wraps."""
    return {"bOverride_WidthOverride": True, "WidthOverride": sz(wd), "bOverride_MinDesiredHeight": True, "MinDesiredHeight": sz(24)}


def MOD_INFO_BOX():
    """The Info text column: as wide as the row leaves it (its slot fills the rest, so it grows with the panel), at least one row high.
    No upper limit since 2026-12-16 (owner: a 460 cap looked lost in a wide panel, DeadSk8 "Controls")."""
    return {"bOverride_MinDesiredHeight": True, "MinDesiredHeight": sz(24)}


def w_mod_field():
    """Checkbox and slider are polled in Tick like the options page does; choice arrows and the button are plain borders,
    OnMouseButtonDown asks which one is under the mouse. Value is what the manager set last or what was reported last,
    so neither side echoes the other. The slider runs 0..1 internally and maps to Min..Max (Slider Value / Slider Pos)."""
    hidden = {"Visibility": "Collapsed"}; vc = {"VerticalAlignment": "VAlign_Center"}
    def pad_l(px): return {"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(px)}
    tree = w(E_BORDER, "Bg", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
        w(U_HBOX, "Row", children=[
            # Header: arrow (only when its section has fields) and text, the whole line clickable - folds the section
            w(E_BORDER, "HeadBtn", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=%d,Right=%d,Bottom=%d)" % (sz(2), sz(8), sz(2)), "Visibility": "Collapsed"},
              slot=vc, children=[w(U_HBOX, "HeadHB", children=[
                  # drawn triangles (T_FoldOpen / T_FoldClosed): the font has no ▾ ▸, they showed as a box with "?" (game test 2026-11-01)
                  sizebox("FoldBox", 22, 24, [w(U_OVERLAY, "FoldOv", slot=vc, children=[fold_img("FoldOpen", "T_FoldOpen"), fold_img("FoldClosed", "T_FoldClosed")])], slot=vc),
                  text("HeadText", "", 13, slot=vc)])]),
            # long labels wrap inside the 260 and the row grows; a fixed height and no wrap let them run across the slider (FreeTop, 2026-11-20)
            w(U_SIZE, "LabelBox", props=MOD_TEXT_BOX(260), slot=vc, children=[text("Label", "Field", 13, wrap=True, slot=vc)]),
            sizebox("CheckWrap", 34, 34, [w(U_SCALE, "CheckScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "Check", props={"WidgetStyle": check_style(CHECK_SIZE)})])], slot=vc),
            # the slider takes the width that is there (at least 120, at most 360) and the value always keeps its room - with fixed widths
            # the row ran past the right edge on a narrower panel and the value was cut off (game test 2026-10-03)
            w(U_HBOX, "SldHB", props=hidden, slot=dict(vc, Size="(SizeRule=Fill,Value=1)"), children=[
                w(U_SIZE, "SldBox", props={"bOverride_MinDesiredWidth": True, "MinDesiredWidth": sz(120), "bOverride_MaxDesiredWidth": True, "MaxDesiredWidth": sz(360),
                                           "bOverride_HeightOverride": True, "HeightOverride": sz(24)}, slot=dict(vc, Size="(SizeRule=Fill,Value=1)"),
                  children=[w(E_SLIDER, "Sld", props={"Value": 0.0, "StepSize": 0.001, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                      "WidgetStyle": "(BarThickness=5.0)"})]),
                sizebox("ValBox", 110, 24, [text("ValText", "0", 12, GREY, slot=vc)], slot=pad_l(10))]),
            w(U_HBOX, "ChoiceHB", props=hidden, slot=vc, children=[
                w(E_BORDER, "Prev", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))}, slot=vc, children=[text("PrevText", "‹", 16, COL_LINK)]),
                sizebox("ChoiceBox", 220, 24, [text("ChoiceText", "", 13, slot=vc, center=True)], slot=vc),
                w(E_BORDER, "Next", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))}, slot=vc, children=[text("NextText", "›", 16, COL_LINK)])]),
            w(E_BORDER, "Act", props={"BrushColor": "(R=1,G=1,B=1,A=0.08)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(10), sz(3), sz(10), sz(3)), "Visibility": "Collapsed"},
              slot=vc, children=[text("ActText", "", 13, COL_LINK)]),
            w(U_HBOX, "NumHB", props=hidden, slot=vc, children=[
                w(E_BORDER, "Minus", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))}, slot=vc, children=[text("MinusText", "\u2212", 16, COL_LINK)]),
                # the number is a text field (2026-10-28): typed values apply on Enter or when the field is left (Tick), clamped
                sizebox("NumBox", 120, 28, [w(E_BORDER, "NumBg", props={"BrushColor": "(R=1,G=1,B=1,A=0.08)", "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"},
                                             children=[w(E_EDIT, "NumEdit", props={"WidgetStyle": NUM_STYLE, "Justification": "Center", "SelectAllTextWhenFocused": True})])], slot=vc),
                w(E_BORDER, "Plus", props={"BrushColor": COL_NONE, "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))}, slot=vc, children=[text("PlusText", "+", 16, COL_LINK)])]),
            sizebox("SwatchBox", 60, 24, [w(E_BORDER, "Swatch", props={"BrushColor": "(R=1,G=1,B=1,A=1)"})], slot=vc),
            sizebox("EditBox", 360, 34, [w(E_BORDER, "EditBg", props={"BrushColor": "(R=1,G=1,B=1,A=0.08)", "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"},
                                          children=[w(E_EDIT, "Edit", props={"WidgetStyle": SEARCH_STYLE})])], slot=vc),
            # Info: takes the room the row leaves (Fill, left-aligned: a short text keeps its own width) and wraps at the panel's edge.
            # A fixed 460 ran past a narrower panel (2026-12-15); a 460 cap looked lost in a wide one (2026-12-16, DeadSk8 "Controls")
            w(U_SIZE, "InfoBox", props=MOD_INFO_BOX(), slot=dict(vc, Size="(SizeRule=Fill,Value=1)", HorizontalAlignment="HAlign_Left"),
              children=[text("InfoText", "", 13, wrap=True, slot=vc)]),
            # Key: the bound key as a button - left click waits for the next key (the panel catches it), right click clears
            sizebox("KeyBox", 260, 30, [w(E_BORDER, "KeyBg", props={"BrushColor": "(R=1,G=1,B=1,A=0.08)", "HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center",
                                                                   "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(10), sz(3), sz(10), sz(3))},
                                          children=[text("KeyText", "", 13, COL_LINK)])], slot=vc),
            # Picture (2026-12-14, internal design notes): W_SubTab chips with previews (the manager fills them, Mod Pic
            # Chips), below them the hint where the player's own pictures go
            w(U_VBOX, "PicVB", props=hidden, slot=dict(vc, Size="(SizeRule=Fill,Value=1)"), children=[
                w(U_WRAP, "PicWrap", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}),
                text("PicHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}, props_extra={"Visibility": "Collapsed"})])])])
    check_layers(tree)
    # Init(field): keep what the tick and the clicks need, show the control of this type
    g = G(); g.brk("bf", mu.FIELD_STRUCT, "@entry.field")
    tail = ["entry"]
    for v in ("Key", "Type", "Min", "Max", "Step", "Options", "NoQuickMenu"):
        g.set("s" + v, v, inp={v: "@bf." + v}); tail.append("s" + v)
    g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@bf.Label"}); tail.append("stl")
    g.get("ga", "ActText"); g.call("sta", E_TEXT, "SetText", inp={"self": "@ga.ActText", "InText": "@bf.Label"}); tail.append("sta")
    g.get("ght", "HeadText"); g.call("sht", E_TEXT, "SetText", inp={"self": "@ght.HeadText", "InText": "@bf.Label"}); tail.append("sht")
    g.get("gfb", "FoldBox"); g.call("hfb", E_WIDGET, "SetVisibility", inp={"self": "@gfb.FoldBox", "InVisibility": "Collapsed"}); tail.append("hfb")
    for i, part in enumerate(("CheckWrap", "SwatchBox", "EditBox", "InfoBox", "KeyBox")):   # size boxes carry no Visibility in the tree
        g.get("gh%d" % i, part); g.call("hh%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gh%d.%s" % (i, part), "InVisibility": "Collapsed"}); tail.append("hh%d" % i)
    shows = [("Toggle", "CheckWrap"), ("Slider", "SldHB"), ("Choice", "ChoiceHB"), ("Button", "Act"), ("Number", "NumHB"), ("Color", "SwatchBox"), ("Text", "EditBox"), ("Info", "InfoBox"), ("Key", "KeyBox"),
             ("Picture", "PicVB"), ("WeaponSkin", "PicVB")]   # a WeaponSkin field: the same picture row (chips of the skin rows)
    for i, (t, part) in enumerate(shows):
        g.call("is%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@bf.Type", "B": t}); g.branch("b%d" % i, "@is%d.ReturnValue" % i)
        g.get("gp%d" % i, part); g.call("sv%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gp%d.%s" % (i, part), "InVisibility": "Visible"})
    g.call("ish", K_MATH, "EqualEqual_NameName", inp={"A": "@bf.Type", "B": "Header"}); g.branch("bhd", "@ish.ReturnValue")
    g.get("ghb", "HeadBtn"); g.call("vhb", E_WIDGET, "SetVisibility", inp={"self": "@ghb.HeadBtn", "InVisibility": "Visible"})
    g.get("glb", "LabelBox"); g.call("hlb", E_WIDGET, "SetVisibility", inp={"self": "@glb.LabelBox", "InVisibility": "Collapsed"})
    g.call("isb", K_MATH, "EqualEqual_NameName", inp={"A": "@bf.Type", "B": "Button"}); g.branch("bbtn", "@isb.ReturnValue")
    g.get("gl2", "Label"); g.call("stl2", E_TEXT, "SetText", inp={"self": "@gl2.Label", "InText": ""})   # a button carries its label itself
    g.set("sv0v", "Value", inp={"Value": "-1.0"}); g.n("setv", "call_self", function="Set Value", inp={"value": "@bf.Min"})   # -1: the first Set Value always applies
    g.n("cc", "call_self", function="Compute Colors")
    g.chain(*tail, "b0")
    for i in range(len(shows)):
        nxt = "b%d" % (i + 1) if i + 1 < len(shows) else "bhd"
        g.chain("b%d" % i, "sv%d" % i, nxt); g.chain("b%d:else" % i, nxt)
    g.chain("bhd", "vhb", "hlb", "bbtn"); g.chain("bhd:else", "bbtn")
    g.chain("bbtn", "stl2", "sv0v", "setv", "cc"); g.chain("bbtn:else", "sv0v")
    # Slider Value(pos) / Slider Pos(value)
    sv = G(); sv.get("gmn", "Min"); sv.get("gmx", "Max"); sv.get("gst", "Step")
    sv.call("rng", K_MATH, "Subtract_FloatFloat", inp={"A": "@gmx.Max", "B": "@gmn.Min"}); sv.call("mul", K_MATH, "Multiply_FloatFloat", inp={"A": "@entry.pos", "B": "@rng.ReturnValue"})
    sv.call("raw", K_MATH, "Add_FloatFloat", inp={"A": "@gmn.Min", "B": "@mul.ReturnValue"})
    sv.call("rel", K_MATH, "Subtract_FloatFloat", inp={"A": "@raw.ReturnValue", "B": "@gmn.Min"}); sv.call("st1", K_MATH, "FMax", inp={"A": "@gst.Step", "B": "0.000001"})
    sv.call("div", K_MATH, "Divide_FloatFloat", inp={"A": "@rel.ReturnValue", "B": "@st1.ReturnValue"}); sv.call("rnd", K_MATH, "Round", inp={"A": "@div.ReturnValue"})
    sv.call("rf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@rnd.ReturnValue"}); sv.call("snp", K_MATH, "Multiply_FloatFloat", inp={"A": "@rf.ReturnValue", "B": "@st1.ReturnValue"})
    sv.call("stp", K_MATH, "Add_FloatFloat", inp={"A": "@gmn.Min", "B": "@snp.ReturnValue"})
    sv.call("hs", K_MATH, "Greater_FloatFloat", inp={"A": "@gst.Step", "B": "0.0"}); sv.call("pick", K_MATH, "SelectFloat", inp={"A": "@stp.ReturnValue", "B": "@raw.ReturnValue", "bPickA": "@hs.ReturnValue"})
    sv.call("cl", K_MATH, "FClamp", inp={"Value": "@pick.ReturnValue", "Min": "@gmn.Min", "Max": "@gmx.Max"}); sv.link("cl.ReturnValue", "return.value")
    sp = G(); sp.get("gmn", "Min"); sp.get("gmx", "Max")
    sp.call("rng", K_MATH, "Subtract_FloatFloat", inp={"A": "@gmx.Max", "B": "@gmn.Min"}); sp.call("rel", K_MATH, "Subtract_FloatFloat", inp={"A": "@entry.value", "B": "@gmn.Min"})
    sp.call("r1", K_MATH, "FMax", inp={"A": "@rng.ReturnValue", "B": "0.000001"}); sp.call("div", K_MATH, "Divide_FloatFloat", inp={"A": "@rel.ReturnValue", "B": "@r1.ReturnValue"})
    sp.call("cl", K_MATH, "FClamp", inp={"Value": "@div.ReturnValue", "Min": "0.0", "Max": "1.0"}); sp.link("cl.ReturnValue", "return.pos")
    # Update Text: the slider's number (no decimals from Step 1 up), the chosen option
    ut = G(); ut.get("gv", "Value"); ut.get("gst", "Step"); ut.call("ge1", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@gst.Step", "B": "1.0"})
    ut.call("dig", K_MATH, "SelectInt", inp={"A": "0", "B": "2", "bPickA": "@ge1.ReturnValue"})
    ut.call("ft", K_TXT, "Conv_FloatToText", inp={"Value": "@gv.Value", "MinimumFractionalDigits": "@dig.ReturnValue", "MaximumFractionalDigits": "@dig.ReturnValue"})
    ut.get("gvt", "ValText"); ut.call("svt", E_TEXT, "SetText", inp={"self": "@gvt.ValText", "InText": "@ft.ReturnValue"})
    # the number field: up to two decimals (a typed 2.37 stays visible with Step 1), no grouping - the text is read back as a number
    ut.get("gne", "NumEdit"); ut.call("nfc", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gne.NumEdit"}); ut.branch("bnf", "@nfc.ReturnValue")
    ut.get("gv3", "Value"); ut.call("fn2", K_TXT, "Conv_FloatToText", inp={"Value": "@gv3.Value", "bUseGrouping": "false", "MinimumFractionalDigits": "@dig.ReturnValue", "MaximumFractionalDigits": "2"})
    ut.get("gne2", "NumEdit"); ut.call("sne", E_EDIT, "SetText", inp={"self": "@gne2.NumEdit", "InText": "@fn2.ReturnValue"})
    ut.call("fns", K_TXT, "Conv_TextToString", inp={"InText": "@fn2.ReturnValue"}); ut.set("sns", "NumShown", inp={"NumShown": "@fns.ReturnValue"})
    ut.get("go", "Options"); ut.call("ol", K_ARR, "Array_Length", inp={"TargetArray": "@go.Options"}); ut.call("hasopt", K_MATH, "Greater_IntInt", inp={"A": "@ol.ReturnValue", "B": "0"}); ut.branch("bo", "@hasopt.ReturnValue")
    ut.get("gv2", "Value"); ut.call("ri", K_MATH, "Round", inp={"A": "@gv2.Value"}); ut.call("mx", K_MATH, "Subtract_IntInt", inp={"A": "@ol.ReturnValue", "B": "1"})
    ut.call("ci", K_MATH, "Clamp", inp={"Value": "@ri.ReturnValue", "Min": "0", "Max": "@mx.ReturnValue"})
    ut.get("go2", "Options"); ut.call("oget", K_ARR, "Array_Get", inp={"TargetArray": "@go2.Options", "Index": "@ci.ReturnValue"})
    ut.get("gct", "ChoiceText"); ut.call("sct", E_TEXT, "SetText", inp={"self": "@gct.ChoiceText", "InText": "@oget.Item"})
    ut.chain("entry", "svt", "bnf", "bo", "sct"); ut.chain("bnf:else", "sne", "sns", "bo")
    # Set Value(value): from the manager (poll) - stored first, so the tick sees no change of its own
    sv2 = G(); sv2.get("gv", "Value"); sv2.call("same", K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@gv.Value", "B": "@entry.value", "ErrorTolerance": "0.0001"}); sv2.branch("bs", "@same.ReturnValue")
    sv2.set("s", "Value", inp={"Value": "@entry.value"})
    sv2.call("gt", K_MATH, "Greater_FloatFloat", inp={"A": "@entry.value", "B": "0.5"}); sv2.get("gc", "Check"); sv2.call("sc", E_CHECK, "SetIsChecked", inp={"self": "@gc.Check", "InIsChecked": "@gt.ReturnValue"})
    sv2.n("pos", "call_self", function="Slider Pos", inp={"value": "@entry.value"}); sv2.get("gsl", "Sld"); sv2.call("ss", E_SLIDER, "SetValue", inp={"self": "@gsl.Sld", "InValue": "@pos.pos"})
    sv2.n("ut", "call_self", function="Update Text")
    sv2.chain("entry", "bs"); sv2.chain("bs:else", "s", "sc", "ss", "ut")
    # Set Color(color) / Set Text(text): from the manager (poll); a text field the player is typing in is left alone
    sc = G(); sc.set("s", "ColorValue", inp={"ColorValue": "@entry.color"}); sc.get("gs", "Swatch"); sc.call("b", E_BORDER, "SetBrushColor", inp={"self": "@gs.Swatch", "InBrushColor": "@entry.color"})
    sc.chain("entry", "s", "b")
    st = G(); st.get("gt", "Type"); st.call("ii", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.Type", "B": "Info"}); st.branch("bi", "@ii.ReturnValue")
    # Picture / WeaponSkin: the chip of the file / skin row (or the default's / original's, "") is the chosen one - redrawn only on a
    # change (PicMarked: the first value always)
    st.call("ip0", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.Type", "B": mu.PICTURE}); st.call("ipw", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.Type", "B": mu.WEAPON_SKIN})
    st.call("ip", K_MATH, "BooleanOR", inp={"A": "@ip0.ReturnValue", "B": "@ipw.ReturnValue"}); st.branch("bpi", "@ip.ReturnValue")
    st.get("gpm", "PicMarked"); st.get("gtvp", "TextValue"); st.call("psm", K_STR, "EqualEqual_StrStr", inp={"A": "@gtvp.TextValue", "B": "@entry.text"})
    st.call("pok", K_MATH, "BooleanAND", inp={"A": "@gpm.PicMarked", "B": "@psm.ReturnValue"}); st.branch("bps", "@pok.ReturnValue")
    st.set("ptv", "TextValue", inp={"TextValue": "@entry.text"}); st.set("ppm", "PicMarked", inp={"PicMarked": "true"}); st.n("pmk", "call_self", function="Mark Pic", inp={"file": "@entry.text"})
    st.call("s2t", K_TXT, "Conv_StringToText", inp={"InString": "@entry.text"}); st.get("gi", "InfoText"); st.call("si", E_TEXT, "SetText", inp={"self": "@gi.InfoText", "InText": "@s2t.ReturnValue"})
    st.get("ge", "Edit"); st.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"}); st.branch("bf", "@hf.ReturnValue")
    st.get("gtv", "TextValue"); st.call("same", K_STR, "EqualEqual_StrStr", inp={"A": "@gtv.TextValue", "B": "@entry.text"}); st.branch("bs", "@same.ReturnValue")
    st.set("stv", "TextValue", inp={"TextValue": "@entry.text"}); st.call("s2t2", K_TXT, "Conv_StringToText", inp={"InString": "@entry.text"})
    st.get("ge2", "Edit"); st.call("se", E_EDIT, "SetText", inp={"self": "@ge2.Edit", "InText": "@s2t2.ReturnValue"})
    st.chain("entry", "bpi", "bps"); st.chain("bps:else", "ptv", "ppm", "pmk"); st.chain("bpi:else", "bi", "si"); st.chain("bi:else", "bf"); st.chain("bf:else", "bs"); st.chain("bs:else", "stv", "se")
    # Mark Pic(file): Selected on the chip MPic:<Key>|<file>, off on the others; Add Pic Chip / Set Pic Hint from the manager
    mpk = G(); mpk.get("gk", "Key"); mpk.call("ks", K_STR, "Conv_NameToString", inp={"InName": "@gk.Key"})
    mpk.call("c1", K_STR, "Concat_StrStr", inp={"A": mu.PIC_CHIP, "B": "@ks.ReturnValue"}); mpk.call("c2", K_STR, "Concat_StrStr", inp={"A": "@c1.ReturnValue", "B": "|"})
    mpk.call("c3", K_STR, "Concat_StrStr", inp={"A": "@c2.ReturnValue", "B": "@entry.file"})
    mpk.get("gw", "PicWrap"); mpk.call("ch", U_PANELW, "GetAllChildren", inp={"self": "@gw.PicWrap"}); mpk.foreach("fe", "@ch.ReturnValue")
    mpk.cast("cs", W_SUB, "@fe.Array Element"); mpk.call("vs", K_SYS, "IsValid", inp={"Object": "@cs.AsW_SubTab"}); mpk.branch("bv", "@vs.ReturnValue")
    mpk.get("gg", "Group", cls=W_SUB); mpk.link("cs.AsW_SubTab", "gg.self"); mpk.call("gs", K_STR, "Conv_NameToString", inp={"InName": "@gg.Group"})
    mpk.call("eq", K_STR, "EqualEqual_StrStr", inp={"A": "@gs.ReturnValue", "B": "@c3.ReturnValue"})
    mpk.n("ssl", "set", var="Selected", cls=W_SUB, inp={"self": "@cs.AsW_SubTab", "Selected": "@eq.ReturnValue"})
    mpk.call("cc", W_SUB, "Compute Colors", inp={"self": "@cs.AsW_SubTab"}); mpk.call("ac", W_SUB, "Apply Colors", inp={"self": "@cs.AsW_SubTab", "hover": "false"})
    mpk.chain("entry", "fe"); mpk.chain("fe", "bv", "ssl", "cc", "ac")
    apc = G(); apc.get("gw", "PicWrap"); apc.call("a", U_WRAP, "AddChildToWrapBox", inp={"self": "@gw.PicWrap", "Content": "@entry.widget"}); apc.chain("entry", "a")
    sph = G(); sph.get("gh", "PicHint"); sph.call("st", E_TEXT, "SetText", inp={"self": "@gh.PicHint", "InText": "@entry.text"})
    sph.call("em", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"})
    sph.branch("bem", "@em.ReturnValue"); sph.get("gh3", "PicHint"); sph.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@gh3.PicHint", "InVisibility": "Collapsed"})
    sph.get("gh4", "PicHint"); sph.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@gh4.PicHint", "InVisibility": "HitTestInvisible"})
    sph.chain("entry", "st", "bem", "hc"); sph.chain("bem:else", "hv")
    # Key fields: Set Key(pressed) from the poll or the capture, Set Capturing(on) while the panel waits; the caption is
    # "press a key…" while waiting, else the key's name or "none" (an empty key)
    sk = G(); sk.set("s", "KeyValue", inp={"KeyValue": "@entry.pressed"}); sk.n("u", "call_self", function="Update Key Text"); sk.chain("entry", "s", "u")
    scp = G(); scp.set("s", "Capturing", inp={"Capturing": "@entry.on"}); scp.n("u", "call_self", function="Update Key Text"); scp.chain("entry", "s", "u")
    uk = G(); uk.get("gkv", "KeyValue"); uk.call("kv", K_IN, "Key_IsValid", inp={"Key": "@gkv.KeyValue"}); uk.call("dn", K_IN, "Key_GetDisplayName", inp={"Key": "@gkv.KeyValue"})
    uk.call("dns", K_TXT, "Conv_TextToString", inp={"InText": "@dn.ReturnValue"}); uk.call("nn", K_TXT, "Conv_TextToString", inp={"InText": mt(uk, "mnk", "Lbl_KeyNone")})
    uk.call("s1", K_MATH, "SelectString", inp={"A": "@dns.ReturnValue", "B": "@nn.ReturnValue", "bPickA": "@kv.ReturnValue"})
    uk.call("pk", K_TXT, "Conv_TextToString", inp={"InText": mt(uk, "mpk", "Lbl_KeyPress")}); uk.get("gcp", "Capturing")
    uk.call("s2", K_MATH, "SelectString", inp={"A": "@pk.ReturnValue", "B": "@s1.ReturnValue", "bPickA": "@gcp.Capturing"})
    uk.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@s2.ReturnValue"}); uk.get("gkt", "KeyText"); uk.call("st", E_TEXT, "SetText", inp={"self": "@gkt.KeyText", "InText": "@t.ReturnValue"})
    uk.chain("entry", "st")
    mp = G(); mp.set("sp", "PressPart", inp={"PressPart": "@entry.part"}); mp.chain("entry", "sp")
    # Set Enabled(yes): greyed out and not clickable while the mod's actor is missing; Set Greyed(greyed): while the mod says so
    # (Get AltUI Greyed, asked every tick by Poll Mods - redrawn only on a change). Both end in Apply Enabled: Live and not Greyed.
    se = G(); se.set("sl", "Live", inp={"Live": "@entry.yes"}); se.n("ap", "call_self", function="Apply Enabled"); se.chain("entry", "sl", "ap")
    sgr = G(); sgr.get("gg", "Greyed"); sgr.call("ne", K_MATH, "NotEqual_BoolBool", inp={"A": "@gg.Greyed", "B": "@entry.greyed"}); sgr.branch("b", "@ne.ReturnValue")
    sgr.set("sg", "Greyed", inp={"Greyed": "@entry.greyed"}); sgr.n("ap", "call_self", function="Apply Enabled"); sgr.chain("entry", "b", "sg", "ap")
    ae = G(); ae.get("gty", "Type"); ae.call("ihd", K_MATH, "EqualEqual_NameName", inp={"A": "@gty.Type", "B": "Header"}); ae.branch("bhd", "@ihd.ReturnValue")   # a header stays usable
    ae.get("glv", "Live"); ae.get("ggr", "Greyed"); ae.call("ng", K_MATH, "Not_PreBool", inp={"A": "@ggr.Greyed"})
    ae.call("on", K_MATH, "BooleanAND", inp={"A": "@glv.Live", "B": "@ng.ReturnValue"})
    ae.self_("me"); ae.call("en", E_WIDGET, "SetIsEnabled", inp={"self": "@me.self", "bInIsEnabled": "@on.ReturnValue"})
    ae.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.4", "bPickA": "@on.ReturnValue"}); ae.self_("me2"); ae.call("ro", E_WIDGET, "SetRenderOpacity", inp={"self": "@me2.self", "InOpacity": "@op.ReturnValue"})
    # AltUI's own rows (OwnHint: the Reactions page, pak AltUI) greyed by Get AltUI Greyed = the body is not converted: the converted-only
    # hint like W_FaceRow - the row disabled and dimmed, the widget itself stays enabled so Bg can show the tooltip over it; un-greyed: no
    # tooltip. Foreign mods' rows stay as they were (their reasons differ): the widget disabled, no tooltip.
    ae.get("gow", "OwnHint"); ae.branch("bow", "@gow.OwnHint")
    ae.self_("ome"); ae.get("olv", "Live"); ae.call("oen", E_WIDGET, "SetIsEnabled", inp={"self": "@ome.self", "bInIsEnabled": "@olv.Live"})
    ae.get("orw", "Row"); ae.call("oren", E_WIDGET, "SetIsEnabled", inp={"self": "@orw.Row", "bInIsEnabled": "@on.ReturnValue"})
    ae.self_("ome2"); ae.call("oro", E_WIDGET, "SetRenderOpacity", inp={"self": "@ome2.self", "InOpacity": "@op.ReturnValue"})
    ae.get("olv2", "Live"); ae.get("ogr", "Greyed"); ae.call("otp", K_MATH, "BooleanAND", inp={"A": "@olv2.Live", "B": "@ogr.Greyed"}); ae.branch("btp", "@otp.ReturnValue")
    ae.call("ogop", E_USERWIDGET, "GetOwningPlayer"); ae.call("octt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@ogop.ReturnValue"}); ae.cast("octc", W_TOOLTIP, "@octt.ReturnValue")
    ae.get("ogmt", "Manager"); ae.n("ostm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@octc.AsW_Tooltip", "Manager": "@ogmt.Manager"})
    ae.call("otti", W_TOOLTIP, "Init", inp={"self": "@octc.AsW_Tooltip", "text": mt(ae, "otx", "Tip_ConvertedOnly")})
    ae.get("obg", "Bg"); ae.call("ost", E_WIDGET, "SetToolTip", inp={"self": "@obg.Bg", "Widget": "@octc.AsW_Tooltip"})
    ae.get("obg2", "Bg"); ae.call("ont", E_WIDGET, "SetToolTip", inp={"self": "@obg2.Bg", "Widget": "None"})
    ae.chain("entry", "bhd"); ae.chain("bhd:else", "bow", "oen", "oren", "oro", "btp", "octt", "ostm", "otti", "ost"); ae.chain("btp:else", "ont")
    ae.chain("bow:else", "en", "ro")
    # Set Fold(section, state): -1 no arrow (nothing to fold), 0 open, 1 folded; Section goes back to the manager on a click
    sf = G(); sf.set("ss", "Section", inp={"Section": "@entry.section"}); sf.call("neg", K_MATH, "Less_IntInt", inp={"A": "@entry.state", "B": "0"}); sf.branch("bn", "@neg.ReturnValue")
    sf.get("gfb", "FoldBox"); sf.call("hfb", E_WIDGET, "SetVisibility", inp={"self": "@gfb.FoldBox", "InVisibility": "Collapsed"})
    sf.get("gfb2", "FoldBox"); sf.call("vfb", E_WIDGET, "SetVisibility", inp={"self": "@gfb2.FoldBox", "InVisibility": "HitTestInvisible"})
    sf.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.state", "B": "1"}); sf.branch("b1", "@is1.ReturnValue")
    vis = {}
    for nm, shown in (("FoldOpen", False), ("FoldClosed", True)):
        for on in (True, False):
            i = "v%s%d" % (nm, on); sf.get("g" + i, nm)
            sf.call(i, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (i, nm), "InVisibility": "HitTestInvisible" if on == shown else "Collapsed"}); vis[(nm, on)] = i
    sf.chain("entry", "ss", "bn", "hfb"); sf.chain("bn:else", "vfb", "b1", vis[("FoldOpen", True)], vis[("FoldClosed", True)])   # folded: the closed triangle
    sf.chain("b1:else", vis[("FoldOpen", False)], vis[("FoldClosed", False)])
    # Report(value): store, redraw the texts, tell the manager
    rp = G(); rp.set("s", "Value", inp={"Value": "@entry.value"}); rp.n("ut", "call_self", function="Update Text")
    rp.get("gm", "Manager"); rp.get("gk", "Key"); rp.call("mc", MGR, "Mod Field Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "value": "@entry.value"})
    rp.chain("entry", "s", "ut", "mc")
    # Tick: checkbox and slider as the player moves them
    tk = G(); tk.get("gt", "Type"); tk.call("ist", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.Type", "B": "Toggle"}); tk.branch("bt", "@ist.ReturnValue")
    tk.get("gc", "Check"); tk.call("ic", E_CHECK, "IsChecked", inp={"self": "@gc.Check"}); tk.call("cv", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@ic.ReturnValue"})
    tk.get("gv", "Value"); tk.call("chg", K_MATH, "NotEqual_FloatFloat", inp={"A": "@cv.ReturnValue", "B": "@gv.Value"}); tk.branch("bc", "@chg.ReturnValue")
    tk.get("gm", "Manager"); tk.get("gk", "Key"); tk.set("scv", "Value", inp={"Value": "@cv.ReturnValue"})
    tk.call("mc", MGR, "Mod Field Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "value": "@cv.ReturnValue"})
    tk.get("gt2", "Type"); tk.call("iss", K_MATH, "EqualEqual_NameName", inp={"A": "@gt2.Type", "B": "Slider"}); tk.branch("bs", "@iss.ReturnValue")
    tk.get("gsl", "Sld"); tk.call("gsv", E_SLIDER, "GetValue", inp={"self": "@gsl.Sld"}); tk.n("sval", "call_self", function="Slider Value", inp={"pos": "@gsv.ReturnValue"})
    tk.get("gv2", "Value"); tk.call("same", K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@sval.value", "B": "@gv2.Value", "ErrorTolerance": "0.0001"}); tk.branch("bsm", "@same.ReturnValue")
    tk.n("rep", "call_self", function="Report", inp={"value": "@sval.value"})
    tk.get("gt3", "Type"); tk.call("isx", K_MATH, "EqualEqual_NameName", inp={"A": "@gt3.Type", "B": "Text"}); tk.branch("bx", "@isx.ReturnValue")
    tk.get("ge", "Edit"); tk.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge.Edit"}); tk.call("gtx", E_EDIT, "GetText", inp={"self": "@ge.Edit"})
    tk.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@gtx.ReturnValue"}); tk.get("gtv", "TextValue")
    tk.call("dif", K_STR, "NotEqual_StrStr", inp={"A": "@t2s.ReturnValue", "B": "@gtv.TextValue"}); tk.call("nf", K_MATH, "Not_PreBool", inp={"A": "@hf.ReturnValue"})
    tk.call("com", K_MATH, "BooleanAND", inp={"A": "@dif.ReturnValue", "B": "@nf.ReturnValue"}); tk.branch("bxc", "@com.ReturnValue")
    tk.set("stv", "TextValue", inp={"TextValue": "@t2s.ReturnValue"})
    tk.get("gm3", "Manager"); tk.get("gk3", "Key"); tk.call("mtc", MGR, "Mod Text Changed", inp={"self": "@gm3.Manager", "key": "@gk3.Key", "text": "@t2s.ReturnValue"})
    # Number: the text differs from what was shown and the field is no longer focused -> a number (comma or point) is clamped and
    # reported, anything else puts the shown value back
    tk.get("gt4", "Type"); tk.call("isn", K_MATH, "EqualEqual_NameName", inp={"A": "@gt4.Type", "B": "Number"}); tk.branch("bn", "@isn.ReturnValue")
    tk.get("gne", "NumEdit"); tk.call("nhf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gne.NumEdit"}); tk.call("ngt", E_EDIT, "GetText", inp={"self": "@gne.NumEdit"})
    tk.call("ns", K_TXT, "Conv_TextToString", inp={"InText": "@ngt.ReturnValue"}); tk.get("gns", "NumShown")
    tk.call("ndf", K_STR, "NotEqual_StrStr", inp={"A": "@ns.ReturnValue", "B": "@gns.NumShown"}); tk.call("nnf", K_MATH, "Not_PreBool", inp={"A": "@nhf.ReturnValue"})
    tk.call("nco", K_MATH, "BooleanAND", inp={"A": "@ndf.ReturnValue", "B": "@nnf.ReturnValue"}); tk.branch("bnc", "@nco.ReturnValue")
    tk.call("nrp", K_STR, "Replace", inp={"SourceString": "@ns.ReturnValue", "From": ",", "To": ".", "SearchCase": "CaseSensitive"})
    tk.call("ntr", K_STR, "Trim", inp={"SourceString": "@nrp.ReturnValue"}); tk.call("ntt", K_STR, "TrimTrailing", inp={"SourceString": "@ntr.ReturnValue"})
    tk.call("nis", K_STR, "IsNumeric", inp={"SourceString": "@ntt.ReturnValue"}); tk.branch("bnn", "@nis.ReturnValue")
    tk.call("nfl", K_STR, "Conv_StringToFloat", inp={"InString": "@ntt.ReturnValue"}); tk.get("gmn", "Min"); tk.get("gmx", "Max")
    tk.call("ncl", K_MATH, "FClamp", inp={"Value": "@nfl.ReturnValue", "Min": "@gmn.Min", "Max": "@gmx.Max"})
    tk.n("nrep", "call_self", function="Report", inp={"value": "@ncl.ReturnValue"}); tk.n("nbad", "call_self", function="Update Text")
    # button feedback: a clickable part lights up under the mouse and stays dark while it is pressed and the mouse is over it
    # (the press holds the mouse, so hover comes from the geometry then)
    tk.call("mp", "/Script/UMG.WidgetLayoutLibrary", "GetMousePositionOnPlatform"); fb = []
    for i, (part, base, hover) in enumerate(MODFIELD_PRESS):
        tk.get("fp%d" % i, part); tk.call("fh%d" % i, E_WIDGET, "IsHovered", inp={"self": "@fp%d.%s" % (i, part)})
        tk.get("fg%d" % i, part); tk.call("fgg%d" % i, E_WIDGET, "GetCachedGeometry", inp={"self": "@fg%d.%s" % (i, part)})
        tk.call("fu%d" % i, K_SLATE, "IsUnderLocation", inp={"Geometry": "@fgg%d.ReturnValue" % i, "AbsoluteCoordinate": "@mp.ReturnValue"})
        tk.get("fpp%d" % i, "PressPart"); tk.call("fe%d" % i, K_STR, "EqualEqual_StrStr", inp={"A": "@fpp%d.PressPart" % i, "B": part})
        tk.call("fa%d" % i, K_MATH, "BooleanAND", inp={"A": "@fe%d.ReturnValue" % i, "B": "@fu%d.ReturnValue" % i})
        tk.call("fc%d" % i, K_MATH, "SelectColor", inp={"A": mcol(tk, "fch%d" % i, hover), "B": mcol(tk, "fcb%d" % i, base) if base else COL_NONE, "bPickA": "@fh%d.ReturnValue" % i})
        tk.call("fd%d" % i, K_MATH, "SelectColor", inp={"A": mcol(tk, "fcp%d" % i, "ColPress"), "B": "@fc%d.ReturnValue" % i, "bPickA": "@fa%d.ReturnValue" % i})
        tk.get("fq%d" % i, part); tk.call("fs%d" % i, E_BORDER, "SetBrushColor", inp={"self": "@fq%d.%s" % (i, part), "InBrushColor": "@fd%d.ReturnValue" % i}); fb.append("fs%d" % i)
    tk.chain("entry", "mp", *fb, "bt", "bc", "scv", "mc"); tk.chain("bt:else", "bs", "bsm"); tk.chain("bsm:else", "rep"); tk.chain("bs:else", "bx", "bxc", "stv", "mtc")
    tk.chain("bx:else", "bn", "bnc", "bnn", "nrep"); tk.chain("bnn:else", "nbad")
    # Clicks: the clickable parts (MODFIELD_PRESS) act on release, like buttons - the press darkens the part and holds the mouse
    # (CaptureMouse), the release over the same part does what it stands for (OnMouseButtonUp), a release elsewhere nothing.
    # A right click on a Key field clears it at once; the colour swatch opens the palette on the press.
    md = G(); md.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"})
    md.call("isl", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "LeftMouseButton"}); md.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"})
    part = ""
    for i, (t, p) in enumerate(PRESS_TYPES):
        md.get("pg%d" % i, p); md.call("ph%d" % i, E_WIDGET, "IsHovered", inp={"self": "@pg%d.%s" % (i, p)}); md.get("pt%d" % i, "Type")
        md.call("pe%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@pt%d.Type" % i, "B": t}); md.call("pa%d" % i, K_MATH, "BooleanAND", inp={"A": "@pe%d.ReturnValue" % i, "B": "@ph%d.ReturnValue" % i})
        md.call("ps%d" % i, K_MATH, "SelectString", inp={"A": p, "B": part, "bPickA": "@pa%d.ReturnValue" % i}); part = "@ps%d.ReturnValue" % i
    md.call("pne", K_STR, "NotEqual_StrStr", inp={"A": part, "B": ""}); md.call("plp", K_MATH, "BooleanAND", inp={"A": "@isl.ReturnValue", "B": "@pne.ReturnValue"}); md.branch("bp", "@plp.ReturnValue")
    md.n("mk", "call_self", function="Mark Press", inp={"part": part})
    md.call("h", K_WBL, "Handled"); md.self_("me"); md.call("cap", K_WBL, "CaptureMouse", inp={"Reply": "@h.ReturnValue", "CapturingWidget": "@me.self"}); md.link("cap.ReturnValue", "return.ReturnValue")
    md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue")
    md.n("r3", "return_new"); md.call("h3", K_WBL, "Handled"); md.link("h3.ReturnValue", "r3.ReturnValue")
    # Key field, right click: none
    md.get("gkb", "KeyBg"); md.call("hk", E_WIDGET, "IsHovered", inp={"self": "@gkb.KeyBg"}); md.get("gt5", "Type")
    md.call("isk", K_MATH, "EqualEqual_NameName", inp={"A": "@gt5.Type", "B": "Key"}); md.call("ak0", K_MATH, "BooleanAND", inp={"A": "@isk.ReturnValue", "B": "@hk.ReturnValue"})
    md.call("akr", K_MATH, "BooleanAND", inp={"A": "@ak0.ReturnValue", "B": "@isr.ReturnValue"}); md.branch("bkr", "@akr.ReturnValue")
    md.get("gnk", "NoKey"); md.n("skn", "call_self", function="Set Key", inp={"pressed": "@gnk.NoKey"})
    md.get("gm6", "Manager"); md.get("gk6", "Key"); md.get("gnk2", "NoKey"); md.call("mkc", MGR, "Mod Key Changed", inp={"self": "@gm6.Manager", "key": "@gk6.Key", "pressed": "@gnk2.NoKey"})
    # colour: the swatch opens AltUI's palette for this field
    md.get("gsw", "Swatch"); md.call("hsw", E_WIDGET, "IsHovered", inp={"self": "@gsw.Swatch"}); md.get("gt4", "Type")
    md.call("isco", K_MATH, "EqualEqual_NameName", inp={"A": "@gt4.Type", "B": "Color"}); md.call("aco0", K_MATH, "BooleanAND", inp={"A": "@isco.ReturnValue", "B": "@hsw.ReturnValue"})
    md.call("aco", K_MATH, "BooleanAND", inp={"A": "@aco0.ReturnValue", "B": "@isl.ReturnValue"}); md.branch("bco", "@aco.ReturnValue")
    md.get("gm4", "Manager"); md.get("gk4", "Key"); md.get("gcv", "ColorValue")
    md.call("omc", MGR, "Open Mod Color", inp={"self": "@gm4.Manager", "key": "@gk4.Key", "color": "@gcv.ColorValue"})
    # Button / Toggle, right click: the quick menu row (Mod Field Context)
    md.get("gt7", "Type"); md.call("ibt", K_MATH, "EqualEqual_NameName", inp={"A": "@gt7.Type", "B": "Button"}); md.call("itg", K_MATH, "EqualEqual_NameName", inp={"A": "@gt7.Type", "B": "Toggle"})
    md.call("obt", K_MATH, "BooleanOR", inp={"A": "@ibt.ReturnValue", "B": "@itg.ReturnValue"}); md.call("abt0", K_MATH, "BooleanAND", inp={"A": "@obt.ReturnValue", "B": "@isr.ReturnValue"})
    md.get("gnq", "NoQuickMenu"); md.call("nnq", K_MATH, "Not_PreBool", inp={"A": "@gnq.NoQuickMenu"}); md.call("abt", K_MATH, "BooleanAND", inp={"A": "@abt0.ReturnValue", "B": "@nnq.ReturnValue"}); md.branch("bmf", "@abt.ReturnValue")   # the mod's NoQuickMenu: no row
    md.get("gm7", "Manager"); md.get("gk7", "Key"); md.call("mfc", MGR, "Mod Field Context", inp={"self": "@gm7.Manager", "key": "@gk7.Key"})
    # a greyed row ignores every click: an own row (OwnHint) stays enabled for its tooltip (Apply Enabled), a foreign greyed row is disabled anyway
    md.get("ggy", "Greyed"); md.branch("bgy", "@ggy.Greyed"); md.n("r4", "return_new"); md.call("u4", K_WBL, "Unhandled"); md.link("u4.ReturnValue", "r4.ReturnValue")
    md.chain("entry", "bgy", "r4"); md.chain("bgy:else", "bp", "mk", "return"); md.chain("bp:else", "bkr", "skn", "mkc", "r3"); md.chain("bkr:else", "bco", "omc", "r3"); md.chain("bco:else", "bmf", "mfc", "r3"); md.chain("bmf:else", "r2")
    # OnMouseButtonUp: the pressed part, released over it -> its action; the press ends either way
    mu_ = G(); mu_.get("gpp", "PressPart"); mu_.call("pne", K_STR, "NotEqual_StrStr", inp={"A": "@gpp.PressPart", "B": ""}); mu_.branch("bp", "@pne.ReturnValue")
    mu_.call("ssp", K_IN, "PointerEvent_GetScreenSpacePosition", inp={"Input": "@entry.MouseEvent"})
    over = "false"
    for i, (part_, _, _) in enumerate(MODFIELD_PRESS):
        mu_.get("og%d" % i, part_); mu_.call("oge%d" % i, E_WIDGET, "GetCachedGeometry", inp={"self": "@og%d.%s" % (i, part_)})
        mu_.call("ou%d" % i, K_SLATE, "IsUnderLocation", inp={"Geometry": "@oge%d.ReturnValue" % i, "AbsoluteCoordinate": "@ssp.ReturnValue"})
        mu_.get("opp%d" % i, "PressPart"); mu_.call("oe%d" % i, K_STR, "EqualEqual_StrStr", inp={"A": "@opp%d.PressPart" % i, "B": part_})
        mu_.call("oa%d" % i, K_MATH, "BooleanAND", inp={"A": "@oe%d.ReturnValue" % i, "B": "@ou%d.ReturnValue" % i})
        mu_.call("oo%d" % i, K_MATH, "BooleanOR", inp={"A": over, "B": "@oa%d.ReturnValue" % i}); over = "@oo%d.ReturnValue" % i
    mu_.branch("bo", over)
    mu_.get("gm", "Manager"); mu_.get("gk", "Key"); mu_.call("x0", MGR, "Mod Field Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "value": "1.0"})
    mu_.self_("me1"); mu_.get("gm1", "Manager"); mu_.call("x1", MGR, "Begin Key Capture", inp={"self": "@gm1.Manager", "field": "@me1.self"})
    mu_.get("gm1a", "Manager"); mu_.call("x1a", MGR, "Arm Key Wait", inp={"self": "@gm1a.Manager"})   # this release is the starting click's: a mouse button from now on is a new press
    mu_.n("x2", "call_self", function="Step Choice", inp={"dir": "-1"}); mu_.n("x3", "call_self", function="Step Choice", inp={"dir": "1"})
    mu_.n("x4", "call_self", function="Step Number", inp={"sign": "-1.0"}); mu_.n("x5", "call_self", function="Step Number", inp={"sign": "1.0"})
    mu_.get("gm6", "Manager"); mu_.get("gsc", "Section"); mu_.call("x6", MGR, "Toggle Mod Section", inp={"self": "@gm6.Manager", "section": "@gsc.Section"})
    acts = [("Act", "x0"), ("KeyBg", ("x1", "x1a")), ("Prev", "x2"), ("Next", "x3"), ("Minus", "x4"), ("Plus", "x5"), ("HeadBtn", "x6")]
    mu_.set("clr", "PressPart", inp={"PressPart": ""})
    prev = "bo"
    for i, (p, act) in enumerate(acts):
        mu_.get("dp%d" % i, "PressPart"); mu_.call("de%d" % i, K_STR, "EqualEqual_StrStr", inp={"A": "@dp%d.PressPart" % i, "B": p}); mu_.branch("db%d" % i, "@de%d.ReturnValue" % i)
        mu_.chain(prev, "db%d" % i); mu_.chain("db%d" % i, *(act if isinstance(act, tuple) else (act,)), "clr"); prev = "db%d:else" % i
    mu_.chain(prev, "clr"); mu_.chain("bo:else", "clr")
    mu_.call("h", K_WBL, "Handled"); mu_.call("rel", K_WBL, "ReleaseMouseCapture", inp={"Reply": "@h.ReturnValue"}); mu_.link("rel.ReturnValue", "return.ReturnValue")
    mu_.n("r2", "return_new"); mu_.call("u", K_WBL, "Unhandled"); mu_.link("u.ReturnValue", "r2.ReturnValue")
    mu_.chain("entry", "bp", "bo"); mu_.chain("clr", "return"); mu_.chain("bp:else", "r2")
    # capture lost (window change, another capture): no press left hanging
    cl = G(); cl.set("clr", "PressPart", inp={"PressPart": ""}); cl.chain("entry", "clr")
    # Step Choice(dir): the next / previous option, round; Step Number(sign): - / + by Step (0 -> 1), clamped
    sch = G(); sch.get("go", "Options"); sch.call("n", K_ARR, "Array_Length", inp={"TargetArray": "@go.Options"})
    sch.get("gv", "Value"); sch.call("ri", K_MATH, "Round", inp={"A": "@gv.Value"})
    sch.call("a1", K_MATH, "Add_IntInt", inp={"A": "@ri.ReturnValue", "B": "@entry.dir"}); sch.call("a2", K_MATH, "Add_IntInt", inp={"A": "@a1.ReturnValue", "B": "@n.ReturnValue"})
    sch.call("n1", K_MATH, "Max", inp={"A": "@n.ReturnValue", "B": "1"}); sch.call("mod", K_MATH, "Percent_IntInt", inp={"A": "@a2.ReturnValue", "B": "@n1.ReturnValue"})
    sch.call("mf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@mod.ReturnValue"}); sch.n("rep", "call_self", function="Report", inp={"value": "@mf.ReturnValue"}); sch.chain("entry", "rep")
    snm = G(); snm.get("gst", "Step"); snm.call("sp0", K_MATH, "Greater_FloatFloat", inp={"A": "@gst.Step", "B": "0.0"}); snm.call("stp", K_MATH, "SelectFloat", inp={"A": "@gst.Step", "B": "1.0", "bPickA": "@sp0.ReturnValue"})
    snm.call("dlt", K_MATH, "Multiply_FloatFloat", inp={"A": "@stp.ReturnValue", "B": "@entry.sign"})
    snm.get("gv3", "Value"); snm.call("nv", K_MATH, "Add_FloatFloat", inp={"A": "@gv3.Value", "B": "@dlt.ReturnValue"})
    snm.get("gmn", "Min"); snm.get("gmx", "Max"); snm.call("ncl", K_MATH, "FClamp", inp={"Value": "@nv.ReturnValue", "Min": "@gmn.Min", "Max": "@gmx.Max"})
    snm.n("repn", "call_self", function="Report", inp={"value": "@ncl.ReturnValue"}); snm.chain("entry", "repn")
    # colours
    c = G(); ct = ["entry"]
    c.get("gt", "Type"); c.call("ih", K_MATH, "EqualEqual_NameName", inp={"A": "@gt.Type", "B": "Header"})
    c.call("lc", K_MATH, "SelectColor", inp={"A": mcol(c, "chd", "ColHead"), "B": mcol(c, "ctx", "ColText"), "bPickA": "@ih.ReturnValue"})
    text_color(c, "tl", "Label", "@lc.ReturnValue", ct); text_color(c, "tv", "ValText", mcol(c, "cdim", "ColTextDim"), ct); text_color(c, "tc", "ChoiceText", mcol(c, "ctx2", "ColText"), ct)
    for i, wn in enumerate(("PrevText", "NextText", "ActText")): text_color(c, "tk%d" % i, wn, mcol(c, "clk%d" % i, "ColLink"), ct)
    brush(c, "bnb", "NumBg", mcol(c, "cnb", "ColInput"), ct); theme_edit(c, "NumEdit", ct, pre="n"); text_color(c, "tif", "InfoText", mcol(c, "ctx4", "ColText"), ct)
    for i, wn in enumerate(("MinusText", "PlusText")): text_color(c, "tp%d" % i, wn, mcol(c, "clp%d" % i, "ColLink"), ct)
    brush(c, "beb", "EditBg", mcol(c, "cch", "ColInput"), ct); text_color(c, "tky", "KeyText", mcol(c, "clky", "ColLink"), ct)
    text_color(c, "thd", "HeadText", mcol(c, "chd2", "ColHead"), ct)
    for i, wn in enumerate(("FoldOpen", "FoldClosed")):   # the fold triangles like the links
        c.get("gfi%d" % i, wn); c.call("sfi%d" % i, E_IMAGE, "SetColorAndOpacity", inp={"self": "@gfi%d.%s" % (i, wn), "InColorAndOpacity": mcol(c, "cfi%d" % i, "ColLink")}); ct.append("sfi%d" % i)
    theme_edit(c, "Edit", ct); theme_check(c, "Check", ct)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ct.append("sbc")   # like the panel's sliders (Apply Theme)
    c.chain(*ct)
    return blueprint(W_MODFIELD, E_USERWIDGET,
                     variables=[var("Manager", "object:" + MGR), var("Key", "name"), var("Type", "name"), var("NoQuickMenu", "bool"), var("Min", "float"), var("Max", "float"), var("Step", "float"),
                                var("Options", "text", "array"), var("Value", "float"), var("ColorValue", S_LINCOLOR), var("TextValue", "string"),
                                var("KeyValue", mu.KEY_TYPE), var("NoKey", mu.KEY_TYPE), var("Capturing", "bool"),   # NoKey: never set - the empty key
                                var("PressPart", "string"),   # the part pressed and not yet released
                                var("NumShown", "string"),   # the text the number field shows for Value; anything else in it was typed
                                var("Section", "name"),   # a header: the id of its section (Set Fold), None = nothing to fold
                                var("Live", "bool", default="true"), var("Greyed", "bool"),   # the mod's actor is there (Set Enabled); the mod greys the field (Set Greyed)
                                var("OwnHint", "bool"),   # AltUI's own row (Rebuild Mod Fields: pak AltUI): greyed shows Tip_ConvertedOnly (Apply Enabled)
                                var("PicMarked", "bool")],   # Picture: a value has been marked (Set Text marks the first one whatever it is)
                     functions=[fn("Init", [param("field", "struct:" + mu.FIELD_STRUCT)], graph=g),
                                fn("Slider Value", [param("pos", "float")], [param("value", "float")], graph=sv, pure=True),
                                fn("Slider Pos", [param("value", "float")], [param("pos", "float")], graph=sp, pure=True),
                                fn("Update Text", graph=ut), fn("Set Value", [param("value", "float")], graph=sv2), fn("Set Enabled", [param("yes", "bool")], graph=se), fn("Set Greyed", [param("greyed", "bool")], graph=sgr), fn("Apply Enabled", graph=ae), fn("Set Fold", [param("section", "name"), param("state", "int")], graph=sf),
                                fn("Set Color", [param("color", S_LINCOLOR)], graph=sc), fn("Set Text", [param("text", "string")], graph=st),
                                fn("Mark Pic", [param("file", "string")], graph=mpk), fn("Add Pic Chip", [param("widget", "object:" + E_WIDGET)], graph=apc), fn("Set Pic Hint", [param("text", "text")], graph=sph),
                                fn("Report", [param("value", "float")], graph=rp), compute_fn(c),
                                fn("Set Key", [param("pressed", mu.KEY_TYPE)], graph=sk), fn("Mark Press", [param("part", "string")], graph=mp), fn("Set Capturing", [param("on", "bool")], graph=scp), fn("Update Key Text", graph=uk),
                                fn("Tick", override=True, graph=tk), fn("OnMouseButtonDown", override=True, graph=md), fn("OnMouseButtonUp", override=True, graph=mu_),
                                fn("OnMouseCaptureLost", override=True, graph=cl), fn("Step Choice", [param("dir", "int")], graph=sch), fn("Step Number", [param("sign", "float")], graph=snm), keep_typing_fn(["Edit", "NumEdit"])],
                     widget_tree=tree, defaults=HAND)


# ---------------- W_FaceRow (one entry of the face tab: tick = own value / off = the game's animation, slider, value) ----------------
W_FACEROW = M + "/W_FaceRow"


def w_face_row():
    """Checkbox and slider polled in Tick like W_ModField. Moving the slider ticks the box; every change goes to
    Manager.Face Row Changed(key, fixed, value). Fixed/Value are what the manager set last or what was reported last,
    so neither side echoes the other. Value 0..Range, a bipolar row (gaze, face shape) -Range..Range with the slider centre at 0;
    Range is 1.0 unless the manager sets it (face shape rows: face_shape.RANGE = 1.25, shown up to "125 %")."""
    vc = {"VerticalAlignment": "VAlign_Center"}
    tree = w(E_BORDER, "Bg", props={"BrushColor": COL_NONE, "Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
        w(U_HBOX, "Row", children=[
            sizebox("CheckWrap", 34, 34, [w(U_SCALE, "CheckScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "Check", props={"WidgetStyle": check_style(CHECK_SIZE)})])], slot=vc),
            sizebox("LabelBox", 240, 24, [text("Label", "Face", 13, slot=vc)], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)}),
            # slider fills (120..360), the value keeps its room: fixed widths pushed the value past the right edge (game test 2026-10-03)
            w(U_SIZE, "SldBox", props={"bOverride_MinDesiredWidth": True, "MinDesiredWidth": sz(120), "bOverride_MaxDesiredWidth": True, "MaxDesiredWidth": sz(360),
                                       "bOverride_HeightOverride": True, "HeightOverride": sz(24)}, slot=dict(vc, Size="(SizeRule=Fill,Value=1)"),
              children=[w(E_SLIDER, "Sld", props={"Value": 0.0, "StepSize": 0.01, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                  "WidgetStyle": "(BarThickness=5.0)"})]),
            sizebox("ValBox", 90, 24, [text("ValText", "", 12, GREY, slot=vc)], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)})])])
    check_layers(tree)
    # Init(key, caption, bipolar)
    g = G(); g.set("sk", "Key", inp={"Key": "@entry.key"}); g.set("sb", "Bipolar", inp={"Bipolar": "@entry.bipolar"})
    g.get("gl", "Label"); g.call("stl", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"})
    g.n("cc", "call_self", function="Compute Colors"); g.chain("entry", "sk", "sb", "stl", "cc")
    # Slider Pos(value) / Slider Value(pos): value / Range, bipolar maps -1..1 of that onto the whole bar; values to 0.01
    sp = G(); sp.get("gb", "Bipolar"); sp.get("gr", "Range"); sp.call("nv", K_MATH, "Divide_FloatFloat", inp={"A": "@entry.value", "B": "@gr.Range"})
    sp.call("a1", K_MATH, "Add_FloatFloat", inp={"A": "@nv.ReturnValue", "B": "1.0"}); sp.call("h", K_MATH, "Multiply_FloatFloat", inp={"A": "@a1.ReturnValue", "B": "0.5"})
    sp.call("sel", K_MATH, "SelectFloat", inp={"A": "@h.ReturnValue", "B": "@nv.ReturnValue", "bPickA": "@gb.Bipolar"}); sp.link("sel.ReturnValue", "return.pos")
    sv = G(); sv.get("gb", "Bipolar"); sv.call("m2", K_MATH, "Multiply_FloatFloat", inp={"A": "@entry.pos", "B": "2.0"}); sv.call("s1", K_MATH, "Subtract_FloatFloat", inp={"A": "@m2.ReturnValue", "B": "1.0"})
    sv.call("sel", K_MATH, "SelectFloat", inp={"A": "@s1.ReturnValue", "B": "@entry.pos", "bPickA": "@gb.Bipolar"})
    sv.get("gr", "Range"); sv.call("xr", K_MATH, "Multiply_FloatFloat", inp={"A": "@sel.ReturnValue", "B": "@gr.Range"})
    sv.call("x100", K_MATH, "Multiply_FloatFloat", inp={"A": "@xr.ReturnValue", "B": "100.0"}); sv.call("rnd", K_MATH, "Round", inp={"A": "@x100.ReturnValue"})
    sv.call("rf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@rnd.ReturnValue"}); sv.call("d", K_MATH, "Divide_FloatFloat", inp={"A": "@rf.ReturnValue", "B": "100.0"}); sv.link("d.ReturnValue", "return.value")
    # Update Look: "N %" (bipolar with sign) or "game"; slider dimmed while the game decides
    ul = G(); ul.get("gv", "Value"); ul.call("x", K_MATH, "Multiply_FloatFloat", inp={"A": "@gv.Value", "B": "100.0"}); ul.call("r", K_MATH, "Round", inp={"A": "@x.ReturnValue"})
    ul.call("i2s", K_STR, "Conv_IntToString", inp={"InInt": "@r.ReturnValue"}); ul.call("pc", K_STR, "Concat_StrStr", inp={"A": "@i2s.ReturnValue", "B": " %"})
    ul.get("gb", "Bipolar"); ul.call("pos", K_MATH, "Greater_IntInt", inp={"A": "@r.ReturnValue", "B": "0"}); ul.call("sg", K_MATH, "BooleanAND", inp={"A": "@gb.Bipolar", "B": "@pos.ReturnValue"})
    ul.call("pl", K_STR, "Concat_StrStr", inp={"A": "+", "B": "@pc.ReturnValue"}); ul.call("ps", K_MATH, "SelectString", inp={"A": "@pl.ReturnValue", "B": "@pc.ReturnValue", "bPickA": "@sg.ReturnValue"})
    ul.get("gf0", "Fixed"); ul.get("gsh", "Shape"); ul.call("gf", K_MATH, "BooleanOR", inp={"A": "@gf0.Fixed", "B": "@gsh.Shape"})   # a face shape row: "0 %", never "game", never dimmed
    ul.call("txt", K_MATH, "SelectString", inp={"A": "@ps.ReturnValue", "B": mts(ul, "tg", "Lbl_FaceGame"), "bPickA": "@gf.ReturnValue"})
    ul.call("t", K_TXT, "Conv_StringToText", inp={"InString": "@txt.ReturnValue"}); ul.get("gvt", "ValText"); ul.call("st", E_TEXT, "SetText", inp={"self": "@gvt.ValText", "InText": "@t.ReturnValue"})
    ul.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.35", "bPickA": "@gf.ReturnValue"}); ul.get("gsb", "SldBox"); ul.call("ro", E_WIDGET, "SetRenderOpacity", inp={"self": "@gsb.SldBox", "InOpacity": "@op.ReturnValue"})
    ul.chain("entry", "st", "ro")
    # Set State(fixed, value): from the manager, or after a change of the player's
    ss = G(); ss.set("sf", "Fixed", inp={"Fixed": "@entry.fixed"}); ss.set("sv", "Value", inp={"Value": "@entry.value"})
    ss.get("gc", "Check"); ss.call("sc", E_CHECK, "SetIsChecked", inp={"self": "@gc.Check", "InIsChecked": "@entry.fixed"})
    ss.n("pos", "call_self", function="Slider Pos", inp={"value": "@entry.value"}); ss.get("gsl", "Sld"); ss.call("ssl", E_SLIDER, "SetValue", inp={"self": "@gsl.Sld", "InValue": "@pos.pos"})
    ss.n("ul", "call_self", function="Update Look"); ss.chain("entry", "sf", "sv", "sc", "ssl", "ul")
    # Tick: slider moved -> fixed with that value; else the box flipped -> fixed/free with the value as it is
    tk = G(); tk.get("gsl", "Sld"); tk.call("gsv", E_SLIDER, "GetValue", inp={"self": "@gsl.Sld"}); tk.n("sval", "call_self", function="Slider Value", inp={"pos": "@gsv.ReturnValue"})
    tk.get("gv", "Value"); tk.call("same", K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@sval.value", "B": "@gv.Value", "ErrorTolerance": "0.006"})
    tk.get("gsw", "Switch"); tk.branch("switch", "@gsw.Switch"); tk.branch("bm", "@same.ReturnValue")
    tk.n("s1", "call_self", function="Set State", inp={"fixed": "true", "value": "@sval.value"})
    tk.get("gsh", "Shape"); tk.branch("bsh", "@gsh.Shape"); tk.call("sab", K_MATH, "Abs", inp={"A": "@sval.value"})
    tk.call("snz", K_MATH, "GreaterEqual_FloatFloat", inp={"A": "@sab.ReturnValue", "B": "0.005"})
    tk.n("s1s", "call_self", function="Set State", inp={"fixed": "@snz.ReturnValue", "value": "@sval.value"})
    tk.get("gc", "Check"); tk.call("ic", E_CHECK, "IsChecked", inp={"self": "@gc.Check"}); tk.get("gf", "Fixed")
    tk.call("flip", K_MATH, "NotEqual_BoolBool", inp={"A": "@ic.ReturnValue", "B": "@gf.Fixed"}); tk.branch("bc", "@flip.ReturnValue")
    tk.get("gv2", "Value"); tk.n("s2", "call_self", function="Set State", inp={"fixed": "@ic.ReturnValue", "value": "@gv2.Value"})
    tk.get("gm", "Manager"); tk.get("gk", "Key"); tk.get("gf2", "Fixed"); tk.get("gv3", "Value")
    tk.call("rep", MGR, "Face Row Changed", inp={"self": "@gm.Manager", "key": "@gk.Key", "fixed": "@gf2.Fixed", "value": "@gv3.Value"})
    tk.chain("entry", "switch", "bc", "s2", "rep"); tk.chain("switch:else", "bm", "bc"); tk.chain("bm:else", "bsh", "s1s", "rep"); tk.chain("bsh:else", "s1", "rep")
    # Set Switch: a plain on/off row (mutation veins / eyes) - slider and value hidden (Hidden keeps the rows aligned), the box alone reports
    sw = G(); sw.set("ss", "Switch", inp={"Switch": "true"})
    sw.get("gsb", "SldBox"); sw.call("h1", E_WIDGET, "SetVisibility", inp={"self": "@gsb.SldBox", "InVisibility": "Hidden"})
    sw.get("gvt", "ValText"); sw.call("h2", E_WIDGET, "SetVisibility", inp={"self": "@gvt.ValText", "InVisibility": "Hidden"})
    sw.chain("entry", "ss", "h1", "h2")
    # Set Supported(enabled): a row that needs a converted body (eyes: ABP_BodyScale) - Mark Converted Only first; others ignore it
    su = G(); su.get("gnc", "ConvertedOnly"); su.branch("bnc", "@gnc.ConvertedOnly"); tail = []
    converted_only(su, "cv_", "Row", "Bg", tail, tip_var="SupportTip"); su.chain("entry", "bnc", tail[0][0])
    mk = G(); mk.set("s", "ConvertedOnly", inp={"ConvertedOnly": "true"}); mk.chain("entry", "s")
    # Mark Shape(since): a face shape row (face_shape.py) - no box (0 = unchanged, nothing left to the game; Hidden keeps the rows aligned);
    # Since = the slider's first face morph version (face_shape.ENTRIES), read back by the manager's Apply Body Support
    msh = G(); msh.set("s", "Shape", inp={"Shape": "true"}); msh.set("si", "Since", inp={"Since": "@entry.since"})
    msh.get("gcw", "CheckWrap"); msh.call("h", E_WIDGET, "SetVisibility", inp={"self": "@gcw.CheckWrap", "InVisibility": "Hidden"})
    msh.chain("entry", "s", "si", "h")
    # Set Support Tip(tip): the greyed-out tooltip instead of Tip_ConvertedOnly (face shape: Face Shape Supported.tip); before Set Supported
    stp = G(); stp.set("s", "SupportTip", inp={"SupportTip": "@entry.tip"}); stp.chain("entry", "s")
    # colours
    c = G(); ct = ["entry"]
    text_color(c, "tl", "Label", mcol(c, "ctx", "ColText"), ct); text_color(c, "tv", "ValText", mcol(c, "cdim", "ColTextDim"), ct)
    c.get("gsl", "Sld"); c.call("sbc", E_SLIDER, "SetSliderBarColor", inp={"self": "@gsl.Sld", "InValue": mcol(c, "csl", "ColSlider")}); ct.append("sbc")
    theme_check(c, "Check", ct)
    c.chain(*ct)
    return blueprint(W_FACEROW, E_USERWIDGET,
                     variables=[var("Manager", "object:" + MGR), var("Key", "name"), var("Bipolar", "bool"), var("Fixed", "bool"), var("Value", "float"), var("Switch", "bool"), var("ConvertedOnly", "bool"), var("Shape", "bool"), var("Since", "int"), var("SupportTip", "text"),
                                var("Range", "float", default="1.0")],   # set by the manager before Set State (face shape rows: face_shape.RANGE)
                     functions=[fn("Init", [param("key", "name"), param("caption", "text"), param("bipolar", "bool")], graph=g),
                                fn("Slider Pos", [param("value", "float")], [param("pos", "float")], graph=sp, pure=True),
                                fn("Slider Value", [param("pos", "float")], [param("value", "float")], graph=sv, pure=True),
                                fn("Update Look", graph=ul), fn("Set State", [param("fixed", "bool"), param("value", "float")], graph=ss),
                                fn("Set Switch", graph=sw), fn("Set Supported", [param("enabled", "bool")], graph=su), fn("Mark Converted Only", graph=mk),
                                fn("Mark Shape", [param("since", "int")], graph=msh), fn("Set Support Tip", [param("tip", "text")], graph=stp),
                                compute_fn(c), fn("Tick", override=True, graph=tk)],
                     widget_tree=tree)


# ---------------- W_HairSwatch (natural hair colour: colour square, frame when it is the current colour, tooltip) ----------------
def w_hair_swatch():
    tree = sizebox("Box", 30, 30, [roundbox("Frame", COL_FRAME, 2, [roundbox("Fill", "(R=0.5,G=0.5,B=0.5,A=1)", 0, None)])])
    g = G(); g.set("sk", "Key", inp={"Key": "@entry.key"})
    g.get("gf", "Fill"); g.call("sb", E_BORDER, "SetBrushColor", inp={"self": "@gf.Fill", "InBrushColor": "@entry.color"})
    g.call("sel", K_MATH, "SelectColor", inp={"A": mcol(g, "cfs", "ColFrameHover"), "B": mcol(g, "cfn", "ColFrame"), "bPickA": "@entry.selected"})
    g.get("gfr", "Frame"); g.call("sf", E_BORDER, "SetBrushColor", inp={"self": "@gfr.Frame", "InBrushColor": "@sel.ReturnValue"})
    g.call("gop", E_USERWIDGET, "GetOwningPlayer"); g.call("ctt", K_WBL, "Create", inp={"WidgetType": W_TOOLTIP, "OwningPlayer": "@gop.ReturnValue"}); g.cast("ctc", W_TOOLTIP, "@ctt.ReturnValue")
    g.get("gmt", "Manager"); g.n("stm", "set", var="Manager", cls=W_TOOLTIP, inp={"self": "@ctc.AsW_Tooltip", "Manager": "@gmt.Manager"})
    g.call("tti", W_TOOLTIP, "Init", inp={"self": "@ctc.AsW_Tooltip", "text": "@entry.tip"}); g.get("gb", "Box"); g.call("tt", E_WIDGET, "SetToolTip", inp={"self": "@gb.Box", "Widget": "@ctc.AsW_Tooltip"})
    g.chain("entry", "sk", "sb", "sf", "ctt", "stm", "tti", "tt")
    return blueprint(W_HSWATCH, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Key", "name")],
                     functions=[fn("Init", [param("key", "name"), param("color", S_LINCOLOR), param("tip", "text"), param("selected", "bool")], graph=g),
                                mouse_down_override("Hair Swatch Clicked", "Hair Swatch Clicked", "Key", pin="key")], widget_tree=tree, defaults=HAND)


# ---------------- W_AltUI (Panel) ----------------
BODY_ROWS = [("Breast", "Breast"), ("Waist", "Waist")]   # the game has no hip morph (Makeup_Save.Hip is an unused remnant)
SCALE_ROWS = [("Sc" + k, k) for k in bg.SLIDER_ORDER]   # bone-scale sliders (ABP_BodyScale), captions via Lbl_Sc<Key>; row order = SLIDER_ORDER
OPTION_ROWS = [("Scroll", "Scroll speed"), ("Scale", "Tile size"), ("OutfitScale", "Outfit tile size"), ("LookScale", "Look tile size"), ("RagScale", "Ragdoll tile size"), ("InvScale", "Inventory tile size"), ("OutfitCols", "Outfit pieces per row"), ("OutfitRows", "Outfit rows of pieces"), ("Fov", "Camera FOV (Jodi view)"), ("Dist", "Camera distance (Jodi view)"), ("Height", "Camera height (Jodi view)"), ("GroupLen", "Group names: max. characters"), ("ChipH", "Group chip area: max. height"),
               ("BgAlpha", "Background opacity"), ("TileAlpha", "Tile opacity"), ("QuickAlpha", "Quick menu opacity"), ("WalkSpeed", "Walk speed"), ("RunSpeed", "Run speed"), ("RagWheel", "Ragdoll lift per wheel notch"), ("SlowMo", "Slow motion speed"), ("HandRange", "Range"), ("HandBatch", "Items per round"), ("BgImgAlpha", "Pattern opacity"), ("BgHue", "Hue"), ("BgSepia", "Sepia"), ("BtnHue", "Hue"), ("BtnSepia", "Sepia")]   # sliders of Get/Set Option Values (the last two sit in the theme block)
OPT_CATS = ["General", "Tiles", "Groups", "Camera", "Controls", "Move", "Fly", "Hand", "Map", "Theme", "Conflicts", "Tabs"]   # Options page: left list (key = widget OptCat_<key>, text OptCat_<key>)
OPTION_ROWS_MAIN = 12   # the first rows sit in the options block, the rest below the theme grid
IMG_ROWS = ["BgImgAlpha", "BgHue", "BgSepia", "BtnHue", "BtnSepia"]   # ... except these: they sit with their picture (image block)
PANEL_TEXTS = [("search", "Search"), ("chipsearch", "ChipSearch"), ("onlyowned", "LblOwned"), ("onlyfav", "LblFav"), ("onlyvanilla", "LblVanilla"), ("onlyworn", "LblOnlyWorn"), ("favorites", "FavHeader"), ("all", "AllHeader"), ("listhint", "ListHint"),
               ("lookonlyfav", "LblLookFav"), ("lookonlyworn", "LblLookWorn"), ("lookfavorites", "LookFavHeader"), ("lookall", "LookAllHeader"), ("favtop", "LblFavTop"),
               ("worn", "BagWornHeader"), ("inbag", "BagListHeader"), ("bagempty", "BagEmpty"), ("breast", "LblBreast"), ("waist", "LblWaist"),
               ("scbreast", "LblScBreast"), ("scwaist", "LblScWaist"), ("scglutes", "LblScGlutes"), ("scthighs", "LblScThighs"), ("sccalves", "LblScCalves"), ("scarms", "LblScArms"), ("schands", "LblScHands"), ("scfeet", "LblScFeet"), ("scheight", "LblScHeight"),
               ("scroll", "LblScroll"), ("scale", "LblScale"), ("quickalpha", "LblQuickAlpha"), ("outfitscale", "LblOutfitScale"), ("lookscale", "LblLookScale"), ("ragscale", "LblRagScale"), ("invscale", "LblInvScale"), ("outfitcols", "LblOutfitCols"), ("outfitrows", "LblOutfitRows"), ("fov", "LblFov"), ("dist", "LblDist"), ("height", "LblHeight"), ("grouplen", "LblGroupLen"), ("chiph", "LblChipH"), ("unlimited", "LblUnlimited"), ("layout", "LblLayout"),
               ("language", "LblLanguage"), ("placeholder", "PlaceholderText"), ("pan", "LblPan"), ("camright", "LblCamRight"), ("nude", "LblNude"), ("merge", "LblMerge"), ("mergemods", "LblMergeMods"), ("chipsearchopt", "LblChipSearch"), ("tipnoprefix", "LblTipNoPrefix"), ("tipnoids", "LblTipNoIds"), ("kodexall", "LblKodexAll"), ("moveon", "LblMoveOn"), ("walkspeed", "LblWalkSpeed"), ("runspeed", "LblRunSpeed"), ("walkstyle", "LblWalkStyle"), ("runstyle", "LblRunStyle"), ("idlestyle", "LblIdleStyle"), ("conflicts", "LblConflicts"), ("conflictshint", "LblConflictsHint"), ("multislots", "LblMultiSlots"), ("multislotshint", "LblMultiSlotsHint"), ("unowned", "LblUnowned"), ("scalehint", "LblScaleHint"),
               ("theme", "LblTheme"), ("bgalpha", "LblBgAlpha"), ("bgimgalpha", "LblBgImgAlpha"), ("tilealpha", "LblTileAlpha"), ("key", "LblKey"), ("onlymods", "LblOnlyMods"), ("casesens", "LblCaseSens"), ("managesearch", "ManageSearch"), ("looksearch", "LookSearch"), ("lookchipsearch", "LookChipSearch"), ("hdrname", "HdrName"), ("hdrdisplay", "HdrDisplay"), ("hdrorigin", "HdrOrigin"), ("hdrcontent", "HdrContent"), ("posesearch", "PoseSearch"), ("invsearch", "InvSearch"), ("posefavorites", "PoseFavHeader"), ("poseall", "PoseAllHeader"), ("weaponsearch", "WeaponSearch"), ("weaponfavorites", "WeaponFavHeader"), ("weaponall", "WeaponAllHeader"), ("weaponmodels", "WeaponModelHeader"), ("weaponsounds", "WeaponSoundHeader"), ("tabshint", "LblTabsHint"), ("quickkey", "LblQuickKey"), ("quickinwheel", "LblQuickInWheel"), ("tabstyle", "LblTabStyle"), ("tabiconpos", "LblTabIconPos"), ("tabrow", "LblTabRow"), ("taborder", "LblTabOrder"), ("bgimage", "LblBgImage"), ("bgfit", "LblBgFit"), ("bghalign", "LblBgHAlign"), ("bgvalign", "LblBgVAlign"), ("btnimage", "LblBtnImage"), ("bghue", "LblBgHue"), ("bgsepia", "LblBgSepia"), ("bginv", "LblBgInv"), ("imgthumbs", "LblImgThumbs"), ("btnhue", "LblBtnHue"), ("btnsepia", "LblBtnSepia"), ("btninv", "LblBtnInv"), ("themesave", "LblThemeSave"), ("themename", "ThemeNameEdit"), ("themepresets", "LblThemePresets"), ("themepresetshint", "ThemePresetsHint"), ("managechipsearch", "ManageChipSearch"), ("quickcontrol", "LblQuickControl"), ("quickkeywidth", "QuickKeyWidth"), ("invbag", "InvBagTitle"), ("folbag", "FolBagTitle"), ("folbox", "FolBoxTitle"), ("invbox", "InvBoxTitle"), ("invcat", "InvCatTitle"), ("invcatalog", "LblInvCatalog"), ("invautoequip", "LblInvAutoEquip"), ("weaponattach", "WeaponAttachHeader")]   # parameter of Set Strings -> widget name (order = gen_manager_ui.PANEL_STRINGS)
PANEL_TEXTS += [("sc" + k.lower(), "LblSc" + k) for k in [k for k in bg.SLIDER_ORDER if k not in bg.FIRST_ROWS]] + [("scgrp" + h[len("Lbl_ScGrp"):].lower(), "LblScGrp" + h[len("Lbl_ScGrp"):]) for h in bg.GROUP_HEADS.values()]   # 2026-10-09 body-physics rows + group headings
PANEL_TEXTS += [("ragwheel", "LblRagWheel"), ("slowmo", "LblSlowMo")]   # 2026-10-11 sliders
PANEL_TEXTS += [("hdr" + k.lower(), "Hdr" + k) for k in ("ThemeColors", "BgPic", "BtnPic", "ThemeSchemes")]   # 2026-10-16 Options > Theme sections
PANEL_TEXTS += [("slowmoon", "LblSlowMoOn")]
PANEL_TEXTS += [("officejump", "LblOfficeJump")]
PANEL_TEXTS += [("footik", "LblFootIK"), ("footcontact", "LblFootContact"), ("footikhint", "HintFootIK")]   # 2026-11-09 Foot IK (BP_AltUIFootIK)
PANEL_TEXTS += [("clothfit", "LblClothFit"), ("clothfithint", "HintClothFit")]
PANEL_TEXTS += [("folrun", "LblFolRun"), ("folrunhint", "HintFolRun"), ("foldirect", "LblFolDirect"), ("foldirecthint", "HintFolDirect")]   # 2026-12-19 followers run outside the play area   # 2026-11-15 clothes follow the body shape
PANEL_TEXTS += [("invautostory", "LblInvAutoStory")]
PANEL_TEXTS += [("freenocollide", "LblFreeNoCollide"), ("freenolimit", "LblFreeNoLimit")]   # 2026-10-16 free camera options
PANEL_TEXTS += [("playwheelzoom", "LblPlayWheelZoom"), ("tiltpaneloff", "LblTiltPanelOff")]   # 2026-10-25 camera in play
PANEL_TEXTS += [("handon", "LblHandOn"), ("handnohand", "LblHandNoHand"), ("handrange", "LblHandRange"), ("handbatch", "LblHandBatch")]
import flight_ui as flu
FLY_CHECKS = [("FlyLook", "Flying look: her whole body flies"), ("FlyDoubleTap", "Double-tap Space starts and stops flying"), ("FlyMouseSteer", "Mouse steers her (off = look around her freely)"),
              ("FlyHairFloat", "Hair floats"), ("FlyClothFloat", "Clothes float")]   # Options > Fly (flight_ui.py); the sliders sit between the third and fourth
FLY_SLIDER_CAPS = {"FlyLooseness": "Looseness (serious ... noodles)", "FlyLean": "Lean (%, 0 = upright, 100 = normal)"}
FLY_SLIDERS = [(k, FLY_SLIDER_CAPS[k]) for k, _, _, _ in flu.FLY_SLIDERS]
MAP_SLIDERS = [("MiniSize", "Minimap size"), ("MiniMargin", "Distance from the edge"), ("MiniZoom", "Minimap view (metres across)")]   # Options > Map (navmap.py)
PANEL_TEXTS += [("mapenablehint", "HintMapEnable")]   # 2026-12-02 the map off by default: the note under its "switch on" button
PANEL_TEXTS += [("mapon", "LblMapOn"), ("maponhint", "HintMapOn"), ("maplegend", "LblMapLegend"), ("maponestyle", "LblMapOneStyle"), ("maponestylehint", "HintMapOneStyle"), ("minion", "LblMiniOn"), ("minihidefree", "LblMiniHideFree"), ("minihidephoto", "LblMiniHidePhoto"), ("minihiderag", "LblMiniHideRag"), ("minicorner", "LblMiniCorner"), ("minishape", "LblMiniShape")] + [(k.lower(), "Lbl" + k) for k, _ in MAP_SLIDERS]   # Options > Map   # 2026-10-25 invisible hand
PANEL_TEXTS += [("flylook", "LblFlyLook"), ("flydoubletap", "LblFlyDoubleTap"), ("flydoubletaphint", "HintFlyDoubleTap"), ("flymousesteer", "LblFlyMouseSteer"), ("flyhairfloat", "LblFlyHairFloat"), ("flyclothfloat", "LblFlyClothFloat")] + [(k.lower(), "Lbl" + k) for k, _ in FLY_SLIDERS]   # Options > Fly (Jodi's Flight)
PANEL_TEXTS += [("nonotices", "LblNoNotices"), ("tvalways", "LblTvAlways")]   # 2026-10-16 no notices at all   # 2026-10-16 free camera options   # 2026-10-12 slow motion on / off next to its slider
PANEL_TEXTS += [("hairfavorites", "HairFavHeader"), ("hairall", "HairAllHeader")]   # 2026-10-15 favourites block of the Coiffure tab
PANEL_TEXTS += [("keybinds", "LblKeyBinds")]   # 2026-10-15 own keys (Options › Quick menu)
PANEL_TEXTS += [("hairsearch", "HairSearch")]   # 2026-10-20 search on the Coiffure tab
PANEL_TEXTS += [("objsearch", "ObjSearch")]   # 2026-10-23 search on the Objects tab
PANEL_TEXTS += [("objload", "LblObjLoad")]   # 2026-11-13 Objects: "Load" (tile pictures)
OBJ_LIGHT_NUMS = ("Bright", "Range", "Cone")   # Objects › Selected › Light: the number fields ValObjLight<k> (Set Obj Light Texts, Get Obj Light "<pin> typed")
PANEL_TEXTS += [("objlighton", "LblObjLightOn"), ("objlightbright", "LblObjLightBright"), ("objlightrange", "LblObjLightRange"), ("objlightcone", "LblObjLightCone"), ("objlightoffset", "LblObjLightOffset"), ("objlightshadows", "LblObjLightShadows")]   # Objects › Selected › Light
PANEL_TEXTS += [("actsearch", "ActSearch")]   # 2026-10-26 search on the Actions tab
PANEL_TEXTS += [("runmodhint", "HintRunMod"), ("idlemodhint", "HintIdleMod")]   # 2026-10-28 walk / run mods: paused sides
PANEL_TEXTS += [("drawersopt", "LblDrawers"), ("chipsopt", "LblChips"), ("lookdamage", "LblLookDamage"), ("damagepersist", "LblDamagePersist")]   # 2026-11-22 Options > Groups: drawers / group chips on and off
THEME_COLS = 5   # theme grid: fixed columns (entries fill column-wise), the wrap box wraps whole columns on narrow panels
THEME_REFRESH = [("TopTabs", W_TOP), ("TabChips", W_SUB), ("QuickKeyLinks", W_TXT), ("LayoutChips", W_SUB), ("UnownedChips", W_SUB), ("ThemePresetChips", W_SUB), ("ManageChips", W_SUB), ("ModTabChips", W_TOP), ("ModTabChipsFixed", W_TOP), ("ModFigureChips", W_SUB), ("ManageChipSearchLinks", W_TXT), ("ThemeSaveLinks", W_TXT), ("TabStyleChips", W_SUB), ("TabIconPosChips", W_SUB), ("TabRowChips", W_SUB), ("TabOrderChips", W_SUB), ("BgImageChips", W_SUB), ("BgFitChips", W_SUB), ("BgHAlignChips", W_SUB), ("MiniCornerChips", W_SUB), ("MiniShapeChips", W_SUB), ("BgVAlignChips", W_SUB), ("BtnImageChips", W_SUB), ("BgInvChips", W_SUB), ("ImgThumbsChips", W_SUB), ("BtnInvChips", W_SUB), ("LangChips", W_SUB), ("KeyChips", W_SUB), ("MultiSlotChips", W_SUB), ("StatusLinks", W_TXT), ("StatusRight", W_TXT), ("StatusLeft", W_TXT)] + [("ThemeCol%d" % i, W_SWATCH) for i in range(THEME_COLS)]
BODY_PRESET_MAX_H = 176   # one row of square preset tiles (164) + padding: more scroll
MOD_FIXED_MAX_H = 300   # fixed head of a mod page (the fields before its Pin row): about half of the field area, beyond that it scrolls in itself
SUBTABS_MAX_H, SUBTABS_MAX_H_MAX = 112, 500   # default ~3.5 chip rows (80 showed 2.5); option range (unscaled units, x SC at runtime)
SCROLL_PAGES = ["LeftScroll", "SubTabsScroll", "BodyChipsScroll", "BodyPresetScroll", "BodySliderScroll", "LookSubTabsScroll", "ManageSubTabsScroll", "ListScroll", "OutfitScroll", "LooksScroll", "ContentScroll", "BagScroll", "HairScroll", "LookCatScroll", "LookScroll", "OptionsScroll", "ManageCatScroll", "ManageScroll", "PoseCatScroll", "PoseSubTabsScroll", "PoseScroll", "WeaponCatScroll", "WeaponSubTabsScroll", "WeaponScroll", "FaceGroupScroll", "FaceScroll", "KodexCatScroll", "KodexScroll", "RagScroll", "InvBagScroll", "InvBoxScroll", "InvCatScroll", "FolBagScroll", "FolBoxScroll", "FolScroll", "TvScroll", "NavScroll", "EnemyScroll", "ObjScroll", "ObjCatScroll", "ActScroll", "ActCatScroll", "ModFieldScroll", "ModFixedScroll"]
# panel-owned texts coloured by Apply Theme: widget -> derived colour
PANEL_TEXT_COLORS = {"ColHead": ["MatPickTitle", "HdrThemeColors", "HdrBgPic", "HdrBtnPic", "HdrThemeSchemes", "FolBagTitle", "FolBoxTitle", "InvBagTitle", "InvBoxTitle", "InvCatTitle", "KodexTitle", "LblQuickControl", "LblQuickInWheel", "LblKeyBinds", "BagWornHeader", "BagListHeader", "FavHeader", "LookFavHeader", "HairFavHeader", "PoseFavHeader", "WeaponFavHeader", "LblTheme", "ContentTitle", "LblConflicts", "LblMultiSlots"],
                     "ColTextDim": ["ActHint", "FolHint", "FolBagNote", "InvBagNote", "InvWeightText", "RagHint", "RagPresetsHint", "ModHint", "FaceHint", "LblTabsHint", "ThemePresetsHint", "LblQuickKeyHint", "KeyBindHint", "AllHeader", "LookAllHeader", "HairAllHeader", "PoseAllHeader", "WeaponAllHeader", "WeaponModelHeader", "ListHint", "BagEmpty", "PlaceholderText", "HdrName", "HdrDisplay", "HdrOrigin", "LblConflictsHint", "LblMultiSlotsHint", "LblScaleHint"] + ["Val" + k for k, _ in OPTION_ROWS] + ["Val" + k for k, _ in BODY_ROWS] + ["Val" + k for k, _ in SCALE_ROWS],
                     "ColText": ["KodexBody", "LblRagKinds", "LblRagSave", "LblRagPresets", "LblQuickKey", "LblOwned", "LblFav", "LblVanilla", "LblOnlyWorn", "LblLookFav", "LblLookWorn", "LblObjLoad", "LblOnlyMods", "LblCaseSens", "LblUnlimited", "LblPan", "LblCamRight", "LblNude", "LblMerge", "LblMergeMods", "LblChipSearch", "LblTipNoPrefix", "LblTipNoIds", "LblKodexAll", "LblMoveOn", "LblWalkStyle", "LblRunStyle", "LblIdleStyle", "LblUnowned", "LblTabStyle", "LblTabIconPos", "LblThemeSave", "LblThemePresets", "LblLayout", "LblLanguage", "LblKey"] + ["Lbl" + k for k, _ in OPTION_ROWS] + ["Lbl" + k for k, _ in BODY_ROWS] + ["Lbl" + k for k, _ in SCALE_ROWS] + ["LblScGrp" + h[len("Lbl_ScGrp"):] for h in bg.GROUP_HEADS.values()]}
# 2026-10-19: labels that kept their colour from the widget tree (found by checking every text without a runtime colour)
PANEL_TEXT_COLORS["ColText"] += ["LblFolRun", "LblFolDirect", "LblFavTop", "ShareTitle", "ShareStatus", "LblEnemyCount", "LblEnemyDist", "LblTvAlways", "TvStatus", "ObjStatus", "LblInvCatalog", "LblInvAutoEquip", "LblNoNotices", "LblFreeNoCollide", "LblFreeNoLimit", "LblDrawers", "LblLookDamage", "LblDamagePersist", "LblChips", "LblPlayWheelZoom", "LblTiltPanelOff", "LblHandOn", "LblHandNoHand", "LblSlowMoOn", "LblOfficeJump", "LblFootIK", "LblFootContact", "LblClothFit", "LblInvAutoStory",
                                 "LblImgThumbs", "LblBgImage", "LblBgFit", "LblBgHAlign", "LblBgVAlign", "LblBgInv", "LblBtnImage", "LblBtnInv", "LblTabRow", "LblTabOrder",
                                 "LblFlyLook", "LblFlyDoubleTap", "LblFlyMouseSteer", "LblFlyHairFloat", "LblFlyClothFloat", "LblMapOn", "LblMapLegend", "LblMiniOn", "LblMiniHideFree", "LblMiniHidePhoto", "LblMiniHideRag", "LblMiniCorner", "LblMiniShape"] + ["Lbl" + k for k, _ in MAP_SLIDERS + FLY_SLIDERS]
PANEL_TEXT_COLORS["ColTextDim"] += ["HintFlyDoubleTap"] + ["Val" + k for k, _ in FLY_SLIDERS]
PANEL_TEXT_COLORS["ColText"] += ["LblObjLightOn", "LblObjLightBright", "LblObjLightRange", "LblObjLightCone", "LblObjLightShadows"]
PANEL_TEXT_COLORS["ColTextDim"] += ["LblObjLightOffset"] + ["UnitObjLight" + k for k in OBJ_LIGHT_NUMS]
PANEL_TEXT_COLORS["ColTextDim"] += ["HintMapOn", "HintMapOneStyle", "HintMapEnable"] + ["Val" + k for k, _ in MAP_SLIDERS]
PANEL_TEXT_COLORS["ColTextDim"] += ["HintFolRun", "HintFolDirect", "HintFootIK", "HintClothFit", "ShareHint", "ModPresetLabel", "BodyPresetLabel", "TvHint", "NavHint", "ValFlySpeed", "EnemyHint", "EnemyLive", "ValEnemyCount", "ValEnemyDist", "LblImgHint", "WeaponAttachHeader", "WeaponSoundHeader"]


# Options page: which category block (OptCat_<key>) every row of the former single options list belongs to
OPT_CAT_ROWS = {"General": ["RowLanguage", "RowLayout", "RowNude", "RowClothFit", "HintClothFit", "RowUnowned", "RowKodexAll", "RowInvCatalog", "RowInvAutoEquip", "RowInvAutoStory", "RowLookDamage", "RowDamagePersist", "RowNoNotices", "RowTvAlways"],
                "Tiles": ["RowScale", "RowOutfitScale", "RowLookScale", "RowRagScale", "RowInvScale", "RowOutfitCols", "RowOutfitRows", "RowUnlimited", "RowFavTop", "RowTipNoPrefix", "RowTipNoIds"],
                "Groups": ["RowMerge", "RowMergeMods", "RowGroupLen", "RowChipH", "RowChipSearch", "RowDrawers", "RowChips"],
                "Camera": ["RowFov", "RowDist", "RowHeight", "RowPan", "RowFreeNoCollide", "RowFreeNoLimit", "RowPlayWheelZoom", "RowTiltPanelOff"],
                "Controls": ["RowKey", "RowScroll", "RowCamRight", "RowRagWheel"],
                "Move": ["RowMoveOn", "RowWalkSpeed", "RowRunSpeed", "RowWalkStyle", "RowRunStyle", "HintRunMod", "RowIdleStyle", "HintIdleMod", "RowSlowMoOn", "RowSlowMo", "RowOfficeJump", "RowFootIK", "RowFootContact", "HintFootIK", "RowFolRun", "HintFolRun", "RowFolDirect", "HintFolDirect", "MoveLinks"],   # reset below everything it resets
                "Fly": ["RowFlyLook", "RowFlyDoubleTap", "HintFlyDoubleTap", "RowFlyMouseSteer", "RowFlyLooseness", "RowFlyLean", "RowFlyHairFloat", "RowFlyClothFloat"],   # Jodi's Flight (flight_ui.py)
                "Hand": ["RowHandOn", "RowHandRange", "RowHandBatch", "RowHandNoHand", "HandLinks"],
                "Map": ["RowMapOn", "HintMapOn", "RowMapLegend", "RowMapOneStyle", "HintMapOneStyle", "RowMiniOn", "RowMiniHideFree", "RowMiniHidePhoto", "RowMiniHideRag", "RowMiniCorner", "RowMiniShape"] + ["Row" + k for k, _ in MAP_SLIDERS],   # 2026-10-25 invisible hand (BP_AltUIHand)
                "Theme": ["LblTheme", "SecThemeColors", "ThemeGrid", "RowBgAlpha", "RowTileAlpha",
                          "SecImgNote", "LblImgHint", "RowImgThumbs", "SecBgPic", "RowBgImage", "RowBgImgAlpha", "RowBgFit", "RowBgHAlign", "RowBgVAlign", "RowBgHue", "RowBgSepia", "RowBgInv",
                          "SecBtnPic", "RowBtnImage", "RowBtnHue", "RowBtnSepia", "RowBtnInv",
                          "SecThemeSchemes", "RowThemeSave", "RowThemePresets"],
                "Conflicts": ["LblConflicts", "LblConflictsHint", "ConflictLinks", "ConflictRows", "LblMultiSlots", "LblMultiSlotsHint", "MultiSlotChips"],
                "Tabs": ["RowTabStyle", "RowTabIconPos", "RowTabRow", "RowTabOrder", "LblTabsHint", "TabChips"]}
OPT_CAT_TITLES = {"LblTheme", "LblConflicts"}   # former block headings: the left list names the category now


def theme_section(key, line=True, heading=True):
    """Options > Theme: a section heading (Hdr<key>, ColHead like the other headings) with a thin line above it (not on the first)."""
    # 2 units: 1 fell under a pixel at the panel scale and came and went with the scroll position (ui-test-105)
    kids = ([sizebox("SecLine%sBox" % key, 10, 2, [w(E_BORDER, "SecLine" + key, props={"BrushColor": "(R=1,G=1,B=1,A=0.14)"})],
                     slot={"HorizontalAlignment": "HAlign_Fill", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(12)})] if line else []) + \
           ([text("Hdr" + key, key, 15, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))")] if heading else [])
    return w(U_VBOX, "Sec" + key, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(28), sz(10))}, children=kids)


ROUND_BUTTONS = ("BtnPlus", "BtnMinus", "BtnCam", "BtnPhoto", "BtnRag", "BtnLight", "BtnLightPower", "BtnLightColor", "BtnLightKeep")   # W_RoundButton in the panel (Init Buttons, Apply Theme)
THEME_SECTIONS = ("ImgNote", "BtnPic", "ThemeSchemes", "FolSep")   # theme_section(..., line=True): their lines (ColLine, Apply Theme)
PANEL_AREAS = ("InvBagArea", "InvBoxArea", "InvCatArea", "FolBagArea", "FolBoxArea")   # inv_area(): light surface (ColArea) + rim (ColAreaFrame)
# Body Shape: zebra of the slider rows, first row tinted; the hint and each group heading start the count again (like W_ValueRow)
BODY_TINTED = ["RowBg" + k for k, _ in (BODY_ROWS + SCALE_ROWS[:1])[::2]]
_n = 0
for _k, _cap in SCALE_ROWS[1:]:
    _n = 0 if _cap in bg.GROUP_HEADS else _n
    if _n % 2 == 0: BODY_TINTED.append("RowBg" + _k)
    _n += 1
PANEL_INPUTS = ("RagNameEdit", "ThemeNameEdit")   # text fields of the panel on a field background (ColInput); the rest are search fields


def scroll_keep_fns():
    """Remember Scrolls / Restore Scrolls: the offsets of every page scroll box (SCROLL_PAGES) - a rebuild of a page clears its list and
    fills it anew, the scroll box would end at the top (Manager: KEEP_SCROLL wrappers). Restore only after a Remember (as many values)."""
    r = G(); r.get("gm", "ScrollMem"); r.call("cl", K_ARR, "Array_Clear", inp={"TargetArray": "@gm.ScrollMem"}); tail = ["entry", "cl"]
    for i, wn in enumerate(SCROLL_PAGES):
        r.get("g%d" % i, wn); r.call("o%d" % i, U_SCROLL, "GetScrollOffset", inp={"self": "@g%d.%s" % (i, wn)})
        r.get("m%d" % i, "ScrollMem"); r.call("a%d" % i, K_ARR, "Array_Add", inp={"TargetArray": "@m%d.ScrollMem" % i, "NewItem": "@o%d.ReturnValue" % i}); tail.append("a%d" % i)
    r.chain(*tail)
    s = G(); s.get("gm", "ScrollMem"); s.call("ln", K_ARR, "Array_Length", inp={"TargetArray": "@gm.ScrollMem"})
    s.call("ok", K_MATH, "EqualEqual_IntInt", inp={"A": "@ln.ReturnValue", "B": str(len(SCROLL_PAGES))}); s.branch("b", "@ok.ReturnValue"); tail = ["entry", "b"]
    for i, wn in enumerate(SCROLL_PAGES):
        s.get("m%d" % i, "ScrollMem"); s.call("v%d" % i, K_ARR, "Array_Get", inp={"TargetArray": "@m%d.ScrollMem" % i, "Index": str(i)})
        s.get("g%d" % i, wn); s.call("s%d" % i, U_SCROLL, "SetScrollOffset", inp={"self": "@g%d.%s" % (i, wn), "NewScrollOffset": "@v%d.Item" % i}); tail.append("s%d" % i)
    s.chain(*tail)
    return [fn("Remember Scrolls", graph=r), fn("Restore Scrolls", graph=s)]


def thumb_filters_fn(name, box):
    """Hue / sepia / invert onto the previews of one picture row (the slider moves, the chips follow without being rebuilt)."""
    g = G(); g.get("gb", box); g.call("ch", U_PANELW, "GetAllChildren", inp={"self": "@gb.%s" % box}); g.foreach("fe", "@ch.ReturnValue")
    g.cast("cs", W_SUB, "@fe.Array Element"); g.call("vs", K_SYS, "IsValid", inp={"Object": "@cs.AsW_SubTab"}); g.branch("bv", "@vs.ReturnValue")
    g.call("st", W_SUB, "Set Thumb Filters", inp={"self": "@cs.AsW_SubTab", "hue": "@entry.hue", "sepia": "@entry.sepia", "invert": "@entry.invert"})
    g.chain("entry", "fe"); g.chain("fe", "bv", "st")
    return fn(name, [param("hue", "float"), param("sepia", "float"), param("invert", "float")], graph=g)


def actions_page(quick_alpha_row):
    """Actions tab: the quick menu's settings - on the left Wheel / Own keys / Available (All, the categories, the mods); on the
    right search + hint (Available only) over one scroll box with the wheel block, the own-keys block or the virtual list "Qa"."""
    H14 = "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))"
    wheel = w(U_VBOX, "ActWheelBlock", children=[   # key (a link that waits for the next key), opacity, the wheel's items in order
        text("LblQuickControl", "Control", 14, H14, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}),
        w(U_HBOX, "RowQuickKey", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
            sizebox("LblQuickKeyBox", OPT_LBL_W, 24, [text("LblQuickKey", "Key (hold)", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Center"}),
            # the key link as wide as its widest text ("Press a key …" while it waits): a hidden copy of that text sets the width,
            # the link fills it (Add Quick Key Link) - the click area no longer shrinks to a single letter
            w(U_OVERLAY, "QuickKeyOv", slot={"VerticalAlignment": "VAlign_Center"}, children=[
                text("QuickKeyWidth", "", 12, props_extra={"Visibility": "Hidden"}, slot={"Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(2), sz(6), sz(2))}),
                w(U_HBOX, "QuickKeyLinks", slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Center"})]),
            text("LblQuickKeyHint", "", 11, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12)})]),
        quick_alpha_row,
        text("LblQuickInWheel", "In the wheel", 14, H14, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(4))}),
        w(U_VBOX, "QuickInWheel")])
    keys = w(U_VBOX, "ActKeysBlock", props={"Visibility": "Collapsed"}, children=[   # own keys: key -> any item of the quick menu, rows with key link and ✕
        text("LblKeyBinds", "Own keys", 14, H14, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}),
        text("KeyBindHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
        w(U_VBOX, "KeyBinds")])
    avail = w(U_VBOX, "QuickAvailable", props={"Visibility": "Collapsed"}, children=[   # virtual list "Qa" (vlist.py), three to a row
        w(U_SIZE, "QaTop", props={"bOverride_HeightOverride": True, "HeightOverride": 0}),
        w(U_VBOX, "QaWrap"),
        w(U_SIZE, "QaBottom", props={"bOverride_HeightOverride": True, "HeightOverride": 0}), w(U_SIZE, "QaBottomRoom", props={"bOverride_HeightOverride": True, "HeightOverride": LIST_ROOM})])
    return w(U_HBOX, "ActionsBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
        sizebox("ActLeftSize", 300, 100, [w(U_SCROLL, "ActCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "ActCats")])],
                slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
        w(U_VBOX, "ActRight", slot=FILL, children=[
            w(U_HBOX, "ActFilters", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}, children=[
                roundbox("ASearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("ASearchFill", COL_CHIP, 0, children=[w(U_HBOX, "ASearchHB", children=[
                    w(E_EDIT, "ActSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                    w(U_HBOX, "ActSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
            text("ActHint", "", 12, GREY, wrap=True, props_extra={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
            w(U_SCROLL, "ActScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ActVB", children=[wheel, keys, avail])])])])


def options_page(rows):
    """Options: category list on the left (OptionCats, W_SlotTab rows), on the right one VBox OptCat_<key> per category holding its rows
    (OPT_CAT_ROWS order); only General is visible at first (Set Option Cat switches). The first row of a block loses its top padding."""
    by_name = {r["name"]: r for r in rows}
    assert sorted(by_name) == sorted(n for v in OPT_CAT_ROWS.values() for n in v), "options row without a category"
    blocks = []
    for cat in OPT_CATS:
        kids = [by_name[n] for n in OPT_CAT_ROWS[cat]]
        for k in kids:
            if k["name"] in OPT_CAT_TITLES: k.setdefault("props", {})["Visibility"] = "Collapsed"
        first = next(k for k in kids if k["name"] not in OPT_CAT_TITLES)
        if "Padding" in first.get("slot", {}): first["slot"] = dict(first["slot"], Padding=re.sub(r"Top=[0-9.]+", "Top=0", first["slot"]["Padding"]))
        blocks.append(w(U_VBOX, "OptCat_" + cat, props={} if cat == OPT_CATS[0] else {"Visibility": "Collapsed"}, children=kids))
    return w(U_HBOX, "OptionsHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
        sizebox("OptLeftSize", 300, 100, [w(U_SCROLL, "OptionsCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "OptionCats")])],
                slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
        w(U_SCROLL, "OptionsScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "OptionsBox", children=blocks)])])


OPT_LBL_W = 300   # Options: label column of slider and chip rows
BODY_LBL_W = 265   # Body Shape: label column, the longest caption is ~258 (ru "Угол (при меньшем колыхании)", Roboto 13, measured 2026-10-10)
OPT_CHIP_WRAP = {"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(8), sz(6))}   # Options chip rows wrap onto more lines when the page is narrow
OPT_CHIP_SLOT = {"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Top"}


def slider_box(key, fill):
    """Slider box: fixed 420 wide (Body page), or with fill the rest of the row, at least 120 (Options: the width follows the page)."""
    if not fill: return lambda children, slot: sizebox("Sld%sBox" % key, 420, 24, children, slot=slot)
    return lambda children, slot: w(U_SIZE, "Sld%sBox" % key, props={"bOverride_MinDesiredWidth": True, "MinDesiredWidth": sz(120), "bOverride_HeightOverride": True, "HeightOverride": sz(24)},
                                    slot=dict(slot, Size="(SizeRule=Fill,Value=1)"), children=children)


VAL_W = {"HandRange": 140, "HandBatch": 140}   # value boxes wider than 70: "10× (≈ 36 × 36 m)"; both hand rows alike so their sliders end in line


def body_row(key, caption, lbl_w=120, fill=False, num_unit=None):
    """fill (Options pages): the label wraps onto a second line instead of running into the slider (long ones in it / es / pt / fr / pl /
    ru / ja, ui-test-228 4, 2026-12-15); the box is at least one row high and grows with the text.
    num_unit (Objects › Selected › Light, 2026-12-25): the value is a number field (EditableText "Val<key>") with the unit beside it
    ("Unit<key>"); the manager reads what was typed once the field loses focus (Enter or a click elsewhere), like a mod page's number field."""
    if fill: lbl = w(U_SIZE, "Lbl%sBox" % key, props=MOD_TEXT_BOX(lbl_w), slot={"VerticalAlignment": "VAlign_Center"},
                     children=[text("Lbl" + key, caption, 13, wrap=True, slot={"VerticalAlignment": "VAlign_Center"})])
    else: lbl = sizebox("Lbl%sBox" % key, lbl_w, 24, [text("Lbl" + key, caption, 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Center"})
    vslot = {"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}
    if num_unit is None: val = sizebox("Val%sBox" % key, VAL_W.get(key, 70), 24, [text("Val" + key, "50 %", 12, GREY, slot={"VerticalAlignment": "VAlign_Center"})], slot=vslot)
    else: val = sizebox("Val%sBox" % key, 84, 26, [w(U_HBOX, "Val%sHB" % key, children=[
        roundbox("Val%sFr" % key, COL_CHIP_FRAME, 1, slot=dict(FILL, VerticalAlignment="VAlign_Center"), children=[
            w(E_EDIT, "Val" + key, props={"WidgetStyle": FIELD_STYLE, "SelectAllTextWhenFocused": True, "Justification": "Right"})]),   # empty at start: the manager's first text is "shown"
        text("Unit" + key, num_unit, 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(3)})])], slot=vslot)
    return w(U_HBOX, "Row" + key, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
        lbl,
        slider_box(key, fill)([w(E_SLIDER, "Sld" + key, props={"Value": 0.5, "StepSize": 0.01, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                              "WidgetStyle": "(BarThickness=5.0)"})],   # the engine default of 2 px drops below 1 px at panel scale ~0.4 and is not rasterised on some rows
                slot={"VerticalAlignment": "VAlign_Center"}),
        val,
    ])


def body_stripe(key, caption):
    """A Body Shape slider row on its stripe: tinted rows (BODY_TINTED) get the theme's light surface, the others stay clear."""
    return w(E_BORDER, "RowBg" + key, props={"BrushColor": INV_AREA_TINT if "RowBg" + key in BODY_TINTED else COL_NONE, "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(6))},
             children=[body_row(key, caption, BODY_LBL_W, fill=True)])


def round_btn(name, top):
    return w(W_ROUND, name, props={"Visibility": "Collapsed"},
             slot={"LayoutData": "(Anchors=(Minimum=(X=0,Y=1),Maximum=(X=0,Y=1)),Offsets=(Left=%d,Top=%d,Right=%d,Bottom=%d),Alignment=(X=1,Y=1))" % (-sz(10.5), -top, BTN_R, BTN_R), "ZOrder": 5})


LIGHT_TOP = sz(10.5) + 5 * (BTN_R + sz(5)); LIGHT_SLD_H = sz(110)


def light_menu():
    """Camera light submenu above the light button, bottom to top: on/off, colour (palette), brightness (vertical slider, top =
    bright), and on top BtnLightKeep (a round button like the others: empty ring / ring with tick, lit while on; tooltip only - the
    light stays on with the panel closed, 2026-12-10; a check box first, its look and its engine tooltip did not fit).
    Collapsed until the button opens it (Update Light Menu); anchored with the buttons (Set Left Free)."""
    sub = {"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(5), "HorizontalAlignment": "HAlign_Center"}
    return w(U_VBOX, "LightMenu", props={"Visibility": "Collapsed"},
             slot={"LayoutData": "(Anchors=(Minimum=(X=0,Y=1),Maximum=(X=0,Y=1)),Offsets=(Left=%d,Top=%d,Right=%d,Bottom=%d),Alignment=(X=1,Y=1))"
                   % (-sz(10.5), -(LIGHT_TOP + BTN_R + sz(5)), BTN_R, LIGHT_SLD_H + 3 * (BTN_R + sz(5))), "ZOrder": 5},
             children=[w(W_ROUND, "BtnLightKeep", slot=sub),
                       w(U_SIZE, "SldLightBox", props={"bOverride_WidthOverride": True, "WidthOverride": BTN_R, "bOverride_HeightOverride": True, "HeightOverride": LIGHT_SLD_H}, slot=sub,
                         children=[w(E_SLIDER, "SldLight", props={"Value": 0.5, "StepSize": 0.01, "Orientation": "Orient_Vertical", "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)",
                                                                  "SliderHandleColor": "(R=1,G=1,B=1,A=1)", "WidgetStyle": "(BarThickness=5.0)"})]),
                       w(W_ROUND, "BtnLightColor", slot=sub), w(W_ROUND, "BtnLightPower", slot={"HorizontalAlignment": "HAlign_Center"})])


FIELD_STYLE = "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0,G=0,B=0,A=0)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(11), sz(5), sz(3), sz(5), sz(3))   # small number fields (the search style was too high for them, ui-test-153)
OBJ_FIELDS = ["ObjFX", "ObjFY", "ObjFZ", "ObjFYaw", "ObjFPitch", "ObjFRoll", "ObjFScale", "ObjFLightX", "ObjFLightY", "ObjFLightZ"]   # Objects › Selected: X Y Z, yaw pitch roll, size (order of Set / Get Obj Fields); 7-9: offset of the light (Objekt-Licht, proplight.py)
SEARCH_STYLE = "(Font=(Size=%d),Padding=(Left=%d,Top=%d,Right=%d,Bottom=%d),BackgroundColor=(SpecifiedColor=(R=0,G=0,B=0,A=0)),ForegroundColor=(SpecifiedColor=(R=1,G=1,B=1,A=1)))" % (sz(SEARCH_FONT), sz(10), sz(SEARCH_PAD), sz(10), sz(SEARCH_PAD))


def set_hint_fn(name, widget):
    """<name>(text): a note text block; empty text hides it."""
    g = G(); g.get("gh", widget); g.call("st", E_TEXT, "SetText", inp={"self": "@gh." + widget, "InText": "@entry.text"})
    g.call("em", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"}); g.branch("b", "@em.ReturnValue")
    g.get("gh2", widget); g.call("hd", E_WIDGET, "SetVisibility", inp={"self": "@gh2." + widget, "InVisibility": "Collapsed"})
    g.get("gh3", widget); g.call("sh", E_WIDGET, "SetVisibility", inp={"self": "@gh3." + widget, "InVisibility": "Visible"})
    g.chain("entry", "st", "b", "hd"); g.chain("b:else", "sh")
    return fn(name, [param("text", "text")], graph=g)


def vis_fn(name, widget):
    """<name>(visible): one widget shown or collapsed."""
    g = G(); g.branch("b", "@entry.visible")
    g.get("g0", widget); g.call("v", E_WIDGET, "SetVisibility", inp={"self": "@g0." + widget, "InVisibility": "Visible"})
    g.get("g1", widget); g.call("c", E_WIDGET, "SetVisibility", inp={"self": "@g1." + widget, "InVisibility": "Collapsed"})
    g.chain("entry", "b", "v"); g.chain("b:else", "c")
    return fn(name, [param("visible", "bool")], graph=g)


def set_enemy_view():
    """Set Enemy View(alive): the Enemies page shows its spawn controls (EnemyBox) or the Followers page (FollowersVB) for the living ones."""
    g = G(); g.branch("b", "@entry.alive")
    for i, (wn, on) in enumerate((("EnemyBox", "Collapsed"), ("FollowersVB", "Visible"))):
        off = "Visible" if on == "Collapsed" else "Collapsed"
        g.get("a%d" % i, wn); g.call("sa%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@a%d.%s" % (i, wn), "InVisibility": on})
        g.get("b%d" % i, wn); g.call("sb%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@b%d.%s" % (i, wn), "InVisibility": off})
    g.chain("entry", "b", "sa0", "sa1"); g.chain("b:else", "sb0", "sb1")
    return fn("Set Enemy View", [param("alive", "bool")], graph=g)


def set_presets_shown(name, bar, tiles):
    """<name>(yes, tiles): a preset bar (label, "..." and links) shown or collapsed (a Mods page without values to keep has none),
    the tiles below it only with tiles (the player folded the area with "...")."""
    g = G()
    for i, (wn, pin) in enumerate(((bar, "@entry.yes"), (tiles, "@entry.tiles"))):
        g.branch("b%d" % i, pin)
        g.get("g%dv" % i, wn); g.call("sv%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%dv.%s" % (i, wn), "InVisibility": "Visible"})
        g.get("g%dh" % i, wn); g.call("hd%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%dh.%s" % (i, wn), "InVisibility": "Collapsed"})
    g.chain("entry", "b0", "sv0", "b1"); g.chain("b0:else", "hd0", "b1"); g.chain("b1", "sv1"); g.chain("b1:else", "hd1")
    return fn(name, [param("yes", "bool"), param("tiles", "bool")], graph=g)


def set_mod_presets_shown():
    return set_presets_shown("Set Mod Presets Shown", "ModPresetBar", "ModPresetTiles")


def mod_figure_bar():
    """Set Mod Figure Bar(label): the figure row of a PerFigure page shown with this label; an empty label hides it (2026-12-14)."""
    g = G(); g.get("gl", "ModFigureLabel"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.ModFigureLabel", "InText": "@entry.label"})
    g.call("em", K_TXT, "TextIsEmpty", inp={"InText": "@entry.label"}); g.branch("b", "@em.ReturnValue")
    g.get("gb", "ModFigureBar"); g.call("hd", E_WIDGET, "SetVisibility", inp={"self": "@gb.ModFigureBar", "InVisibility": "Collapsed"})
    g.get("gb2", "ModFigureBar"); g.call("sh", E_WIDGET, "SetVisibility", inp={"self": "@gb2.ModFigureBar", "InVisibility": "Visible"})
    g.chain("entry", "st", "b", "hd"); g.chain("b:else", "sh")
    return fn("Set Mod Figure Bar", [param("label", "text")], graph=g)


def set_mod_hint():
    """Set Mod Hint(text): the note above the fields of the Mods page (actor missing, no fields); empty text hides it."""
    g = G(); g.get("gh", "ModHint"); g.call("st", E_TEXT, "SetText", inp={"self": "@gh.ModHint", "InText": "@entry.text"})
    g.call("em", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"}); g.branch("b", "@em.ReturnValue")
    g.get("gh2", "ModHint"); g.call("hd", E_WIDGET, "SetVisibility", inp={"self": "@gh2.ModHint", "InVisibility": "Collapsed"})
    g.get("gh3", "ModHint"); g.call("sh", E_WIDGET, "SetVisibility", inp={"self": "@gh3.ModHint", "InVisibility": "Visible"})
    g.chain("entry", "st", "b", "hd"); g.chain("b:else", "sh")
    return fn("Set Mod Hint", [param("text", "text")], graph=g)


# ---------------- share as JSON (internal design notes): a window over the panel with a text field ----------------
E_MLEDIT = "/Script/UMG.MultiLineEditableTextBox"


def bg_image_graph(layer, scale, image, tile, panel):
    """Set Bg Image (Options > Theme): the picture under the background colour (which, at its own opacity, lies over it), filled as fit
    says - 0 fill (crop), 1 fit, 2 stretch (ScaleBox; h / v: 0 left / top, 1 centre, 2 right / bottom - for fill that is where it is cut),
    3 tile (an Image brush with Tiling at the picture's own size); alpha = the pattern opacity (BgImgAlpha). on false: the layer goes.
    layer / scale / image / tile: the widgets; panel: the panel's own (remembers BgImgOn, then Set Share Bg Image does the share window)."""
    sbi = G(); sbi.branch("bon", "@entry.on")
    L, S, I, T = ("@%%s.%s" % n for n in (layer, scale, image, tile))
    sbi.get("goff", layer); sbi.call("loff", E_WIDGET, "SetVisibility", inp={"self": L % "goff", "InVisibility": "Collapsed"})
    sbi.get("gon", layer); sbi.call("lon", E_WIDGET, "SetVisibility", inp={"self": L % "gon", "InVisibility": "HitTestInvisible"})
    sbi.call("tint", K_MATH, "MakeColor", inp={"R": "1.0", "G": "1.0", "B": "1.0", "A": "@entry.alpha"})
    sbi.call("ist", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.fit", "B": "3"}); sbi.branch("bt", "@ist.ReturnValue")
    # tile
    sbi.get("gs0", scale); sbi.call("hs0", E_WIDGET, "SetVisibility", inp={"self": S % "gs0", "InVisibility": "Collapsed"})
    sbi.get("gt0", tile); sbi.call("vt0", E_WIDGET, "SetVisibility", inp={"self": T % "gt0", "InVisibility": "Visible"})
    sbi.call("sx", E_TEX2D, "Blueprint_GetSizeX", inp={"self": "@entry.tex"}); sbi.call("sy", E_TEX2D, "Blueprint_GetSizeY", inp={"self": "@entry.tex"})
    sbi.call("fx", K_MATH, "Conv_IntToFloat", inp={"InInt": "@sx.ReturnValue"}); sbi.call("fy", K_MATH, "Conv_IntToFloat", inp={"InInt": "@sy.ReturnValue"})
    sbi.call("isz", K_MATH, "MakeVector2D", inp={"X": "@fx.ReturnValue", "Y": "@fy.ReturnValue"})
    sbi.make("mb", "/Script/SlateCore.SlateBrush", ImageSize="@isz.ReturnValue", DrawAs="Image", Tiling="Both"); sbi.set("stb", "TileBrush", inp={"TileBrush": "@mb.SlateBrush"})
    sbi.get("gtb", "TileBrush"); sbi.call("srt", "/Script/UMG.WidgetBlueprintLibrary", "SetBrushResourceToMaterial", inp={"Brush": "@gtb.TileBrush", "Material": "@entry.mat"})
    sbi.get("gtb2", "TileBrush"); sbi.get("gt1", tile); sbi.call("stl", E_IMAGE, "SetBrush", inp={"self": T % "gt1", "InBrush": "@gtb2.TileBrush"})
    sbi.get("gt2", tile); sbi.call("ctl", E_IMAGE, "SetColorAndOpacity", inp={"self": T % "gt2", "InColorAndOpacity": "@tint.ReturnValue"})
    # fill / fit / stretch
    sbi.get("gt3", tile); sbi.call("ht3", E_WIDGET, "SetVisibility", inp={"self": T % "gt3", "InVisibility": "Collapsed"})
    sbi.get("gs1", scale); sbi.call("vs1", E_WIDGET, "SetVisibility", inp={"self": S % "gs1", "InVisibility": "HitTestInvisible"})
    sbi.make("mb2", "/Script/SlateCore.SlateBrush", ImageSize="@isz.ReturnValue", DrawAs="Image"); sbi.set("stbi", "TileBrush", inp={"TileBrush": "@mb2.SlateBrush"})
    sbi.get("gtb3", "TileBrush"); sbi.call("srm2", "/Script/UMG.WidgetBlueprintLibrary", "SetBrushResourceToMaterial", inp={"Brush": "@gtb3.TileBrush", "Material": "@entry.mat"})
    sbi.get("gtb4", "TileBrush"); sbi.get("gi0", image); sbi.call("sbt", E_IMAGE, "SetBrush", inp={"self": I % "gi0", "InBrush": "@gtb4.TileBrush"})   # the picture's size: the ScaleBox scales from it
    sbi.get("gi1", image); sbi.call("cim", E_IMAGE, "SetColorAndOpacity", inp={"self": I % "gi1", "InColorAndOpacity": "@tint.ReturnValue"})
    sbi.chain("bon", "lon", "bt")
    sbi.chain("bt", "hs0", "vt0", "stb", "srt", "stl", "ctl"); sbi.chain("bt:else", "ht3", "vs1", "stbi", "srm2", "sbt", "cim")
    prev = ["cim"]
    def switch(p, pin, cases):
        """Branch chain on an int 0..n-1: case i runs the node made by cases[i](id); returns the exits."""
        nonlocal prev
        exits = []; at = prev
        for i, mk in enumerate(cases):
            sbi.call(p + "e%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": pin, "B": str(i)}); sbi.branch(p + "b%d" % i, "@%se%d.ReturnValue" % (p, i))
            for a in at: sbi.chain(a, p + "b%d" % i)
            node = mk(p + "n%d" % i); sbi.chain(p + "b%d" % i, node); exits.append(node); at = [p + "b%d:else" % i]
        prev = exits + at
    def stretch(st):
        def mk(id): sbi.get(id + "g", scale); sbi.call(id, U_SCALE, "SetStretch", inp={"self": S % (id + "g"), "InStretch": st}); return id
        return mk
    switch("st", "@entry.fit", [stretch("ScaleToFill"), stretch("ScaleToFit"), stretch("Fill")])
    sbi.get("gi2", image); sbi.call("slot", "/Script/UMG.WidgetLayoutLibrary", "SlotAsScaleBoxSlot", inp={"Widget": I % "gi2"})
    def halign(v):
        def mk(id): sbi.call(id, "/Script/UMG.ScaleBoxSlot", "SetHorizontalAlignment", inp={"self": "@slot.ReturnValue", "InHorizontalAlignment": v}); return id
        return mk
    def valign(v):
        def mk(id): sbi.call(id, "/Script/UMG.ScaleBoxSlot", "SetVerticalAlignment", inp={"self": "@slot.ReturnValue", "InVerticalAlignment": v}); return id
        return mk
    switch("ha", "@entry.h", [halign("HAlign_Left"), halign("HAlign_Center"), halign("HAlign_Right")])
    switch("va", "@entry.v", [valign("VAlign_Top"), valign("VAlign_Center"), valign("VAlign_Bottom")])
    if not panel:
        sbi.chain("entry", "bon"); sbi.chain("bon:else", "loff"); return sbi
    # the panel's: BgImgOn remembered; afterwards the same picture into the share window
    sbi.set("so", "BgImgOn", inp={"BgImgOn": "@entry.on"}); sbi.chain("entry", "so", "bon"); sbi.chain("bon:else", "loff")
    sbi.n("shb", "call_self", function="Set Share Bg Image", inp={k: "@entry." + k for k in ("tex", "mat", "fit", "h", "v", "alpha", "on")})
    for a in prev + ["ctl", "loff"]: sbi.chain(a, "shb")
    return sbi


BG_IMAGE_PARAMS = [param("tex", "object:" + E_TEX2D), param("mat", "object:/Script/Engine.MaterialInterface"), param("fit", "int"), param("h", "int"), param("v", "int"), param("alpha", "float"), param("on", "bool")]


def share_layer():
    """Dimmed layer over everything of the panel, a box in the middle: title, hint, the text field (copy from / paste into), status,
    links. Inside the panel's tree, so the focus guard and the panel's key handling cover it."""
    # like the panel itself (Apply Theme, Set Share Bg Image): frame, the background picture with its filters, the background colour over it.
    # The picture sits in a canvas: stretched by anchors it adds nothing to the window's size (an image would ask for its own).
    fill = {"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}
    img = w(U_CANVAS, "ShareImgCanvas", props={"Visibility": "HitTestInvisible"}, slot=fill, children=[
        w(U_OVERLAY, "ShareImgLayer", props={"Clipping": "ClipToBounds", "Visibility": "Collapsed"}, slot=FULL, children=[
            w(U_SCALE, "ShareScale", props={"Stretch": "ScaleToFill"}, slot=fill, children=[w(E_IMAGE, "ShareImage")]),
            w(E_IMAGE, "ShareTile", props={"Visibility": "Collapsed"}, slot=fill)])])
    box = w(E_BORDER, "ShareFrame", props={"BrushColor": COL_CHIP_FRAME, "Padding": "(Left=1,Top=1,Right=1,Bottom=1)"}, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}, children=[
        w(U_OVERLAY, "ShareFace", children=[img,
        w(E_BORDER, "ShareBg", props={"BrushColor": COL_BG, "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(18),) * 4)}, slot=fill, children=[sizebox("ShareBox", 900, None, [w(U_VBOX, "ShareVB", children=[
            text("ShareTitle", "", 16, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
            text("ShareHint", "", 12, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
            sizebox("ShareEditBox", 900, 420, [w(E_MLEDIT, "ShareEdit", props={"AllowContextMenu": True, "AutoWrapText": True, "TextStyle": "(Font=(Size=%d))" % sz(12), "WidgetStyle": "(ScrollBarStyle=%s)" % BAR_STYLE})]),
            text("ShareStatus", "", 12, WHITE, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(10))}),
            w(U_HBOX, "ShareLinks")])])])])])
    return w(E_BORDER, "ShareLayer", props={"BrushColor": "(R=0,G=0,B=0,A=0.6)", "Visibility": "Collapsed", "HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"},
             slot=dict(FULL, ZOrder=50), children=[box])


def map_full_layer():
    """The fullscreen map (spec 2026-11-19, navmap.py Map Full Open): over the whole panel, a dark backdrop with a rim (Set Map Full:
    3 % of the screen height), the map's head (label + links), its own W_NavMap "FullMap" and the legend under it
    (a wrapping line as in the panel; play test 2026-11-19: not as a column on the right)."""
    fill = {"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}
    area = w(E_BORDER, "MapFullArea", props={"Background": ROUNDBOX, "BrushColor": "(R=0.03,G=0.03,B=0.04,A=0.97)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(14),) * 4)}, slot=fill, children=[
        w(U_VBOX, "MapFullVB", children=[
            # as the panel's head; "Close" at the far right (MapFullClose)
            w(U_HBOX, "MapFullHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                w(U_HBOX, "MapFullLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                w("/Script/UMG.Spacer", "MapFullHeadGap", slot={"Size": "(SizeRule=Fill,Value=1)"}),
                text("MapFullLabel", "", 14, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(14), sz(14))}),
                w(U_HBOX, "MapFullClose", slot={"VerticalAlignment": "VAlign_Center"})]),
            w(U_VBOX, "MapFullBody", slot={"Size": "(SizeRule=Fill,Value=1)"}, children=[
                w(W_NAVMAP, "FullMap", slot={"Size": "(SizeRule=Fill,Value=1)", "HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}),
                w(U_WRAP, "MapFullLegend", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(2), sz(2))}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(8)})])])])
    return w(E_BORDER, "MapFull", props={"BrushColor": "(R=0,G=0,B=0,A=0.9)", "Visibility": "Collapsed", "Padding": "(Left=30,Top=30,Right=30,Bottom=30)"},
             slot=dict(FULL, ZOrder=45), children=[area])


def map_full_fns(clear):
    """The panel's map functions that serve both places (Navigation tab / fullscreen): links, label and legend go where the map is
    shown (FullOn), Set Map Full switches the layer."""
    def to_either(name, small, small_cls, small_fn, big, big_cls, big_fn):
        g = G(); g.get("gf", "FullOn"); g.branch("b", "@gf.FullOn")
        g.get("gb", big); g.call("ab", big_cls, big_fn, inp={"self": "@gb.%s" % big, "Content": "@entry.widget"})
        g.get("gs", small); g.call("as", small_cls, small_fn, inp={"self": "@gs.%s" % small, "Content": "@entry.widget"})
        g.chain("entry", "b", "ab"); g.chain("b:else", "as"); return fn(name, [param("widget", "object:" + E_WIDGET)], graph=g)
    def clear_both(name, *boxes):
        g = G(); tail = ["entry"]
        for i, b in enumerate(boxes):
            g.get("g%d" % i, b); g.call("c%d" % i, U_PANELW, "ClearChildren", inp={"self": "@g%d.%s" % (i, b)}); tail.append("c%d" % i)
        g.chain(*tail); return fn(name, graph=g)
    mc = G(); mc.get("gb", "MapFullClose"); mc.call("ab", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gb.MapFullClose", "Content": "@entry.widget"}); mc.chain("entry", "ab")
    def shown_both(name, names):
        g = G(); tail = ["entry"]
        for wn in names:
            g.get("g" + wn, wn); g.branch("b" + wn, "@entry.shown")
            g.call("v" + wn, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (wn, wn), "InVisibility": "SelfHitTestInvisible"})
            g.call("c" + wn, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (wn, wn), "InVisibility": "Collapsed"})
            g.n("j" + wn, "sequence", count=1); g.chain(tail[-1], "b" + wn, "v" + wn, "j" + wn); g.chain("b%s:else" % wn, "c" + wn, "j" + wn); tail.append("j%s:then_0" % wn)
        return fn(name, [param("shown", "bool")], graph=g)
    lbl = G(); lbl.get("gl", "MapLabel"); lbl.call("st", E_TEXT, "SetText", inp={"self": "@gl.MapLabel", "InText": "@entry.label"})
    lbl.get("gl2", "MapFullLabel"); lbl.call("st2", E_TEXT, "SetText", inp={"self": "@gl2.MapFullLabel", "InText": "@entry.label"}); lbl.chain("entry", "st", "st2")
    sf = G(); sf.set("so", "FullOn", inp={"FullOn": "@entry.on"}); sf.get("gm", "MapFull"); sf.branch("b", "@entry.on")
    sf.make("mg", "/Script/SlateCore.Margin", Left="@entry.pad", Top="@entry.pad", Right="@entry.pad", Bottom="@entry.pad")
    sf.call("sp", E_BORDER, "SetPadding", inp={"self": "@gm.MapFull", "InPadding": "@mg.Margin"})
    sf.call("v", E_WIDGET, "SetVisibility", inp={"self": "@gm.MapFull", "InVisibility": "Visible"}); sf.call("c", E_WIDGET, "SetVisibility", inp={"self": "@gm.MapFull", "InVisibility": "Collapsed"})
    sf.chain("entry", "so", "b", "sp", "v"); sf.chain("b:else", "c")
    gf = G(); gf.get("gm", "FullMap"); gf.link("gm.FullMap", "return.map")
    return [clear_both("Clear Map Links", "MapLinks", "MapFullLinks", "MapFullClose"), fn("Add Map Close", [param("widget", "object:" + E_WIDGET)], graph=mc), to_either("Add Map Link", "MapLinks", U_HBOX, "AddChildToHorizontalBox", "MapFullLinks", U_HBOX, "AddChildToHorizontalBox"),
            clear_both("Clear Map Legend", "MapLegend", "MapFullLegend"), to_either("Add Map Legend", "MapLegend", U_WRAP, "AddChildToWrapBox", "MapFullLegend", U_WRAP, "AddChildToWrapBox"),
            shown_both("Set Map Legend Shown", ("MapLegend", "MapFullLegend")), fn("Set Map Label", [param("label", "text")], graph=lbl),
            fn("Set Map Full", [param("on", "bool"), param("pad", "float")], graph=sf), fn("Get Full Map", outputs=[param("map", "object:" + W_NAVMAP)], graph=gf, pure=True)]


W_MAPMENU = M + "/W_MapMenu"


def w_map_menu():
    """AltUI's map of a level in the main menu (BPI_AltUIMapView.Map Show from AltMapsUI, navmap.py Map Menu Open): the fullscreen map's
    head (label, links, Close) and its own W_NavMap, without the panel (the main menu has none) and without a legend (no live
    markers). Every key, button and the wheel stay here; Esc closes on its release (Manager.Map Menu Close)."""
    fill = {"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}
    area = w(E_BORDER, "MapFullArea", props={"Background": ROUNDBOX, "BrushColor": "(R=0.03,G=0.03,B=0.04,A=0.97)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % ((sz(14),) * 4)}, slot=fill, children=[
        w(U_VBOX, "MapFullVB", children=[
            w(U_HBOX, "MapFullHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                w(U_HBOX, "MapFullLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                w("/Script/UMG.Spacer", "MapFullHeadGap", slot={"Size": "(SizeRule=Fill,Value=1)"}),
                text("MapFullLabel", "", 14, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(14), sz(14))}),
                w(U_HBOX, "MapFullClose", slot={"VerticalAlignment": "VAlign_Center"})]),
            w(W_NAVMAP, "FullMap", slot={"Size": "(SizeRule=Fill,Value=1)", "HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"})])])
    tree = w(E_BORDER, "MapMenuBack", props={"BrushColor": "(R=0,G=0,B=0,A=0.9)", "Visibility": "Visible", "Padding": "(Left=30,Top=30,Right=30,Bottom=30)"}, children=[area])
    cl = G(); cl.get("g1", "MapFullLinks"); cl.call("c1", U_PANELW, "ClearChildren", inp={"self": "@g1.MapFullLinks"})
    cl.get("g2", "MapFullClose"); cl.call("c2", U_PANELW, "ClearChildren", inp={"self": "@g2.MapFullClose"}); cl.chain("entry", "c1", "c2")
    def add(name, box):
        g = G(); g.get("gb", box); g.call("ab", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@gb.%s" % box, "Content": "@entry.widget"}); g.chain("entry", "ab")
        return fn(name, [param("widget", "object:" + E_WIDGET)], graph=g)
    lbl = G(); lbl.get("gl", "MapFullLabel"); lbl.call("st", E_TEXT, "SetText", inp={"self": "@gl.MapFullLabel", "InText": "@entry.label"}); lbl.chain("entry", "st")
    pad = G(); pad.make("mg", "/Script/SlateCore.Margin", Left="@entry.pad", Top="@entry.pad", Right="@entry.pad", Bottom="@entry.pad")
    pad.get("gb", "MapMenuBack"); pad.call("sp", E_BORDER, "SetPadding", inp={"self": "@gb.MapMenuBack", "InPadding": "@mg.Margin"}); pad.chain("entry", "sp")
    gf = G(); gf.get("gm", "FullMap"); gf.link("gm.FullMap", "return.map")
    def handled(name):
        g = G(); g.call("h", K_WBL, "Handled"); g.link("h.ReturnValue", "return.ReturnValue"); g.chain("entry", "return"); return fn(name, override=True, graph=g)
    ku = G(); ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"}); ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"})
    ku.branch("b", "@esc.ReturnValue"); ku.get("gm", "Manager"); ku.call("mc", MGR, "Map Menu Close", inp={"self": "@gm.Manager"})
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue"); ku.chain("entry", "b", "mc", "return"); ku.chain("b:else", "return")
    return blueprint(W_MAPMENU, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)], widget_tree=tree,
                     functions=[fn("Clear Map Links", graph=cl), add("Add Map Link", "MapFullLinks"), add("Add Map Close", "MapFullClose"),
                                fn("Set Map Label", [param("label", "text")], graph=lbl), fn("Set Pad", [param("pad", "float")], graph=pad),
                                fn("Get Full Map", outputs=[param("map", "object:" + W_NAVMAP)], graph=gf, pure=True),
                                handled("OnKeyDown"), fn("OnKeyUp", override=True, graph=ku),
                                handled("OnMouseButtonDown"), handled("OnMouseButtonUp"), handled("OnMouseWheel")],
                     defaults={"bIsFocusable": "true"})   # else SetKeyboardFocus (Map Menu Open) cannot focus it and Esc never reaches OnKeyUp


def share_fns(clear, add):
    """clear / add: the panel's own helpers (local to w_panel)."""
    sh = G(); sh.get("gl", "ShareLayer"); sh.call("v", E_WIDGET, "SetVisibility", inp={"self": "@gl.ShareLayer", "InVisibility": "Visible"})
    sh.get("gt", "ShareTitle"); sh.call("st", E_TEXT, "SetText", inp={"self": "@gt.ShareTitle", "InText": "@entry.title"})
    sh.get("gh", "ShareHint"); sh.call("sh", E_TEXT, "SetText", inp={"self": "@gh.ShareHint", "InText": "@entry.hint"})
    sh.call("bt", K_TXT, "Conv_StringToText", inp={"InString": "@entry.body"}); sh.get("ge", "ShareEdit")
    sh.call("se", E_MLEDIT, "SetText", inp={"self": "@ge.ShareEdit", "InText": "@bt.ReturnValue"})
    sh.get("ge2", "ShareEdit"); sh.call("ro", E_MLEDIT, "SetIsReadOnly", inp={"self": "@ge2.ShareEdit", "bReadOnly": "@entry.read_only"})
    sh.get("gs", "ShareStatus"); sh.call("ss", E_TEXT, "SetText", inp={"self": "@gs.ShareStatus", "InText": ""})
    sh.get("ge3", "ShareEdit"); sh.call("kf", E_WIDGET, "SetKeyboardFocus", inp={"self": "@ge3.ShareEdit"})
    sh.chain("entry", "v", "st", "sh", "se", "ro", "ss", "kf")
    hd = G(); hd.get("gl", "ShareLayer"); hd.call("v", E_WIDGET, "SetVisibility", inp={"self": "@gl.ShareLayer", "InVisibility": "Collapsed"}); hd.chain("entry", "v")
    tx = G(); tx.get("ge", "ShareEdit"); tx.call("gt", E_MLEDIT, "GetText", inp={"self": "@ge.ShareEdit"}); tx.call("s", K_TXT, "Conv_TextToString", inp={"InText": "@gt.ReturnValue"})
    tx.link("s.ReturnValue", "return.s"); tx.chain("entry", "return")
    io = G(); io.get("gl", "ShareLayer"); io.call("v", E_WIDGET, "IsVisible", inp={"self": "@gl.ShareLayer"}); io.link("v.ReturnValue", "return.yes"); io.chain("entry", "return")
    st = G(); st.get("gs", "ShareStatus"); st.call("s", E_TEXT, "SetText", inp={"self": "@gs.ShareStatus", "InText": "@entry.text"}); st.chain("entry", "s")
    return [fn("Share Show", [param("title", "text"), param("body", "string"), param("hint", "text"), param("read_only", "bool")], graph=sh), fn("Share Hide", graph=hd),
            fn("Share Text", [], [param("s", "string")], graph=tx), fn("Share Is Open", [], [param("yes", "bool")], graph=io), fn("Share Set Status", [param("text", "text")], graph=st),
            clear("Clear Share Links", "ShareLinks"), add("Add Share Link", "ShareLinks", U_HBOX, "AddChildToHorizontalBox")]


def w_panel():
    tree = w(U_CANVAS, "Root", children=[
        # Jodi drag: transparent catcher over the free area (Set Left Free anchors it 0..fraction); clicks on Jodi start the drag, everything else bubbles to the viewport
        w(E_BORDER, "JodiCatcher", props={"BrushColor": "(R=0,G=0,B=0,A=0)", "Visibility": "Collapsed"},
          slot={"LayoutData": "(Anchors=(Minimum=(X=0,Y=0),Maximum=(X=0,Y=1)),Offsets=(Left=0,Top=0,Right=0,Bottom=0))", "ZOrder": 0}),
        round_btn("BtnPhoto", sz(10.5) + 4 * (BTN_R + sz(5))), round_btn("BtnCam", sz(10.5) + 3 * (BTN_R + sz(5))), round_btn("BtnRag", sz(10.5) + 2 * (BTN_R + sz(5))),   # Ragdolls mode right under the free camera
        round_btn("BtnPlus", sz(10.5) + BTN_R + sz(5)), round_btn("BtnMinus", sz(10.5)),
        round_btn("BtnLight", LIGHT_TOP), light_menu(),   # camera light on top of the column, its submenu above it
        # background image (Options > Theme): under Bg, which goes transparent while it shows; same anchors as Bg (Set Left Free)
        w(U_OVERLAY, "BgImgLayer", props={"Clipping": "ClipToBounds", "Visibility": "Collapsed"}, slot=FULL, children=[
            w(U_SCALE, "BgScale", props={"Stretch": "ScaleToFill"}, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"},
              children=[w(E_IMAGE, "BgImage")]),
            w(E_IMAGE, "BgTile", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"})]),
        w(E_BORDER, "Bg", props={"BrushColor": COL_BG, "Padding": "(Left=46,Top=30,Right=46,Bottom=46)"}, slot=FULL, children=[
          w(U_VBOX, "Main", children=[
            # tabs wrap into a second row when the panel is narrow (half-width layouts do not fit ten tabs)
            w(U_WRAP, "TopTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
            # virtual: only the rows in view hold tiles; OutfitTop / OutfitBottom stand in for the rows above and below (Outfit Window Update)
            w(U_SCROLL, "OutfitScroll", props={"Visibility": "Collapsed", "WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "OutfitVB", children=[
                w(U_SIZE, "OutfitTop", props={"bOverride_HeightOverride": True, "HeightOverride": 0}),
                w(U_VBOX, "OutfitList"),
                w(U_SIZE, "OutfitBottom", props={"bOverride_HeightOverride": True, "HeightOverride": 0}), w(U_SIZE, "OutfitBottomRoom", props={"bOverride_HeightOverride": True, "HeightOverride": LIST_ROOM})])]),
            w(U_SCROLL, "LooksScroll", props={"Visibility": "Collapsed", "WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_WRAP, "LooksList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})]),
            # content view (outfit / preset / look): back link + title, sections below
            w(U_VBOX, "ContentBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                w(U_HBOX, "ContentHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                    w(U_HBOX, "ContentLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                    text("ContentTitle", "", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12)})]),
                w(U_SCROLL, "ContentScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ContentList")])]),
            w(U_SCROLL, "PlaceholderScroll", props={"Visibility": "Collapsed"}, slot=FILL, children=[text("PlaceholderText", "This tab is not finished yet.", 13, GREY)]),
            # Coiffure: search (stays while the tiles scroll), link row (hair colour) + tiles
            w(U_VBOX, "HairPage", props={"Visibility": "Collapsed"}, slot=FILL, children=[
            w(U_HBOX, "HairFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                roundbox("HSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("HSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "HSearchHB", children=[
                    w(E_EDIT, "HairSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                    w(U_HBOX, "HairSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
            w(U_SCROLL, "HairScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "HairVB", children=[
                w(U_HBOX, "HairLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                w(U_WRAP, "HairSwatches", props={"Visibility": "Collapsed", "InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                text("HairFavHeader", "Favourites", 13, "(SpecifiedColor=(R=0.95,G=0.8,B=0.3,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                w(U_WRAP, "HairFavList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=23)"}),
                text("HairAllHeader", "All", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                w(U_WRAP, "HairList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])])]),
            # Poses: mod chips + search + link row ("stop") + tiles (favourites block, all) - the right half of the appearance page without the favourites checkbox
            # Poses: categories on the left (measured height class / motion), chips + search + tiles on the right
            w(U_HBOX, "PoseHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("PoseLeftSize", 300, 100, [w(U_SCROLL, "PoseCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "PoseCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "PoseRight", slot=FILL, children=[
                    w(U_SIZE, "PoseSubTabsBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        w(U_SCROLL, "PoseSubTabsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                            w(U_WRAP, "PoseSubTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                    w(U_HBOX, "PoseFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        roundbox("PSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("PSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "PSearchHB", children=[
                            w(E_EDIT, "PoseSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "PoseSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                    w(U_HBOX, "PoseLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                    w(U_SCROLL, "PoseScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "PoseVB", children=[
                        text("PoseFavHeader", "Favourites", 13, "(SpecifiedColor=(R=0.95,G=0.8,B=0.3,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "PoseFavList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=23)"}),
                        text("PoseAllHeader", "All", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "PoseList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])])])]),
            # Appearance: categories on the left, tiles on the right
            w(U_HBOX, "LookHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("LookLeftSize", 300, 100, [w(U_SCROLL, "LookCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "LookCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "LookRight", slot=FILL, children=[
                    # a search of its own, only for the mod chips, above the chip row
                    w(U_HBOX, "LookChipSearchRow", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                        roundbox("LCSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("LCSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "LCSearchHB", children=[
                            w(E_EDIT, "LookChipSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "LookChipSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                    # mod chips (Vanilla, one per mod, Hidden) like the group chips of the clothes page; hidden for presets
                    w(U_SIZE, "LookSubTabsBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        w(U_SCROLL, "LookSubTabsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                            w(U_WRAP, "LookSubTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                    # search above the tiles (same box as the clothes page: frame, field, x link) + "only favourites"
                    w(U_HBOX, "LookFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        roundbox("LSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("LSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "LSearchHB", children=[
                            w(E_EDIT, "LookSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "LookSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])]),
                        sizebox("LookFavBox", 34, 34, [w(U_SCALE, "LookFavScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "LookOnlyFav", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblLookFav", "only\nfavourites", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("LookWornBox", 34, 34, [w(U_SCALE, "LookWornScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "LookOnlyWorn", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblLookWorn", "only\nworn", 11, slot={"VerticalAlignment": "VAlign_Center"})]),
                    w(U_SCROLL, "LookScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "LookVB", children=[
                        w(U_VBOX, "LookRowList"),   # the mutation entry's rows (W_FaceRow) and its reset link
                        text("LookFavHeader", "Favourites", 13, "(SpecifiedColor=(R=0.95,G=0.8,B=0.3,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "LookFavList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=23)"}),
                        text("LookAllHeader", "All", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "LookList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])])])]),
            # Mods: the entries other mods registered on the left, the fields of the chosen one on the right (W_ModField rows)
            w(U_HBOX, "ModsHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("ModsLeftSize", 300, 100, [w(U_SCROLL, "ModEntryScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "ModEntries")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "ModsRight", slot=FILL, children=[
                    text("ModHint", "", 13, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    # 2026-12-14 figure row of a PerFigure page (internal design notes): "Settings for", then a W_SubTab chip
                    # per figure (Jodi, the followers); collapsed on other pages and while there is no follower
                    w(U_HBOX, "ModFigureBar", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}, children=[
                        text("ModFigureLabel", "", 13, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                        w(U_WRAP, "ModFigureChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot=dict(FILL, VerticalAlignment="VAlign_Center"))]),
                    # presets of the shown entry: a bar (label, "..." folds the area, a link shows hidden shipped presets again), then the
                    # W_ModPresetButton tiles ("+" first); both collapsed for a page without values to keep
                    w(U_HBOX, "ModPresetBar", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                        text("ModPresetLabel", "", 13, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                        w(U_HBOX, "ModPresetLinks", slot={"VerticalAlignment": "VAlign_Center"})]),
                    w(U_WRAP, "ModPresetTiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1), "Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    # 2026-11-26 fixed head of a mod page (internal design notes): the search box (the page has a Search
                    # row), the fields before the Pin row (at most MOD_FIXED_MAX_H high, then scrolling in itself), the tab row when it is fixed
                    w(U_HBOX, "ModSearchRow", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                        w(E_EDIT, "ModSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                        w(U_HBOX, "ModSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})]),
                    w(U_SIZE, "ModFixedBox", props={"Visibility": "Collapsed", "bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(MOD_FIXED_MAX_H)}, children=[
                        w(U_SCROLL, "ModFixedScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "ModFieldFixed")])]),
                    w(U_WRAP, "ModTabChipsFixed", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1), "Visibility": "Collapsed"},
                      slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}),
                    w(U_SCROLL, "ModFieldScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ModFieldOuter", children=[
                        w(U_VBOX, "ModFieldPre"),   # lead fields of a page with tabs (before its first Tab row): on every tab
                        w(U_WRAP, "ModTabChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1), "Visibility": "Collapsed"},
                          slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}),   # the page's tabs (W_TopTab, page MTab:<id>), right on the tab's surface; same spacing as TopTabs
                        w(U_VBOX, "ModFieldList"),
                        text("ModNoHits", "", 13, GREY, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}, props_extra={"Visibility": "Collapsed"})])])])]),   # the search found nothing
            # Face: groups on the left (expression / gaze / mouth / saved faces), on the right the links, a note and the rows or the saved-face tiles
            w(U_HBOX, "FaceHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("FaceLeftSize", 300, 100, [w(U_SCROLL, "FaceGroupScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "FaceGroups")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "FaceRight", slot=FILL, children=[
                    w(U_HBOX, "FaceLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                    text("FaceHint", "", 13, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    w(U_SCROLL, "FaceScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "FaceVB", children=[
                        w(U_VBOX, "FaceRowList"),
                        w(U_WRAP, "FaceTiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])])])]),
            # Weapons: the weapons on the left, the skins of the selected one on the right (chips per mod, search, favourites)
            w(U_HBOX, "WeaponHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("WeaponLeftSize", 300, 100, [w(U_SCROLL, "WeaponCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "WeaponCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "WeaponRight", slot=FILL, children=[
                    w(U_SIZE, "WeaponSubTabsBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        w(U_SCROLL, "WeaponSubTabsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                            w(U_WRAP, "WeaponSubTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                    w(U_HBOX, "WeaponFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        roundbox("WSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("WSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "WSearchHB", children=[
                            w(E_EDIT, "WeaponSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "WeaponSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                    w(U_SCROLL, "WeaponScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "WeaponVB", children=[
                        # one scroll area: the attachments (one section per slot, chips), the shot sounds as text buttons (they wrap), then the model tiles, then the skin tiles
                        text("WeaponAttachHeader", "Attachments", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", props_extra={"Visibility": "Collapsed"}),
                        w(U_VBOX, "WeaponAttachList", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=19)"}),
                        text("WeaponSoundHeader", "Sound", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "WeaponSoundList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=19)"}),
                        text("WeaponModelHeader", "Model", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "WeaponModelList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=23)"}),
                        text("WeaponFavHeader", "Favourites", 13, "(SpecifiedColor=(R=0.95,G=0.8,B=0.3,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "WeaponFavList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=23)"}),
                        text("WeaponAllHeader", "All", 13, "(SpecifiedColor=(R=0.7,G=0.7,B=0.7,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=8)"}),
                        w(U_WRAP, "WeaponList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])])])]),
            # Manage (custom names): categories on the left, name rows on the right, search + "only mods" above the rows
            w(U_HBOX, "ManageHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("ManageLeftSize", 300, 100, [w(U_SCROLL, "ManageCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "ManageCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "ManageRight", slot=FILL, children=[
                    # Clothes / Appearance / Poses: chip search + group / mod chips like on their own tabs (Rebuild Manage Chips; collapsed elsewhere)
                    w(U_HBOX, "ManageChipSearchRow", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                        roundbox("MCSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("MCSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "MCSearchHB", children=[
                            w(E_EDIT, "ManageChipSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "ManageChipSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                    w(U_SIZE, "ManageSubTabsBox", props={"Visibility": "Collapsed", "bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        w(U_SCROLL, "ManageSubTabsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                            w(U_WRAP, "ManageChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                    w(U_HBOX, "ManageFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        roundbox("MSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("MSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "MSearchHB", children=[
                            w(E_EDIT, "ManageSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "ManageSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])]),
                        sizebox("OnlyModsBox", 34, 34, [w(U_SCALE, "OnlyModsScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "OnlyMods", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblOnlyMods", "only\nmods", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("CaseSensBox", 34, 34, [w(U_SCALE, "CaseSensScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "CaseSens", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblCaseSens", "case-\nsensitive", 11, slot={"VerticalAlignment": "VAlign_Center"})]),
                    # column headers (fixed above the scrolling rows): same fill weights as W_NameRow, hidden placeholders keep the widths of its links
                    w(U_HBOX, "ManageHead", slot={"Padding": "(Left=%d,Top=0,Right=%d,Bottom=%d)" % (sz(5), sz(5), sz(4))}, children=[
                        text("HdrName", "Default name", 11, GREY, slot=dict(FILL1, Padding="(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(ROW_PAD), sz(8)))),
                        text("HdrDisplay", "Display name", 11, GREY, slot=dict(FILL1, Padding="(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8))),
                        w(E_TEXT, "HdrRevert", props={"Text": "\u21ba", "Font": "(Size=%d)" % sz(14), "Visibility": "Hidden"}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(12)}),
                        text("HdrOrigin", "Identifiers", 11, GREY, slot=dict(FILL1, Padding="(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8))),
                        w(E_TEXT, "HdrContent", props={"Text": "View content", "Font": "(Size=%d)" % sz(11), "Visibility": "Hidden"}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(ROW_PAD)})]),
                    w(U_SCROLL, "ManageScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ManageRows")])])]),
            # Ragdolls: spawn / remove links, a hint while there are no figures, one W_LinkRow per figure (and per joint when opened)
            w(U_SCROLL, "RagScroll", props={"Visibility": "Collapsed", "WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "RagBox", children=[
                w(U_HBOX, "RagTop", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(12)}),
                # zombies / NPCs: one W_RagTile per base kind (picture from the encyclopedia, variant links in the tile)
                text("LblRagKinds", "", 13, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                w(U_WRAP, "RagKinds", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(10))}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(16)}),
                text("RagHint", "", 13, GREY, wrap=True, props_extra={"LineHeightPercentage": 1.5}, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(12), sz(12))}),
                w(U_VBOX, "RagRows"),
                # saved scenes of this level: a name + "save" (the same name overwrites), one chip per scene (click loads, right click: load / delete)
                w(U_HBOX, "RagSaveRow", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(24), sz(6))}, children=[
                    text("LblRagSave", "", 13, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(12)}),
                    sizebox("RagNameBox", 260, None, [w(E_EDIT, "RagNameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True})], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(12)}),
                    w(U_HBOX, "RagSaveLinks", slot={"VerticalAlignment": "VAlign_Center"})]),
                text("LblRagPresets", "", 13, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}),
                w(U_WRAP, "RagPresetChips", props=OPT_CHIP_WRAP),
                text("RagPresetsHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)})])]),
            # Kodex: sections on the left (manual chapters, encyclopedia, passwords), on the right one area the manager fills:
            # back link, title, picture, text, tiles, link rows (Rebuild Kodex shows what the section needs)
            w(U_HBOX, "KodexHB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("KodexLeftSize", 300, 100, [w(U_SCROLL, "KodexCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "KodexCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_SCROLL, "KodexScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "KodexBox", children=[
                    w(U_HBOX, "KodexBack", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                    text("KodexTitle", "", 18, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    sizebox("KodexImageBox", 320, 480, [w(E_IMAGE, "KodexImage")], slot={"HorizontalAlignment": "HAlign_Left", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(12)}),
                    text("KodexBody", "", 13, wrap=True, props_extra={"LineHeightPercentage": 1.5}, slot={"Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(12), sz(12))}),
                    w(U_WRAP, "KodexTiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}),
                    w(U_VBOX, "KodexLinks")])])]),
            actions_page(body_row("QuickAlpha", dict(OPTION_ROWS)["QuickAlpha"], OPT_LBL_W, fill=True)),
            # TV: state of the nearest TV, the on / off link, a hint while its list is unknown, one row per video
            # Objects (prototype, ui-test-148): catalogue state, links, the first tiles of the catalogue
            # Objects: catalogue / world on the left (Rebuild Obj Cats), on the right search, state line, links, tiles (+ "show more")
            w(U_HBOX, "ObjectsBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("ObjLeftSize", 300, 100, [w(U_SCROLL, "ObjCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "ObjCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "ObjRight", slot=FILL, children=[
                    w(U_HBOX, "ObjFilters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}, children=[
                        roundbox("OSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("OSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "OSearchHB", children=[
                            w(E_EDIT, "ObjSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "ObjSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])]),
                        # "Load": tile pictures only when ticked (ObjLoadIcons, spec 2026-11-13-panel-load-time-design)
                        # ObjLoadRow carries the tooltip (Tip_ObjLoad, set by Set Obj Load) over box and label
                        w(U_HBOX, "ObjLoadRow", props={"Visibility": "Visible"}, slot={"VerticalAlignment": "VAlign_Center"}, children=[
                            sizebox("ObjLoadBox", 34, 34, [w(U_SCALE, "ObjLoadScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "ObjLoadIcons", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                    slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                            text("LblObjLoad", "Load", 11, slot={"VerticalAlignment": "VAlign_Center"})])]),
                    text("ObjStatus", "", 13, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                    w(U_HBOX, "ObjLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    w(U_SCROLL, "ObjScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ObjVB", children=[
                        w(U_VBOX, "ObjList"),   # WORLD pages: the objects in the world / the scenes (rows, chips)
                        w(U_WRAP, "ObjTiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}),
                        w(U_HBOX, "ObjMore", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)})])]),
                    # "Selected" (spec): fixed below the tiles - picture, name, state, links; position / turn / size fields (Enter applies); a hint without a selection
                    roundbox("ObjSelFrame", COL_CHIP_FRAME, 1, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}, children=[roundbox("ObjSelFill", COL_CHIP, 6, children=[w(U_VBOX, "ObjSelVB", children=[
                        text("ObjSelHead", "Selected", 13, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                        text("ObjSelHint", "", 12, GREY, wrap=True),
                        w(U_HBOX, "ObjSelBody", props={"Visibility": "Collapsed"}, children=[
                            fit_image("ObjSelImg", 96, 96, slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}),
                            w(U_VBOX, "ObjSelInfo", slot=FILL, children=[
                                text("ObjSelName", "", 14, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(2)}),
                                text("ObjSelState", "", 11, GREY, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                                w(U_WRAP, "ObjSelLinks", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(2) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                                # a table: row caption, then label + field per column - each grid column is as wide as its widest
                                # label, so the fields line up whatever the (translated) captions are
                                w(U_GRID, "ObjSelGrid", children=[c for r, fs in enumerate([("X", "Y", "Z"), ("Yaw", "Pitch", "Roll"), ("Scale",)]) for c in [
                                    text("ObjSelLbl%d" % r, "", 12, GREY, slot={"Row": r, "Column": 0, "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(10), sz(3))})] + [c for i, f in enumerate(fs) for c in [
                                    text("ObjF%sL" % f, f if f in ("X", "Y", "Z") else "", 11, GREY, slot={"Row": r, "Column": 1 + 2 * i, "HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(3), sz(3))}),
                                    sizebox("ObjF%sBox" % f, 78, 26, [roundbox("ObjF%sFr" % f, COL_CHIP_FRAME, 1, children=[
                                        # Enter must leave the focus in the field: the panel's key-up applies only while a field has it (ui-test-153)
                                        w(E_EDIT, "ObjF" + f, props={"WidgetStyle": FIELD_STYLE, "ClearKeyboardFocusOnCommit": False, "SelectAllTextWhenFocused": True})])],
                                        slot={"Row": r, "Column": 2 + 2 * i, "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(8), sz(3))})]]]),
                                # light of the selected object (spec 2026-12-24-objekt-licht-design): a fold link, then the rows; off: all but "Light on" greyed
                                w(U_HBOX, "ObjLightHead", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(8), sz(4))}),
                                w(U_VBOX, "ObjLightBox", props={"Visibility": "Collapsed"}, children=[
                                    w(U_HBOX, "RowObjLightOn", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}, children=[
                                        w(E_CHECK, "OptObjLightOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                                        text("LblObjLightOn", "Light on", 12, slot={"VerticalAlignment": "VAlign_Center"})]),
                                    w(U_VBOX, "ObjLightDetail", children=[
                                        w(U_HBOX, "ObjLightTop", children=[
                                            w(U_WRAP, "ObjLightLinks", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(2) + 1)}, slot=FILL),
                                            sizebox("ObjLightSwatchBox", 22, 22, [w(E_IMAGE, "ObjLightSwatch")], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(6)})]),
                                        body_row("ObjLightBright", "Brightness", 90, fill=True, num_unit="%"), body_row("ObjLightRange", "Range", 90, fill=True, num_unit="m"), body_row("ObjLightCone", "Cone", 90, fill=True, num_unit="°"),   # fill: a fixed 420 slider pushed the number fields out of the block (ui-test-253 4)
                                        w(U_GRID, "ObjLightOffGrid", children=[
                                            text("LblObjLightOffset", "Offset", 12, GREY, slot={"Row": 0, "Column": 0, "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(10), sz(3))})] + [c for i, f in enumerate(("X", "Y", "Z")) for c in [
                                            text("ObjFLight%sL" % f, f, 11, GREY, slot={"Row": 0, "Column": 1 + 2 * i, "HorizontalAlignment": "HAlign_Right", "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(3), sz(3))}),
                                            sizebox("ObjFLight%sBox" % f, 78, 26, [roundbox("ObjFLight%sFr" % f, COL_CHIP_FRAME, 1, children=[
                                                w(E_EDIT, "ObjFLight" + f, props={"WidgetStyle": FIELD_STYLE, "ClearKeyboardFocusOnCommit": False, "SelectAllTextWhenFocused": True})])],
                                                slot={"Row": 0, "Column": 2 + 2 * i, "VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=%d)" % (sz(8), sz(3))})]]),
                                        w(U_HBOX, "RowObjLightShadows", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}, children=[
                                            w(E_CHECK, "OptObjLightShadows", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                                            text("LblObjLightShadows", "Shadows", 12, slot={"VerticalAlignment": "VAlign_Center"})])])]),
                                ])])])])])])]),
            # on the left "All videos" and the video playlists (playlists.py, Tv Add Cats), scrolling like the Poses sidebar
            w(U_HBOX, "TvBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                sizebox("TvLeftSize", 300, 100, [w(U_SCROLL, "TvCatScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "TvCats")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "TvRight", slot=FILL, children=[
                    text("TvStatus", "", 16, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                    w(U_HBOX, "TvLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    w(U_HBOX, "TvControls", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),   # skip, repeat, volume
                    text("TvHint", "", 13, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    w(U_SCROLL, "TvScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[sizebox("TvListSize", 560, None, [w(U_VBOX, "TvList")], slot={"HorizontalAlignment": "HAlign_Left"})])])]),
            # Navigation: a hint line (no beds / blocked / no free spot), the save beds of the level as striped W_LinkRow rows
            w(U_VBOX, "NavBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                # the map (navmap.py) first: floor label and links, the map area over the whole width and half the height
                # (it shares the rest with the bed list), then the hint and the beds (play test 2026-11-17)
                # nothing moves when a caption changes (play test 2026-11-21): the links on the left, the changing ones in W_MapSlot
                # (as wide as their widest caption), the floor label on the right behind a filling gap
                w(U_HBOX, "MapHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(U_HBOX, "MapLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                    w("/Script/UMG.Spacer", "MapHeadGap", slot={"Size": "(SizeRule=Fill,Value=1)"}),
                    text("MapLabel", "", 14, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(14)})]),
                # the map area: the map, or - the map off (MapOn false, the default since 2026-12-02) - in its middle a button that
                # switches it on (navmap.py Map Enable; it is added by Map Open) and under it a note on the extra video memory
                w(U_OVERLAY, "MapArea", slot={"Size": "(SizeRule=Fill,Value=1)", "HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(W_NAVMAP, "NavMap", slot={"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}),
                    w(U_VBOX, "MapOffBox", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"}, children=[
                        roundbox("MapEnableFr", COL_CHIP_FRAME, 1, slot={"HorizontalAlignment": "HAlign_Center", "Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)},
                                 children=[w(U_HBOX, "MapEnableBtn")]),
                        sizebox("MapEnableHintBox", 420, None, [text("HintMapEnable", "Takes pictures from above while Jodi walks. Needs extra video memory: with little of it, textures can turn blurry. Travelling very fast can lead to stutters.", 12, GREY, wrap=True, center=True)])])]),
                # the legend (navmap.py Map Rebuild Legend; spec 2026-11-19): what the level has, a click hides / shows a kind
                w(U_WRAP, "MapLegend", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(2), sz(2))}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                text("NavHint", "", 13, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                w(U_SCROLL, "NavScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[sizebox("NavListSize", 560, None, [w(U_VBOX, "NavList")], slot={"HorizontalAlignment": "HAlign_Left"})])]),
            # Enemies: count and distance sliders, behaviour chips, links + "Alive: n", hints, the zombie kinds as tiles
            # Enemies: "Spawn" / "Alive (n)" - Spawn = EnemyBox; Alive = the Followers page (FollowersVB) with the enemy figures and a row per spawned zombie
            w(U_HBOX, "EnemyViews", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
            w(U_VBOX, "EnemyBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                w(U_HBOX, "EnemyTop", children=[
                    text("LblEnemyCount", "", 13, slot={"VerticalAlignment": "VAlign_Center"}),
                    sizebox("SldEnemyCountBox", 140, 24, [w(E_SLIDER, "SldEnemyCount", props={"Value": 0.0, "StepSize": 1.0 / 19, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)", "WidgetStyle": "(BarThickness=5.0)"})],
                            slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)}),
                    text("ValEnemyCount", "", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(6), sz(20))}),
                    text("LblEnemyDist", "", 13, slot={"VerticalAlignment": "VAlign_Center"}),
                    sizebox("SldEnemyDistBox", 140, 24, [w(E_SLIDER, "SldEnemyDist", props={"Value": 1.0 / 29, "StepSize": 1.0 / 29, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)", "WidgetStyle": "(BarThickness=5.0)"})],
                            slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)}),
                    text("ValEnemyDist", "", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(6)})]),
                w(U_WRAP, "EnemyModes", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6), sz(6))}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}),
                w(U_HBOX, "EnemyLinksRow", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}, children=[
                    w(U_HBOX, "EnemyLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                    text("EnemyLive", "", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(16)})]),
                w(U_SCROLL, "EnemyScroll", props={"WheelScrollMultiplier": 2.0}, slot=dict(FILL, Padding="(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)), children=[
                    w(U_WRAP, "EnemyKinds", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})]),
                text("EnemyHint", "", 12, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(8)})]),
            # Body Shape: body chips (Standard + body mods) above the sliders
            w(U_VBOX, "BodyBox", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                # body chips: at most the chip area height (Options › Groups, like the clothes groups), then the box scrolls (many body mods)
                w(U_SIZE, "BodyChipsBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(14)}, children=[
                    w(U_SCROLL, "BodyChipsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                        w(U_WRAP, "BodyChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                # presets of the shown body (internal design notes): a bar (label, "..." folds the tiles), then the
                # W_BodyPresetButton tiles ("+" first) in a box one tile row tall that scrolls - the page itself does not scroll
                w(U_HBOX, "BodyPresetBar", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    text("BodyPresetLabel", "", 13, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    w(U_HBOX, "BodyPresetLinks", slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_SIZE, "BodyPresetBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(BODY_PRESET_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}, children=[
                    w(U_SCROLL, "BodyPresetScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                        w(U_WRAP, "BodyPresetTiles", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)})])]),
                # the slider rows scroll in the rest of the page (2026-10-31: with the preset bar the last rows ran under the status bar)
                w(U_SCROLL, "BodySliderScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "BodySliders", children=
              [body_stripe(k, cap) for k, cap in BODY_ROWS] + [body_stripe(k, cap) for k, cap in SCALE_ROWS[:1]] +   # "Height" scales the component: every body
              [text("LblScaleHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(4))})] +   # greyed-out rows need ABP_BodyScale (converted bodies)
              [x for k, cap in SCALE_ROWS[1:] for x in (
                  ([text("LblScGrp" + bg.GROUP_HEADS[cap][len("Lbl_ScGrp"):], "", 14, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(2))})] if cap in bg.GROUP_HEADS else [])
                  + [body_stripe(k, cap)])])])]),   # "Reset shape": status bar
            # Options: sliders (scroll speed, tile size, camera), checks, chips, theme block (scrollable: the theme block makes the page tall)
            options_page([body_row(k, cap, OPT_LBL_W, fill=True) for k, cap in OPTION_ROWS[:OPTION_ROWS_MAIN]] + [
                w(U_HBOX, "RowUnlimited", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptUnlimited", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblUnlimited", "show unlimited items at once", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowFreeNoCollide", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    w(E_CHECK, "OptFreeNoCollide", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFreeNoCollide", "Free camera: no collision", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowFreeNoLimit", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(0), sz(6))}, children=[
                    w(E_CHECK, "OptFreeNoLimit", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFreeNoLimit", "Free camera: any distance from Jodi", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowPlayWheelZoom", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(0), sz(6))}, children=[
                    w(E_CHECK, "OptPlayWheelZoom", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblPlayWheelZoom", "Mouse wheel zooms while playing (panel closed)", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowTiltPanelOff", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(0), sz(6))}, children=[
                    w(E_CHECK, "OptTiltPanelOff", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblTiltPanelOff", "Image straight while the panel is open", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowPan", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptPan", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblPan", "Camera follows slot / face", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowCamRight", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(E_CHECK, "OptCamRight", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblCamRight", "Camera height with the right mouse button", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowMoveOn", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptMoveOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMoveOn", "Own walk / run speed", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowSlowMoOn", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    w(E_CHECK, "OptSlowMoOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblSlowMoOn", "Slow motion on", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowOfficeJump", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    w(E_CHECK, "OptOfficeJump", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblOfficeJump", "Jumping in the office", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowFootIK", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    w(E_CHECK, "OptFootIK", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFootIK", "Feet follow the ground", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowFootContact", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(E_CHECK, "OptFootContact", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFootContact", "Knees and hands follow the ground", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintFootIK", "Only on bodies converted for AltUI.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),   # Foot IK: always shown (the ABP nodes exist only on converted bodies)
                w(U_HBOX, "RowFolRun", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[   # 2026-12-19 followers run outside the play area (Apply Fol Run)
                    w(E_CHECK, "OptFolRun", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFolRun", "Widen the map's navigation for followers", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintFolRun", "Once per level. Zombies can follow you there as well.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),
                w(U_HBOX, "RowFolDirect", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[   # 2026-12-21 own option: running without a path (BP_AltUIFollowerAI)
                    w(E_CHECK, "OptFolDirect", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFolDirect", "Followers run straight to you without a path", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintFolDirect", "Where the map's navigation ends, followers far behind run instead of walking.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),
                w(U_HBOX, "MoveLinks", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}),
                w(U_HBOX, "RowHandOn", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptHandOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblHandOn", "Own settings for the invisible hand", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowHandNoHand", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    w(E_CHECK, "OptHandNoHand", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblHandNoHand", "Also without a hand in the backpack", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "HandLinks", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}),
                # Options > Fly (flight_ui.py): Jodi's whole-body flight
                *[x for k, cap in FLY_CHECKS[:3] for x in ([w(U_HBOX, "Row" + k, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10 if k == "FlyLook" else 6), sz(6))}, children=[
                    w(E_CHECK, "Opt" + k, props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("Lbl" + k, cap, 13, slot={"VerticalAlignment": "VAlign_Center"})])] + ([text("HintFlyDoubleTap", "Space jumps too: off by default so a quick double jump does not lift her off.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))})] if k == "FlyDoubleTap" else []))],
                *[body_row(k, cap, OPT_LBL_W, fill=True) for k, cap in FLY_SLIDERS],
                *[w(U_HBOX, "Row" + k, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    w(E_CHECK, "Opt" + k, props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("Lbl" + k, cap, 13, slot={"VerticalAlignment": "VAlign_Center"})]) for k, cap in FLY_CHECKS[3:]],
                # Options > Map (navmap.py): the map on / off (off: nothing recorded, nothing drawn), the minimap and its place
                w(U_HBOX, "RowMapOn", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptMapOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMapOn", "Level map (Navigation tab)", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintMapOn", "Off: no pictures are taken and nothing is drawn.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),
                w(U_HBOX, "RowMapLegend", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    w(E_CHECK, "OptMapLegend", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMapLegend", "Show legend", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowMapOneStyle", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    w(E_CHECK, "OptMapOneStyle", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMapOneStyle", "Only take pictures for the active map style", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintMapOneStyle", "After a style switch the map shows only what was recorded in that style.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),
                w(U_HBOX, "RowMiniOn", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptMiniOn", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMiniOn", "Minimap", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                # 2026-11-22: the minimap hidden in the free camera / photo mode / ragdolls mode (default: hidden), below "Minimap", indented
                *[w(U_HBOX, "RowMiniHide" + k, slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}, children=[
                    w(E_CHECK, "OptMiniHide" + k, props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMiniHide" + k, cap, 13, slot={"VerticalAlignment": "VAlign_Center"})])
                  for k, cap in (("Free", "Hide in the free camera"), ("Photo", "Hide in photo mode"), ("Rag", "Hide in ragdolls mode"))],
                w(U_HBOX, "RowMiniCorner", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblMiniCornerBox", OPT_LBL_W, 24, [text("LblMiniCorner", "Corner", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}),
                    w(U_WRAP, "MiniCornerChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowMiniShape", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblMiniShapeBox", OPT_LBL_W, 24, [text("LblMiniShape", "Shape", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)}),
                    w(U_WRAP, "MiniShapeChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                *[body_row(k, cap, OPT_LBL_W, fill=True) for k, cap in MAP_SLIDERS],
                *[w(U_HBOX, "Row%sStyle" % k, props={} if k == "Idle" and len(styles) > 1 else {"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(14), sz(6))}, children=[
                    sizebox("Lbl%sStyleBox" % k, OPT_LBL_W, 24, [text("Lbl%sStyle" % k, cap, 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "%sStyleChips" % k, props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]) for k, cap, styles in (("Walk", "Walk style", gen_move.WALK_STYLES), ("Run", "Run style", gen_move.RUN_STYLES), ("Idle", "Standing", gen_move.IDLE_STYLES))],   # a row only with a choice (walk / run: Rebuild Options shows them, walk / run mods add chips)
                text("HintRunMod", "Paused while a walk mod is chosen: running plays normal.", 12, GREY, wrap=True, props_extra={"Visibility": "Collapsed"},
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (sz(OPT_LBL_W), sz(6))}),   # walk / run mods: the run side lost
                text("HintIdleMod", "Paused while a walk / run mod is chosen: standing plays normal.", 12, GREY, wrap=True, props_extra={"Visibility": "Collapsed"},
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (sz(OPT_LBL_W), sz(6))}),   # the idle side lost
                w(U_HBOX, "RowNude", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptNude", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblNude", "Underwear may be taken off", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowClothFit", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptClothFit", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblClothFit", "Clothes follow the body shape", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                text("HintClothFit", "Swinging cloth (skirts, dresses, tops) stays closer to bigger thighs and breasts. Hardly helps with the glutes. Only on bodies converted for AltUI - details in the tooltip.", 12, GREY, wrap=True,
                     slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=%d)" % (CHECK_SIZE + sz(8), sz(6))}),   # 2026-11-15: SetClothMaxDistanceScale (Apply Cloth Fit)
                w(U_HBOX, "RowMerge", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptMerge", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMerge", "Merge groups with the same name", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowMergeMods", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(E_CHECK, "OptMergeMods", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblMergeMods", "Merge mods with the same name", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowChipSearch", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    w(E_CHECK, "OptChipSearch", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblChipSearch", "Show chip search", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowDrawers", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[   # 2026-11-22: drawer bar of the Clothes page on / off
                    w(E_CHECK, "OptDrawers", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblDrawers", "Show drawers", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowChips", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[   # 2026-11-22: group chips (Clothes, Looks, Manage) on / off
                    w(E_CHECK, "OptChips", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblChips", "Show group chips", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowTipNoPrefix", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptTipNoPrefix", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblTipNoPrefix", "Tooltips without prefixes", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowTvAlways", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptTvAlways", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblTvAlways", "Always show the TV tab", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowLookDamage", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[   # 2026-11-23: looks keep the damage of their pieces
                    w(E_CHECK, "OptLookDamage", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblLookDamage", "Looks keep the damage of their pieces", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowDamagePersist", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[   # 2026-11-23: clothing damage carried into the next level
                    w(E_CHECK, "OptDamagePersist", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblDamagePersist", "Clothing damage persists between levels", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowNoNotices", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptNoNotices", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblNoNotices", "No notices", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowKodexAll", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptKodexAll", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblKodexAll", "Codex: show all encyclopedia entries", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowInvCatalog", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptInvCatalog", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblInvCatalog", "All-items catalogue in the Inventory tab", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowInvAutoEquip", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptInvAutoEquip", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblInvAutoEquip", "Auto-equip weapons", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowInvAutoStory", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptInvAutoStory", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblInvAutoStory", "Refill marked items in story mode too", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowFavTop", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[   # the favourites block above the lists (Clothes, Coiffure, Poses, Appearance, weapon skins)
                    w(E_CHECK, "OptFavTop", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblFavTop", "Show favourites on top of everything", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowTipNoIds", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    w(E_CHECK, "OptTipNoIds", props={"WidgetStyle": check_style(CHECK_SIZE)}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
                    text("LblTipNoIds", "Tooltips: display names only", 13, slot={"VerticalAlignment": "VAlign_Center"})]),
                # ownership: not-owned mode chips (locked / greyed / like owned)
                w(U_HBOX, "RowUnowned", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblUnownedBox", OPT_LBL_W, 24, [text("LblUnowned", "Not owned items", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "UnownedChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowLayout", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblLayoutBox", OPT_LBL_W, 24, [text("LblLayout", "Space for Jodi", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "LayoutChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowLanguage", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblLanguageBox", OPT_LBL_W, 24, [text("LblLanguage", "Language", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "LangChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowKey", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblKeyBox", OPT_LBL_W, 24, [text("LblKey", "Panel key", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "KeyChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                # theme: heading, swatch grid (W_ColorSwatch per base colour), opacity sliders, reset link
                text("LblTheme", "Colours", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(16), sz(6))}),
                w(U_WRAP, "ThemeGrid", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(10) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(18)},
                  children=[w(U_VBOX, "ThemeCol%d" % i) for i in range(THEME_COLS)])] +
                [body_row(k, cap, OPT_LBL_W, fill=True) for k, cap in OPTION_ROWS[OPTION_ROWS_MAIN:] if k not in IMG_ROWS and k != "QuickAlpha"] + [
                # background / button images (Rebuild Image Chips): built in + the user's own files, how the background fills and aligns
                w(U_HBOX, "RowImgThumbs", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblImgThumbsBox", OPT_LBL_W, 24, [text("LblImgThumbs", "Show previews", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "ImgThumbsChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowBgImage", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(2), sz(6))}, children=[
                    sizebox("LblBgImageBox", OPT_LBL_W, 24, [text("LblBgImage", "Background image", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BgImageChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                body_row("BgImgAlpha", "Pattern opacity", OPT_LBL_W, fill=True),
                w(U_HBOX, "RowBgFit", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblBgFitBox", OPT_LBL_W, 24, [text("LblBgFit", "Image fill", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BgFitChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowBgHAlign", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblBgHAlignBox", OPT_LBL_W, 24, [text("LblBgHAlign", "Horizontal", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BgHAlignChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowBgVAlign", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblBgVAlignBox", OPT_LBL_W, 24, [text("LblBgVAlign", "Vertical", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BgVAlignChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                body_row("BgHue", "Hue", OPT_LBL_W, fill=True),
                body_row("BgSepia", "Sepia", OPT_LBL_W, fill=True),
                w(U_HBOX, "RowBgInv", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblBgInvBox", OPT_LBL_W, 24, [text("LblBgInv", "Invert", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BgInvChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowBtnImage", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(2), sz(6))}, children=[
                    sizebox("LblBtnImageBox", OPT_LBL_W, 24, [text("LblBtnImage", "Button image", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BtnImageChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                body_row("BtnHue", "Hue", OPT_LBL_W, fill=True),
                body_row("BtnSepia", "Sepia", OPT_LBL_W, fill=True),
                w(U_HBOX, "RowBtnInv", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblBtnInvBox", OPT_LBL_W, 24, [text("LblBtnInv", "Invert", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "BtnInvChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                text("LblImgHint", "", 12, GREY, wrap=True, props_extra={"LineHeightPercentage": 1.35}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}),
                theme_section("ThemeColors", False),
                theme_section("ImgNote", True, heading=False), theme_section("BgPic", False),
                theme_section("BtnPic", True),
                theme_section("ThemeSchemes", True),
                # saved colour schemes: a name + "save" (same name overwrites), then one chip per scheme (click applies, right click: apply / delete)
                w(U_HBOX, "RowThemeSave", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(18), sz(6))}, children=[
                    sizebox("LblThemeSaveBox", OPT_LBL_W, 24, [text("LblThemeSave", "Save scheme as", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Center"}),
                    sizebox("ThemeNameBox", 260, None, [w(E_EDIT, "ThemeNameEdit", props={"HintText": "", "WidgetStyle": EDIT_STYLE, "SelectAllTextWhenFocused": True})], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(12)}),
                    w(U_HBOX, "ThemeSaveLinks", slot={"VerticalAlignment": "VAlign_Center"})]),
                w(U_HBOX, "RowThemePresets", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(6), sz(6))}, children=[
                    sizebox("LblThemePresetsBox", OPT_LBL_W, 24, [text("LblThemePresets", "Saved schemes", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_VBOX, "ThemePresetsCol", slot=OPT_CHIP_SLOT, children=[
                        w(U_WRAP, "ThemePresetChips", props=OPT_CHIP_WRAP),
                        text("ThemePresetsHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)})])]),
                # slot conflicts: heading, hint, global links, one W_ConflictRow per slot with conflicts (Rebuild Conflicts)
                text("LblConflicts", "Slot conflicts", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(24), sz(4))}),
                text("LblConflictsHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                w(U_HBOX, "ConflictLinks", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                w(U_VBOX, "ConflictRows"),
                # several pieces in one slot: one W_SubTab chip per slot (Rebuild Multi Slots; not Acc - the game allows it there already)
                text("LblMultiSlots", "Several pieces in one slot", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(24), sz(4))}),
                text("LblMultiSlotsHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}),
                w(U_WRAP, "MultiSlotChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}),
                # tabs: tab bar style (text / icons / both), icon position (left / right), hint, one chip per tab (W_SubTab "Tab:<page>", selected = shown), Options has none
                w(U_HBOX, "RowTabStyle", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblTabStyleBox", OPT_LBL_W, 24, [text("LblTabStyle", "Tab bar", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "TabStyleChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowTabIconPos", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(6))}, children=[
                    sizebox("LblTabIconPosBox", OPT_LBL_W, 24, [text("LblTabIconPos", "Icon position", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "TabIconPosChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowTabRow", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(12))}, children=[
                    sizebox("LblTabRowBox", OPT_LBL_W, 24, [text("LblTabRow", "Tab rows", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "TabRowChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                w(U_HBOX, "RowTabOrder", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(12)}, children=[
                    sizebox("LblTabOrderBox", OPT_LBL_W, 24, [text("LblTabOrder", "Tab order", 13, slot={"VerticalAlignment": "VAlign_Center"})], slot={"VerticalAlignment": "VAlign_Top", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(3)}),
                    w(U_WRAP, "TabOrderChips", props=OPT_CHIP_WRAP, slot=OPT_CHIP_SLOT)]),
                text("LblTabsHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                w(U_WRAP, "TabChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})]),
            w(U_SCROLL, "BagScroll", props={"Visibility": "Collapsed", "WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "BagVB", children=[
                w(U_HBOX, "BagWornHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    text("BagWornHeader", "Worn", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                    w(U_HBOX, "BagWornLinks", slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12), "VerticalAlignment": "VAlign_Center"})]),
                w(U_WRAP, "BagWorn", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(14)}),
                w(U_HBOX, "BagListHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                    text("BagListHeader", "In backpack", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                    w(U_HBOX, "BagLinks", slot={"Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12), "VerticalAlignment": "VAlign_Center"})]),
                w(U_WRAP, "BagList", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(6) + 1, sz(6) + 1)}),
                text("BagEmpty", "Backpack is empty", 11, GREY)])]),
            # Inventory: chips over both boxes, backpack items (weight head) and the storage box; the two boxes share the height,
            # each scrolls on its own (narrow panels: rows, not columns). The manager fills InvBagList / InvBoxList with W_ContentSection.
            # Every list sits on a surface of its own (inv_area: the light tint of the slot conflict stripes), so the boxes do not run into each other.
            w(U_VBOX, "InventoryVB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                w(U_WRAP, "InvChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}),
                w(U_HBOX, "InvBagHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}, children=[
                    text("InvBagTitle", "Backpack · Items", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                    inv_head_btns("InvBagBtns"),
                    sizebox("InvWeightSize", 160, 10, [w(E_BORDER, "InvWeightTrack", props={"BrushColor": COL_CHIP, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"}, children=[   # the track: a border of its own (ColChip) - the bar's style draws only the fill
                        w(U_PROGRESS, "InvWeightBar", props={"Percent": 0.0, "WidgetStyle": "(BackgroundImage=(DrawAs=NoDrawType))"})])],
                            slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=%d,Bottom=0)" % (sz(14), sz(8))}),
                    text("InvWeightText", "", 11, GREY, slot={"VerticalAlignment": "VAlign_Center"}),
                    # "not saved on this map - keep what you want in the box" (Manager.Fol Bag Saved): Set Inv Bag Note
                    text("InvBagNote", "", 11, GREY, wrap=True, props_extra={"Visibility": "Collapsed"}, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(14)})]),
                inv_area("InvBagArea", "InvBagScroll", "InvBagList"),
                w(U_HBOX, "InvBoxHead", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(4))}, children=[
                    text("InvBoxTitle", "Storage box", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                    inv_head_btns("InvBoxBtns")]),
                inv_area("InvBoxArea", "InvBoxScroll", "InvBoxList"),
                # all-items catalogue (Options > General): hidden unless switched on
                w(U_HBOX, "InvCatHead", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(4))}, children=[
                    text("InvCatTitle", "All items", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                    inv_head_btns("InvCatBtns"),
                    # search over the catalogue (name as shown or row name): the panel's key-up -> Manager.On Inv Search Changed
                    roundbox("ISearchFrame", COL_CHIP_FRAME, 1, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(14)},
                             children=[roundbox("ISearchFill", COL_CHIP, 0, children=[w(U_HBOX, "ISearchHB", children=[
                                 w(E_EDIT, "InvSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                                 w(U_HBOX, "InvSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                inv_area("InvCatArea", "InvCatScroll", "InvCatList", hidden=True)]),
            # Followers: backpack (left) and storage box (right) side by side in the top third, each with its head (title outside,
            # "..." inside: folds it - the folded column keeps only its head, the other takes the width); the figures below (two
            # thirds), one W_FolRow each. The manager fills FolBagList / FolBoxList with W_ContentSection, FolRows with W_FolRow.
            w(U_VBOX, "FollowersVB", props={"Visibility": "Collapsed"}, slot=FILL, children=[
                w(U_HBOX, "FolTop", slot={"Size": "(SizeRule=Fill,Value=1)"}, children=[
                    w(U_VBOX, "FolBagCol", slot={"Size": "(SizeRule=Fill,Value=1)", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(6)}, children=[
                        w(U_HBOX, "FolBagHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}, children=[
                            text("FolBagTitle", "Backpack", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}),   # gap to "..." also when folded (no spacer width left)
                            # "not saved on this map" (the shooting range never saves Jodi's backpack): Set Fol Bag Note
                            text("FolBagNote", "", 11, GREY, props_extra={"Visibility": "Collapsed"}, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(10)}),
                            w("/Script/UMG.Spacer", "FolBagGap", slot=FILL),
                            w(U_HBOX, "FolBagBtns", slot={"VerticalAlignment": "VAlign_Center"})]),
                        inv_area("FolBagArea", "FolBagScroll", "FolBagList")]),
                    w(U_VBOX, "FolBoxCol", slot={"Size": "(SizeRule=Fill,Value=1)", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(6)}, children=[
                        w(U_HBOX, "FolBoxHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(4)}, children=[
                            w(U_HBOX, "FolBoxBtns", slot={"VerticalAlignment": "VAlign_Center"}),
                            w("/Script/UMG.Spacer", "FolBoxGap", slot=FILL),
                            text("FolBoxTitle", "Storage box", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)})]),
                        inv_area("FolBoxArea", "FolBoxScroll", "FolBoxList")])]),
                # which rows: all / followers / NPCs (Manager.FolShow, chips "FolShow<n>")
                w(U_HBOX, "FolShowChips", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(10)}),
                text("FolHint", "", 11, GREY, wrap=True, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(10), sz(4))}),
                # followers above, a line, the NPCs below (2026-10-19); the line only while both have rows (Set Fol Sep Visible)
                w(U_SCROLL, "FolScroll", props={"WheelScrollMultiplier": 2.0}, slot={"Size": "(SizeRule=Fill,Value=2)", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(FOL_ROW_GAP)}, children=[w(U_VBOX, "FolRowsVB", children=[
                    w(U_VBOX, "FolRows"),
                    # 3 units high (2 were not drawn at all, game test 2026-10-19); 1.5 x the row gap above and below (the row above brings 1 x)
                    w(U_SIZE, "FolSepBox", props={"bOverride_HeightOverride": True, "HeightOverride": 3, "Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=%d)" % (sz(FOL_ROW_GAP * 0.5), sz(FOL_ROW_GAP * 1.5))},
                      children=[w(E_BORDER, "SecLineFolSep", props={"BrushColor": COL_LINE, "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"})]),
                    w(U_VBOX, "FolNpcRows")])])]),
            w(U_HBOX, "HB", slot=FILL, children=[
                sizebox("LeftSize", 340, 100, [w(U_SCROLL, "LeftScroll", props={"WheelScrollMultiplier": 2.0}, children=[w(U_VBOX, "LeftBox")])],
                        slot={"Size": "(SizeRule=Automatic)", "VerticalAlignment": "VAlign_Fill", "Padding": "(Left=0,Top=0,Right=30,Bottom=0)"}),
                w(U_VBOX, "RightBox", slot=FILL, children=[
                    # material picker (Manager.MatPickTarget set): "Material for: <piece>", "Back" and one chip per material slot of the
                    # piece (a swapped one with a ✕ link beside it); a left click on a tile of the clothes list below opens its material menu
                    w(U_VBOX, "MatPickBar", props={"Visibility": "Collapsed"}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}, children=[
                        w(U_HBOX, "MatPickHead", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)}, children=[
                            text("MatPickTitle", "", 14, "(SpecifiedColor=(R=0.85,G=0.75,B=0.4,A=1))", slot={"VerticalAlignment": "VAlign_Center"}),
                            w("/Script/UMG.Spacer", "MatPickGap", slot=FILL),
                            w(U_HBOX, "MatPickLinks", slot={"VerticalAlignment": "VAlign_Center"})]),
                        w(U_WRAP, "MatPickChips", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}),
                        # see-through row of the active slot (sheer.py, Add Sheer Row)
                        w(U_VBOX, "MatPickSheer", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(4)})]),
                    # drawers (spec 2026-10-20-drawers-design): Default, the user's drawers, "+" - wraps into as many rows as needed
                    w(U_WRAP, "DrawerTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(10)}),
                    # a search of its own, only for the chips, above the chip row
                    w(U_HBOX, "ChipSearchRow", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(8)}, children=[
                        roundbox("CSearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("CSearchFill", COL_CHIP, 0, children=[w(U_HBOX, "CSearchHB", children=[
                            w(E_EDIT, "ChipSearch", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "ChipSearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])])]),
                    # group chips: at most ~3 rows, then the box scrolls (one tab per mod gets long)
                    w(U_SIZE, "SubTabsBox", props={"bOverride_MaxDesiredHeight": True, "MaxDesiredHeight": sz(SUBTABS_MAX_H)}, slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        w(U_SCROLL, "SubTabsScroll", props={"WheelScrollMultiplier": 2.0}, children=[
                            w(U_WRAP, "SubTabs", props={"InnerSlotPadding": "(X=%d,Y=%d)" % (sz(4) + 1, sz(4) + 1)})])]),
                    w(U_HBOX, "Filters", slot={"Padding": "(Left=0,Top=0,Right=0,Bottom=15)"}, children=[
                        roundbox("SearchFrame", COL_CHIP_FRAME, 1, slot=FILL, children=[roundbox("SearchFill", COL_CHIP, 0, children=[w(U_HBOX, "SearchHB", children=[
                            w(E_EDIT, "Search", props={"HintText": "Search...", "WidgetStyle": SEARCH_STYLE}, slot=FILL),
                            w(U_HBOX, "SearchLinks", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(4)})])])]),
                        sizebox("OwnedBox", 34, 34, [w(U_SCALE, "OwnedScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "OnlyOwned", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblOwned", "only\nowned", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("FavBox", 34, 34, [w(U_SCALE, "FavScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "OnlyFav", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblFav", "only\nfavourites", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("VanillaBox", 34, 34, [w(U_SCALE, "VanillaScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "OnlyVanilla", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblVanilla", "only\nvanilla", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("WornBox", 34, 34, [w(U_SCALE, "WornScale", props={"Stretch": "ScaleToFit"}, children=[w(E_CHECK, "OnlyWorn", props={"WidgetStyle": check_style(CHECK_SIZE)})])],
                                slot={"Padding": "(Left=30,Top=0,Right=10,Bottom=0)", "VerticalAlignment": "VAlign_Center"}),
                        text("LblOnlyWorn", "only\nworn", 11, slot={"VerticalAlignment": "VAlign_Center"}),
                    ]),
                    w(U_SCROLL, "ListScroll", props={"WheelScrollMultiplier": 2.0}, slot=FILL, children=[w(U_VBOX, "ListVB", children=[
                        # virtual list "Clo" (vlist.py): the favourites / all headings are entries of it; FavHeader / AllHeader only keep
                        # Set Strings' parameters and stay collapsed
                        text("FavHeader", "Favourites", 13, props_extra={"Visibility": "Collapsed"}), text("AllHeader", "All", 13, props_extra={"Visibility": "Collapsed"}),
                        w(U_SIZE, "CloTop", props={"bOverride_HeightOverride": True, "HeightOverride": 0}),
                        w(U_VBOX, "List"),
                        w(U_SIZE, "CloBottom", props={"bOverride_HeightOverride": True, "HeightOverride": 0}), w(U_SIZE, "CloBottomRoom", props={"bOverride_HeightOverride": True, "HeightOverride": LIST_ROOM}),
                        text("ListHint", "Only the first 400 matches are shown - please narrow the search.", 11, GREY, slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(8)})])]),
                ]),
            ]),
            w(U_VBOX, "StatusBar", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(8)}, children=[
                w(U_SIZE, "StatusLineBox", props={"bOverride_HeightOverride": True, "HeightOverride": 1}, children=[w(E_BORDER, "StatusLine", props={"BrushColor": "(R=1,G=1,B=1,A=0.35)", "Padding": "(Left=0,Top=0,Right=0,Bottom=0)"})]),
                # the links sit in the middle, a second box hangs on the right: page actions belong there, not in the
                # page itself, where they wander with the content (poses: "Stop pose" and "Measure all"; weapons: the
                # button that takes the tile pictures again)
                w(U_OVERLAY, "StatusRow", slot={"Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(6)}, children=[
                    w(U_HBOX, "StatusLinks", slot={"HorizontalAlignment": "HAlign_Center"}),
                    # Navigation: Fly / Land and the flight speed (slider + "N m/s"), bottom left (play test 2026-10-27); shown on that page only
                    w(U_HBOX, "NavStatus", props={"Visibility": "Collapsed"}, slot={"HorizontalAlignment": "HAlign_Left", "VerticalAlignment": "VAlign_Center"}, children=[
                        w(U_HBOX, "NavLinks", slot={"VerticalAlignment": "VAlign_Center"}),
                        sizebox("SldFlySpeedBox", 160, 24, [w(E_SLIDER, "SldFlySpeed", props={"Value": 0.5, "StepSize": 0.01, "SliderBarColor": "(R=0.35,G=0.42,B=0.55,A=1)", "SliderHandleColor": "(R=1,G=1,B=1,A=1)",
                                                                                        "WidgetStyle": "(BarThickness=5.0)"})], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(14)}),
                        text("ValFlySpeed", "", 12, GREY, slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(8)})]),
                    # page actions bottom left (2026-11-22: Appearance - "Clean Jodi", "Dry Jodi"); empty on the other pages
                    w(U_HBOX, "StatusLeft", slot={"HorizontalAlignment": "HAlign_Left", "VerticalAlignment": "VAlign_Center"}),
                    w(U_HBOX, "StatusRight", slot={"HorizontalAlignment": "HAlign_Right"})])]),
            ])])])
    panel_checks = check_layers(tree); panel_scrolls = bar_styles(tree)   # themed in Apply Theme
    panel_edits = []
    def _edits(n):
        if n.get("class") == E_EDIT: panel_edits.append(n["name"])
        for c in n.get("children") or []: _edits(c)
    _edits(tree)
    # small helper functions for the manager
    def clear(name, box):
        g = G(); g.get("g", box); g.call("c", U_PANELW, "ClearChildren", inp={"self": "@g." + box}); g.chain("entry", "c"); return fn(name, graph=g)
    # the key link fills the overlay that the hidden "Press a key …" sizes
    qg = G(); qg.get("g", "QuickKeyLinks"); qg.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g.QuickKeyLinks", "Content": "@entry.widget"})
    qg.call("sz", "/Script/UMG.HorizontalBoxSlot", "SetSize", inp={"self": "@a.ReturnValue", "InSize": "(SizeRule=Fill,Value=1.0)"}); qg.chain("entry", "a", "sz")
    qkl = fn("Add Quick Key Link", [param("widget", "object:" + E_WIDGET)], graph=qg)
    def padded_add(name, box):   # inventory head chips: a small gap between them
        g = G(); g.get("g", box); g.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g." + box, "Content": "@entry.widget"})
        g.call("p", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=0,Top=0,Right=%d,Bottom=0)" % (sz(4) + 1)})
        g.call("v", "/Script/UMG.HorizontalBoxSlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Center"})
        g.chain("entry", "a", "p", "v"); return fn(name, [param("widget", "object:" + E_WIDGET)], graph=g)
    # Followers page: rows of both boxes (followers / NPCs) and the line between them, the "which rows" chips
    cfr = G(); tail = ["entry"]
    for b in ("FolRows", "FolNpcRows"): cfr.get("g" + b, b); cfr.call("c" + b, U_PANELW, "ClearChildren", inp={"self": "@g%s.%s" % (b, b)}); tail.append("c" + b)
    cfr.get("gsb", "FolSepBox"); cfr.call("hsb", E_WIDGET, "SetVisibility", inp={"self": "@gsb.FolSepBox", "InVisibility": "Collapsed"}); tail.append("hsb"); cfr.chain(*tail)
    fsv = G(); fsv.branch("b", "@entry.visible"); fsv.get("g0", "FolSepBox"); fsv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.FolSepBox", "InVisibility": "HitTestInvisible"})
    fsv.get("h0", "FolSepBox"); fsv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.FolSepBox", "InVisibility": "Collapsed"}); fsv.chain("entry", "b", "v0"); fsv.chain("b:else", "c0")
    cfs = G(); cfs.get("g", "FolShowChips"); cfs.call("c", U_PANELW, "ClearChildren", inp={"self": "@g.FolShowChips"}); cfs.chain("entry", "c")
    # Followers page: head chips, the two columns (a folded one keeps only its head and gives the width away), the hint line
    cfh = G(); tail = ["entry"]
    for b in ("FolBagBtns", "FolBoxBtns"): cfh.get("g" + b, b); cfh.call("c" + b, U_PANELW, "ClearChildren", inp={"self": "@g%s.%s" % (b, b)}); tail.append("c" + b)
    cfh.chain(*tail)
    flo = G(); ends = ["entry"]
    for k, pin in (("Bag", "bagshown"), ("Box", "boxshown")):
        a = "Fol%sArea" % k; col = "Fol%sCol" % k
        flo.branch("bs" + k, "@entry." + pin); flo.get("gv" + k, a); flo.call("vv" + k, E_WIDGET, "SetVisibility", inp={"self": "@gv%s.%s" % (k, a), "InVisibility": "SelfHitTestInvisible"})
        flo.get("gh" + k, a); flo.call("vh" + k, E_WIDGET, "SetVisibility", inp={"self": "@gh%s.%s" % (k, a), "InVisibility": "Collapsed"})
        flo.get("gc" + k, col); flo.call("sl" + k, "/Script/UMG.WidgetLayoutLibrary", "SlotAsHorizontalBoxSlot", inp={"Widget": "@gc%s.%s" % (k, col)})
        flo.call("sf" + k, "/Script/UMG.HorizontalBoxSlot", "SetSize", inp={"self": "@sl%s.ReturnValue" % k, "InSize": "(SizeRule=Fill,Value=1.0)"})
        flo.call("sa" + k, "/Script/UMG.HorizontalBoxSlot", "SetSize", inp={"self": "@sl%s.ReturnValue" % k, "InSize": "(SizeRule=Automatic,Value=1.0)"})
        for e in ends: flo.chain(e, "bs" + k)
        flo.chain("bs" + k, "vv" + k, "sf" + k); flo.chain("bs%s:else" % k, "vh" + k, "sa" + k); ends = ["sf" + k, "sa" + k]
    def text_or_hide(name):
        """SetText on widget `name`; an empty text collapses it."""
        t = G(); t.get("gt", name); t.call("st", E_TEXT, "SetText", inp={"self": "@gt." + name, "InText": "@entry.text"}); t.call("e", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"})
        t.branch("b", "@e.ReturnValue"); t.get("gt2", name); t.call("h", E_WIDGET, "SetVisibility", inp={"self": "@gt2." + name, "InVisibility": "Collapsed"})
        t.get("gt3", name); t.call("v", E_WIDGET, "SetVisibility", inp={"self": "@gt3." + name, "InVisibility": "HitTestInvisible"}); t.chain("entry", "st", "b", "h"); t.chain("b:else", "v")
        return t
    fhi = text_or_hide("FolHint"); fbn = text_or_hide("FolBagNote"); ibn = text_or_hide("InvBagNote")
    cih = G(); tail = ["entry"]
    for b in ("InvBagBtns", "InvBoxBtns", "InvCatBtns"): cih.get("g" + b, b); cih.call("c" + b, U_PANELW, "ClearChildren", inp={"self": "@g%s.%s" % (b, b)}); tail.append("c" + b)
    cih.chain(*tail)

    def add(name, box, cls, func):
        g = G(); g.get("g", box); g.call("a", cls, func, inp={"self": "@g." + box, "Content": "@entry.widget"}); g.chain("entry", "a")
        if box in TILE_LISTS:   # a row of tiles is as tall as its tallest tile
            g.call("va", "/Script/UMG.WrapBoxSlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Fill"}); g.chain("a", "va")
        return fn(name, [param("widget", "object:" + E_WIDGET)], graph=g)
    gs = G(); gs.get("g", "Search"); gs.call("t", E_EDIT, "GetText", inp={"self": "@g.Search"}); gs.link("t.ReturnValue", "return.text")
    go = G(); go.get("g", "OnlyOwned"); go.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OnlyOwned"}); go.link("c.ReturnValue", "return.yes")
    gf = G(); gf.get("g", "OnlyFav"); gf.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OnlyFav"}); gf.link("c.ReturnValue", "return.yes")
    gv = G(); gv.get("g", "OnlyVanilla"); gv.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OnlyVanilla"}); gv.link("c.ReturnValue", "return.yes")
    gw = G(); gw.get("g", "OnlyWorn"); gw.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OnlyWorn"}); gw.link("c.ReturnValue", "return.yes")
    # Manage page: search box, "only mods" checkbox; Coiffure: swatch row visibility
    gtn = G(); gtn.get("g", "ThemeNameEdit"); gtn.call("t", E_EDIT, "GetText", inp={"self": "@g.ThemeNameEdit"}); gtn.link("t.ReturnValue", "return.text")
    ctn = G(); ctn.get("g", "ThemeNameEdit"); ctn.call("st", E_EDIT, "SetText", inp={"self": "@g.ThemeNameEdit", "InText": ""}); ctn.chain("entry", "st")
    gms = G(); gms.get("g", "ManageSearch"); gms.call("t", E_EDIT, "GetText", inp={"self": "@g.ManageSearch"}); gms.link("t.ReturnValue", "return.text")
    gom = G(); gom.get("g", "OnlyMods"); gom.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OnlyMods"}); gom.link("c.ReturnValue", "return.yes")
    cms = G(); cms.get("g", "ManageSearch"); cms.call("st", E_EDIT, "SetText", inp={"self": "@g.ManageSearch", "InText": ""}); cms.chain("entry", "st")
    sms = G(); sms.get("g", "ManageSearch"); sms.call("st", E_EDIT, "SetText", inp={"self": "@g.ManageSearch", "InText": "@entry.text"}); sms.chain("entry", "st")
    gls = G(); gls.get("g", "LookSearch"); gls.call("t", E_EDIT, "GetText", inp={"self": "@g.LookSearch"}); gls.link("t.ReturnValue", "return.text")
    cls_ = G(); cls_.get("g", "LookSearch"); cls_.call("st", E_EDIT, "SetText", inp={"self": "@g.LookSearch", "InText": ""}); cls_.chain("entry", "st")
    gcse = G(); gcse.get("g", "ChipSearch"); gcse.call("t", E_EDIT, "GetText", inp={"self": "@g.ChipSearch"}); gcse.link("t.ReturnValue", "return.text")
    ccse = G(); ccse.get("g", "ChipSearch"); ccse.call("st", E_EDIT, "SetText", inp={"self": "@g.ChipSearch", "InText": ""}); ccse.chain("entry", "st")
    # SetVisibility expects ESlateVisibility: two branch paths (like Set Look Chips Visible)
    csv_ = G(); csv_.branch("b", "@entry.visible")
    csv_.get("g0", "ChipSearchRow"); csv_.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.ChipSearchRow", "InVisibility": "Visible"})
    csv_.get("h0", "ChipSearchRow"); csv_.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.ChipSearchRow", "InVisibility": "Collapsed"})
    csv_.chain("entry", "b", "v0"); csv_.chain("b:else", "c0")
    # drawer bar shown / collapsed (Options > Groups "Show drawers", 2026-11-22)
    dbv = G(); dbv.branch("b", "@entry.visible")
    dbv.get("g0", "DrawerTabs"); dbv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.DrawerTabs", "InVisibility": "Visible"})
    dbv.get("h0", "DrawerTabs"); dbv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.DrawerTabs", "InVisibility": "Collapsed"})
    dbv.chain("entry", "b", "v0"); dbv.chain("b:else", "c0")
    # group chip box of the Clothes page shown / collapsed (Options > Groups "Show group chips")
    stv = G(); stv.branch("b", "@entry.visible")
    stv.get("g0", "SubTabsBox"); stv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.SubTabsBox", "InVisibility": "Visible"})
    stv.get("h0", "SubTabsBox"); stv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.SubTabsBox", "InVisibility": "Collapsed"})
    stv.chain("entry", "b", "v0"); stv.chain("b:else", "c0")
    # the option rows that only matter with chips: enabled and full opacity, or disabled and dimmed (converted_only without a hint)
    coe = G(); coe_tail = ["entry"]
    for k in ("ChipSearch", "ChipH"): converted_only(coe, "r%s_" % k, "Row" + k, None, coe_tail)
    chain_converted(coe, coe_tail)
    glcs = G(); glcs.get("g", "LookChipSearch"); glcs.call("t", E_EDIT, "GetText", inp={"self": "@g.LookChipSearch"}); glcs.link("t.ReturnValue", "return.text")
    clcs = G(); clcs.get("g", "LookChipSearch"); clcs.call("st", E_EDIT, "SetText", inp={"self": "@g.LookChipSearch", "InText": ""}); clcs.chain("entry", "st")
    # own function, not part of Set Look Chips Visible: the option may hide the search row without taking the chips with it
    # Manage chips: the chip box, and the chip search row only when the chip search is wanted (option) - both decided by the caller
    mcv = G(); mcv.branch("b", "@entry.chips"); mcv.branch("b2", "@entry.search")
    for i, wn in enumerate(["ManageSubTabsBox", "ManageChipSearchRow"]):
        mcv.get("gv%d" % i, wn); mcv.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gv%d.%s" % (i, wn), "InVisibility": "Visible"})
        mcv.get("gc%d" % i, wn); mcv.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gc%d.%s" % (i, wn), "InVisibility": "Collapsed"})
    mcv.chain("entry", "b", "v0", "b2", "v1"); mcv.chain("b:else", "c0", "b2"); mcv.chain("b2:else", "c1")
    cmcs = G(); cmcs.get("g", "ManageChipSearch"); cmcs.call("st", E_EDIT, "SetText", inp={"self": "@g.ManageChipSearch", "InText": ""}); cmcs.chain("entry", "st")
    lcsv = G(); lcsv.branch("b", "@entry.visible")
    lcsv.get("g0", "LookChipSearchRow"); lcsv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.LookChipSearchRow", "InVisibility": "Visible"})
    lcsv.get("h0", "LookChipSearchRow"); lcsv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.LookChipSearchRow", "InVisibility": "Collapsed"})
    lcsv.chain("entry", "b", "v0"); lcsv.chain("b:else", "c0")
    som = G(); som.get("g", "OnlyMods"); som.call("s", E_CHECK, "SetIsChecked", inp={"self": "@g.OnlyMods", "InIsChecked": "@entry.on"}); som.chain("entry", "s")
    gcs = G(); gcs.get("g", "CaseSens"); gcs.call("c", E_CHECK, "IsChecked", inp={"self": "@g.CaseSens"}); gcs.link("c.ReturnValue", "return.yes")
    scs = G(); scs.get("g", "CaseSens"); scs.call("s", E_CHECK, "SetIsChecked", inp={"self": "@g.CaseSens", "InIsChecked": "@entry.on"}); scs.chain("entry", "s")
    shs = G(); shs.branch("b", "@entry.visible")
    shs.get("g0", "HairSwatches"); shs.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.HairSwatches", "InVisibility": "Visible"})
    shs.get("h0", "HairSwatches"); shs.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.HairSwatches", "InVisibility": "Collapsed"})
    shs.chain("entry", "b", "v0"); shs.chain("b:else", "c0")
    # Manage page: "only mods" checkbox + label shown only for Clothes / Look (Mods / Vanilla list mod or vanilla rows anyway)
    somv = G(); somv.branch("b", "@entry.visible"); somv.chain("entry", "b"); prev = {"v": "b", "c": "b:else"}
    for i, wn in enumerate(("OnlyModsBox", "LblOnlyMods")):
        somv.get("gv%d" % i, wn); somv.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gv%d.%s" % (i, wn), "InVisibility": "Visible"}); somv.chain(prev["v"], "v%d" % i); prev["v"] = "v%d" % i
        somv.get("gc%d" % i, wn); somv.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gc%d.%s" % (i, wn), "InVisibility": "Collapsed"}); somv.chain(prev["c"], "c%d" % i); prev["c"] = "c%d" % i
    # keyboard: game actions (Esc, HideUI=Backspace, Inventory=Tab, Screenshot=F9) are bound to IE_Released in the controller.
    # Hence: swallow all key-downs AND key-ups while the panel is open; close only on key-up (Esc / the panel key, B by default),
    # so no release slips through to the game. K does not close while the search field has focus (typing).
    # Exception: LeftShift / RightShift pass through (Unhandled -> SViewport -> PlayerInput) so PlayerInput keeps seeing the
    # modifier while the panel has the focus; the game binds Shift only to Run (pawn action, locked while the panel is open).
    def is_shift(g, id, key):
        g.call(id + "l", K_IN, "EqualEqual_KeyKey", inp={"A": key, "B": "LeftShift"}); g.call(id + "r", K_IN, "EqualEqual_KeyKey", inp={"A": key, "B": "RightShift"})
        g.call(id + "o", K_MATH, "BooleanOR", inp={"A": "@%sl.ReturnValue" % id, "B": "@%sr.ReturnValue" % id}); return "@%so.ReturnValue" % id
    kd = G(); kd.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"}); kd.branch("bs", is_shift(kd, "s", "@key.ReturnValue"))
    kd.call("u", K_WBL, "Unhandled"); kd.link("u.ReturnValue", "return.ReturnValue")
    kd.n("r2", "return_new"); kd.call("h", K_WBL, "Handled"); kd.link("h.ReturnValue", "r2.ReturnValue")
    if os.environ.get("ALTUI_FOCUSLOG") == "1":   # which key events reach the panel at all (Esc and the pause menu)
        kd.call("kn", K_IN, "Key_GetDisplayName", inp={"Key": "@key.ReturnValue"}); kd.call("ks", K_TXT, "Conv_TextToString", inp={"InText": "@kn.ReturnValue"})
        kd.call("kc", K_STR, "Concat_StrStr", inp={"A": "down ", "B": "@ks.ReturnValue"}); kd.get("gmf", "Manager"); kd.call("flk", MGR, "Focus Log Key", inp={"self": "@gmf.Manager", "what": "@kc.ReturnValue"})
        kd.chain("entry", "flk", "bs", "return")
    else:
        kd.chain("entry", "bs", "return")
    kd.chain("bs:else", "r2")
    # OnPreviewKeyDown (tunnel, before the text field): a Key field of the Mods tab waiting (Manager.Capturing Key) takes the key -
    # Escape cancels instead - and the key's key-up is swallowed (SwallowUp), so Esc or the panel key do not close the panel.
    # Otherwise: swallow Escape (the text field must not react)
    pk = G()
    pk.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    pk.get("gmc", "Manager"); pk.call("cap", MGR, "Capturing Key", inp={"self": "@gmc.Manager"}); pk.branch("bc", "@cap.yes")
    pk.call("esc0", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); pk.branch("be", "@esc0.ReturnValue")
    pk.get("gm1", "Manager"); pk.call("cn", MGR, "Cancel Key Capture", inp={"self": "@gm1.Manager"})
    pk.get("gm2", "Manager"); pk.call("kc", MGR, "Key Captured", inp={"self": "@gm2.Manager", "pressed": "@key.ReturnValue"})
    pk.get("gm3", "Manager"); pk.n("ssu", "set", var="SwallowUp", cls=MGR, inp={"self": "@gm3.Manager", "SwallowUp": "true"})
    pk.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); pk.branch("b", "@esc.ReturnValue")
    pk.call("h", K_WBL, "Handled"); pk.link("h.ReturnValue", "return.ReturnValue")
    pk.n("r2", "return_new"); pk.call("u", K_WBL, "Unhandled"); pk.link("u.ReturnValue", "r2.ReturnValue")
    # lock keys are no answer: under Proton a NumLock event (Wine syncing the lock state) came before every key and was taken instead
    # (play test 2026-10-26) - they are handled without ending the wait
    lk = None
    for i, kn in enumerate(("NumLock", "CapsLock", "ScrollLock")):
        pk.call("lk%d" % i, K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": kn})
        if lk: pk.call("lo%d" % i, K_MATH, "BooleanOR", inp={"A": lk, "B": "@lk%d.ReturnValue" % i}); lk = "@lo%d.ReturnValue" % i
        else: lk = "@lk%d.ReturnValue" % i
    pk.branch("blk", lk); pk.n("r3", "return_new"); pk.call("h3", K_WBL, "Handled"); pk.link("h3.ReturnValue", "r3.ReturnValue")
    pk_head = ["entry"]
    if os.environ.get("ALTUI_FOCUSLOG") == "1":   # every key at the panel before anything else sees it, and whether a key is awaited
        pk.call("pkn", K_IN, "Key_GetDisplayName", inp={"Key": "@key.ReturnValue"}); pk.call("pks", K_TXT, "Conv_TextToString", inp={"InText": "@pkn.ReturnValue"})
        pk.call("pkc", K_STR, "Conv_BoolToString", inp={"InBool": "@cap.yes"}); pk.call("pk1", K_STR, "Concat_StrStr", inp={"A": "preview ", "B": "@pks.ReturnValue"})
        pk.call("pk2", K_STR, "Concat_StrStr", inp={"A": "@pk1.ReturnValue", "B": " waiting="}); pk.call("pk3", K_STR, "Concat_StrStr", inp={"A": "@pk2.ReturnValue", "B": "@pkc.ReturnValue"})
        pk.get("gmfl", "Manager"); pk.call("pkl", MGR, "Focus Log Key", inp={"self": "@gmfl.Manager", "what": "@pk3.ReturnValue"}); pk_head.append("pkl")
    pk.chain(*pk_head, "bc", "blk", "r3"); pk.chain("blk:else", "be", "cn", "ssu", "return"); pk.chain("be:else", "kc", "ssu"); pk.chain("bc:else", "b", "return"); pk.chain("b:else", "r2")
    # OnPreviewMouseButtonDown: a click anywhere while a Key field waits cancels it and goes on as the click it is (on the
    # same field it starts the wait again). Mouse buttons are no keys for a Key field - unless its row has Min >= 1 (2026-12-17,
    # Manager.Key Wait Mouse): then the click is taken (Handled), a mouse button is the new key, and only Esc cancels. (pvm: pm is the panel's own
    # OnMouseButtonDown further down - the same name once made both events run that one.)
    # It also closes an open context menu first: a tile handles its own click, so the panel's OnMouseButtonDown (closes the
    # menu) never saw a click on another tile and the menu stayed open (2026-10-16). The menu is a viewport widget of its
    # own, not in the panel: clicks on its rows do not pass here. A right click on a tile opens its menu after this.
    pvm = G()
    pvm.get("gmm", "Manager"); pvm.call("cm", MGR, "Close Menu", inp={"self": "@gmm.Manager"})
    pvm.get("gmc", "Manager"); pvm.call("cap", MGR, "Capturing Key", inp={"self": "@gmc.Manager"}); pvm.branch("bc", "@cap.yes")
    pvm.get("gm1", "Manager"); pvm.call("cn", MGR, "Cancel Key Capture", inp={"self": "@gm1.Manager"})
    pvm.call("u", K_WBL, "Unhandled"); pvm.link("u.ReturnValue", "return.ReturnValue")
    hov = None
    for i, wn in enumerate(("BtnLight", "BtnLightPower", "BtnLightColor", "SldLight", "BtnLightKeep")):
        pvm.get("lh%d" % i, wn); pvm.call("lv%d" % i, E_WIDGET, "IsHovered", inp={"self": "@lh%d.%s" % (i, wn)})
        if hov: pvm.call("lo%d" % i, K_MATH, "BooleanOR", inp={"A": hov, "B": "@lv%d.ReturnValue" % i}); hov = "@lo%d.ReturnValue" % i
        else: hov = "@lv%d.ReturnValue" % i
    pvm.branch("blh", hov); pvm.get("gml", "Manager"); pvm.call("clm", MGR, "Close Light Menu", inp={"self": "@gml.Manager"})
    pvm.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"})
    pvm.get("gmw", "Manager"); pvm.call("kwm", MGR, "Key Wait Mouse", inp={"self": "@gmw.Manager", "button": "@btn.ReturnValue"}); pvm.branch("bkw", "@kwm.taken")
    pvm.n("rh", "return_new"); pvm.call("hk", K_WBL, "Handled"); pvm.link("hk.ReturnValue", "rh.ReturnValue")
    pvm.chain("entry", "cm", "blh", "bc", "kwm", "bkw", "rh"); pvm.chain("bkw:else", "cn", "return"); pvm.chain("blh:else", "clm", "bc"); pvm.chain("bc:else", "return")
    # OnMouseButtonDoubleClick: a quick second click comes as a double click, not through OnPreviewMouseButtonDown; it bubbles up here
    # from the field (W_ModField has no double click) - a Key field taking mouse buttons takes it like a press
    pdc = G()
    pdc.get("gmc", "Manager"); pdc.call("cap", MGR, "Capturing Key", inp={"self": "@gmc.Manager"}); pdc.branch("bc", "@cap.yes")
    pdc.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.InMouseEvent"})
    pdc.get("gmw", "Manager"); pdc.call("kwm", MGR, "Key Wait Mouse", inp={"self": "@gmw.Manager", "button": "@btn.ReturnValue"}); pdc.branch("bkw", "@kwm.taken")
    pdc.call("h", K_WBL, "Handled"); pdc.link("h.ReturnValue", "return.ReturnValue")
    pdc.n("r2", "return_new"); pdc.call("u", K_WBL, "Unhandled"); pdc.link("u.ReturnValue", "r2.ReturnValue")
    pdc.chain("entry", "bc", "kwm", "bkw", "return"); pdc.chain("bc:else", "r2"); pdc.chain("bkw:else", "r2")
    # OnKeyUp: search -> Manager.On Search Changed(text); Esc or the panel key (without focus in a search box) -> Panel Key Close (Esc with the palette open: the palette, else the panel); Handled except Shift (see OnKeyDown)
    ku = G()
    ku.get("gs", "Search"); ku.call("t", E_EDIT, "GetText", inp={"self": "@gs.Search"})
    ku.get("gm", "Manager"); ku.call("sc", MGR, "On Search Changed", inp={"self": "@gm.Manager", "text": "@t.ReturnValue"})
    ku.get("gsm", "ManageSearch"); ku.call("tm", E_EDIT, "GetText", inp={"self": "@gsm.ManageSearch"})
    ku.get("gm9", "Manager"); ku.call("scm", MGR, "On Manage Search Changed", inp={"self": "@gm9.Manager", "text": "@tm.ReturnValue"})
    ku.get("gsl", "LookSearch"); ku.call("tl", E_EDIT, "GetText", inp={"self": "@gsl.LookSearch"})
    ku.get("gm8", "Manager"); ku.call("scl", MGR, "On Look Search Changed", inp={"self": "@gm8.Manager", "text": "@tl.ReturnValue"})
    ku.get("gsp", "PoseSearch"); ku.call("tp", E_EDIT, "GetText", inp={"self": "@gsp.PoseSearch"})
    ku.get("gm7", "Manager"); ku.call("scp", MGR, "On Pose Search Changed", inp={"self": "@gm7.Manager", "text": "@tp.ReturnValue"})
    ku.get("gsw", "WeaponSearch"); ku.call("tw", E_EDIT, "GetText", inp={"self": "@gsw.WeaponSearch"})
    ku.get("gm6", "Manager"); ku.call("scw", MGR, "On Weapon Search Changed", inp={"self": "@gm6.Manager", "text": "@tw.ReturnValue"})
    ku.get("gsc", "ChipSearch"); ku.call("tc", E_EDIT, "GetText", inp={"self": "@gsc.ChipSearch"})
    ku.get("gm5", "Manager"); ku.call("scc", MGR, "On Chip Search Changed", inp={"self": "@gm5.Manager", "text": "@tc.ReturnValue"})
    ku.get("gsmc", "ManageChipSearch"); ku.call("tmc", E_EDIT, "GetText", inp={"self": "@gsmc.ManageChipSearch"})
    ku.get("gm3", "Manager"); ku.call("scmc", MGR, "On Manage Chip Search Changed", inp={"self": "@gm3.Manager", "text": "@tmc.ReturnValue"})
    ku.get("gslc", "LookChipSearch"); ku.call("tlc", E_EDIT, "GetText", inp={"self": "@gslc.LookChipSearch"})
    ku.get("gm4", "Manager"); ku.call("sclc", MGR, "On Look Chip Search Changed", inp={"self": "@gm4.Manager", "text": "@tlc.ReturnValue"})
    ku.get("gsh", "HairSearch"); ku.call("th", E_EDIT, "GetText", inp={"self": "@gsh.HairSearch"})
    ku.get("gm11", "Manager"); ku.call("sch", MGR, "On Hair Search Changed", inp={"self": "@gm11.Manager", "text": "@th.ReturnValue"})
    ku.get("gso", "ObjSearch"); ku.call("tob", E_EDIT, "GetText", inp={"self": "@gso.ObjSearch"})
    ku.get("gm12", "Manager"); ku.call("scob", MGR, "On Obj Search Changed", inp={"self": "@gm12.Manager", "text": "@tob.ReturnValue"})
    ku.get("gsmo", "ModSearch"); ku.call("tmo", E_EDIT, "GetText", inp={"self": "@gsmo.ModSearch"})   # 2026-11-26 search of a mod page
    ku.get("gmmo", "Manager"); ku.call("scmo", MGR, "On Mod Search Changed", inp={"self": "@gmmo.Manager", "text": "@tmo.ReturnValue"})
    ku.get("gsa", "ActSearch"); ku.call("tas", E_EDIT, "GetText", inp={"self": "@gsa.ActSearch"})
    ku.get("gma", "Manager"); ku.call("scas", MGR, "On Act Search Changed", inp={"self": "@gma.Manager", "text": "@tas.ReturnValue"})
    prev_of = None
    for i, f in enumerate(OBJ_FIELDS):
        ku.get("gof%d" % i, f); ku.call("hof%d" % i, E_WIDGET, "HasKeyboardFocus", inp={"self": "@gof%d.%s" % (i, f)})
        if prev_of: ku.call("oof%d" % i, K_MATH, "BooleanOR", inp={"A": prev_of, "B": "@hof%d.ReturnValue" % i}); prev_of = "@oof%d.ReturnValue" % i
        else: prev_of = "@hof%d.ReturnValue" % i
    ku.call("oent", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Enter"}); ku.call("oapp", K_MATH, "BooleanAND", inp={"A": "@oent.ReturnValue", "B": prev_of})
    ku.branch("boap", "@oapp.ReturnValue"); ku.get("gm13", "Manager"); ku.call("ofc", MGR, "Obj Fields Commit", inp={"self": "@gm13.Manager"})
    ku.get("gsi", "InvSearch"); ku.call("tiv", E_EDIT, "GetText", inp={"self": "@gsi.InvSearch"})
    ku.get("gm10", "Manager"); ku.call("sciv", MGR, "On Inv Search Changed", inp={"self": "@gm10.Manager", "text": "@tiv.ReturnValue"})
    ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"})
    ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"})
    ku.call("kdn", K_IN, "Key_GetDisplayName", inp={"Key": "@key.ReturnValue"}); ku.call("kds", K_TXT, "Conv_TextToString", inp={"InText": "@kdn.ReturnValue"})
    ku.get("gmk", "Manager"); ku.get("gtk", "ToggleKey", cls=MGR); ku.link("gmk.Manager", "gtk.self"); ku.call("tks", K_STR, "Conv_NameToString", inp={"InName": "@gtk.ToggleKey"})
    ku.call("kk", K_STR, "EqualEqual_StriStri", inp={"A": "@kds.ReturnValue", "B": "@tks.ReturnValue"})
    ku.get("gs2", "Search"); ku.call("hf", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs2.Search"})
    ku.get("gs3", "ManageSearch"); ku.call("hfm", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs3.ManageSearch"})   # typing the panel key into any search box
    ku.get("gs4", "LookSearch"); ku.call("hfl", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs4.LookSearch"})
    ku.get("gs5", "PoseSearch"); ku.call("hfp", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs5.PoseSearch"})
    ku.get("gs6", "WeaponSearch"); ku.call("hfw", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs6.WeaponSearch"})
    ku.call("hfa0", K_MATH, "BooleanOR", inp={"A": "@hf.ReturnValue", "B": "@hfm.ReturnValue"}); ku.call("hfa1", K_MATH, "BooleanOR", inp={"A": "@hfa0.ReturnValue", "B": "@hfl.ReturnValue"}); ku.call("hfa2", K_MATH, "BooleanOR", inp={"A": "@hfa1.ReturnValue", "B": "@hfp.ReturnValue"}); ku.call("hfa", K_MATH, "BooleanOR", inp={"A": "@hfa2.ReturnValue", "B": "@hfw.ReturnValue"})
    ku.get("gs7", "ChipSearch"); ku.call("hfc", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs7.ChipSearch"})
    ku.call("hfb", K_MATH, "BooleanOR", inp={"A": "@hfa.ReturnValue", "B": "@hfc.ReturnValue"})
    ku.get("gs8", "LookChipSearch"); ku.call("hfd", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs8.LookChipSearch"})
    ku.get("gs9", "ManageChipSearch"); ku.call("hfg", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs9.ManageChipSearch"})
    ku.call("hfe0", K_MATH, "BooleanOR", inp={"A": "@hfb.ReturnValue", "B": "@hfd.ReturnValue"}); ku.call("hfe1", K_MATH, "BooleanOR", inp={"A": "@hfe0.ReturnValue", "B": "@hfg.ReturnValue"})
    ku.get("gs10", "InvSearch"); ku.call("hfi", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs10.InvSearch"}); ku.call("hfe2", K_MATH, "BooleanOR", inp={"A": "@hfe1.ReturnValue", "B": "@hfi.ReturnValue"})
    ku.get("gs11", "RagNameEdit"); ku.call("hfr", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs11.RagNameEdit"}); ku.call("hfe3", K_MATH, "BooleanOR", inp={"A": "@hfe2.ReturnValue", "B": "@hfr.ReturnValue"})
    ku.get("gs12", "ThemeNameEdit"); ku.call("hft", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs12.ThemeNameEdit"}); ku.call("hfe4", K_MATH, "BooleanOR", inp={"A": "@hfe3.ReturnValue", "B": "@hft.ReturnValue"})
    ku.get("gs13", "HairSearch"); ku.call("hfh", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs13.HairSearch"}); ku.call("hfe5", K_MATH, "BooleanOR", inp={"A": "@hfe4.ReturnValue", "B": "@hfh.ReturnValue"})
    ku.get("gs14", "ObjSearch"); ku.call("hfo", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs14.ObjSearch"}); ku.call("hfe6", K_MATH, "BooleanOR", inp={"A": "@hfe5.ReturnValue", "B": "@hfo.ReturnValue"})
    ku.get("gs15", "ActSearch"); ku.call("hfas", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs15.ActSearch"}); ku.call("hfe7", K_MATH, "BooleanOR", inp={"A": "@hfe6.ReturnValue", "B": "@hfas.ReturnValue"})
    ku.get("gs16", "ShareEdit"); ku.call("hfsh", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs16.ShareEdit"}); ku.call("hfe8", K_MATH, "BooleanOR", inp={"A": "@hfe7.ReturnValue", "B": "@hfsh.ReturnValue"})   # share window
    ku.get("gs17", "ModSearch"); ku.call("hfmo", E_WIDGET, "HasKeyboardFocus", inp={"self": "@gs17.ModSearch"}); ku.call("hfe9", K_MATH, "BooleanOR", inp={"A": "@hfe8.ReturnValue", "B": "@hfmo.ReturnValue"})   # search of a mod page
    ku.call("hfe10", K_MATH, "BooleanOR", inp={"A": "@hfe9.ReturnValue", "B": prev_of})   # the Selected fields
    # the light's number fields (Objects › Selected › Light): typing the panel key into them does not close it; their Enter is not
    # Obj Fields Commit (not in prev_of) - the field loses focus and Poll Obj Light reads it
    prev_lf = "@hfe10.ReturnValue"
    for k in OBJ_LIGHT_NUMS:
        ku.get("glf" + k, "ValObjLight" + k); ku.call("hlf" + k, E_WIDGET, "HasKeyboardFocus", inp={"self": "@glf%s.ValObjLight%s" % (k, k)})
        nid = "hfe" if k == OBJ_LIGHT_NUMS[-1] else "olf" + k
        ku.call(nid, K_MATH, "BooleanOR", inp={"A": prev_lf, "B": "@hlf%s.ReturnValue" % k}); prev_lf = "@%s.ReturnValue" % nid
    ku.call("nf", K_MATH, "Not_PreBool", inp={"A": "@hfe.ReturnValue"})
    ku.call("kx", K_MATH, "BooleanAND", inp={"A": "@kk.ReturnValue", "B": "@nf.ReturnValue"})
    ku.get("gmk2", "Manager"); ku.call("mfk", MGR, "Map Full Key", inp={"self": "@gmk2.Manager", "key": "@kds.ReturnValue"})   # the fullscreen map's own quick key closes it
    ku.call("or0", K_MATH, "BooleanOR", inp={"A": "@esc.ReturnValue", "B": "@kx.ReturnValue"}); ku.call("or", K_MATH, "BooleanOR", inp={"A": "@or0.ReturnValue", "B": "@mfk.yes"}); ku.branch("b", "@or.ReturnValue")
    ku.get("gm2", "Manager"); ku.call("cl", MGR, "Panel Key Close", inp={"self": "@gm2.Manager", "esc": "@esc.ReturnValue"})   # Esc with the palette open: only the palette
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.branch("bs", is_shift(ku, "s", "@key.ReturnValue"))
    ku.n("r2", "return_new"); ku.call("u", K_WBL, "Unhandled"); ku.link("u.ReturnValue", "r2.ReturnValue")
    ku.get("gsu", "Manager"); ku.get("gsu2", "SwallowUp", cls=MGR); ku.link("gsu.Manager", "gsu2.self"); ku.branch("bsu", "@gsu2.SwallowUp")   # the key-up of a key a Key field took
    ku.get("gsu3", "Manager"); ku.n("csu", "set", var="SwallowUp", cls=MGR, inp={"self": "@gsu3.Manager", "SwallowUp": "false"})
    if os.environ.get("ALTUI_FOCUSLOG") == "1":
        ku.call("fkc", K_STR, "Concat_StrStr", inp={"A": "up ", "B": "@kds.ReturnValue"}); ku.get("gmf", "Manager"); ku.call("flk", MGR, "Focus Log Key", inp={"self": "@gmf.Manager", "what": "@fkc.ReturnValue"})
        ku.chain("entry", "flk", "bsu", "csu", "return")
    else:
        ku.chain("entry", "bsu", "csu", "return")
    ku.chain("bsu:else", "sc")
    ku.chain("sc", "scm", "scl", "scp", "scw", "scc", "sclc", "scmc", "sciv", "sch", "scob", "scmo", "scas", "boap"); ku.chain("boap", "ofc", "return"); ku.chain("boap:else", "mfk", "b", "cl", "return"); ku.chain("b:else", "bs", "r2"); ku.chain("bs:else", "return")
    # SetVisibility expects ESlateVisibility: via two branch paths (Visible / Collapsed)
    fv2 = G(); fv2.branch("b", "@entry.visible")
    fv2.chain("entry", "b")   # clothes favourites: the headings are entries of the virtual list now (kept for its callers)
    # Manage header: the hidden "View content" placeholder keeps its width only where rows have that link (Mods category)
    mhv = G(); mhv.branch("b", "@entry.visible"); mhv.get("g0", "ManageHead"); mhv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.ManageHead", "InVisibility": "Visible"})
    mhv.get("g1", "ManageHead"); mhv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@g1.ManageHead", "InVisibility": "Collapsed"}); mhv.chain("entry", "b", "v0"); mhv.chain("b:else", "c0")   # Usage: no name columns
    mcs = G(); mcs.branch("b", "@entry.keep"); mcs.get("g0", "HdrContent"); mcs.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.HdrContent", "InVisibility": "Hidden"})
    mcs.get("g1", "HdrContent"); mcs.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@g1.HdrContent", "InVisibility": "Collapsed"}); mcs.chain("entry", "b", "v0"); mcs.chain("b:else", "c0")
    sft = G(); sft.get("g", "OptFavTop"); sft.call("c", E_CHECK, "SetIsChecked", inp={"self": "@g.OptFavTop", "InIsChecked": "@entry.on"}); sft.chain("entry", "c")
    gft = G(); gft.get("g", "OptFavTop"); gft.call("c", E_CHECK, "IsChecked", inp={"self": "@g.OptFavTop"}); gft.link("c.ReturnValue", "return.on")
    lav = G(); lav.branch("b", "@entry.visible")   # the "All" heading alone: gone when "only favourites" leaves only the block
    lav.get("g0", "LookAllHeader"); lav.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.LookAllHeader", "InVisibility": "Visible"})
    lav.get("h0", "LookAllHeader"); lav.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.LookAllHeader", "InVisibility": "Collapsed"}); lav.chain("entry", "b", "v0"); lav.chain("b:else", "c0")
    lfv = G(); lfv.branch("b", "@entry.visible")
    for i, wn in enumerate(["LookFavHeader", "LookFavList", "LookAllHeader"]):
        lfv.get("g%d" % i, wn); lfv.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        lfv.get("h%d" % i, wn); lfv.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
    lfv.chain("entry", "b", "v0", "v1", "v2"); lfv.chain("b:else", "c0", "c1", "c2")
    # search + "only favourites" / "only worn" above the tiles: off on the mutation page (rows, no tiles to filter)
    lfiv = G(); lfiv.branch("b", "@entry.visible"); lfiv.get("g0", "LookFilters"); lfiv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.LookFilters", "InVisibility": "Visible"})
    lfiv.get("h0", "LookFilters"); lfiv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.LookFilters", "InVisibility": "Collapsed"}); lfiv.chain("entry", "b", "v0"); lfiv.chain("b:else", "c0")
    # the tab row of a mod page: in the scroll area (ModTabChips) or, fixed, above it (ModTabChipsFixed) - only one of them is filled
    mtv = G(); mtv.call("nfx", K_MATH, "Not_PreBool", inp={"A": "@entry.fixed"})
    mtv.call("vs", K_MATH, "BooleanAND", inp={"A": "@entry.visible", "B": "@nfx.ReturnValue"}); mtv.call("vf", K_MATH, "BooleanAND", inp={"A": "@entry.visible", "B": "@entry.fixed"})
    mtv.branch("b", "@vs.ReturnValue"); mtv.branch("bf", "@vf.ReturnValue")
    mtv.get("g0", "ModTabChips"); mtv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.ModTabChips", "InVisibility": "Visible"})
    mtv.get("h0", "ModTabChips"); mtv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.ModTabChips", "InVisibility": "Collapsed"})
    mtv.get("g1", "ModTabChipsFixed"); mtv.call("v1", E_WIDGET, "SetVisibility", inp={"self": "@g1.ModTabChipsFixed", "InVisibility": "Visible"})
    mtv.get("h1", "ModTabChipsFixed"); mtv.call("c1", E_WIDGET, "SetVisibility", inp={"self": "@h1.ModTabChipsFixed", "InVisibility": "Collapsed"})
    mtv.chain("entry", "b", "v0", "bf", "v1"); mtv.chain("b:else", "c0", "bf"); mtv.chain("bf:else", "c1")
    # 2026-11-26 the fixed head of a mod page: its box shows with the first widget and folds when it is cleared
    mfc = G(); mfc.get("g", "ModFieldFixed"); mfc.call("c", U_PANELW, "ClearChildren", inp={"self": "@g.ModFieldFixed"})
    mfc.get("gb", "ModFixedBox"); mfc.call("h", E_WIDGET, "SetVisibility", inp={"self": "@gb.ModFixedBox", "InVisibility": "Collapsed"}); mfc.chain("entry", "c", "h")
    mfa = G(); mfa.get("g", "ModFieldFixed"); mfa.call("a", U_VBOX, "AddChildToVerticalBox", inp={"self": "@g.ModFieldFixed", "Content": "@entry.widget"})
    mfa.get("gb", "ModFixedBox"); mfa.call("v", E_WIDGET, "SetVisibility", inp={"self": "@gb.ModFixedBox", "InVisibility": "SelfHitTestInvisible"}); mfa.chain("entry", "a", "v")
    # the search box of a mod page: shown for a page with a Search row, the hint = that row's label (or AltUI's own "Search...")
    mss = G(); mss.branch("b", "@entry.visible"); mss.get("ge", "ModSearch"); mss.call("sh", E_EDIT, "SetHintText", inp={"self": "@ge.ModSearch", "InText": "@entry.hint"})
    mss.get("g0", "ModSearchRow"); mss.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.ModSearchRow", "InVisibility": "Visible"})
    mss.get("h0", "ModSearchRow"); mss.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.ModSearchRow", "InVisibility": "Collapsed"})
    mss.chain("entry", "sh", "b", "v0"); mss.chain("b:else", "c0")
    msc = G(); msc.get("g", "ModSearch"); msc.call("st", E_EDIT, "SetText", inp={"self": "@g.ModSearch", "InText": ""}); msc.chain("entry", "st")
    mst = G(); mst.get("g", "ModFieldScroll"); mst.call("s", U_SCROLL, "ScrollToStart", inp={"self": "@g.ModFieldScroll"}); mst.chain("entry", "s")
    lcv = G(); lcv.branch("b", "@entry.visible")
    lcv.get("g0", "LookSubTabsBox"); lcv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.LookSubTabsBox", "InVisibility": "Visible"})
    lcv.get("h0", "LookSubTabsBox"); lcv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.LookSubTabsBox", "InVisibility": "Collapsed"})
    lcv.chain("entry", "b", "v0"); lcv.chain("b:else", "c0")
    glf = G(); glf.get("g", "LookOnlyFav"); glf.call("c", E_CHECK, "IsChecked", inp={"self": "@g.LookOnlyFav"}); glf.link("c.ReturnValue", "return.yes")
    slf = G(); slf.get("g", "LookOnlyFav"); slf.call("c", E_CHECK, "SetIsChecked", inp={"self": "@g.LookOnlyFav", "InIsChecked": "@entry.yes"}); slf.chain("entry", "c")
    glw = G(); glw.get("g", "LookOnlyWorn"); glw.call("c", E_CHECK, "IsChecked", inp={"self": "@g.LookOnlyWorn"}); glw.link("c.ReturnValue", "return.yes")
    slw = G(); slw.get("g", "LookOnlyWorn"); slw.call("s", E_CHECK, "SetIsChecked", inp={"self": "@g.LookOnlyWorn", "InIsChecked": "@entry.yes"}); slw.chain("entry", "s")
    # panel click (no child handled the click): close the context menu. Click on Jodi in the free area (catcher hovered + Manager.Begin Jodi Drag:
    # cursor trace hits her) -> capture the mouse for the drag (the viewport never sees it -> the camera stays); otherwise Unhandled -> viewport (camera drag)
    pm = G(); pm.get("gm", "Manager"); pm.call("cm", MGR, "Close Menu", inp={"self": "@gm.Manager"})
    pm.get("gjc", "JodiCatcher"); pm.call("hov", E_WIDGET, "IsHovered", inp={"self": "@gjc.JodiCatcher"}); pm.branch("bh", "@hov.ReturnValue")
    pm.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"})
    pm.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"})   # the manager needs the button: with the option on, right drags the height and left only turns
    pm.get("gm2", "Manager"); pm.call("psh", K_IN, "InputEvent_IsShiftDown", inp={"Input": "@entry.MouseEvent"})   # Ragdolls: Shift + click locks / frees a joint
    pm.call("bd", MGR, "Begin Jodi Drag", inp={"self": "@gm2.Manager", "right": "@isr.ReturnValue", "shift": "@psh.ReturnValue"}); pm.branch("bj", "@bd.yes")
    # right click while a ragdoll part is held: it stays there (Manager.Rag Pin Grab, GMod) - the left drag goes on, the capture stays
    pm.get("gm4", "Manager"); pm.get("grgp", "RagGrab", cls=MGR); pm.link("gm4.Manager", "grgp.self")
    pm.call("pgr", K_MATH, "BooleanAND", inp={"A": "@isr.ReturnValue", "B": "@grgp.RagGrab"}); pm.branch("bpg", "@pgr.ReturnValue")
    pm.get("gm5", "Manager"); pm.call("rpg", MGR, "Rag Pin Grab", inp={"self": "@gm5.Manager"}); pm.call("h2", K_WBL, "Handled"); pm.n("r3", "return_new"); pm.link("h2.ReturnValue", "r3.ReturnValue")
    pm.call("h", K_WBL, "Handled"); pm.self_("me"); pm.call("cap", K_WBL, "CaptureMouse", inp={"Reply": "@h.ReturnValue", "CapturingWidget": "@me.self"}); pm.link("cap.ReturnValue", "return.ReturnValue")
    pm.n("r2", "return_new"); pm.call("u", K_WBL, "Unhandled"); pm.link("u.ReturnValue", "r2.ReturnValue")
    lgpm = []
    if os.environ.get("ALTUI_RAGLOG") == "1":   # ui-test-116: does a right click during a ragdoll drag reach the panel, is the catcher hovered then
        pm.call("lpr", K_STR, "Conv_BoolToString", inp={"InBool": "@isr.ReturnValue"}); pm.call("lph", K_STR, "Conv_BoolToString", inp={"InBool": "@hov.ReturnValue"})
        pm.get("gm6", "Manager"); pm.get("lpg", "RagGrab", cls=MGR); pm.link("gm6.Manager", "lpg.self"); pm.call("lpgs", K_STR, "Conv_BoolToString", inp={"InBool": "@lpg.RagGrab"})
        pm.call("lc1", K_STR, "Concat_StrStr", inp={"A": "panel down right=", "B": "@lpr.ReturnValue"}); pm.call("lc2", K_STR, "Concat_StrStr", inp={"A": "@lc1.ReturnValue", "B": " hov="})
        pm.call("lc3", K_STR, "Concat_StrStr", inp={"A": "@lc2.ReturnValue", "B": "@lph.ReturnValue"}); pm.call("lc4", K_STR, "Concat_StrStr", inp={"A": "@lc3.ReturnValue", "B": " grab="})
        pm.call("lc5", K_STR, "Concat_StrStr", inp={"A": "@lc4.ReturnValue", "B": "@lpgs.ReturnValue"}); pm.get("gm7", "Manager"); pm.call("lgp", MGR, "Log Line", inp={"self": "@gm7.Manager", "text": "@lc5.ReturnValue"}); lgpm = ["lgp"]
    # the grab check comes before the hover check: while the panel holds the mouse for the drag the catcher is not hovered (RAGLOG, ui-test-116)
    pm.chain("entry", "cm", *lgpm, "bpg", "rpg", "r3"); pm.chain("bpg:else", "bh", "bd", "bj", "return"); pm.chain("bh:else", "r2"); pm.chain("bj:else", "r2")
    # OnMouseWheel: a frozen ragdoll being dragged -> Manager.Rag Lift(notches), Handled (the panel holds the mouse during the drag, so the
    # player controller's wheel axis does not see it); else Unhandled as before
    mw = G(); mw.get("gm", "Manager"); mw.get("grm", "RagMove", cls=MGR); mw.link("gm.Manager", "grm.self"); mw.branch("b", "@grm.RagMove")
    mw.call("wd", K_IN, "PointerEvent_GetWheelDelta", inp={"Input": "@entry.MouseEvent"}); mw.call("wc", K_IN, "InputEvent_IsControlDown", inp={"Input": "@entry.MouseEvent"})   # Ctrl: an object scales
    mw.get("gm2", "Manager"); mw.call("rl", MGR, "Rag Lift", inp={"self": "@gm2.Manager", "notches": "@wd.ReturnValue", "ctrl": "@wc.ReturnValue"})
    mw.call("h", K_WBL, "Handled"); mw.link("h.ReturnValue", "return.ReturnValue")
    mw.n("r2", "return_new"); mw.call("u", K_WBL, "Unhandled"); mw.link("u.ReturnValue", "r2.ReturnValue")
    mw.chain("entry", "b", "rl", "return"); mw.chain("b:else", "r2")
    # OnMouseMove: drag running -> Manager.Jodi Drag(cursor delta), Handled; else Unhandled
    mm = G(); mm.get("gm", "Manager"); mm.get("gjd", "JodiDrag", cls=MGR); mm.link("gm.Manager", "gjd.self"); mm.branch("b", "@gjd.JodiDrag")
    mm.call("cd", K_IN, "PointerEvent_GetCursorDelta", inp={"Input": "@entry.MouseEvent"}); mm.call("bv", K_MATH, "BreakVector2D", inp={"InVec": "@cd.ReturnValue"})
    mm.get("gm2", "Manager"); mm.call("jd", MGR, "Jodi Drag", inp={"self": "@gm2.Manager", "dx": "@bv.X", "dy": "@bv.Y", "shift": "false"})
    mm.call("h", K_WBL, "Handled"); mm.link("h.ReturnValue", "return.ReturnValue")
    mm.n("r2", "return_new"); mm.call("u", K_WBL, "Unhandled"); mm.link("u.ReturnValue", "r2.ReturnValue")
    mm.chain("entry", "b", "jd", "return"); mm.chain("b:else", "r2")
    # OnMouseButtonUp: drag running -> End Jodi Drag + release the capture, Handled; else Unhandled
    mu = G(); mu.get("gm", "Manager"); mu.get("gjd", "JodiDrag", cls=MGR); mu.link("gm.Manager", "gjd.self"); mu.branch("b", "@gjd.JodiDrag")
    mu.get("gm2", "Manager"); mu.call("ed", MGR, "End Jodi Drag", inp={"self": "@gm2.Manager"})
    mu.get("gm3", "Manager"); mu.call("fp", MGR, "Focus Color Keys", inp={"self": "@gm3.Manager"})   # a drag beside an open palette: Esc closes it (through the panel)
    mu.call("h", K_WBL, "Handled"); mu.call("rel", K_WBL, "ReleaseMouseCapture", inp={"Reply": "@h.ReturnValue"}); mu.link("rel.ReturnValue", "return.ReturnValue")
    mu.n("r2", "return_new"); mu.call("u", K_WBL, "Unhandled"); mu.link("u.ReturnValue", "r2.ReturnValue")
    mu.chain("entry", "b", "ed", "fp", "return"); mu.chain("b:else", "r2")
    # Set Page(page): exactly one page visible (Clothes = HB, Outfits = OutfitScroll, Bag = BagScroll)
    sp = G(); pages = [("HB", "Clothes"), ("OutfitScroll", "Outfits"), ("LooksScroll", "Looks"), ("BagScroll", "Bag"), ("InventoryVB", "Inventory"), ("FollowersVB", "Followers"), ("HairPage", "Hair"), ("PoseHB", "Poses"), ("WeaponHB", "Weapons"), ("ModsHB", ("Mods", "Reactions")), ("FaceHB", "Face"), ("LookHB", "Look"), ("BodyBox", "Body"), ("OptionsHB", "Options"), ("ContentBox", "Content"), ("ManageHB", "Manage"), ("RagScroll", "Ragdolls"), ("KodexHB", "Kodex"), ("TvBox", "TV"), ("NavBox", "Navigation"), ("NavStatus", "Navigation"), ("EnemyViews", "Enemies"), ("EnemyBox", "Enemies"), ("ObjectsBox", "Objects"), ("ActionsBox", "Actions")]
    sp.set("sk", "TmpKnown", inp={"TmpKnown": "false"})
    for i, (wn, page) in enumerate(pages):
        if isinstance(page, tuple):   # one widget for several pages (ModsHB: the mod page builder serves Mods and Reactions)
            sp.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.page", "B": page[0]}); cond = "@eq%d.ReturnValue" % i
            for j, pg in enumerate(page[1:]):
                sp.call("eq%d_%d" % (i, j), K_MATH, "EqualEqual_NameName", inp={"A": "@entry.page", "B": pg})
                sp.call("or%d_%d" % (i, j), K_MATH, "BooleanOR", inp={"A": cond, "B": "@eq%d_%d.ReturnValue" % (i, j)}); cond = "@or%d_%d.ReturnValue" % (i, j)
            sp.branch("b%d" % i, cond)
        else:
            sp.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.page", "B": page}); sp.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        sp.get("g%d" % i, wn); sp.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        sp.set("k%d" % i, "TmpKnown", inp={"TmpKnown": "true"})
        sp.get("h%d" % i, wn); sp.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
        sp.chain("b%d" % i, "v%d" % i, "k%d" % i); sp.chain("b%d:else" % i, "c%d" % i)
        nxt = "b%d" % (i + 1) if i + 1 < len(pages) else "bk"
        sp.chain("k%d" % i, nxt); sp.chain("c%d" % i, nxt)
    # unknown page (Coiffure/Appearance/Body Shape): placeholder
    sp.get("gk", "TmpKnown"); sp.branch("bk", "@gk.TmpKnown")
    sp.get("gp0", "PlaceholderScroll"); sp.call("pc", E_WIDGET, "SetVisibility", inp={"self": "@gp0.PlaceholderScroll", "InVisibility": "Collapsed"})
    sp.get("gp1", "PlaceholderScroll"); sp.call("pv", E_WIDGET, "SetVisibility", inp={"self": "@gp1.PlaceholderScroll", "InVisibility": "Visible"})
    sp.chain("entry", "sk", "b0"); sp.chain("bk", "pc"); sp.chain("bk:else", "pv")
    qkh = G(); qkh.get("g", "LblQuickKeyHint"); qkh.call("s", E_TEXT, "SetText", inp={"self": "@g.LblQuickKeyHint", "InText": "@entry.text"}); qkh.chain("entry", "s")
    kbh = G(); kbh.get("g", "KeyBindHint"); kbh.call("s", E_TEXT, "SetText", inp={"self": "@g.KeyBindHint", "InText": "@entry.text"}); kbh.chain("entry", "s")
    gkb = G(); gkb.get("g", "KeyBindHint"); gkb.call("t", E_TEXT, "GetText", inp={"self": "@g.KeyBindHint"}); gkb.link("t.ReturnValue", "return.text")
    # Set Act Hint(text): the line above the Actions list (own key: waiting / taken); empty = collapsed
    ah = G(); ah.get("g", "ActHint"); ah.call("s", E_TEXT, "SetText", inp={"self": "@g.ActHint", "InText": "@entry.text"})
    ah.call("emp", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"})
    ah.branch("be", "@emp.ReturnValue"); ah.get("g2", "ActHint"); ah.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@g2.ActHint", "InVisibility": "Collapsed"})
    ah.get("g3", "ActHint"); ah.call("hv", E_WIDGET, "SetVisibility", inp={"self": "@g3.ActHint", "InVisibility": "Visible"})
    ah.chain("entry", "s", "be", "hc"); ah.chain("be:else", "hv")
    # Set Option Cat(cat): exactly one category block of the Options page visible, scrolled to the top
    # Set Act Cat(cat, avail): the Actions tab's right side - wheel block, own-keys block or the list (with search); to the top only when the category changes
    sac = G(); tail = ["entry"]
    for i, (wn, cat) in enumerate((("ActWheelBlock", "Wheel"), ("ActKeysBlock", "Keys"))):
        sac.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.cat", "B": cat}); sac.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        sac.get("g%d" % i, wn); sac.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        sac.get("h%d" % i, wn); sac.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
        for t in tail: sac.chain(t, "b%d" % i)
        sac.chain("b%d" % i, "v%d" % i); sac.chain("b%d:else" % i, "c%d" % i); tail = ["v%d" % i, "c%d" % i]
    sac.branch("bav", "@entry.avail")
    for j, wn in enumerate(("QuickAvailable", "ActFilters")):
        sac.get("ga%d" % j, wn); sac.call("va%d" % j, E_WIDGET, "SetVisibility", inp={"self": "@ga%d.%s" % (j, wn), "InVisibility": "Visible"})
        sac.get("gb%d" % j, wn); sac.call("ca%d" % j, E_WIDGET, "SetVisibility", inp={"self": "@gb%d.%s" % (j, wn), "InVisibility": "Collapsed"})
    for t in tail: sac.chain(t, "bav")
    sac.chain("bav", "va0", "va1", "bchg"); sac.chain("bav:else", "ca0", "ca1", "bchg")
    sac.get("gsc", "ShownActCat"); sac.call("chg", K_MATH, "NotEqual_NameName", inp={"A": "@gsc.ShownActCat", "B": "@entry.cat"}); sac.branch("bchg", "@chg.ReturnValue")
    sac.set("ssc", "ShownActCat", inp={"ShownActCat": "@entry.cat"}); sac.get("gsm", "ScrollMem"); sac.call("csm", K_ARR, "Array_Clear", inp={"TargetArray": "@gsm.ScrollMem"})
    sac.get("gas", "ActScroll"); sac.call("sts", U_SCROLL, "ScrollToStart", inp={"self": "@gas.ActScroll"})
    sac.chain("bchg", "ssc", "csm", "sts")
    # the quick menu opacity row of the Actions tab (Show / Poll Quick Alpha; the Options sliders are not polled there)
    sqa = G(); sqa.get("g", "SldQuickAlpha"); sqa.call("s", E_SLIDER, "SetValue", inp={"self": "@g.SldQuickAlpha", "InValue": "@entry.value"})
    sqa.get("gv", "ValQuickAlpha"); sqa.call("st", E_TEXT, "SetText", inp={"self": "@gv.ValQuickAlpha", "InText": "@entry.text"}); sqa.chain("entry", "s", "st")
    ast = G(); ast.get("gsm", "ScrollMem"); ast.call("csm", K_ARR, "Array_Clear", inp={"TargetArray": "@gsm.ScrollMem"}); ast.get("g", "ActScroll"); ast.call("s", U_SCROLL, "ScrollToStart", inp={"self": "@g.ActScroll"}); ast.chain("entry", "csm", "s")
    soc = G(); tail = ["entry"]
    for i, cat in enumerate(OPT_CATS):
        wn = "OptCat_" + cat
        soc.call("eq%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.cat", "B": cat})
        soc.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        soc.get("g%d" % i, wn); soc.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        soc.get("h%d" % i, wn); soc.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
        for t in tail: soc.chain(t, "b%d" % i)
        soc.chain("b%d" % i, "v%d" % i); soc.chain("b%d:else" % i, "c%d" % i); tail = ["v%d" % i, "c%d" % i]
    # to the top only when the category changes (2026-10-17: rebuilding the page for a picture / theme chip jumped to the top); a jump
    # to the top drops the remembered offsets, so the delayed Restore Scrolls of a rebuild does not undo it
    soc.get("gsc", "ShownOptCat"); soc.call("chg", K_MATH, "NotEqual_NameName", inp={"A": "@gsc.ShownOptCat", "B": "@entry.cat"}); soc.branch("bchg", "@chg.ReturnValue")
    soc.set("ssc", "ShownOptCat", inp={"ShownOptCat": "@entry.cat"}); soc.get("gsm", "ScrollMem"); soc.call("csm", K_ARR, "Array_Clear", inp={"TargetArray": "@gsm.ScrollMem"})
    soc.get("gos", "OptionsScroll"); soc.call("sts", U_SCROLL, "ScrollToStart", inp={"self": "@gos.OptionsScroll"})
    for t in tail: soc.chain(t, "bchg")
    soc.chain("bchg", "ssc", "csm", "sts")
    # read / set the body sliders (values 0..1, displayed as percent)
    # vanilla breast / waist: slider 0..1 <-> value VANILLA_RANGE (the game's own UI covers 0..1 = 0..100 %)
    vlo, vhi = bg.VANILLA_RANGE
    gb = G()
    for k, _ in BODY_ROWS:
        gb.get("g" + k, "Sld" + k); gb.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@g%s.Sld%s" % (k, k)})
        gb.call("vm" + k, K_MATH, "Multiply_FloatFloat", inp={"A": "@v%s.ReturnValue" % k, "B": str(vhi - vlo)}); gb.call("va" + k, K_MATH, "Add_FloatFloat", inp={"A": "@vm%s.ReturnValue" % k, "B": str(vlo)})
        gb.link("va%s.ReturnValue" % k, "return." + k.lower())
    gb.chain("entry", "return")
    sb = G(); tail = ["entry"]
    for k, _ in BODY_ROWS:
        sb.call("vs" + k, K_MATH, "Subtract_FloatFloat", inp={"A": "@entry." + k.lower(), "B": str(vlo)}); sb.call("vd" + k, K_MATH, "Divide_FloatFloat", inp={"A": "@vs%s.ReturnValue" % k, "B": str(vhi - vlo)})
        sb.get("g" + k, "Sld" + k); sb.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@g%s.Sld%s" % (k, k), "InValue": "@vd%s.ReturnValue" % k}); tail.append("s" + k)
        sb.call("m" + k, K_MATH, "Multiply_FloatFloat", inp={"A": "@entry." + k.lower(), "B": "100.0"}); sb.call("r" + k, K_MATH, "Round", inp={"A": "@m%s.ReturnValue" % k})
        sb.call("i" + k, K_STR, "Conv_IntToString", inp={"InInt": "@r%s.ReturnValue" % k}); sb.call("c" + k, K_STR, "Concat_StrStr", inp={"A": "@i%s.ReturnValue" % k, "B": " %"})
        sb.call("t" + k, K_TXT, "Conv_StringToText", inp={"InString": "@c%s.ReturnValue" % k})
        sb.get("gv" + k, "Val" + k); sb.call("st" + k, E_TEXT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": "@t%s.ReturnValue" % k}); tail.append("st" + k)
    sb.chain(*tail)
    # bone-scale sliders: raw 0..1 values; the display shows the factor FACTOR_MIN + (FACTOR_MAX - FACTOR_MIN) * value as "x1.00"
    gsc = G()
    for k, key in SCALE_ROWS:
        gsc.get("g" + k, "Sld" + k); gsc.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@g%s.Sld%s" % (k, k)}); gsc.link("v%s.ReturnValue" % k, "return." + key.lower())
    gsc.chain("entry", "return")
    ssc = G(); tail = ["entry"]
    for k, key in SCALE_ROWS:
        ssc.get("g" + k, "Sld" + k); ssc.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@g%s.Sld%s" % (k, k), "InValue": "@entry." + key.lower()}); tail.append("s" + k)
        lo, hi = bg.factor_range(key)
        ssc.call("m" + k, K_MATH, "Multiply_FloatFloat", inp={"A": "@entry." + key.lower(), "B": str(hi - lo)}); ssc.call("a" + k, K_MATH, "Add_FloatFloat", inp={"A": "@m%s.ReturnValue" % k, "B": str(lo)})
        tpin = factor_text(ssc, "t" + k, key, "@a%s.ReturnValue" % k)   # x1.00 / 75 % / 5° / 0.40 (bodyscale_groups.DISPLAY)
        ssc.get("gv" + k, "Val" + k); ssc.call("st" + k, E_TEXT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": tpin}); tail.append("st" + k)
    ssc.chain(*tail)
    esc = G(); tail = ["entry"]
    for k, key in SCALE_ROWS:
        if key in bg.ALL_BODIES: continue   # component scale / the game's physics / a morph: every body
        converted_only(esc, "c%s_" % k, "Row" + k, "RowBg" + k, tail)   # the whole row (label, slider, value); the hint on its stripe
    chain_converted(esc, tail)
    # Set Foot IK Enabled(enabled): the two switches need ABP_BodyScale as well, and "Clothes follow the body shape" (it reads the bone sliders)
    efk = G(); tail = ["entry"]
    for k in ("FootIK", "FootContact", "ClothFit"):   # ClothFit: where it works and where not, also on a converted body (play test 2026-11-16)
        converted_only(efk, "o%s_" % k, "Opt" + k, "Row" + k, tail, tip_enabled="Tip_ClothFit" if k == "ClothFit" else None)
        converted_only(efk, "l%s_" % k, "Lbl" + k, None, tail)
    chain_converted(efk, tail)
    # read / set the option sliders (0..1; display computed by the manager)
    gov = G()
    for k, _ in OPTION_ROWS:
        gov.get("g" + k, "Sld" + k); gov.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@g%s.Sld%s" % (k, k)}); gov.link("v%s.ReturnValue" % k, "return." + k.lower())
    gov.get("gu", "OptUnlimited"); gov.call("vu", E_CHECK, "IsChecked", inp={"self": "@gu.OptUnlimited"}); gov.link("vu.ReturnValue", "return.unlimited")
    gov.get("gpn", "OptPan"); gov.call("vp", E_CHECK, "IsChecked", inp={"self": "@gpn.OptPan"}); gov.link("vp.ReturnValue", "return.pan")
    gov.get("gcr", "OptCamRight"); gov.call("vcr", E_CHECK, "IsChecked", inp={"self": "@gcr.OptCamRight"}); gov.link("vcr.ReturnValue", "return.camright")
    gov.get("gnd", "OptNude"); gov.call("vn", E_CHECK, "IsChecked", inp={"self": "@gnd.OptNude"}); gov.link("vn.ReturnValue", "return.nude")
    gov.get("gmg", "OptMerge"); gov.call("vm", E_CHECK, "IsChecked", inp={"self": "@gmg.OptMerge"}); gov.link("vm.ReturnValue", "return.merge")
    gov.get("gmm", "OptMergeMods"); gov.call("vmm", E_CHECK, "IsChecked", inp={"self": "@gmm.OptMergeMods"}); gov.link("vmm.ReturnValue", "return.mergemods")
    gov.get("gcsh", "OptChipSearch"); gov.call("vcsh", E_CHECK, "IsChecked", inp={"self": "@gcsh.OptChipSearch"}); gov.link("vcsh.ReturnValue", "return.chipsearch")
    gov.get("gtp", "OptTipNoPrefix"); gov.call("vtp", E_CHECK, "IsChecked", inp={"self": "@gtp.OptTipNoPrefix"}); gov.link("vtp.ReturnValue", "return.tipnoprefix")
    gov.get("gti", "OptTipNoIds"); gov.call("vti", E_CHECK, "IsChecked", inp={"self": "@gti.OptTipNoIds"}); gov.link("vti.ReturnValue", "return.tipnoids")
    gov.get("gkx", "OptKodexAll"); gov.call("vkx", E_CHECK, "IsChecked", inp={"self": "@gkx.OptKodexAll"}); gov.link("vkx.ReturnValue", "return.kodexall")
    gov.get("gic", "OptInvCatalog"); gov.call("vic", E_CHECK, "IsChecked", inp={"self": "@gic.OptInvCatalog"}); gov.link("vic.ReturnValue", "return.invcatalog")
    gov.get("gia", "OptInvAutoEquip"); gov.call("via", E_CHECK, "IsChecked", inp={"self": "@gia.OptInvAutoEquip"}); gov.link("via.ReturnValue", "return.invautoequip")
    gov.get("gmo", "OptMoveOn"); gov.call("vmo", E_CHECK, "IsChecked", inp={"self": "@gmo.OptMoveOn"}); gov.link("vmo.ReturnValue", "return.moveon")
    gov.get("gsmo", "OptSlowMoOn"); gov.call("vsmo", E_CHECK, "IsChecked", inp={"self": "@gsmo.OptSlowMoOn"}); gov.link("vsmo.ReturnValue", "return.slowmoon")
    for k in ("FreeNoCollide", "FreeNoLimit", "NoNotices", "TvAlways", "PlayWheelZoom", "TiltPanelOff", "HandOn", "HandNoHand", "OfficeJump", "InvAutoStory", "FootIK", "FootContact", "ClothFit", "Drawers", "Chips", "LookDamage", "DamagePersist", "FolRun", "FolDirect"):
        gov.get("g" + k, "Opt" + k); gov.call("v" + k, E_CHECK, "IsChecked", inp={"self": "@g%s.Opt%s" % (k, k)}); gov.link("v%s.ReturnValue" % k, "return." + k.lower())
    gov.chain("entry", "return")
    # static texts (language): search field hint + labels
    sst = G(); tail = ["entry"]
    for p, widget in PANEL_TEXTS:
        sst.get("g" + p, widget)
        if widget in ("Search", "ManageSearch", "LookSearch", "PoseSearch", "WeaponSearch", "ChipSearch", "LookChipSearch", "ThemeNameEdit", "ManageChipSearch", "InvSearch", "HairSearch", "ObjSearch", "ActSearch"):
            sst.call("s" + p, E_EDIT, "SetHintText", inp={"self": "@g%s.%s" % (p, widget), "InText": "@entry." + p})
        else:
            sst.call("s" + p, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (p, widget), "InText": "@entry." + p})
        tail.append("s" + p)
    sst.chain(*tail)
    su = G(); su.get("g", "OptUnlimited"); su.call("s", E_CHECK, "SetIsChecked", inp={"self": "@g.OptUnlimited", "InIsChecked": "@entry.unlimited"})
    su.get("g2", "OptPan"); su.call("s2", E_CHECK, "SetIsChecked", inp={"self": "@g2.OptPan", "InIsChecked": "@entry.pan"})
    su.get("g3", "OptNude"); su.call("s3", E_CHECK, "SetIsChecked", inp={"self": "@g3.OptNude", "InIsChecked": "@entry.nude"})
    su.get("g4", "OptMerge"); su.call("s4", E_CHECK, "SetIsChecked", inp={"self": "@g4.OptMerge", "InIsChecked": "@entry.merge"})
    su.get("g5", "OptTipNoPrefix"); su.call("s5", E_CHECK, "SetIsChecked", inp={"self": "@g5.OptTipNoPrefix", "InIsChecked": "@entry.tipnoprefix"})
    su.get("g6", "OptTipNoIds"); su.call("s6", E_CHECK, "SetIsChecked", inp={"self": "@g6.OptTipNoIds", "InIsChecked": "@entry.tipnoids"})
    su.get("g7", "OptMergeMods"); su.call("s7", E_CHECK, "SetIsChecked", inp={"self": "@g7.OptMergeMods", "InIsChecked": "@entry.mergemods"})
    su.get("g9", "OptChipSearch"); su.call("s9", E_CHECK, "SetIsChecked", inp={"self": "@g9.OptChipSearch", "InIsChecked": "@entry.chipsearch"})
    su.get("g8", "OptCamRight"); su.call("s8", E_CHECK, "SetIsChecked", inp={"self": "@g8.OptCamRight", "InIsChecked": "@entry.camright"}); su.get("g10", "OptKodexAll"); su.call("s10", E_CHECK, "SetIsChecked", inp={"self": "@g10.OptKodexAll", "InIsChecked": "@entry.kodexall"})
    su.get("g11", "OptMoveOn"); su.call("s11", E_CHECK, "SetIsChecked", inp={"self": "@g11.OptMoveOn", "InIsChecked": "@entry.moveon"})
    su.get("g12", "OptInvCatalog"); su.call("s12", E_CHECK, "SetIsChecked", inp={"self": "@g12.OptInvCatalog", "InIsChecked": "@entry.invcatalog"})
    su.get("g13", "OptInvAutoEquip"); su.call("s13", E_CHECK, "SetIsChecked", inp={"self": "@g13.OptInvAutoEquip", "InIsChecked": "@entry.invautoequip"})
    su.get("g14", "OptSlowMoOn"); su.call("s14", E_CHECK, "SetIsChecked", inp={"self": "@g14.OptSlowMoOn", "InIsChecked": "@entry.slowmoon"})
    for k in ("FreeNoCollide", "FreeNoLimit", "NoNotices", "TvAlways", "PlayWheelZoom", "TiltPanelOff", "HandOn", "HandNoHand", "OfficeJump", "InvAutoStory", "FootIK", "FootContact", "ClothFit", "Drawers", "Chips", "LookDamage", "DamagePersist", "FolRun", "FolDirect"):
        su.get("g" + k, "Opt" + k); su.call("s" + k, E_CHECK, "SetIsChecked", inp={"self": "@g%s.Opt%s" % (k, k), "InIsChecked": "@entry." + k.lower()})
    su.chain("entry", "s", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s13", "s14", "sFreeNoCollide", "sFreeNoLimit", "sNoNotices", "sTvAlways", "sPlayWheelZoom", "sTiltPanelOff", "sHandOn", "sHandNoHand", "sOfficeJump", "sInvAutoStory", "sFootIK", "sFootContact", "sClothFit", "sDrawers", "sChips", "sLookDamage", "sDamagePersist", "sFolRun", "sFolDirect")
    # keep the left side of the panel free: anchor of the background border (Minimum.X = fraction)
    la = G(); la.get("g", "Bg"); la.call("sl", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@g.Bg"})
    la.call("mk", K_MATH, "MakeVector2D", inp={"X": "@entry.fraction", "Y": "0.0"})
    la.make("an", "/Script/Slate.Anchors", Minimum="@mk.ReturnValue", Maximum="(X=1,Y=1)")
    la.call("sa", "/Script/UMG.CanvasPanelSlot", "SetAnchors", inp={"self": "@sl.ReturnValue", "InAnchors": "@an.Anchors"})
    la.get("gil", "BgImgLayer"); la.call("sli", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@gil.BgImgLayer"})
    la.call("sai", "/Script/UMG.CanvasPanelSlot", "SetAnchors", inp={"self": "@sli.ReturnValue", "InAnchors": "@an.Anchors"})
    # +/- buttons: anchored at the edge of the free area, visible only when a free area exists
    la.call("mk2", K_MATH, "MakeVector2D", inp={"X": "@entry.fraction", "Y": "1.0"}); la.make("an2", "/Script/Slate.Anchors", Minimum="@mk2.ReturnValue", Maximum="@mk2.ReturnValue")
    la.call("gt0", K_MATH, "Greater_FloatFloat", inp={"A": "@entry.fraction", "B": "0.0"}); la.branch("bv", "@gt0.ReturnValue")
    tail = ["sa", "sai"]; on = ["bv"]; off = ["bv:else"]
    la.get("glm", "LightMenu"); la.call("sllm", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@glm.LightMenu"})
    la.call("salm", "/Script/UMG.CanvasPanelSlot", "SetAnchors", inp={"self": "@sllm.ReturnValue", "InAnchors": "@an2.Anchors"}); tail.append("salm")
    for b in ("BtnPlus", "BtnMinus", "BtnCam", "BtnPhoto", "BtnRag", "BtnLight"):
        la.get("g" + b, b); la.call("sl" + b, "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@g%s.%s" % (b, b)})
        la.call("sa" + b, "/Script/UMG.CanvasPanelSlot", "SetAnchors", inp={"self": "@sl%s.ReturnValue" % b, "InAnchors": "@an2.Anchors"}); tail.append("sa" + b)
        la.get("h" + b, b); la.call("sv" + b, E_WIDGET, "SetVisibility", inp={"self": "@h%s.%s" % (b, b), "InVisibility": "Visible"}); on.append("sv" + b)
        la.get("k" + b, b); la.call("sc" + b, E_WIDGET, "SetVisibility", inp={"self": "@k%s.%s" % (b, b), "InVisibility": "Collapsed"}); off.append("sc" + b)
    # Jodi catcher: 0..fraction over the full height, visible only with a free area
    la.make("an3", "/Script/Slate.Anchors", Minimum="(X=0,Y=0)", Maximum="@mk2.ReturnValue")
    la.get("gjc", "JodiCatcher"); la.call("sljc", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@gjc.JodiCatcher"})
    la.call("sajc", "/Script/UMG.CanvasPanelSlot", "SetAnchors", inp={"self": "@sljc.ReturnValue", "InAnchors": "@an3.Anchors"}); tail.append("sajc")
    la.get("hjc", "JodiCatcher"); la.call("svjc", E_WIDGET, "SetVisibility", inp={"self": "@hjc.JodiCatcher", "InVisibility": "Visible"}); on.append("svjc")
    la.get("kjc", "JodiCatcher"); la.call("scjc", E_WIDGET, "SetVisibility", inp={"self": "@kjc.JodiCatcher", "InVisibility": "Collapsed"}); off.append("scjc")
    la.chain("entry", *tail, "bv"); la.chain(*on); la.chain(*off)
    # +/- round buttons: pass the manager through, set action + icon (tree instances otherwise never get an init)
    ib = G(); tail = ["entry"]
    for b, action, tex, tipkey in (("BtnPlus", "DistPlus", T_PLUS, "Tip_DistPlus"), ("BtnMinus", "DistMinus", T_MINUS, "Tip_DistMinus"),
                                   ("BtnCam", "FreeCam", T_CAM, "Tip_FreeCam"), ("BtnPhoto", "PhotoMode", T_PHOTO, "Tip_PhotoMode"), ("BtnRag", "ModeRagdoll", M + "/T_RagMode", "Tip_RagdollMode"),
                                   ("BtnLight", "LightMenu", T_LIGHT, "Tip_Light"), ("BtnLightPower", "LightPower", T_POWER, "Tip_LightPower"), ("BtnLightColor", "LightColor", T_SWATCH, "Tip_LightColor"), ("BtnLightKeep", "LightKeep", T_KEEP_OFF, "Tip_LightKeep")):
        ib.get("g" + b, b); ib.get("m" + b, "Manager"); ib.n("s" + b, "set", var="Manager", cls=W_ROUND, inp={"self": "@g%s.%s" % (b, b), "Manager": "@m%s.Manager" % b})
        ib.get("h" + b, b); ib.call("i" + b, W_ROUND, "Init", inp={"self": "@h%s.%s" % (b, b), "action": action, "icon": tex, "tip": mt(ib, "t" + b, tipkey)}); tail += ["s" + b, "i" + b]
    ib.chain(*tail)
    # camera light: Update Light Menu(on, color, power, open) - light button and on/off lit while on, the colour button in the
    # light's colour, the slider at the brightness, the submenu up or collapsed; Get Light Slider -> its value (Manager.Poll Light)
    ulm = G()
    for i, b in enumerate(("BtnLight", "BtnLightPower")):
        ulm.get("g%d" % i, b); ulm.call("l%d" % i, W_ROUND, "Set Lit", inp={"self": "@g%d.%s" % (i, b), "lit": "@entry.on"})
    ulm.get("gc", "BtnLightColor"); ulm.call("tc", W_ROUND, "Set Tint", inp={"self": "@gc.BtnLightColor", "color": "@entry.color"})
    ulm.get("gs", "SldLight"); ulm.call("sv", E_SLIDER, "SetValue", inp={"self": "@gs.SldLight", "InValue": "@entry.power"})
    ulm.get("gk", "BtnLightKeep"); ulm.call("sk", W_ROUND, "Set Lit", inp={"self": "@gk.BtnLightKeep", "lit": "@entry.keep"})
    ulm.branch("bk", "@entry.keep")
    ulm.get("gk2", "BtnLightKeep"); ulm.call("ki1", W_ROUND, "Set Icon", inp={"self": "@gk2.BtnLightKeep", "icon": T_KEEP_ON})
    ulm.get("gk3", "BtnLightKeep"); ulm.call("ki0", W_ROUND, "Set Icon", inp={"self": "@gk3.BtnLightKeep", "icon": T_KEEP_OFF})
    ulm.branch("bo", "@entry.open")
    ulm.get("gm1", "LightMenu"); ulm.call("so", E_WIDGET, "SetVisibility", inp={"self": "@gm1.LightMenu", "InVisibility": "SelfHitTestInvisible"})
    ulm.get("gm2", "LightMenu"); ulm.call("sc", E_WIDGET, "SetVisibility", inp={"self": "@gm2.LightMenu", "InVisibility": "Collapsed"})
    ulm.chain("entry", "l0", "l1", "tc", "sv", "sk", "bk", "ki1", "bo", "so"); ulm.chain("bk:else", "ki0", "bo"); ulm.chain("bo:else", "sc")
    glsv = G(); glsv.get("gs", "SldLight"); glsv.call("gv", E_SLIDER, "GetValue", inp={"self": "@gs.SldLight"}); glsv.link("gv.ReturnValue", "return.value")
    # Set Cam Mode(on): free cam hides Bg + the round buttons (input goes to the game viewport meanwhile); off restores Bg (buttons come back via Set Left Free)
    scm = G(); scm.branch("b", "@entry.on"); on = ["b"]
    for i, wn in enumerate(("Bg", "BtnPlus", "BtnMinus", "BtnCam", "BtnPhoto", "BtnRag", "BtnLight", "LightMenu", "JodiCatcher")):
        scm.get("g%d" % i, wn); scm.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Collapsed"}); on.append("c%d" % i)
    scm.get("gbg", "Bg"); scm.call("vbg", E_WIDGET, "SetVisibility", inp={"self": "@gbg.Bg", "InVisibility": "Visible"})
    scm.get("gil", "BgImgLayer"); scm.call("cil", E_WIDGET, "SetVisibility", inp={"self": "@gil.BgImgLayer", "InVisibility": "Collapsed"}); on.append("cil")
    scm.get("gio", "BgImgOn"); scm.branch("bio", "@gio.BgImgOn")
    scm.get("gil2", "BgImgLayer"); scm.call("vil", E_WIDGET, "SetVisibility", inp={"self": "@gil2.BgImgLayer", "InVisibility": "HitTestInvisible"})
    scm.chain("entry", *on); scm.chain("b:else", "vbg", "bio", "vil")
    # Set Palette Lock(on): the game's Show Palette makes the whole panel HitTestInvisible + disabled, which also takes the Jodi catcher
    # away (a click on her went to the viewport = camera). on: panel back to Visible + enabled, only Bg and the round buttons disabled
    # (dimmed, no clicks); off (Close Color, every way the palette closes): Bg and the buttons enabled again
    spl = G(); spl.call("nt", K_MATH, "Not_PreBool", inp={"A": "@entry.on"}); tail = ["entry"]
    for i, wn in enumerate(("Bg", "BtnPlus", "BtnMinus", "BtnCam", "BtnPhoto", "BtnRag", "BtnLight", "LightMenu")):
        spl.get("g%d" % i, wn); spl.call("e%d" % i, E_WIDGET, "SetIsEnabled", inp={"self": "@g%d.%s" % (i, wn), "bInIsEnabled": "@nt.ReturnValue"}); tail.append("e%d" % i)
    spl.branch("b", "@entry.on"); spl.self_("me"); spl.call("sv", E_WIDGET, "SetVisibility", inp={"self": "@me.self", "InVisibility": "Visible"})
    spl.self_("me2"); spl.call("en", E_WIDGET, "SetIsEnabled", inp={"self": "@me2.self", "bInIsEnabled": "true"})
    spl.chain(*tail, "b", "sv", "en")
    sov = G(); tail = ["entry"]
    for k, _ in OPTION_ROWS:
        sov.get("g" + k, "Sld" + k); sov.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@g%s.Sld%s" % (k, k), "InValue": "@entry." + k.lower()}); tail.append("s" + k)
        sov.get("gv" + k, "Val" + k); sov.call("st" + k, E_TEXT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": "@entry." + k.lower() + " text"}); tail.append("st" + k)
    sov.chain(*tail)
    # max height of the group chip area (option; unscaled units -> x SC)
    sth = G(); sth.call("m", K_MATH, "Multiply_FloatFloat", inp={"A": "@entry.height", "B": str(SC)})
    sth.get("gb", "SubTabsBox"); sth.call("s", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gb.SubTabsBox", "InMaxDesiredHeight": "@m.ReturnValue"})
    sth.get("gbl", "LookSubTabsBox"); sth.call("sl", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gbl.LookSubTabsBox", "InMaxDesiredHeight": "@m.ReturnValue"})
    sth.get("gbp", "PoseSubTabsBox"); sth.call("sp", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gbp.PoseSubTabsBox", "InMaxDesiredHeight": "@m.ReturnValue"})
    sth.get("gbw", "WeaponSubTabsBox"); sth.call("sw", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gbw.WeaponSubTabsBox", "InMaxDesiredHeight": "@m.ReturnValue"})
    sth.get("gbm", "ManageSubTabsBox"); sth.call("sm", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gbm.ManageSubTabsBox", "InMaxDesiredHeight": "@m.ReturnValue"})
    sth.get("gbb", "BodyChipsBox"); sth.call("sb", U_SIZE, "SetMaxDesiredHeight", inp={"self": "@gbb.BodyChipsBox", "InMaxDesiredHeight": "@m.ReturnValue"}); sth.chain("entry", "s", "sl", "sp", "sw", "sm", "sb")
    # scroll multiplier for all scroll areas
    sm = G(); tail = ["entry"]
    for i, wn in enumerate(SCROLL_PAGES):
        sm.get("g%d" % i, wn); sm.call("s%d" % i, U_SCROLL, "SetWheelScrollMultiplier", inp={"self": "@g%d.%s" % (i, wn), "NewWheelScrollMultiplier": "@entry.mult"}); tail.append("s%d" % i)
    sm.chain(*tail)
    # bring the checkbox boxes to the actual height of the search field (Tick; only sets on change)
    # check boxes next to a search box follow the search box height (clothes page: SearchFrame, Manage page: MSearchFrame - the collapsed one reports 0)
    cs2 = G(); cs2.get("gsf", "SearchFrame"); cs2.call("ds", E_WIDGET, "GetDesiredSize", inp={"self": "@gsf.SearchFrame"}); cs2.call("bv0", K_MATH, "BreakVector2D", inp={"InVec": "@ds.ReturnValue"})
    cs2.get("gmf", "MSearchFrame"); cs2.call("dsm", E_WIDGET, "GetDesiredSize", inp={"self": "@gmf.MSearchFrame"}); cs2.call("bvm", K_MATH, "BreakVector2D", inp={"InVec": "@dsm.ReturnValue"})
    cs2.call("bv", K_MATH, "FMax", inp={"A": "@bv0.Y", "B": "@bvm.Y"})
    cs2.get("gcs", "CheckSize"); cs2.call("ne0", K_MATH, "NearlyEqual_FloatFloat", inp={"A": "@bv.ReturnValue", "B": "@gcs.CheckSize", "ErrorTolerance": "0.5"}); cs2.call("ne", K_MATH, "Not_PreBool", inp={"A": "@ne0.ReturnValue"})
    cs2.call("gt", K_MATH, "Greater_FloatFloat", inp={"A": "@bv.ReturnValue", "B": "1.0"}); cs2.call("and", K_MATH, "BooleanAND", inp={"A": "@ne.ReturnValue", "B": "@gt.ReturnValue"}); cs2.branch("b", "@and.ReturnValue")
    cs2.set("scs", "CheckSize", inp={"CheckSize": "@bv.ReturnValue"}); tail = ["entry", "b", "scs"]
    for i, wn in enumerate(["OwnedBox", "FavBox", "VanillaBox", "OnlyModsBox", "CaseSensBox"]):
        cs2.get("g%d" % i, wn); cs2.call("w%d" % i, U_SIZE, "SetWidthOverride", inp={"self": "@g%d.%s" % (i, wn), "InWidthOverride": "@bv.ReturnValue"})
        cs2.get("h%d" % i, wn); cs2.call("hh%d" % i, U_SIZE, "SetHeightOverride", inp={"self": "@h%d.%s" % (i, wn), "InHeightOverride": "@bv.ReturnValue"}); tail += ["w%d" % i, "hh%d" % i]
    cs2.chain(*tail)
    # clear search / list hint
    cs = G(); cs.get("g", "Search"); cs.call("st", E_EDIT, "SetText", inp={"self": "@g.Search", "InText": ""}); cs.chain("entry", "st")
    lh = G(); lh.branch("b", "@entry.visible")
    lh.get("g0", "ListHint"); lh.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.ListHint", "InVisibility": "Visible"})
    lh.get("h0", "ListHint"); lh.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.ListHint", "InVisibility": "Collapsed"})
    lh.chain("entry", "b", "v0"); lh.chain("b:else", "c0")
    # BagEmpty hint
    be = G(); be.branch("b", "@entry.visible")
    be.get("g0", "BagEmpty"); be.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.BagEmpty", "InVisibility": "Visible"})
    be.get("h0", "BagEmpty"); be.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.BagEmpty", "InVisibility": "Collapsed"})
    be.chain("entry", "b", "v0"); be.chain("b:else", "c0")
    ft = G(); ft.get("g1", "OnlyOwned"); ft.call("c1", E_CHECK, "SetIsChecked", inp={"self": "@g1.OnlyOwned", "InIsChecked": "@entry.owned"})
    ft.get("g2", "OnlyFav"); ft.call("c2", E_CHECK, "SetIsChecked", inp={"self": "@g2.OnlyFav", "InIsChecked": "@entry.fav"})
    ft.get("g3", "OnlyVanilla"); ft.call("c3", E_CHECK, "SetIsChecked", inp={"self": "@g3.OnlyVanilla", "InIsChecked": "@entry.vanilla"})
    ft.get("g4", "OnlyWorn"); ft.call("c4", E_CHECK, "SetIsChecked", inp={"self": "@g4.OnlyWorn", "InIsChecked": "@entry.worn"}); ft.chain("entry", "c1", "c2", "c3", "c4")
    # Apply Theme: panel-owned parts from Manager.Col* (background, status line, search box, headings, labels, slider bars)
    at = G(); tail = ["entry"]
    brush(at, "sbg", "Bg", mcol(at, "cbg", "ColBg"), tail); brush(at, "ssl", "StatusLine", mcol(at, "csl", "ColStatusLine"), tail)
    for _wn, _col in (("ShareLayer", "ColDim"), ("ShareFrame", "ColChipFrame"), ("ShareBg", "ColBg")): brush(at, "sh" + _wn, _wn, mcol(at, "csh" + _wn, _col), tail)   # the share window like the panel
    brush(at, "ssf", "SearchFrame", mcol(at, "csf", "ColChipFrame"), tail); brush(at, "ssi", "SearchFill", mcol(at, "csi", "ColChip"), tail)
    # these frames kept their static colours: after a theme change every search box but the clothes page's sat visibly
    # beside it - and the new chip search sits directly above one of them.
    for _i, (_fr, _fi) in enumerate([("CSearchFrame", "CSearchFill"), ("LCSearchFrame", "LCSearchFill"), ("LSearchFrame", "LSearchFill"), ("PSearchFrame", "PSearchFill"),
                                     ("WSearchFrame", "WSearchFill"), ("MSearchFrame", "MSearchFill"), ("ISearchFrame", "ISearchFill"), ("MCSearchFrame", "MCSearchFill"), ("HSearchFrame", "HSearchFill"), ("OSearchFrame", "OSearchFill")]):
        brush(at, "sf%d" % _i, _fr, mcol(at, "cf%d" % _i, "ColChipFrame"), tail)
        brush(at, "si%d" % _i, _fi, mcol(at, "ci%d" % _i, "ColChip"), tail)
    for col, names in PANEL_TEXT_COLORS.items():
        pin = mcol(at, "c_" + col, col)
        for wn in names: text_color(at, "t_" + wn, wn, pin, tail)
    sld = mcol(at, "c_slider", "ColSlider")
    at.get("gs_light", "SldLight"); at.call("ss_light", E_SLIDER, "SetSliderBarColor", inp={"self": "@gs_light.SldLight", "InValue": sld}); tail.append("ss_light")
    at.get("gs_fly", "SldFlySpeed"); at.call("ss_fly", E_SLIDER, "SetSliderBarColor", inp={"self": "@gs_fly.SldFlySpeed", "InValue": sld}); tail.append("ss_fly")   # Navigation, status bar
    for k, _ in OPTION_ROWS + BODY_ROWS + SCALE_ROWS + MAP_SLIDERS + FLY_SLIDERS:
        at.get("gs_" + k, "Sld" + k); at.call("ss_" + k, E_SLIDER, "SetSliderBarColor", inp={"self": "@gs_%s.Sld%s" % (k, k), "InValue": sld}); tail.append("ss_" + k)
    # 2026-10-19: every surface of the panel from the theme - check boxes (layers + tick), text fields (search fields: text only, the
    # named ones on ColInput), scroll bars, the light inventory areas and their rims, section lines, the weight bar's track
    for k in panel_checks: theme_check(at, k, tail, pre="p")
    for k in panel_edits: theme_edit(at, k, tail, bg="ColInput" if k in PANEL_INPUTS else None, pre="p")
    at.get("tmew", "ShareEdit"); at.get("tmem", "Manager"); at.call("tme", MGR, "Theme Multi Edit Box", inp={"self": "@tmem.Manager", "box": "@tmew.ShareEdit"}); tail.append("tme")
    for k in panel_scrolls:
        at.get("tsw" + k, k); at.get("tsm" + k, "Manager"); at.call("ts" + k, MGR, "Theme Scroll Box", inp={"self": "@tsm%s.Manager" % k, "box": "@tsw%s.%s" % (k, k)}); tail.append("ts" + k)
    for k in PANEL_AREAS:
        brush(at, "ar" + k, k, mcol(at, "car" + k, "ColArea"), tail)
        at.get("arw" + k, k + "OvRim"); at.call("arr" + k, E_IMAGE, "SetColorAndOpacity", inp={"self": "@arw%s.%sOvRim" % (k, k), "InColorAndOpacity": mcol(at, "carr" + k, "ColAreaFrame")}); tail.append("arr" + k)
    for k in THEME_SECTIONS: brush(at, "sl" + k, "SecLine" + k, mcol(at, "csl" + k, "ColLine"), tail)
    for k in BODY_TINTED: brush(at, "zb" + k, k, mcol(at, "czb" + k, "ColArea"), tail)
    brush(at, "iwt", "InvWeightTrack", mcol(at, "ciwt", "ColChip"), tail)
    for b in ROUND_BUTTONS:
        at.get("rbw" + b, b); at.get("rbh" + b, b); at.call("rbi" + b, E_WIDGET, "IsHovered", inp={"self": "@rbh%s.%s" % (b, b)})
        at.call("rba" + b, W_ROUND, "Apply Icon", inp={"self": "@rbw%s.%s" % (b, b), "hover": "@rbi%s.ReturnValue" % b}); tail.append("rba" + b)
    at.chain(*tail); prev = tail[-1]
    # element widgets visible while the theme is edited (Options page + top tabs + status bar): Refresh Theme; every other page is rebuilt on select
    for i, (box, cls) in enumerate(THEME_REFRESH):
        at.get("rg%d" % i, box); at.call("rc%d" % i, U_PANELW, "GetAllChildren", inp={"self": "@rg%d.%s" % (i, box)})
        at.foreach("rf%d" % i, "@rc%d.ReturnValue" % i); wp = "@rx%d.As%s" % (i, cls.rsplit("/", 1)[-1]); at.cast("rx%d" % i, cls, "@rf%d.Array Element" % i)
        at.call("rv%d" % i, K_SYS, "IsValid", inp={"Object": wp}); at.branch("rb%d" % i, "@rv%d.ReturnValue" % i); at.call("rr%d" % i, cls, "Refresh Theme", inp={"self": wp})
        at.chain(prev, "rf%d" % i); at.chain("rf%d" % i, "rb%d" % i, "rr%d" % i); prev = "rf%d:Completed" % i   # GetAllChildren is const -> pure
    # theme grid: clear all columns / add to column i (entries fill column-wise); slot padding between rows
    cts = G(); tail = ["entry"]
    for i in range(THEME_COLS):
        cts.get("g%d" % i, "ThemeCol%d" % i); cts.call("c%d" % i, U_PANELW, "ClearChildren", inp={"self": "@g%d.ThemeCol%d" % (i, i)}); tail.append("c%d" % i)
    cts.chain(*tail)
    ats = G(); prev = "entry"
    for i in range(THEME_COLS):
        ats.call("e%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.column", "B": str(i)}); ats.branch("b%d" % i, "@e%d.ReturnValue" % i)
        ats.get("g%d" % i, "ThemeCol%d" % i); ats.call("a%d" % i, U_VBOX, "AddChildToVerticalBox", inp={"self": "@g%d.ThemeCol%d" % (i, i), "Content": "@entry.widget"})
        ats.call("p%d" % i, "/Script/UMG.VerticalBoxSlot", "SetPadding", inp={"self": "@a%d.ReturnValue" % i, "InPadding": "(Left=0,Top=0,Right=0,Bottom=%d)" % sz(6)})
        ats.chain(prev, "b%d" % i, "a%d" % i, "p%d" % i); prev = "b%d:else" % i
    # content view: title + scroll a tile into view on the page's scroll box (Show in tab)
    # Kodex: text (an empty body is hidden), picture (None hides it), scroll to the top
    kt = G(); kt.get("gt", "KodexTitle"); kt.call("st", E_TEXT, "SetText", inp={"self": "@gt.KodexTitle", "InText": "@entry.title"})
    kt.get("gb", "KodexBody"); kt.call("sb", E_TEXT, "SetText", inp={"self": "@gb.KodexBody", "InText": "@entry.body"})
    kt.call("emp", K_TXT, "TextIsEmpty", inp={"InText": "@entry.body"})
    kt.branch("be", "@emp.ReturnValue"); kt.get("gb2", "KodexBody"); kt.call("hb", E_WIDGET, "SetVisibility", inp={"self": "@gb2.KodexBody", "InVisibility": "Collapsed"})
    kt.get("gb3", "KodexBody"); kt.call("vb", E_WIDGET, "SetVisibility", inp={"self": "@gb3.KodexBody", "InVisibility": "Visible"})
    kt.chain("entry", "st", "sb", "be", "hb"); kt.chain("be:else", "vb")
    ki = G(); ki.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.tex"}); ki.branch("b", "@iv.ReturnValue")
    ki.get("gi", "KodexImage"); ki.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.KodexImage", "Texture": "@entry.tex", "bMatchSize": "false"})
    ki.get("gx", "KodexImageBox"); ki.call("vx", E_WIDGET, "SetVisibility", inp={"self": "@gx.KodexImageBox", "InVisibility": "Visible"})
    ki.get("gx2", "KodexImageBox"); ki.call("hx", E_WIDGET, "SetVisibility", inp={"self": "@gx2.KodexImageBox", "InVisibility": "Collapsed"})
    ki.chain("entry", "b", "sb", "vx"); ki.chain("b:else", "hx")
    rh = G(); rh.get("g", "RagHint"); rh.call("t", E_TEXT, "SetText", inp={"self": "@g.RagHint", "InText": "@entry.text"}); rh.call("e", K_TXT, "TextIsEmpty", inp={"InText": "@entry.text"})
    rh.branch("b", "@e.ReturnValue"); rh.get("g2", "RagHint"); rh.call("h", E_WIDGET, "SetVisibility", inp={"self": "@g2.RagHint", "InVisibility": "Collapsed"})
    rh.get("g3", "RagHint"); rh.call("s", E_WIDGET, "SetVisibility", inp={"self": "@g3.RagHint", "InVisibility": "Visible"}); rh.chain("entry", "t", "b", "h"); rh.chain("b:else", "s")
    rt = G(); tail = ["entry"]
    for w_, pn in (("LblRagSave", "save"), ("LblRagPresets", "presets"), ("RagPresetsHint", "hint")):
        rt.get("g" + pn, w_); rt.call("s" + pn, E_TEXT, "SetText", inp={"self": "@g%s.%s" % (pn, w_), "InText": "@entry." + pn}); tail.append("s" + pn)
    rt.chain(*tail)
    grn = G(); grn.get("g", "RagNameEdit"); grn.call("t", E_EDIT, "GetText", inp={"self": "@g.RagNameEdit"}); grn.link("t.ReturnValue", "return.text")
    crn = G(); crn.get("g", "RagNameEdit"); crn.call("st", E_EDIT, "SetText", inp={"self": "@g.RagNameEdit", "InText": ""}); crn.chain("entry", "st")
    # Weapons tab: the attachments header and list only for a weapon that takes attachments
    wav = G(); wav.branch("b", "@entry.visible"); wav.get("gh", "WeaponAttachHeader"); wav.get("gl", "WeaponAttachList")
    wav.call("v1", E_WIDGET, "SetVisibility", inp={"self": "@gh.WeaponAttachHeader", "InVisibility": "Visible"}); wav.call("v2", E_WIDGET, "SetVisibility", inp={"self": "@gl.WeaponAttachList", "InVisibility": "Visible"})
    wav.get("gh2", "WeaponAttachHeader"); wav.get("gl2", "WeaponAttachList")
    wav.call("h1", E_WIDGET, "SetVisibility", inp={"self": "@gh2.WeaponAttachHeader", "InVisibility": "Collapsed"}); wav.call("h2", E_WIDGET, "SetVisibility", inp={"self": "@gl2.WeaponAttachList", "InVisibility": "Collapsed"})
    wav.chain("entry", "b", "v1", "v2"); wav.chain("b:else", "h1", "h2")
    # Inventory: the catalogue's title and list shown only with the option on
    icv = G()
    icv.get("gt", "InvCatHead"); icv.branch("b", "@entry.on")
    icv.call("v1", E_WIDGET, "SetVisibility", inp={"self": "@gt.InvCatHead", "InVisibility": "SelfHitTestInvisible"})
    icv.get("gt2", "InvCatHead"); icv.call("h1", E_WIDGET, "SetVisibility", inp={"self": "@gt2.InvCatHead", "InVisibility": "Collapsed"})
    icv.chain("entry", "b", "v1"); icv.chain("b:else", "h1")
    # Set Inv Layout, per list: shown (else collapsed - folded, another list has the full height, catalogue off) and fill
    # (share the height; else only as high as the content: an empty list shrinks to its note)
    ilo = G(); ends = ["entry"]
    for k in ("Bag", "Box", "Cat"):
        a = "Inv%sArea" % k; lk = k.lower()
        ilo.branch("bs" + k, "@entry.%sshown" % lk); ilo.get("gv" + k, a); ilo.call("vv" + k, E_WIDGET, "SetVisibility", inp={"self": "@gv%s.%s" % (k, a), "InVisibility": "SelfHitTestInvisible"})
        ilo.get("gh" + k, a); ilo.call("vh" + k, E_WIDGET, "SetVisibility", inp={"self": "@gh%s.%s" % (k, a), "InVisibility": "Collapsed"})
        ilo.get("gs" + k, a); ilo.call("sl" + k, "/Script/UMG.WidgetLayoutLibrary", "SlotAsVerticalBoxSlot", inp={"Widget": "@gs%s.%s" % (k, a)}); ilo.branch("bf" + k, "@entry.%sfill" % lk)
        ilo.call("sf" + k, "/Script/UMG.VerticalBoxSlot", "SetSize", inp={"self": "@sl%s.ReturnValue" % k, "InSize": "(SizeRule=Fill,Value=1.0)"})
        ilo.call("sa" + k, "/Script/UMG.VerticalBoxSlot", "SetSize", inp={"self": "@sl%s.ReturnValue" % k, "InSize": "(SizeRule=Automatic,Value=1.0)"})
        for e in ends: ilo.chain(e, "bs" + k)
        ilo.chain("bs" + k, "vv" + k, "bf" + k); ilo.chain("bs%s:else" % k, "vh" + k, "bf" + k); ilo.chain("bf" + k, "sf" + k); ilo.chain("bf%s:else" % k, "sa" + k)
        ends = ["sf" + k, "sa" + k]
    # Inventory: weight bar (0..1), its text, warning colour when overloaded
    iw = G(); iw.call("cl", K_MATH, "FClamp", inp={"Value": "@entry.percent", "Min": "0.0", "Max": "1.0"})
    iw.get("gb", "InvWeightBar"); iw.call("sp", U_PROGRESS, "SetPercent", inp={"self": "@gb.InvWeightBar", "InPercent": "@cl.ReturnValue"})
    iw.call("col", K_MATH, "SelectColor", inp={"A": mcol(iw, "cwn", "ColWarn"), "B": mcol(iw, "chd", "ColHead"), "bPickA": "@entry.over"})
    iw.get("gb2", "InvWeightBar"); iw.call("sf", U_PROGRESS, "SetFillColorAndOpacity", inp={"self": "@gb2.InvWeightBar", "InColor": "@col.ReturnValue"})
    iw.get("gt", "InvWeightText"); iw.call("st", E_TEXT, "SetText", inp={"self": "@gt.InvWeightText", "InText": "@entry.text"})
    iw.chain("entry", "sp", "sf", "st")
    ks = G(); ks.get("g", "KodexScroll"); ks.call("s", U_SCROLL, "ScrollToStart", inp={"self": "@g.KodexScroll"})
    ks.get("gsm", "ScrollMem"); ks.call("csm", K_ARR, "Array_Clear", inp={"TargetArray": "@gsm.ScrollMem"}); ks.chain("entry", "csm", "s")   # see Set Option Cat
    # TV: state line, hint (an empty hint is hidden)
    objt = G(); objt.get("gs", "ObjStatus"); objt.call("ss", E_TEXT, "SetText", inp={"self": "@gs.ObjStatus", "InText": "@entry.status"}); objt.chain("entry", "ss")
    tvt = G(); tvt.get("gs", "TvStatus"); tvt.call("ss", E_TEXT, "SetText", inp={"self": "@gs.TvStatus", "InText": "@entry.status"})
    tvt.get("gh", "TvHint"); tvt.call("sh", E_TEXT, "SetText", inp={"self": "@gh.TvHint", "InText": "@entry.hint"})
    tvt.call("emp", K_TXT, "TextIsEmpty", inp={"InText": "@entry.hint"}); tvt.branch("be", "@emp.ReturnValue")
    tvt.get("gh2", "TvHint"); tvt.call("hh", E_WIDGET, "SetVisibility", inp={"self": "@gh2.TvHint", "InVisibility": "Collapsed"})
    tvt.get("gh3", "TvHint"); tvt.call("vh", E_WIDGET, "SetVisibility", inp={"self": "@gh3.TvHint", "InVisibility": "Visible"})
    tvt.chain("entry", "ss", "sh", "be", "hh"); tvt.chain("be:else", "vh")
    # Navigation: the hint line (an empty hint is hidden)
    nvt = G(); nvt.get("gh", "NavHint"); nvt.call("sh", E_TEXT, "SetText", inp={"self": "@gh.NavHint", "InText": "@entry.hint"})
    nvt.call("emp", K_TXT, "TextIsEmpty", inp={"InText": "@entry.hint"}); nvt.branch("be", "@emp.ReturnValue")
    nvt.get("gh2", "NavHint"); nvt.call("hh", E_WIDGET, "SetVisibility", inp={"self": "@gh2.NavHint", "InVisibility": "Collapsed"})
    nvt.get("gh3", "NavHint"); nvt.call("vh", E_WIDGET, "SetVisibility", inp={"self": "@gh3.NavHint", "InVisibility": "Visible"})
    nvt.chain("entry", "sh", "be", "hh"); nvt.chain("be:else", "vh")
    gnm = G(); gnm.get("gm", "NavMap"); gnm.link("gm.NavMap", "return.map")
    MAP_CHECKS = (("MapOn", "mapon"), ("MapLegend", "legend"), ("MapOneStyle", "onestyle"), ("MiniOn", "minion"), ("MiniHideFree", "hidefree"), ("MiniHidePhoto", "hidephoto"), ("MiniHideRag", "hiderag"))
    # the three "hide in ..." rows: enabled and full opacity with a minimap, else disabled and dimmed
    mme = G(); mme_tail = ["entry"]
    for k in ("Free", "Photo", "Rag"): converted_only(mme, "r%s_" % k, "RowMiniHide" + k, None, mme_tail)
    chain_converted(mme, mme_tail)
    smo = G(); tl = ["entry"]   # Options > Map: checks, slider positions (0..1) and their value texts
    for k, pin in MAP_CHECKS:
        smo.get("g" + k, "Opt" + k); smo.call("c" + k, E_CHECK, "SetIsChecked", inp={"self": "@g%s.Opt%s" % (k, k), "InIsChecked": "@entry.%s" % pin}); tl.append("c" + k)
    for k, _ in MAP_SLIDERS:
        smo.get("gs" + k, "Sld" + k); smo.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@gs%s.Sld%s" % (k, k), "InValue": "@entry.%s" % k.lower()})
        smo.get("gv" + k, "Val" + k); smo.call("t" + k, E_TEXT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": "@entry.%s text" % k.lower()}); tl += ["s" + k, "t" + k]
    smo.chain(*tl)
    gmo = G()
    for k, pin in MAP_CHECKS:
        gmo.get("g" + k, "Opt" + k); gmo.call("c" + k, E_CHECK, "IsChecked", inp={"self": "@g%s.Opt%s" % (k, k)}); gmo.link("c%s.ReturnValue" % k, "return." + pin)
    for k, _ in MAP_SLIDERS:
        gmo.get("gs" + k, "Sld" + k); gmo.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@gs%s.Sld%s" % (k, k)}); gmo.link("v%s.ReturnValue" % k, "return." + k.lower())
    sfo = G(); tl = ["entry"]   # Options > Fly: checks, slider positions (0..1) and their value texts
    for k, _ in FLY_CHECKS:
        sfo.get("g" + k, "Opt" + k); sfo.call("c" + k, E_CHECK, "SetIsChecked", inp={"self": "@g%s.Opt%s" % (k, k), "InIsChecked": "@entry.%s" % k.lower()}); tl.append("c" + k)
    for k, _ in FLY_SLIDERS:
        sfo.get("gs" + k, "Sld" + k); sfo.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@gs%s.Sld%s" % (k, k), "InValue": "@entry.%s" % k.lower()})
        sfo.get("gv" + k, "Val" + k); sfo.call("t" + k, E_TEXT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": "@entry.%s text" % k.lower()}); tl += ["s" + k, "t" + k]
    sfo.chain(*tl)
    gfo = G()
    for k, _ in FLY_CHECKS:
        gfo.get("g" + k, "Opt" + k); gfo.call("c" + k, E_CHECK, "IsChecked", inp={"self": "@g%s.Opt%s" % (k, k)}); gfo.link("c%s.ReturnValue" % k, "return." + k.lower())
    for k, _ in FLY_SLIDERS:
        gfo.get("gs" + k, "Sld" + k); gfo.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@gs%s.Sld%s" % (k, k)}); gfo.link("v%s.ReturnValue" % k, "return." + k.lower())
    msh = G(); tl = ["entry"]
    for wn in ("MapHead", "NavMap", "MapLegend"):   # the legend: Map Rebuild Legend may hide it again (Options > Map)
        msh.get("g" + wn, wn); msh.branch("b" + wn, "@entry.shown")
        msh.call("v" + wn, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (wn, wn), "InVisibility": "Visible" if wn == "NavMap" else "SelfHitTestInvisible"})
        msh.call("c" + wn, E_WIDGET, "SetVisibility", inp={"self": "@g%s.%s" % (wn, wn), "InVisibility": "Collapsed"})
    msh.chain("entry", "bMapHead", "vMapHead", "bNavMap", "vNavMap", "bMapLegend", "vMapLegend"); msh.chain("bMapHead:else", "cMapHead", "bNavMap"); msh.chain("bNavMap:else", "cNavMap", "bMapLegend"); msh.chain("bMapLegend:else", "cMapLegend")
    # the map off: the button to switch it on in the middle of the map area (2026-12-02), else hidden
    msh.get("gob", "MapOffBox"); msh.call("hob", E_WIDGET, "SetVisibility", inp={"self": "@gob.MapOffBox", "InVisibility": "Collapsed"})
    msh.get("gob2", "MapOffBox"); msh.call("vob", E_WIDGET, "SetVisibility", inp={"self": "@gob2.MapOffBox", "InVisibility": "SelfHitTestInvisible"})
    msh.chain("vMapLegend", "hob"); msh.chain("cMapLegend", "vob")
    # Navigation: the flight speed slider (Show / Poll Fly Speed)
    sfs = G(); sfs.get("g", "SldFlySpeed"); sfs.call("s", E_SLIDER, "SetValue", inp={"self": "@g.SldFlySpeed", "InValue": "@entry.value"})
    sfs.get("gv", "ValFlySpeed"); sfs.call("st", E_TEXT, "SetText", inp={"self": "@gv.ValFlySpeed", "InText": "@entry.text"}); sfs.chain("entry", "s", "st")
    gfs = G(); gfs.get("g", "SldFlySpeed"); gfs.call("v", E_SLIDER, "GetValue", inp={"self": "@g.SldFlySpeed"}); gfs.link("v.ReturnValue", "return.value")
    def slider_fns(sld, val):
        """Set <x>(value, text) / Get <x>() for an Enemies slider; the label beside it comes from the Strings table (Compute Colors keeps it)."""
        s = G(); s.get("gs", sld); s.call("sv", E_SLIDER, "SetValue", inp={"self": "@gs." + sld, "InValue": "@entry.value"})
        s.get("gt", val); s.call("st", E_TEXT, "SetText", inp={"self": "@gt." + val, "InText": "@entry.text"}); s.chain("entry", "sv", "st")
        r = G(); r.get("gs", sld); r.call("gv", E_SLIDER, "GetValue", inp={"self": "@gs." + sld}); r.link("gv.ReturnValue", "return.value"); r.chain("entry", "return")
        return s, r
    secs, gecs = slider_fns("SldEnemyCount", "ValEnemyCount"); seds, geds = slider_fns("SldEnemyDist", "ValEnemyDist")
    def set_text_fn(widget):
        t = G(); t.get("g", widget); t.call("s", E_TEXT, "SetText", inp={"self": "@g." + widget, "InText": "@entry.text"}); t.chain("entry", "s"); return t
    selv = set_text_fn("EnemyLive"); sehn = set_text_fn("EnemyHint")
    elab = G(); elab.get("gc", "LblEnemyCount"); elab.call("sc", E_TEXT, "SetText", inp={"self": "@gc.LblEnemyCount", "InText": "@entry.count"})
    elab.get("gd", "LblEnemyDist"); elab.call("sd", E_TEXT, "SetText", inp={"self": "@gd.LblEnemyDist", "InText": "@entry.dist"}); elab.chain("entry", "sc", "sd")
    ct = G(); ct.get("g", "ContentTitle"); ct.call("s", E_TEXT, "SetText", inp={"self": "@g.ContentTitle", "InText": "@entry.text"}); ct.chain("entry", "s")
    si = G(); prev = "entry"
    for i, (page, box) in enumerate([("Clothes", "ListScroll"), ("Hair", "HairScroll"), ("Look", "LookScroll"), ("Manage", "ManageScroll")]):
        si.call("e%d" % i, K_MATH, "EqualEqual_NameName", inp={"A": "@entry.page", "B": page}); si.branch("b%d" % i, "@e%d.ReturnValue" % i)
        si.get("g%d" % i, box); si.call("s%d" % i, U_SCROLL, "ScrollWidgetIntoView", inp={"self": "@g%d.%s" % (i, box), "WidgetToFind": "@entry.widget", "AnimateScroll": "false", "ScrollDestination": "Center"})
        si.chain(prev, "b%d" % i, "s%d" % i); prev = "b%d:else" % i
    def fav_visible(names):
        g = G(); g.branch("b", "@entry.visible")
        for i, wn in enumerate(names):
            g.get("g%d" % i, wn); g.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
            g.get("h%d" % i, wn); g.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
        g.chain("entry", "b", "v0", "v1", "v2"); g.chain("b:else", "c0", "c1", "c2"); return g
    # Options > Move: walk / run style rows (shown with a choice: built-in styles or walk / run mods) and the hints of a paused side
    msv = G(); prev = ["entry"]
    for n, (wn, pn) in enumerate((("RowWalkStyle", "walk"), ("RowRunStyle", "run"), ("HintRunMod", "run_hint"), ("HintIdleMod", "idle_hint"))):
        msv.branch("b%d" % n, "@entry." + pn)
        msv.get("g%d" % n, wn); msv.call("v%d" % n, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (n, wn), "InVisibility": "Visible"})
        msv.get("h%d" % n, wn); msv.call("c%d" % n, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (n, wn), "InVisibility": "Collapsed"})
        for e in prev: msv.chain(e, "b%d" % n)
        msv.chain("b%d" % n, "v%d" % n); msv.chain("b%d:else" % n, "c%d" % n); prev = ["v%d" % n, "c%d" % n]
    pfv = fav_visible(["PoseFavHeader", "PoseFavList", "PoseAllHeader"]); hfv = fav_visible(["HairFavHeader", "HairFavList", "HairAllHeader"])
    pcv = G(); pcv.branch("b", "@entry.visible")
    pcv.get("g0", "PoseSubTabsBox"); pcv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.PoseSubTabsBox", "InVisibility": "Visible"})
    pcv.get("h0", "PoseSubTabsBox"); pcv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.PoseSubTabsBox", "InVisibility": "Collapsed"})
    pcv.chain("entry", "b", "v0"); pcv.chain("b:else", "c0")
    gps = G(); gps.get("g", "PoseSearch"); gps.call("t", E_EDIT, "GetText", inp={"self": "@g.PoseSearch"}); gps.link("t.ReturnValue", "return.text")
    cps = G(); cps.get("g", "PoseSearch"); cps.call("st", E_EDIT, "SetText", inp={"self": "@g.PoseSearch", "InText": ""}); cps.chain("entry", "st")
    chs = G(); chs.get("g", "HairSearch"); chs.call("st", E_EDIT, "SetText", inp={"self": "@g.HairSearch", "InText": ""}); chs.chain("entry", "st")
    ost = G(); ost.get("g", "ObjScroll"); ost.call("s", U_SCROLL, "ScrollToStart", inp={"self": "@g.ObjScroll"}); ost.chain("entry", "s")
    # Selected block: body / hint, texts, picture (None: kept), the row captions
    oss = G(); oss.branch("b", "@entry.shown")
    oss.get("gb", "ObjSelBody"); oss.call("vb", E_WIDGET, "SetVisibility", inp={"self": "@gb.ObjSelBody", "InVisibility": "Visible"}); oss.get("gh", "ObjSelHint"); oss.call("ch", E_WIDGET, "SetVisibility", inp={"self": "@gh.ObjSelHint", "InVisibility": "Collapsed"})
    oss.get("gb2", "ObjSelBody"); oss.call("cb", E_WIDGET, "SetVisibility", inp={"self": "@gb2.ObjSelBody", "InVisibility": "Collapsed"}); oss.get("gh2", "ObjSelHint"); oss.call("vh", E_WIDGET, "SetVisibility", inp={"self": "@gh2.ObjSelHint", "InVisibility": "Visible"})
    oss.get("gn", "ObjSelName"); oss.call("sn", E_TEXT, "SetText", inp={"self": "@gn.ObjSelName", "InText": "@entry.name"})
    oss.get("gs", "ObjSelState"); oss.call("ss", E_TEXT, "SetText", inp={"self": "@gs.ObjSelState", "InText": "@entry.state"})
    oss.get("gh3", "ObjSelHint"); oss.call("sh", E_TEXT, "SetText", inp={"self": "@gh3.ObjSelHint", "InText": "@entry.hint"})
    oss.get("ghd", "ObjSelHead"); oss.call("shd", E_TEXT, "SetText", inp={"self": "@ghd.ObjSelHead", "InText": "@entry.head"})
    tail_oss = ["sn", "ss", "sh", "shd"]
    for r, wn in enumerate(["ObjSelLbl0", "ObjSelLbl1", "ObjSelLbl2", "ObjFYawL", "ObjFPitchL", "ObjFRollL"]):   # row captions, then the turn fields' own
        oss.call("rg%d" % r, K_ARR, "Array_Get", inp={"TargetArray": "@entry.rows", "Index": str(r)}); oss.get("gl%d" % r, wn)
        oss.call("sl%d" % r, E_TEXT, "SetText", inp={"self": "@gl%d.%s" % (r, wn), "InText": "@rg%d.Item" % r}); tail_oss.append("sl%d" % r)
    oss.call("tv", K_SYS, "IsValid", inp={"Object": "@entry.tex"}); oss.branch("bt", "@tv.ReturnValue")
    oss.get("gi", "ObjSelImg"); oss.call("si", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.ObjSelImg", "Texture": "@entry.tex", "bMatchSize": "true"})
    # no picture ("Load" off, not taken yet): the box goes, not the last object's picture left standing
    oss.get("gib", "ObjSelImgBox"); oss.call("vis", E_WIDGET, "SetVisibility", inp={"self": "@gib.ObjSelImgBox", "InVisibility": "Visible"})
    oss.get("gib2", "ObjSelImgBox"); oss.call("col", E_WIDGET, "SetVisibility", inp={"self": "@gib2.ObjSelImgBox", "InVisibility": "Collapsed"})
    oss.chain("entry", "b", "vb", "ch", *tail_oss, "bt", "vis", "si"); oss.chain("bt:else", "col"); oss.chain("b:else", "cb", "vh", tail_oss[0])
    osf = G(); tail_osf = ["entry"]
    for i, f in enumerate(OBJ_FIELDS):
        osf.call("g%d" % i, K_ARR, "Array_Get", inp={"TargetArray": "@entry.values", "Index": str(i)}); osf.call("t%d" % i, K_TXT, "Conv_StringToText", inp={"InString": "@g%d.Item" % i})
        osf.get("w%d" % i, f); osf.call("s%d" % i, E_EDIT, "SetText", inp={"self": "@w%d.%s" % (i, f), "InText": "@t%d.ReturnValue" % i}); tail_osf.append("s%d" % i)
    osf.chain(*tail_osf)
    ogf = G(); ogf.n("mk", "make_array", count=len(OBJ_FIELDS), type="string", inp={"[%d]" % i: "@c%d.ReturnValue" % i for i in range(len(OBJ_FIELDS))})
    for i, f in enumerate(OBJ_FIELDS):
        ogf.get("w%d" % i, f); ogf.call("t%d" % i, E_EDIT, "GetText", inp={"self": "@w%d.%s" % (i, f)}); ogf.call("c%d" % i, K_TXT, "Conv_TextToString", inp={"InText": "@t%d.ReturnValue" % i})
    ogf.link("mk.Array", "return.values")
    sol = G()   # Objects › Selected › Light: fold, checks, sliders + texts, swatch, greyed rows
    sol.get("gbx", "ObjLightBox"); sol.branch("bop", "@entry.open")
    sol.call("vo", E_WIDGET, "SetVisibility", inp={"self": "@gbx.ObjLightBox", "InVisibility": "Visible"}); sol.call("vc", E_WIDGET, "SetVisibility", inp={"self": "@gbx.ObjLightBox", "InVisibility": "Collapsed"})
    sol.chain("entry", "bop", "vo"); sol.chain("bop:else", "vc"); tl = []
    for k, pin in (("ObjLightOn", "on"), ("ObjLightShadows", "shadows")):
        sol.get("g" + k, "Opt" + k); sol.call("c" + k, E_CHECK, "SetIsChecked", inp={"self": "@g%s.Opt%s" % (k, k), "InIsChecked": "@entry." + pin}); tl.append("c" + k)
    for k, pin in (("ObjLightBright", "bright"), ("ObjLightRange", "range"), ("ObjLightCone", "cone")):
        sol.get("gs" + k, "Sld" + k); sol.call("s" + k, E_SLIDER, "SetValue", inp={"self": "@gs%s.Sld%s" % (k, k), "InValue": "@entry." + pin}); tl.append("s" + k)
    sol.n("tx", "call_self", function="Set Obj Light Texts", inp={"bright text": "@entry.bright text", "range text": "@entry.range text", "cone text": "@entry.cone text"}); tl.append("tx")
    sol.get("gsw", "ObjLightSwatch"); sol.get("gsh", "OptObjLightShadows"); sol.call("stp", E_WIDGET, "SetToolTipText", inp={"self": "@gsh.OptObjLightShadows", "InToolTipText": "@entry.shadows tip"}); tl.append("stp")
    sol.call("sw", E_IMAGE, "SetColorAndOpacity", inp={"self": "@gsw.ObjLightSwatch", "InColorAndOpacity": "@entry.color"}); tl.append("sw")
    sol.get("gdt", "ObjLightDetail"); sol.call("en", E_WIDGET, "SetIsEnabled", inp={"self": "@gdt.ObjLightDetail", "bInIsEnabled": "@entry.on"}); tl.append("en")
    sol.get("grc", "RowObjLightCone"); sol.call("enc", E_WIDGET, "SetIsEnabled", inp={"self": "@grc.RowObjLightCone", "bInIsEnabled": "@entry.spot"}); tl.append("enc")
    sol.chain("vo", *tl); sol.chain("vc", tl[0])
    gol = G()
    for k, pin in (("ObjLightOn", "on"), ("ObjLightShadows", "shadows")):
        gol.get("g" + k, "Opt" + k); gol.call("c" + k, E_CHECK, "IsChecked", inp={"self": "@g%s.Opt%s" % (k, k)}); gol.link("c%s.ReturnValue" % k, "return." + pin)
    for k, pin in (("ObjLightBright", "bright"), ("ObjLightRange", "range"), ("ObjLightCone", "cone")):
        gol.get("gs" + k, "Sld" + k); gol.call("v" + k, E_SLIDER, "GetValue", inp={"self": "@gs%s.Sld%s" % (k, k)}); gol.link("v%s.ReturnValue" % k, "return." + pin)
        # the number field: "typed" once it lost focus (Enter, a click elsewhere) with a text other than the one shown; "entry" is that text
        gol.get("ge" + k, "Val" + k); gol.call("hf" + k, E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge%s.Val%s" % (k, k)}); gol.call("nf" + k, K_MATH, "Not_PreBool", inp={"A": "@hf%s.ReturnValue" % k})
        gol.get("gt" + k, "Val" + k); gol.call("tt" + k, E_EDIT, "GetText", inp={"self": "@gt%s.Val%s" % (k, k)}); gol.call("ts" + k, K_TXT, "Conv_TextToString", inp={"InText": "@tt%s.ReturnValue" % k})
        gol.get("gw" + k, "Shown" + k); gol.call("df" + k, K_STR, "NotEqual_StrStr", inp={"A": "@ts%s.ReturnValue" % k, "B": "@gw%s.Shown%s" % (k, k)})
        gol.call("ty" + k, K_MATH, "BooleanAND", inp={"A": "@df%s.ReturnValue" % k, "B": "@nf%s.ReturnValue" % k})
        gol.link("ty%s.ReturnValue" % k, "return.%s typed" % pin); gol.link("ts%s.ReturnValue" % k, "return.%s entry" % pin)
    # Set Obj Light Texts: the number fields (and what they show), each only while it is not being typed into
    solt = G(); ends = ["entry"]   # the next field follows both ends of a field's branch
    for k, pin in (("ObjLightBright", "bright"), ("ObjLightRange", "range"), ("ObjLightCone", "cone")):
        solt.get("ge" + k, "Val" + k); solt.call("hf" + k, E_WIDGET, "HasKeyboardFocus", inp={"self": "@ge%s.Val%s" % (k, k)}); solt.branch("b" + k, "@hf%s.ReturnValue" % k)
        solt.get("gv" + k, "Val" + k); solt.call("t" + k, E_EDIT, "SetText", inp={"self": "@gv%s.Val%s" % (k, k), "InText": "@entry.%s text" % pin})
        solt.call("c" + k, K_TXT, "Conv_TextToString", inp={"InText": "@entry.%s text" % pin}); solt.set("w" + k, "Shown" + k, inp={"Shown" + k: "@c%s.ReturnValue" % k})
        for e in ends: solt.chain(e, "b" + k)
        solt.chain("b%s:else" % k, "t" + k, "w" + k); ends = ["b" + k, "w" + k]
    cas = G(); cas.get("g", "ActSearch"); cas.call("st", E_EDIT, "SetText", inp={"self": "@g.ActSearch", "InText": ""}); cas.chain("entry", "st")
    cos = G(); cos.get("g", "ObjSearch"); cos.call("st", E_EDIT, "SetText", inp={"self": "@g.ObjSearch", "InText": ""}); cos.chain("entry", "st")
    wfv = G(); wfv.branch("b", "@entry.visible")
    # only the favourites block: "WeaponAllHeader" is the caption of the skin section and stays, with or without favourites
    for i, wn in enumerate(["WeaponFavHeader", "WeaponFavList"]):
        wfv.get("g%d" % i, wn); wfv.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        wfv.get("h%d" % i, wn); wfv.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
    wfv.chain("entry", "b", "v0", "v1"); wfv.chain("b:else", "c0", "c1")
    wsv = G(); wsv.branch("b", "@entry.visible")
    for i, wn in enumerate(["WeaponSoundHeader", "WeaponSoundList"]):
        wsv.get("g%d" % i, wn); wsv.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@g%d.%s" % (i, wn), "InVisibility": "Visible"})
        wsv.get("h%d" % i, wn); wsv.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@h%d.%s" % (i, wn), "InVisibility": "Collapsed"})
    wsv.chain("entry", "b", "v0", "v1"); wsv.chain("b:else", "c0", "c1")
    wcv = G(); wcv.branch("b", "@entry.visible")
    wcv.get("g0", "WeaponSubTabsBox"); wcv.call("v0", E_WIDGET, "SetVisibility", inp={"self": "@g0.WeaponSubTabsBox", "InVisibility": "Visible"})
    wcv.get("h0", "WeaponSubTabsBox"); wcv.call("c0", E_WIDGET, "SetVisibility", inp={"self": "@h0.WeaponSubTabsBox", "InVisibility": "Collapsed"})
    wcv.chain("entry", "b", "v0"); wcv.chain("b:else", "c0")
    gwse = G(); gwse.get("g", "WeaponSearch"); gwse.call("t", E_EDIT, "GetText", inp={"self": "@g.WeaponSearch"}); gwse.link("t.ReturnValue", "return.text")
    cise = G(); cise.get("g", "InvSearch"); cise.call("st", E_EDIT, "SetText", inp={"self": "@g.InvSearch", "InText": ""}); cise.chain("entry", "st")
    cwse = G(); cwse.get("g", "WeaponSearch"); cwse.call("st", E_EDIT, "SetText", inp={"self": "@g.WeaponSearch", "InText": ""}); cwse.chain("entry", "st")
    # the mouse wheel over the panel must not reach the camera: over plain background, and in a scroll box that has
    # reached its end, nothing consumes the wheel, so the notch arrived at the player controller and moved the Jodi view
    ov = G(); ov.get("obg", "Bg"); ov.call("ohov", E_WIDGET, "IsHovered", inp={"self": "@obg.Bg"})
    ov.link("ohov.ReturnValue", "return.yes")   # Bg is hovered anywhere over the panel: Slate marks the whole hover chain
    sbi = bg_image_graph("BgImgLayer", "BgScale", "BgImage", "BgTile", panel=True)
    # one-row tab bar (Options > Tabs, TabOneRow): the bar's width, and shrinking the captions until the tabs fit beside each other
    ttw = G(); ttw.get("g", "TopTabs"); ttw.call("geo", E_WIDGET, "GetCachedGeometry", inp={"self": "@g.TopTabs"}); ttw.call("ls", K_SLATE, "GetLocalSize", inp={"Geometry": "@geo.ReturnValue"})
    ttw.call("bv", K_MATH, "BreakVector2D", inp={"InVec": "@ls.ReturnValue"}); ttw.link("bv.X", "return.width"); ttw.chain("entry", "return")
    ftt = G(); ftt.set("s0", "FitDone", inp={"FitDone": "false"}); ftt.get("gt", "TopTabs"); ftt.call("ch", E_PANEL, "GetAllChildren", inp={"self": "@gt.TopTabs"}); ftt.set("sk", "FitKids", inp={"FitKids": "@ch.ReturnValue"})
    ftt.n("steps", "make_array", count=len(TOP_FIT_STEPS), type="int", inp={"[%d]" % i: str(v) for i, v in enumerate(TOP_FIT_STEPS)}); ftt.foreach("fs", "@steps.Array")
    ftt.get("gd", "FitDone"); ftt.call("nd", K_MATH, "Not_PreBool", inp={"A": "@gd.FitDone"}); ftt.branch("bnd", "@nd.ReturnValue")
    ftt.call("size", K_MATH, "Divide_IntInt", inp={"A": "@fs.Array Element", "B": "100"}); ftt.call("maxc", K_MATH, "Percent_IntInt", inp={"A": "@fs.Array Element", "B": "100"})
    ftt.get("gk1", "FitKids"); ftt.foreach("f1", "@gk1.FitKids"); ftt.cast("c1", W_TOP, "@f1.Array Element", pure=False, miss="ignore")
    ftt.call("sf", W_TOP, "Set Fit", inp={"self": "@c1.AsW_TopTab", "size": "@size.ReturnValue", "maxc": "@maxc.ReturnValue"})
    ftt.set("ss0", "FitSum", inp={"FitSum": "0.0"}); ftt.get("gk2", "FitKids"); ftt.foreach("f2", "@gk2.FitKids")
    ftt.call("pp", E_WIDGET, "ForceLayoutPrepass", inp={"self": "@f2.Array Element"}); ftt.call("ds", E_WIDGET, "GetDesiredSize", inp={"self": "@f2.Array Element"})
    ftt.call("bd", K_MATH, "BreakVector2D", inp={"InVec": "@ds.ReturnValue"}); ftt.get("gs", "FitSum"); ftt.call("a1", K_MATH, "Add_FloatFloat", inp={"A": "@gs.FitSum", "B": "@bd.X"})
    ftt.call("a2", K_MATH, "Add_FloatFloat", inp={"A": "@a1.ReturnValue", "B": str(float(sz(4) + 1))}); ftt.set("ss1", "FitSum", inp={"FitSum": "@a2.ReturnValue"})
    ftt.get("gs2", "FitSum"); ftt.call("fits", K_MATH, "LessEqual_FloatFloat", inp={"A": "@gs2.FitSum", "B": "@entry.avail"}); ftt.branch("bfit", "@fits.ReturnValue")
    ftt.set("sd", "FitDone", inp={"FitDone": "true"})
    ftt.chain("entry", "s0", "sk", "fs"); ftt.chain("fs", "bnd", "f1"); ftt.chain("f1", "c1", "sf"); ftt.chain("f1:Completed", "ss0", "f2"); ftt.chain("f2", "pp", "ss1")
    ftt.chain("f2:Completed", "bfit", "sd")
    funcs = [fn("Over Panel", outputs=[param("yes", "bool")], graph=ov, pure=True),
             clear("Clear Left", "LeftBox"), add("Add Left", "LeftBox", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Content", "ContentList"), add("Add Content Section", "ContentList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Content Links", "ContentLinks"), add("Add Content Link", "ContentLinks", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Content Title", [param("text", "text")], graph=ct), fn("Scroll Into View", [param("page", "name"), param("widget", "object:" + E_WIDGET)], graph=si),
             fn("Apply Theme", graph=at), fn("Clear Theme Swatches", graph=cts), fn("Add Theme Swatch", [param("widget", "object:" + E_WIDGET), param("column", "int")], graph=ats),
             clear("Clear TopTabs", "TopTabs"), add("Add TopTab", "TopTabs", U_WRAP, "AddChildToWrapBox"),
             *vlist_panel_fns("Ofl", "OutfitScroll", "OutfitVB", "OutfitTop", "OutfitList", "OutfitBottom"),
             clear("Clear Look Tiles", "LooksList"), add("Add Look Tile", "LooksList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Bag Worn", "BagWorn"), add("Add Bag Worn", "BagWorn", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Bag List", "BagList"), add("Add Bag Item", "BagList", U_WRAP, "AddChildToWrapBox"),
             fn("Set Page", [param("page", "name")], graph=sp), fn("Set Bag Empty", [param("visible", "bool")], graph=be),
             fn("Clear Search", graph=cs), fn("Set List Hint", [param("visible", "bool")], graph=lh), fn("Sync Check Size", graph=cs2),
             clear("Clear Bag Links", "BagLinks"), add("Add Bag Link", "BagLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Bag Worn Links", "BagWornLinks"), add("Add Bag Worn Link", "BagWornLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Search Links", "SearchLinks"), add("Add Search Link", "SearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Hair Links", "HairLinks"), add("Add Hair Link", "HairLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Hair", "HairList"), add("Add Hair", "HairList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Hair Fav", "HairFavList"), add("Add Hair Fav", "HairFavList", U_WRAP, "AddChildToWrapBox"), fn("Set Hair Fav Visible", [param("visible", "bool")], graph=hfv),
             clear("Clear Look Cats", "LookCats"), add("Add Look Cat", "LookCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Rag Kinds", "RagKinds"), add("Add Rag Kind", "RagKinds", U_WRAP, "AddChildToWrapBox"), set_hint_fn("Set Rag Kinds Title", "LblRagKinds"), clear("Clear Rag Top", "RagTop"), add("Add Rag Top", "RagTop", U_HBOX, "AddChildToHorizontalBox"), clear("Clear Rag Rows", "RagRows"), add("Add Rag Row", "RagRows", U_VBOX, "AddChildToVerticalBox"),
             fn("Set Rag Hint", [param("text", "text")], graph=rh), fn("Set Rag Texts", [param("save", "text"), param("presets", "text"), param("hint", "text")], graph=rt),
             fn("Get Rag Name", outputs=[param("text", "text")], graph=grn, pure=True), fn("Clear Rag Name", graph=crn),
             clear("Clear Rag Save Links", "RagSaveLinks"), add("Add Rag Save Link", "RagSaveLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Drawer Tabs", "DrawerTabs"), add("Add Drawer Tab", "DrawerTabs", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Rag Preset Chips", "RagPresetChips"), add("Add Rag Preset Chip", "RagPresetChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Inv Chips", "InvChips"), add("Add Inv Chip", "InvChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Inv Bag", "InvBagList"), add("Add Inv Bag", "InvBagList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Inv Box", "InvBoxList"), add("Add Inv Box", "InvBoxList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Inv Cat", "InvCatList"), add("Add Inv Cat", "InvCatList", U_VBOX, "AddChildToVerticalBox"), fn("Set Inv Catalog", [param("on", "bool")], graph=icv),
             clear("Clear Fol Bag", "FolBagList"), add("Add Fol Bag", "FolBagList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Fol Box", "FolBoxList"), add("Add Fol Box", "FolBoxList", U_VBOX, "AddChildToVerticalBox"),
             fn("Clear Fol Rows", graph=cfr), add("Add Fol Row", "FolRows", U_VBOX, "AddChildToVerticalBox"), add("Add Fol Npc Row", "FolNpcRows", U_VBOX, "AddChildToVerticalBox"),
             fn("Set Fol Sep Visible", [param("visible", "bool")], graph=fsv), set_enemy_view(), vis_fn("Set Fol Show Chips Visible", "FolShowChips"),
             clear("Clear Enemy Views", "EnemyViews"), padded_add("Add Enemy View", "EnemyViews"), fn("Clear Fol Show Chips", graph=cfs), padded_add("Add Fol Show Chip", "FolShowChips"),
             fn("Clear Fol Heads", graph=cfh), padded_add("Add Fol Bag Head", "FolBagBtns"), padded_add("Add Fol Box Head", "FolBoxBtns"),
             fn("Set Fol Layout", [param("bagshown", "bool"), param("boxshown", "bool")], graph=flo), fn("Set Fol Hint", [param("text", "text")], graph=fhi), fn("Set Fol Bag Note", [param("text", "text")], graph=fbn), fn("Set Inv Bag Note", [param("text", "text")], graph=ibn),
             fn("Clear Inv Heads", graph=cih), fn("Clear Inv Search", graph=cise), clear("Clear Inv Search Links", "InvSearchLinks"), add("Add Inv Search Link", "InvSearchLinks", U_HBOX, "AddChildToHorizontalBox"), padded_add("Add Inv Bag Head", "InvBagBtns"), padded_add("Add Inv Box Head", "InvBoxBtns"), padded_add("Add Inv Cat Head", "InvCatBtns"),
             fn("Set Inv Layout", [param(k + s, "bool") for k in ("bag", "box", "cat") for s in ("shown", "fill")], graph=ilo),
             fn("Set Inv Weight", [param("percent", "float"), param("text", "text"), param("over", "bool")], graph=iw),
             clear("Clear Kodex Cats", "KodexCats"), add("Add Kodex Cat", "KodexCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Kodex Tiles", "KodexTiles"), add("Add Kodex Tile", "KodexTiles", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Kodex Links", "KodexLinks"), add("Add Kodex Link", "KodexLinks", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Kodex Back", "KodexBack"), add("Add Kodex Back", "KodexBack", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Kodex Text", [param("title", "text"), param("body", "text")], graph=kt), fn("Set Kodex Image", [param("tex", "object:" + E_TEX2D)], graph=ki),
             fn("Kodex Scroll Top", graph=ks),
             clear("Clear Tv Links", "TvLinks"), add("Add Tv Link", "TvLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Tv List", "TvList"), add("Add Tv Row", "TvList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Tv Cats", "TvCats"), add("Add Tv Cat", "TvCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Tv Controls", "TvControls"), add("Add Tv Control", "TvControls", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Tv Text", [param("status", "text"), param("hint", "text")], graph=tvt),
             clear("Clear Nav List", "NavList"), add("Add Nav Row", "NavList", U_VBOX, "AddChildToVerticalBox"),
             fn("Set Nav Hint", [param("hint", "text")], graph=nvt),
             clear("Clear Nav Links", "NavLinks"), add("Add Nav Link", "NavLinks", U_HBOX, "AddChildToHorizontalBox"),
             *map_full_fns(clear), fn("Set Map Shown", [param("shown", "bool")], graph=msh),
             clear("Clear Map Enable", "MapEnableBtn"), add("Add Map Enable", "MapEnableBtn", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Mini Mode Opts Enabled", [param("enabled", "bool")], graph=mme), fn("Set Map Options", [param("mapon", "bool"), param("legend", "bool"), param("onestyle", "bool"), param("minion", "bool"), param("hidefree", "bool"), param("hidephoto", "bool"), param("hiderag", "bool")] + [p for k, _ in MAP_SLIDERS for p in (param(k.lower(), "float"), param(k.lower() + " text", "text"))], graph=smo),
             fn("Set Fly Options", [param(k.lower(), "bool") for k, _ in FLY_CHECKS] + [p for k, _ in FLY_SLIDERS for p in (param(k.lower(), "float"), param(k.lower() + " text", "text"))], graph=sfo), fn("Get Fly Options", outputs=[param(k.lower(), "bool") for k, _ in FLY_CHECKS] + [param(k.lower(), "float") for k, _ in FLY_SLIDERS], graph=gfo, pure=True),
             fn("Get Map Options", outputs=[param("mapon", "bool"), param("legend", "bool"), param("onestyle", "bool"), param("minion", "bool"), param("hidefree", "bool"), param("hidephoto", "bool"), param("hiderag", "bool")] + [param(k.lower(), "float") for k, _ in MAP_SLIDERS], graph=gmo, pure=True),
             clear("Clear MiniCorner Chips", "MiniCornerChips"), add("Add MiniCorner Chip", "MiniCornerChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear MiniShape Chips", "MiniShapeChips"), add("Add MiniShape Chip", "MiniShapeChips", U_WRAP, "AddChildToWrapBox"), fn("Get Nav Map", outputs=[param("map", "object:" + W_NAVMAP)], graph=gnm, pure=True),
             fn("Set Fly Speed", [param("value", "float"), param("text", "text")], graph=sfs), fn("Get Fly Speed", outputs=[param("value", "float")], graph=gfs, pure=True),
             fn("Set Enemy Count", [param("value", "float"), param("text", "text")], graph=secs), fn("Get Enemy Count", outputs=[param("value", "float")], graph=gecs, pure=True),
             fn("Set Enemy Dist", [param("value", "float"), param("text", "text")], graph=seds), fn("Get Enemy Dist", outputs=[param("value", "float")], graph=geds, pure=True),
             fn("Set Enemy Live", [param("text", "text")], graph=selv), fn("Set Enemy Hint", [param("text", "text")], graph=sehn),
             fn("Set Enemy Labels", [param("count", "text"), param("dist", "text")], graph=elab),
             clear("Clear Enemy Modes", "EnemyModes"), add("Add Enemy Mode", "EnemyModes", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Enemy Links", "EnemyLinks"), add("Add Enemy Link", "EnemyLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Enemy Kinds", "EnemyKinds"), add("Add Enemy Kind", "EnemyKinds", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Obj Links", "ObjLinks"), add("Add Obj Link", "ObjLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Obj Tiles", "ObjTiles"), add("Add Obj Tile", "ObjTiles", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Obj List", "ObjList"), add("Add Obj List", "ObjList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Obj Cats", "ObjCats"), add("Add Obj Cat", "ObjCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Obj More", "ObjMore"), add("Add Obj More", "ObjMore", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Obj Search Links", "ObjSearchLinks"), add("Add Obj Search Link", "ObjSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             fn("Clear Obj Search", graph=cos), fn("Obj Scroll Top", graph=ost),
             fn("Set Obj Light", [param("open", "bool"), param("on", "bool"), param("spot", "bool"), param("shadows", "bool"), param("shadows tip", "text"), param("bright", "float"), param("bright text", "text"),
                                  param("range", "float"), param("range text", "text"), param("cone", "float"), param("cone text", "text"), param("color", "struct:/Script/CoreUObject.LinearColor")], graph=sol),
             fn("Get Obj Light", outputs=[param("on", "bool"), param("shadows", "bool"), param("bright", "float"), param("range", "float"), param("cone", "float"),
                                          param("bright typed", "bool"), param("bright entry", "string"), param("range typed", "bool"), param("range entry", "string"),
                                          param("cone typed", "bool"), param("cone entry", "string")], graph=gol, pure=True),
             fn("Set Obj Light Texts", [param("bright text", "text"), param("range text", "text"), param("cone text", "text")], graph=solt),
             clear("Clear Obj Light Links", "ObjLightLinks"), add("Add Obj Light Link", "ObjLightLinks", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Obj Light Head", "ObjLightHead"), add("Add Obj Light Head", "ObjLightHead", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Obj Sel Links", "ObjSelLinks"), add("Add Obj Sel Link", "ObjSelLinks", U_WRAP, "AddChildToWrapBox"),
             fn("Set Obj Sel", [param("shown", "bool"), param("name", "text"), param("state", "text"), param("tex", "object:" + E_TEX2D), param("hint", "text"),
                                param("head", "text"), param("rows", "text", "array")], graph=oss),
             fn("Set Obj Fields", [param("values", "string", "array")], graph=osf), fn("Get Obj Fields", outputs=[param("values", "string", "array")], graph=ogf, pure=True),
             fn("Set Obj Text", [param("status", "text")], graph=objt),
             clear("Clear Option Cats", "OptionCats"), add("Add Option Cat", "OptionCats", U_VBOX, "AddChildToVerticalBox"), fn("Set Option Cat", [param("cat", "name")], graph=soc),
             clear("Clear Act Cats", "ActCats"), add("Add Act Cat", "ActCats", U_VBOX, "AddChildToVerticalBox"), fn("Set Act Cat", [param("cat", "name"), param("avail", "bool")], graph=sac), fn("Act Scroll Top", graph=ast), fn("Set Quick Alpha", [param("value", "float"), param("text", "text")], graph=sqa),
             fn("Clear Act Search", graph=cas), clear("Clear Act Search Links", "ActSearchLinks"), add("Add Act Search Link", "ActSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Tab Chips", "TabChips"), add("Add Tab Chip", "TabChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Tab Style Chips", "TabStyleChips"), add("Add Tab Style Chip", "TabStyleChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Tab Icon Pos Chips", "TabIconPosChips"), add("Add Tab Icon Pos Chip", "TabIconPosChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Tab Row Chips", "TabRowChips"), add("Add Tab Row Chip", "TabRowChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Tab Order Chips", "TabOrderChips"), add("Add Tab Order Chip", "TabOrderChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BgImage Chips", "BgImageChips"), add("Add BgImage Chip", "BgImageChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BgFit Chips", "BgFitChips"), add("Add BgFit Chip", "BgFitChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BgHAlign Chips", "BgHAlignChips"), add("Add BgHAlign Chip", "BgHAlignChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BgVAlign Chips", "BgVAlignChips"), add("Add BgVAlign Chip", "BgVAlignChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BtnImage Chips", "BtnImageChips"), add("Add BtnImage Chip", "BtnImageChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BgInv Chips", "BgInvChips"), add("Add BgInv Chip", "BgInvChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear BtnInv Chips", "BtnInvChips"), add("Add BtnInv Chip", "BtnInvChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear ImgThumbs Chips", "ImgThumbsChips"), add("Add ImgThumbs Chip", "ImgThumbsChips", U_WRAP, "AddChildToWrapBox"),
             thumb_filters_fn("Bg Thumb Filters", "BgImageChips"), thumb_filters_fn("Btn Thumb Filters", "BtnImageChips"),
             set_hint_fn("Set Image Hint", "LblImgHint"), fn("Set Bg Image", BG_IMAGE_PARAMS, graph=sbi), fn("Set Share Bg Image", BG_IMAGE_PARAMS, graph=bg_image_graph("ShareImgLayer", "ShareScale", "ShareImage", "ShareTile", panel=False)),
             fn("Top Tabs Width", outputs=[param("width", "float")], graph=ttw, pure=True), fn("Fit Top Tabs", [param("avail", "float")], graph=ftt),
             clear("Clear Quick Key Links", "QuickKeyLinks"), qkl, fn("Set Quick Key Hint", [param("text", "text")], graph=qkh),
             clear("Clear Quick In Wheel", "QuickInWheel"), add("Add Quick In Wheel", "QuickInWheel", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Key Binds", "KeyBinds"), add("Add Key Bind", "KeyBinds", U_VBOX, "AddChildToVerticalBox"), fn("Set Key Bind Hint", [param("text", "text")], graph=kbh), fn("Get Key Bind Hint", outputs=[param("text", "text")], graph=gkb, pure=True), fn("Set Act Hint", [param("text", "text")], graph=ah),
             *vlist_panel_fns("Qa", "ActScroll", "QuickAvailable", "QaTop", "QaWrap", "QaBottom"),
             clear("Clear Look", "LookList"), add("Add Look", "LookList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Look Rows", "LookRowList"), add("Add Look Row", "LookRowList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Look Fav", "LookFavList"), add("Add Look Fav", "LookFavList", U_WRAP, "AddChildToWrapBox"), fn("Set Look Fav Visible", [param("visible", "bool")], graph=lfv), fn("Set Look All Visible", [param("visible", "bool")], graph=lav),
             fn("Set Fav Top Option", [param("on", "bool")], graph=sft), fn("Get Fav Top Option", outputs=[param("on", "bool")], graph=gft, pure=True), fn("Set Look Filters Visible", [param("visible", "bool")], graph=lfiv), fn("Set Manage Content Space", [param("keep", "bool")], graph=mcs), fn("Set Manage Head Visible", [param("visible", "bool")], graph=mhv),
             clear("Clear Look SubTabs", "LookSubTabs"), add("Add Look SubTab", "LookSubTabs", U_WRAP, "AddChildToWrapBox"), fn("Set Look Chips Visible", [param("visible", "bool")], graph=lcv),
             clear("Clear Pose Cats", "PoseCats"), add("Add Pose Cat", "PoseCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Mod Entries", "ModEntries"), add("Add Mod Entry", "ModEntries", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Mod Figure Chips", "ModFigureChips"), add("Add Mod Figure Chip", "ModFigureChips", U_WRAP, "AddChildToWrapBox"), mod_figure_bar(),
             clear("Clear Mod Fields", "ModFieldList"), add("Add Mod Field Widget", "ModFieldList", U_VBOX, "AddChildToVerticalBox"), set_mod_hint(),
             clear("Clear Mod Pre", "ModFieldPre"), add("Add Mod Pre Widget", "ModFieldPre", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Mod Tab Chips", "ModTabChips"), add("Add Mod Tab Chip", "ModTabChips", U_WRAP, "AddChildToWrapBox"), fn("Set Mod Tabs Visible", [param("visible", "bool"), param("fixed", "bool")], graph=mtv),
             fn("Clear Mod Fixed", graph=mfc), fn("Add Mod Fixed Widget", [param("widget", "object:" + E_WIDGET)], graph=mfa),
             clear("Clear Mod Tab Chips Fixed", "ModTabChipsFixed"), add("Add Mod Tab Chip Fixed", "ModTabChipsFixed", U_WRAP, "AddChildToWrapBox"),
             fn("Set Mod Search", [param("visible", "bool"), param("hint", "text")], graph=mss), fn("Clear Mod Search", graph=msc), fn("Mod Scroll Top", graph=mst),
             clear("Clear Mod Search Links", "ModSearchLinks"), add("Add Mod Search Link", "ModSearchLinks", U_HBOX, "AddChildToHorizontalBox"), set_hint_fn("Set Mod No Hits", "ModNoHits"),
             clear("Clear Body Preset Tiles", "BodyPresetTiles"), add("Add Body Preset Tile", "BodyPresetTiles", U_WRAP, "AddChildToWrapBox"),
             set_presets_shown("Set Body Presets Shown", "BodyPresetBar", "BodyPresetBox"),
             clear("Clear Body Preset Links", "BodyPresetLinks"), add("Add Body Preset Link", "BodyPresetLinks", U_HBOX, "AddChildToHorizontalBox"), set_hint_fn("Set Body Preset Label", "BodyPresetLabel"),
             clear("Clear Mod Preset Tiles", "ModPresetTiles"), add("Add Mod Preset Tile", "ModPresetTiles", U_WRAP, "AddChildToWrapBox"), set_mod_presets_shown(),
             clear("Clear Mod Preset Links", "ModPresetLinks"), add("Add Mod Preset Link", "ModPresetLinks", U_HBOX, "AddChildToHorizontalBox"), set_hint_fn("Set Mod Preset Label", "ModPresetLabel"),
             clear("Clear Face Groups", "FaceGroups"), add("Add Face Group", "FaceGroups", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Face Links", "FaceLinks"), add("Add Face Link", "FaceLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Face Rows", "FaceRowList"), add("Add Face Row", "FaceRowList", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Face Tiles", "FaceTiles"), add("Add Face Tile", "FaceTiles", U_WRAP, "AddChildToWrapBox"), set_hint_fn("Set Face Hint", "FaceHint"),
             clear("Clear Pose", "PoseList"), add("Add Pose", "PoseList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Pose Fav", "PoseFavList"), add("Add Pose Fav", "PoseFavList", U_WRAP, "AddChildToWrapBox"), fn("Set Pose Fav Visible", [param("visible", "bool")], graph=pfv), fn("Set Move Style Rows Visible", [param("walk", "bool"), param("run", "bool"), param("run_hint", "bool"), param("idle_hint", "bool")], graph=msv),
             clear("Clear Pose SubTabs", "PoseSubTabs"), add("Add Pose SubTab", "PoseSubTabs", U_WRAP, "AddChildToWrapBox"), fn("Set Pose Chips Visible", [param("visible", "bool")], graph=pcv),
             clear("Clear Pose Links", "PoseLinks"), add("Add Pose Link", "PoseLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Pose Search Links", "PoseSearchLinks"), add("Add Pose Search Link", "PoseSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Hair Search Links", "HairSearchLinks"), add("Add Hair Search Link", "HairSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Weapon Cats", "WeaponCats"), add("Add Weapon Cat", "WeaponCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Weapon Models", "WeaponModelList"), add("Add Weapon Model", "WeaponModelList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Weapon Attach", "WeaponAttachList"), add("Add Weapon Attach", "WeaponAttachList", U_VBOX, "AddChildToVerticalBox"), fn("Set Weapon Attach Visible", [param("visible", "bool")], graph=wav),
             clear("Clear Weapon Sounds", "WeaponSoundList"), add("Add Weapon Sound", "WeaponSoundList", U_WRAP, "AddChildToWrapBox"), fn("Set Weapon Sounds Visible", [param("visible", "bool")], graph=wsv),
             clear("Clear Weapon Skins", "WeaponList"), add("Add Weapon Skin", "WeaponList", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Weapon Skin Fav", "WeaponFavList"), add("Add Weapon Skin Fav", "WeaponFavList", U_WRAP, "AddChildToWrapBox"), fn("Set Weapon Fav Visible", [param("visible", "bool")], graph=wfv),
             clear("Clear Weapon SubTabs", "WeaponSubTabs"), add("Add Weapon SubTab", "WeaponSubTabs", U_WRAP, "AddChildToWrapBox"), fn("Set Weapon Chips Visible", [param("visible", "bool")], graph=wcv),
             clear("Clear Weapon Search Links", "WeaponSearchLinks"), add("Add Weapon Search Link", "WeaponSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             fn("Get Weapon Search", outputs=[param("text", "text")], graph=gwse, pure=True), fn("Clear Weapon Search", graph=cwse),
             fn("Get Pose Search", outputs=[param("text", "text")], graph=gps, pure=True), fn("Clear Pose Search", graph=cps), fn("Clear Hair Search", graph=chs),
             fn("Get Look Only Fav", outputs=[param("yes", "bool")], graph=glf, pure=True), *obj_load_fns(), fn("Set Look Only Fav", [param("yes", "bool")], graph=slf),
             fn("Get Look Only Worn", outputs=[param("yes", "bool")], graph=glw, pure=True), fn("Set Look Only Worn", [param("yes", "bool")], graph=slw),
             fn("Get Option Values", outputs=[param(k.lower(), "float") for k, _ in OPTION_ROWS] + [param("unlimited", "bool"), param("pan", "bool"), param("nude", "bool"), param("merge", "bool"), param("mergemods", "bool"), param("chipsearch", "bool"), param("tipnoprefix", "bool"), param("tipnoids", "bool"), param("camright", "bool"), param("kodexall", "bool"), param("moveon", "bool"), param("invcatalog", "bool"), param("invautoequip", "bool"), param("slowmoon", "bool"), param("freenocollide", "bool"), param("freenolimit", "bool"), param("nonotices", "bool"), param("tvalways", "bool"), param("playwheelzoom", "bool"), param("tiltpaneloff", "bool"), param("handon", "bool"), param("handnohand", "bool"), param("officejump", "bool"), param("folrun", "bool"), param("foldirect", "bool"), param("invautostory", "bool"), param("footik", "bool"), param("footcontact", "bool"), param("clothfit", "bool"), param("drawers", "bool"), param("chips", "bool"), param("lookdamage", "bool"), param("damagepersist", "bool")], graph=gov),
             fn("Set Option Checks", [param("unlimited", "bool"), param("pan", "bool"), param("nude", "bool"), param("merge", "bool"), param("mergemods", "bool"), param("chipsearch", "bool"), param("tipnoprefix", "bool"), param("tipnoids", "bool"), param("camright", "bool"), param("kodexall", "bool"), param("moveon", "bool"), param("invcatalog", "bool"), param("invautoequip", "bool"), param("slowmoon", "bool"), param("freenocollide", "bool"), param("freenolimit", "bool"), param("nonotices", "bool"), param("tvalways", "bool"), param("playwheelzoom", "bool"), param("tiltpaneloff", "bool"), param("handon", "bool"), param("handnohand", "bool"), param("officejump", "bool"), param("folrun", "bool"), param("foldirect", "bool"), param("invautostory", "bool"), param("footik", "bool"), param("footcontact", "bool"), param("clothfit", "bool"), param("drawers", "bool"), param("chips", "bool"), param("lookdamage", "bool"), param("damagepersist", "bool")], graph=su), fn("Set Left Free", [param("fraction", "float")], graph=la), fn("Set Cam Mode", [param("on", "bool")], graph=scm), fn("Set Palette Lock", [param("on", "bool")], graph=spl),
             clear("Clear Layout Chips", "LayoutChips"), add("Add Layout Chip", "LayoutChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Unowned Chips", "UnownedChips"), add("Add Unowned Chip", "UnownedChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Conflict Rows", "ConflictRows"), add("Add Conflict Row", "ConflictRows", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Conflict Links", "ConflictLinks"), add("Add Conflict Link", "ConflictLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Multi Slot Chips", "MultiSlotChips"), add("Add Multi Slot Chip", "MultiSlotChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Move Links", "MoveLinks"), add("Add Move Link", "MoveLinks", U_HBOX, "AddChildToHorizontalBox"), clear("Clear Hand Links", "HandLinks"), add("Add Hand Link", "HandLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Walk Style Chips", "WalkStyleChips"), add("Add Walk Style Chip", "WalkStyleChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Run Style Chips", "RunStyleChips"), add("Add Run Style Chip", "RunStyleChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Idle Style Chips", "IdleStyleChips"), add("Add Idle Style Chip", "IdleStyleChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Body Chips", "BodyChips"), add("Add Body Chip", "BodyChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Lang Chips", "LangChips"), add("Add Lang Chip", "LangChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Key Chips", "KeyChips"), add("Add Key Chip", "KeyChips", U_WRAP, "AddChildToWrapBox"),
             fn("Set Strings", [param(p, "text") for p, _ in PANEL_TEXTS], graph=sst), fn("Init Buttons", graph=ib), fn("Update Light Menu", [param("on", "bool"), param("color", S_LINCOLOR), param("power", "float"), param("open", "bool"), param("keep", "bool")], graph=ulm), fn("Get Light Slider", outputs=[param("value", "float")], graph=glsv, pure=True),
             clear("Clear Status", "StatusLinks"), add("Add Status", "StatusLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Status Left", "StatusLeft"), add("Add Status Left", "StatusLeft", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Status Right", "StatusRight"), add("Add Status Right", "StatusRight", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Option Values", [param(k.lower(), "float") for k, _ in OPTION_ROWS] + [param(k.lower() + " text", "text") for k, _ in OPTION_ROWS], graph=sov),
             fn("Set Scroll Mult", [param("mult", "float")], graph=sm), *scroll_keep_fns(),
             fn("Set SubTabs Height", [param("height", "float")], graph=sth),
             fn("Get Body Values", outputs=[param("breast", "float"), param("waist", "float")], graph=gb),
             fn("Set Body Values", [param("breast", "float"), param("waist", "float")], graph=sb),
             fn("Get Body Scales", outputs=[param(key.lower(), "float") for _, key in SCALE_ROWS], graph=gsc),
             fn("Set Body Scales", [param(key.lower(), "float") for _, key in SCALE_ROWS], graph=ssc),
             fn("Set Body Scales Enabled", [param("enabled", "bool")], graph=esc), fn("Set Foot IK Enabled", [param("enabled", "bool")], graph=efk),
             *vlist_panel_fns("Clo", "ListScroll", "ListVB", "CloTop", "List", "CloBottom"),
             fn("Set Fav Visible", [param("visible", "bool")], graph=fv2), fn("OnMouseButtonDown", override=True, graph=pm), fn("OnMouseMove", override=True, graph=mm), fn("OnMouseButtonUp", override=True, graph=mu), fn("OnMouseWheel", override=True, graph=mw),

             clear("Clear SubTabs", "SubTabs"), add("Add SubTab", "SubTabs", U_WRAP, "AddChildToWrapBox"),
             vis_fn("Set Mat Pick Visible", "MatPickBar"), set_hint_fn("Set Mat Pick Title", "MatPickTitle"),
             clear("Clear Mat Pick Chips", "MatPickChips"), add("Add Mat Pick Chip", "MatPickChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Mat Pick Links", "MatPickLinks"), add("Add Mat Pick Link", "MatPickLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Mat Pick Sheer", "MatPickSheer"), add("Add Mat Pick Sheer", "MatPickSheer", U_VBOX, "AddChildToVerticalBox"),
             fn("Get Search", outputs=[param("text", "text")], graph=gs, pure=True),
             fn("Get Chip Search", outputs=[param("text", "text")], graph=gcse, pure=True), fn("Clear Chip Search", graph=ccse),
             fn("Set Chip Search Visible", [param("visible", "bool")], graph=csv_), fn("Set Drawer Bar Visible", [param("visible", "bool")], graph=dbv), fn("Set SubTabs Visible", [param("visible", "bool")], graph=stv), fn("Set Chip Opts Enabled", [param("enabled", "bool")], graph=coe),
             fn("Get Look Chip Search", outputs=[param("text", "text")], graph=glcs, pure=True), fn("Clear Look Chip Search", graph=clcs),
             fn("Set Look Chip Search Visible", [param("visible", "bool")], graph=lcsv),
             fn("Set Manage Chips Visible", [param("chips", "bool"), param("search", "bool")], graph=mcv), fn("Clear Manage Chip Search", graph=cmcs),
             clear("Clear Manage Chips", "ManageChips"), add("Add Manage Chip", "ManageChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Manage Chip Search Links", "ManageChipSearchLinks"), add("Add Manage Chip Search Link", "ManageChipSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Look Chip Search Links", "LookChipSearchLinks"), add("Add Look Chip Search Link", "LookChipSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             clear("Clear Chip Search Links", "ChipSearchLinks"), add("Add Chip Search Link", "ChipSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             fn("Get Only Owned", outputs=[param("yes", "bool")], graph=go, pure=True),
             fn("Get Only Fav", outputs=[param("yes", "bool")], graph=gf, pure=True),
             fn("Get Only Vanilla", outputs=[param("yes", "bool")], graph=gv, pure=True),
             fn("Get Only Worn", outputs=[param("yes", "bool")], graph=gw, pure=True),
             clear("Clear Manage Cats", "ManageCats"), add("Add Manage Cat", "ManageCats", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Manage Rows", "ManageRows"), add("Add Manage Row", "ManageRows", U_VBOX, "AddChildToVerticalBox"),
             clear("Clear Hair Swatches", "HairSwatches"), add("Add Hair Swatch", "HairSwatches", U_WRAP, "AddChildToWrapBox"),
             fn("Get Manage Search", outputs=[param("text", "text")], graph=gms, pure=True), fn("Get Theme Name", outputs=[param("text", "text")], graph=gtn, pure=True), fn("Clear Theme Name", graph=ctn),
             clear("Clear Theme Presets", "ThemePresetChips"), add("Add Theme Preset", "ThemePresetChips", U_WRAP, "AddChildToWrapBox"),
             clear("Clear Theme Save Links", "ThemeSaveLinks"), add("Add Theme Save Link", "ThemeSaveLinks", U_HBOX, "AddChildToHorizontalBox"), fn("Get Only Mods", outputs=[param("yes", "bool")], graph=gom, pure=True),
             fn("Set Only Mods", [param("on", "bool")], graph=som), fn("Get Case Sens", outputs=[param("yes", "bool")], graph=gcs, pure=True), fn("Set Case Sens", [param("on", "bool")], graph=scs), fn("Set Hair Swatches Visible", [param("visible", "bool")], graph=shs), fn("Set Only Mods Visible", [param("visible", "bool")], graph=somv),
             fn("Clear Manage Search", graph=cms), fn("Set Manage Search", [param("text", "text")], graph=sms),
             fn("Get Look Search", outputs=[param("text", "text")], graph=gls, pure=True), fn("Clear Look Search", graph=cls_), clear("Clear Look Search Links", "LookSearchLinks"), add("Add Look Search Link", "LookSearchLinks", U_HBOX, "AddChildToHorizontalBox"), clear("Clear Manage Search Links", "ManageSearchLinks"), add("Add Manage Search Link", "ManageSearchLinks", U_HBOX, "AddChildToHorizontalBox"),
             fn("Set Filter Toggles", [param("owned", "bool"), param("fav", "bool"), param("vanilla", "bool"), param("worn", "bool")], graph=ft),
             fn("OnKeyDown", override=True, graph=kd), fn("OnKeyUp", override=True, graph=ku), fn("OnPreviewKeyDown", override=True, graph=pk),
             fn("OnPreviewMouseButtonDown", override=True, graph=pvm), fn("OnMouseButtonDoubleClick", override=True, graph=pdc)] + share_fns(clear, add)
    tree["children"].append(map_full_layer())   # the fullscreen map: over the panel (ZOrder 45), under the share window
    tree["children"].append(share_layer())   # last child: over everything of the panel
    return blueprint(W_PANEL, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)] + [var("ShownObjLight" + k, "string") for k in OBJ_LIGHT_NUMS] + [   # text each light number field shows
                                                       var("ScrollMem", "float", "array"), var("ShownOptCat", "name"), var("ShownActCat", "name"), var("TmpKnown", "bool"), var("CheckSize", "float"), var("FitDone", "bool"), var("FitSum", "float"),
                                                       var("FitKids", "object:" + E_WIDGET, "array"), var("BgImgOn", "bool"), var("TileBrush", "struct:/Script/SlateCore.SlateBrush"), var("FullOn", "bool")], functions=funcs, widget_tree=tree,
                     defaults={"bIsFocusable": "true"})


# ---------------- W_QuickRow (Options › Quick menu: one item; mode 0 = in the wheel with ↑ ↓ ✕ links, 1 = available with a check
# box - a click toggles it, 2 = group heading) ----------------
W_QROW = M + "/W_QuickRow"


def w_quick_row():
    tree = w(E_BORDER, "Bg", props={"BrushColor": "(R=1,G=1,B=1,A=0)", "Padding": "(Left=%d,Top=%d,Right=%d,Bottom=%d)" % (sz(6), sz(3), sz(6), sz(3)),
                                    "VerticalAlignment": "VAlign_Center"}, children=[   # one or two lines: centred in the fixed row height
        w(U_HBOX, "Row", children=[
            sizebox("CheckBox", 20, 20, [w(U_OVERLAY, "CheckOv", children=[   # check box layers like check_layers(); the tick shows when checked
                layer_image("CheckUnder", T_CHECK_FILL, COL_CHIP_FRAME), layer_image("CheckFill", T_CHECK_INNER, COL_CHIP), layer_image("Check", T_CHECK_ON, "(R=1,G=1,B=1,A=1)")])], slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
            sizebox("IconBox", 32, 32, [w(U_SCALE, "IconScale", props={"Stretch": "ScaleToFit"}, children=[w(E_IMAGE, "Icon")])],
                    slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=0,Top=0,Right=%d,Bottom=0)" % sz(8)}),
            text("Label", "", 13, wrap=True, break_all=True, slot={"Size": "(SizeRule=Fill,Value=1)", "VerticalAlignment": "VAlign_Center"}),   # two lines in a third of the row, also without spaces
            w(U_HBOX, "Links", slot={"VerticalAlignment": "VAlign_Center", "Padding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(12)})])])
    tree = w(U_SIZE, "Box", props={"Clipping": "ClipToBounds"}, children=[tree])   # Set Tile Size: a third of the row in the "Available" list
    g = G(); tail = ["entry"]
    g.set("si", "Item", inp={"Item": "@entry.item"}); g.set("sm", "Mode", inp={"Mode": "@entry.mode"}); tail += ["si", "sm"]
    g.get("gl", "Label"); g.call("st", E_TEXT, "SetText", inp={"self": "@gl.Label", "InText": "@entry.caption"}); tail.append("st")
    g.call("m1", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": "1"})
    g.branch("bc", "@m1.ReturnValue"); tail.append("bc")
    g.call("ct", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.0", "bPickA": "@entry.checked"})
    g.get("gc", "Check"); g.call("sb", E_WIDGET, "SetRenderOpacity", inp={"self": "@gc.Check", "InOpacity": "@ct.ReturnValue"})
    g.get("gcb", "CheckBox"); g.call("hc", E_WIDGET, "SetVisibility", inp={"self": "@gcb.CheckBox", "InVisibility": "Collapsed"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.branch("bi", "@iv.ReturnValue")
    g.get("gi", "Icon"); g.call("sbi", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "true"})
    g.call("hd", K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": "2"}); g.branch("bhd", "@hd.ReturnValue")   # no icon: keep its space so the names line up; headings take none
    g.get("gib", "IconBox"); g.call("hi", E_WIDGET, "SetVisibility", inp={"self": "@gib.IconBox", "InVisibility": "Collapsed"})
    g.get("gib4", "IconBox"); g.call("hh", E_WIDGET, "SetVisibility", inp={"self": "@gib4.IconBox", "InVisibility": "Hidden"})
    g.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.45", "bPickA": "@entry.valid"})
    g.get("gl2", "Label"); g.call("so", E_WIDGET, "SetRenderOpacity", inp={"self": "@gl2.Label", "InOpacity": "@op.ReturnValue"})
    # pooled by the "Available" list: what one item hides, the next one shows again (else icons stayed hidden, game test 2026-10-06)
    g.get("gcb2", "CheckBox"); g.call("vc", E_WIDGET, "SetVisibility", inp={"self": "@gcb2.CheckBox", "InVisibility": "Visible"})
    g.get("gib2", "IconBox"); g.call("vi", E_WIDGET, "SetVisibility", inp={"self": "@gib2.IconBox", "InVisibility": "Visible"})
    g.chain(*tail); g.chain("bc", "vc", "sb", "bi"); g.chain("bc:else", "hc", "bi"); g.chain("bi", "vi", "sbi", "so"); g.chain("bi:else", "bhd", "hi", "so"); g.chain("bhd:else", "hh", "so")
    g.n("cc", "call_self", function="Compute Colors"); g.chain("so", "sbg", "cc")
    # zebra stripe like the slot conflicts: tinted rows a light white, headings never
    g.call("tbc", K_MATH, "SelectColor", inp={"A": mcol(g, "car", "ColArea"), "B": COL_NONE, "bPickA": "@entry.tinted"})
    g.get("gbg", "Bg"); g.call("sbg", E_BORDER, "SetBrushColor", inp={"self": "@gbg.Bg", "InBrushColor": "@tbc.ReturnValue"})
    init = fn("Init", [param("item", "string"), param("caption", "text"), param("icon", "object:" + E_TEX2D), param("mode", "int"), param("checked", "bool"), param("valid", "bool"),
                       param("tinted", "bool")], graph=g)
    a = G(); a.get("g", "Links"); a.call("a", U_HBOX, "AddChildToHorizontalBox", inp={"self": "@g.Links", "Content": "@entry.widget"})
    a.call("ss", "/Script/UMG.HorizontalBoxSlot", "SetPadding", inp={"self": "@a.ReturnValue", "InPadding": "(Left=%d,Top=0,Right=0,Bottom=0)" % sz(10)}); a.chain("entry", "a", "ss")
    c = G(); tail = ["entry"]; c.get("gmo", "Mode"); c.call("isg", K_MATH, "EqualEqual_IntInt", inp={"A": "@gmo.Mode", "B": "2"})
    c.call("col", K_MATH, "SelectColor", inp={"A": mcol(c, "ch", "ColHead"), "B": mcol(c, "ct", "ColText"), "bPickA": "@isg.ReturnValue"})
    text_color(c, "tl", "Label", "@col.ReturnValue", tail)
    for wn, col in (("CheckUnder", "ColChipFrame"), ("CheckFill", "ColChip"), ("Check", "ColCheck")):
        c.get("gl" + wn, wn); c.call("sl" + wn, E_IMAGE, "SetColorAndOpacity", inp={"self": "@gl%s.%s" % (wn, wn), "InColorAndOpacity": mcol(c, "cl" + wn, col)}); tail.append("sl" + wn)
    c.chain(*tail)
    # a left click on an available row toggles it, a right click waits for a key for it (own keys); rows of the wheel list and headings ignore clicks
    md = G(); md.get("gmo", "Mode"); md.call("is1", K_MATH, "EqualEqual_IntInt", inp={"A": "@gmo.Mode", "B": "1"}); md.branch("b", "@is1.ReturnValue")
    md.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"}); md.call("isr", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "RightMouseButton"}); md.branch("br", "@isr.ReturnValue")
    md.get("gm", "Manager"); md.get("gi", "Item"); md.call("t", MGR, "Quick Toggle", inp={"self": "@gm.Manager", "item": "@gi.Item"})
    md.get("gm2", "Manager"); md.get("gi2", "Item"); md.call("kb", MGR, "Bind Begin", inp={"self": "@gm2.Manager", "item": "@gi2.Item"})
    md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.n("r2", "return_new"); md.call("u", K_WBL, "Unhandled"); md.link("u.ReturnValue", "r2.ReturnValue")
    md.chain("entry", "b", "br", "kb", "return"); md.chain("br:else", "t", "return"); md.chain("b:else", "r2")
    return blueprint(W_QROW, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Item", "string"), var("Mode", "int")],
                     functions=[fn("Set Tile Size", [param("width", "float"), param("height", "float")], graph=tile_size_graph()), init, fn("Add Link", [param("widget", "object:" + E_WIDGET)], graph=a), compute_fn(c), fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree, defaults=HAND)


# ---------------- Quick menu wheel (internal design notes) ----------------
# W_QuickWheel: full screen, the wheel centred; one W_QuickSector per item (each the full wheel size: the sector material picks
# its own wedge), the item name in the dark centre. Mouse move -> Manager.Quick Hover, the quick key's release / a left click ->
# Quick Release, Esc -> Quick Cancel.
W_QUICK = M + "/W_QuickWheel"; W_QSECTOR = M + "/W_QuickSector"
M_QSECTOR = M + "/Mat/M_QuickSector"
MID = "/Script/Engine.MaterialInstanceDynamic"
QUICK_SIZE = 560                 # wheel diameter (units, x SC)
QUICK_INNER = 0.36               # dead zone / centre radius share (= the material's Inner, manager QUICK_INNER)
QUICK_LABEL_R = (1 + QUICK_INNER) / 2   # labels sit halfway across the ring
QUICK_TEXT_MAX = 12              # up to this many sectors a name under the icon; more: icon only
QUICK_ICON = 56                  # icon size with names (units)
QUICK_ICON_MIN = 22
QSEC_BRUSH = "(ResourceObject=Material'%s.M_QuickSector',ImageSize=(X=%d,Y=%d),DrawAs=Image)" % (M_QSECTOR, sz(QUICK_SIZE), sz(QUICK_SIZE))
FILL_OV = {"HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}


def w_quick_sector():
    R = sz(QUICK_SIZE) / 2.0; RL = R * QUICK_LABEL_R
    tree = sizebox("Box", QUICK_SIZE, QUICK_SIZE, [w(U_OVERLAY, "Ov", children=[
        w(E_IMAGE, "Seg", props={"Brush": QSEC_BRUSH, "Visibility": "HitTestInvisible"}, slot=FILL_OV),
        w(U_CANVAS, "Cv", props={"Visibility": "HitTestInvisible"}, slot=FILL_OV, children=[
            w(U_VBOX, "Lbl", slot={"LayoutData": "(Anchors=(Minimum=(X=0,Y=0),Maximum=(X=0,Y=0)),Offsets=(Left=0,Top=0,Right=0,Bottom=0),Alignment=(X=0.5,Y=0.5))", "bAutoSize": True}, children=[
                sizebox("IconBox", QUICK_ICON, QUICK_ICON, [w(U_SCALE, "IconScale", props={"Stretch": "ScaleToFit"}, children=[w(E_IMAGE, "Icon")])], slot={"HorizontalAlignment": "HAlign_Center"}),
                text("Name", "", 12, center=True, slot={"HorizontalAlignment": "HAlign_Center", "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(2)})])])])])
    g = G(); tail = ["entry"]
    g.set("sv", "Valid", inp={"Valid": "@entry.valid"}); tail.append("sv")
    g.get("gs", "Seg"); g.call("dm", E_IMAGE, "GetDynamicMaterial", inp={"self": "@gs.Seg"}); g.set("sm", "Mid", inp={"Mid": "@dm.ReturnValue"}); tail += ["dm", "sm"]
    g.call("cf", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.count"}); g.call("if", K_MATH, "Conv_IntToFloat", inp={"InInt": "@entry.index"})
    g.get("gm1", "Mid"); g.call("pc", MID, "SetScalarParameterValue", inp={"self": "@gm1.Mid", "ParameterName": "Count", "Value": "@cf.ReturnValue"}); tail.append("pc")
    g.get("gm2", "Mid"); g.call("pi", MID, "SetScalarParameterValue", inp={"self": "@gm2.Mid", "ParameterName": "Index", "Value": "@if.ReturnValue"}); tail.append("pi")
    g.n("mk", "call_self", function="Set Marked", inp={"on": "false"}); tail.append("mk")
    # label position: sector centre angle, clockwise from the top
    g.call("c1", K_MATH, "Max", inp={"A": "@entry.count", "B": "1"}); g.call("c1f", K_MATH, "Conv_IntToFloat", inp={"InInt": "@c1.ReturnValue"})
    g.call("st", K_MATH, "Divide_FloatFloat", inp={"A": "360.0", "B": "@c1f.ReturnValue"}); g.call("ang", K_MATH, "Multiply_FloatFloat", inp={"A": "@if.ReturnValue", "B": "@st.ReturnValue"})
    g.call("sn", K_MATH, "DegSin", inp={"A": "@ang.ReturnValue"}); g.call("cs", K_MATH, "DegCos", inp={"A": "@ang.ReturnValue"})
    g.call("x1", K_MATH, "Multiply_FloatFloat", inp={"A": "@sn.ReturnValue", "B": str(RL)}); g.call("x", K_MATH, "Add_FloatFloat", inp={"A": "@x1.ReturnValue", "B": str(R)})
    g.call("y1", K_MATH, "Multiply_FloatFloat", inp={"A": "@cs.ReturnValue", "B": str(RL)}); g.call("y", K_MATH, "Subtract_FloatFloat", inp={"A": str(R), "B": "@y1.ReturnValue"})
    g.call("pos", K_MATH, "MakeVector2D", inp={"X": "@x.ReturnValue", "Y": "@y.ReturnValue"})
    g.get("gl", "Lbl"); g.call("sl", "/Script/UMG.WidgetLayoutLibrary", "SlotAsCanvasSlot", inp={"Widget": "@gl.Lbl"})
    g.call("sp", "/Script/UMG.CanvasPanelSlot", "SetPosition", inp={"self": "@sl.ReturnValue", "InPosition": "@pos.ReturnValue"}); tail.append("sp")
    # icon size: with names fixed, else 55 % of the arc at the label radius, QUICK_ICON_MIN..QUICK_ICON
    g.call("few", K_MATH, "LessEqual_IntInt", inp={"A": "@entry.count", "B": str(QUICK_TEXT_MAX)})
    g.call("arc", K_MATH, "Divide_FloatFloat", inp={"A": str(2 * 3.14159265 * RL * 0.55), "B": "@c1f.ReturnValue"})
    g.call("acl", K_MATH, "FClamp", inp={"Value": "@arc.ReturnValue", "Min": str(float(sz(QUICK_ICON_MIN))), "Max": str(float(sz(QUICK_ICON)))})
    g.call("isz", K_MATH, "SelectFloat", inp={"A": str(float(sz(QUICK_ICON))), "B": "@acl.ReturnValue", "bPickA": "@few.ReturnValue"})
    g.call("iv", K_SYS, "IsValid", inp={"Object": "@entry.icon"}); g.branch("bi", "@iv.ReturnValue"); tail.append("bi")
    g.get("gi", "Icon"); g.call("sb", E_IMAGE, "SetBrushFromTexture", inp={"self": "@gi.Icon", "Texture": "@entry.icon", "bMatchSize": "true"})
    g.get("gib", "IconBox"); g.call("sw", U_SIZE, "SetWidthOverride", inp={"self": "@gib.IconBox", "InWidthOverride": "@isz.ReturnValue"})
    g.get("gib2", "IconBox"); g.call("sh", U_SIZE, "SetHeightOverride", inp={"self": "@gib2.IconBox", "InHeightOverride": "@isz.ReturnValue"})
    g.get("gib3", "IconBox"); g.call("ic", E_WIDGET, "SetVisibility", inp={"self": "@gib3.IconBox", "InVisibility": "Collapsed"})
    # name: up to QUICK_TEXT_MAX sectors, cut to 14 characters + ".." (the centre shows the whole name)
    g.call("t2s", K_TXT, "Conv_TextToString", inp={"InText": "@entry.caption"}); g.call("ln", K_STR, "Len", inp={"S": "@t2s.ReturnValue"})
    g.call("lg", K_MATH, "Greater_IntInt", inp={"A": "@ln.ReturnValue", "B": "16"}); g.call("lf", K_STR, "Left", inp={"SourceString": "@t2s.ReturnValue", "Count": "14"})
    g.call("ld", K_STR, "Concat_StrStr", inp={"A": "@lf.ReturnValue", "B": ".."}); g.call("ls", K_MATH, "SelectString", inp={"A": "@ld.ReturnValue", "B": "@t2s.ReturnValue", "bPickA": "@lg.ReturnValue"})
    # icons only (more than QUICK_TEXT_MAX) and no icon: the initials of the name's words instead (at most 3, upper case)
    g.call("wd", K_STR, "ParseIntoArray", inp={"SourceString": "@t2s.ReturnValue", "Delimiter": " ", "CullEmptyStrings": "true"}); g.set("swd", "Words", inp={"Words": "@wd.ReturnValue"})
    g.set("si0", "Initials", inp={"Initials": ""}); g.get("gwd", "Words"); g.foreach("fw", "@gwd.Words")
    g.call("w1", K_STR, "Left", inp={"SourceString": "@fw.Array Element", "Count": "1"}); g.call("wu", K_STR, "ToUpper", inp={"SourceString": "@w1.ReturnValue"})
    g.get("gin", "Initials"); g.call("wc", K_STR, "Concat_StrStr", inp={"A": "@gin.Initials", "B": "@wu.ReturnValue"}); g.call("w3", K_STR, "Left", inp={"SourceString": "@wc.ReturnValue", "Count": "3"})
    g.set("si1", "Initials", inp={"Initials": "@w3.ReturnValue"}); g.chain("fw", "si1")
    g.get("gin2", "Initials"); g.call("tsel", K_MATH, "SelectString", inp={"A": "@ls.ReturnValue", "B": "@gin2.Initials", "bPickA": "@few.ReturnValue"})
    g.call("lt", K_TXT, "Conv_StringToText", inp={"InString": "@tsel.ReturnValue"})
    g.get("gn", "Name"); g.call("stx", E_TEXT, "SetText", inp={"self": "@gn.Name", "InText": "@lt.ReturnValue"})
    g.call("noi", K_MATH, "Not_PreBool", inp={"A": "@iv.ReturnValue"}); g.call("shw", K_MATH, "BooleanOR", inp={"A": "@few.ReturnValue", "B": "@noi.ReturnValue"})
    g.branch("bf", "@shw.ReturnValue")   # the name line: with names, or as initials when there is no icon
    g.get("gn2", "Name"); g.call("nh", E_WIDGET, "SetVisibility", inp={"self": "@gn2.Name", "InVisibility": "Collapsed"})
    g.call("op", K_MATH, "SelectFloat", inp={"A": "1.0", "B": "0.4", "bPickA": "@entry.valid"})
    g.get("gl2", "Lbl"); g.call("so", E_WIDGET, "SetRenderOpacity", inp={"self": "@gl2.Lbl", "InOpacity": "@op.ReturnValue"})
    tc = []; text_color(g, "tcn", "Name", mcol(g, "ctx", "ColText"), tc)
    g.chain(*tail); g.chain("bi", "sb", "sw", "sh", "swd"); g.chain("bi:else", "ic", "swd"); g.chain("swd", "si0", "fw"); g.chain("fw:Completed", "stx"); g.chain("stx", "bf", "so"); g.chain("bf:else", "nh", "so"); g.chain("so", *tc)
    init = fn("Init", [param("index", "int"), param("count", "int"), param("caption", "text"), param("icon", "object:" + E_TEX2D), param("valid", "bool")], graph=g)
    m = G(); m.call("c", K_MATH, "SelectColor", inp={"A": mcol(m, "ca", "ColAccent"), "B": mcol(m, "cb", "ColMenuBg"), "bPickA": "@entry.on"})
    # the fill takes the quick menu opacity (Options › Quick menu; follows the panel background until set) - only the fill: icon and
    # name are widgets of their own and stay opaque
    m.get("gqm", "Manager"); m.call("qa", MGR, "Quick Alpha", inp={"self": "@gqm.Manager"}); m.call("bc", K_MATH, "BreakColor", inp={"InColor": "@c.ReturnValue"})
    m.call("mc", K_MATH, "MakeColor", inp={"R": "@bc.R", "G": "@bc.G", "B": "@bc.B", "A": "@qa.alpha"})
    m.get("gm", "Mid"); m.call("sv", MID, "SetVectorParameterValue", inp={"self": "@gm.Mid", "ParameterName": "Color", "Value": "@mc.ReturnValue"}); m.chain("entry", "sv")
    marked = fn("Set Marked", [param("on", "bool")], graph=m)
    return blueprint(W_QSECTOR, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Mid", "object:" + MID), var("Valid", "bool"), var("Words", "string", "array"), var("Initials", "string")],
                     functions=[init, marked], widget_tree=tree)


def w_quick_wheel():
    S = sz(QUICK_SIZE); C = QUICK_SIZE * QUICK_INNER * 0.97   # QUICK_INNER is a share of the radius: diameter = size x inner
    # Root hit-testable over the whole screen: panels default to SelfHitTestInvisible, so only the centre image got OnMouseMove
    # and the marking stuck over the sectors; the angle counts everywhere, also outside the ring
    tree = w(U_CANVAS, "Root", props={"Visibility": "Visible"}, children=[
        w(U_SIZE, "Wheel", props={"bOverride_WidthOverride": True, "WidthOverride": S, "bOverride_HeightOverride": True, "HeightOverride": S},
          slot={"LayoutData": "(Anchors=(Minimum=(X=0.5,Y=0.5),Maximum=(X=0.5,Y=0.5)),Offsets=(Left=0,Top=0,Right=%d,Bottom=%d),Alignment=(X=0.5,Y=0.5))" % (S, S)}, children=[
            w(U_OVERLAY, "WheelOv", children=[
                w(U_OVERLAY, "Sectors", slot=FILL_OV),
                sizebox("CenterBox", C, C, [w(U_OVERLAY, "CenterOv", children=[
                    w(E_IMAGE, "CenterBg", props={"Brush": QSEC_BRUSH}, slot=FILL_OV),
                    sizebox("CenterTextBox", C * 0.8, None, [text("CenterText", "", 13, wrap=True, center=True, break_all=True)], slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"})])],
                        slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center"})])])])
    # Init Center: the centre disc (the sector material with one sector, no hole) in a darker menu colour
    ic = G(); tail = ["entry"]
    ic.get("gc", "CenterBg"); ic.call("dm", E_IMAGE, "GetDynamicMaterial", inp={"self": "@gc.CenterBg"}); tail.append("dm")
    for i, (pn, v) in enumerate((("Count", "1.0"), ("Index", "0.0"), ("Inner", "0.0"), ("Gap", "0.0"))):
        ic.call("sp%d" % i, MID, "SetScalarParameterValue", inp={"self": "@dm.ReturnValue", "ParameterName": pn, "Value": v}); tail.append("sp%d" % i)
    ic.call("bc", K_MATH, "BreakColor", inp={"InColor": mcol(ic, "cb", "ColMenuBg")}); ic.call("r", K_MATH, "Multiply_FloatFloat", inp={"A": "@bc.R", "B": "0.6"})
    ic.call("gg", K_MATH, "Multiply_FloatFloat", inp={"A": "@bc.G", "B": "0.6"}); ic.call("b", K_MATH, "Multiply_FloatFloat", inp={"A": "@bc.B", "B": "0.6"})
    ic.get("gqm", "Manager"); ic.call("qa", MGR, "Quick Alpha", inp={"self": "@gqm.Manager"})   # the same opacity as the sectors
    ic.call("mc", K_MATH, "MakeColor", inp={"R": "@r.ReturnValue", "G": "@gg.ReturnValue", "B": "@b.ReturnValue", "A": "@qa.alpha"})
    ic.call("sc", MID, "SetVectorParameterValue", inp={"self": "@dm.ReturnValue", "ParameterName": "Color", "Value": "@mc.ReturnValue"}); tail.append("sc")
    text_color(ic, "tct", "CenterText", mcol(ic, "ctx", "ColText"), tail); ic.chain(*tail)
    sc = G(); sc.get("gt", "CenterText"); sc.call("st", E_TEXT, "SetText", inp={"self": "@gt.CenterText", "InText": "@entry.text"}); sc.chain("entry", "st")
    cl = G(); cl.get("gs", "Sectors"); cl.call("c", E_PANEL, "ClearChildren", inp={"self": "@gs.Sectors"}); cl.chain("entry", "c")
    ad = G(); ad.get("gs", "Sectors"); ad.call("a", U_OVERLAY, "AddChildToOverlay", inp={"self": "@gs.Sectors", "Content": "@entry.widget"})
    ad.call("h", "/Script/UMG.OverlaySlot", "SetHorizontalAlignment", inp={"self": "@a.ReturnValue", "InHorizontalAlignment": "HAlign_Fill"})
    ad.call("v", "/Script/UMG.OverlaySlot", "SetVerticalAlignment", inp={"self": "@a.ReturnValue", "InVerticalAlignment": "VAlign_Fill"}); ad.chain("entry", "a", "h", "v")
    # mouse: offset from the screen centre (the wheel sits there) -> Manager.Quick Hover
    mm = G(); mm.call("sp", K_IN, "PointerEvent_GetScreenSpacePosition", inp={"Input": "@entry.MouseEvent"})
    mm.call("loc", K_SLATE, "AbsoluteToLocal", inp={"Geometry": "@entry.MyGeometry", "AbsoluteCoordinate": "@sp.ReturnValue"}); mm.call("sz", K_SLATE, "GetLocalSize", inp={"Geometry": "@entry.MyGeometry"})
    mm.call("bl", K_MATH, "BreakVector2D", inp={"InVec": "@loc.ReturnValue"}); mm.call("bs", K_MATH, "BreakVector2D", inp={"InVec": "@sz.ReturnValue"})
    mm.call("hx", K_MATH, "Multiply_FloatFloat", inp={"A": "@bs.X", "B": "0.5"}); mm.call("hy", K_MATH, "Multiply_FloatFloat", inp={"A": "@bs.Y", "B": "0.5"})
    mm.call("dx", K_MATH, "Subtract_FloatFloat", inp={"A": "@bl.X", "B": "@hx.ReturnValue"}); mm.call("dy", K_MATH, "Subtract_FloatFloat", inp={"A": "@bl.Y", "B": "@hy.ReturnValue"})
    mm.get("gm", "Manager"); mm.call("qh", MGR, "Quick Hover", inp={"self": "@gm.Manager", "dx": "@dx.ReturnValue", "dy": "@dy.ReturnValue", "radius": str(S / 2.0)})
    mm.call("h", K_WBL, "Handled"); mm.link("h.ReturnValue", "return.ReturnValue"); mm.chain("entry", "qh", "return")
    # keys: the quick key's release runs the marked item, Esc cancels; every key is kept from the game while the wheel is open
    ku = G(); ku.call("key", K_IN, "GetKey", inp={"Input": "@entry.InKeyEvent"}); ku.call("esc", K_IN, "EqualEqual_KeyKey", inp={"A": "@key.ReturnValue", "B": "Escape"}); ku.branch("be", "@esc.ReturnValue")
    ku.call("kdn", K_IN, "Key_GetDisplayName", inp={"Key": "@key.ReturnValue"}); ku.call("kds", K_TXT, "Conv_TextToString", inp={"InText": "@kdn.ReturnValue"})
    ku.get("gmk", "Manager"); ku.get("gqk", "QuickKey", cls=MGR); ku.link("gmk.Manager", "gqk.self"); ku.call("qks", K_STR, "Conv_NameToString", inp={"InName": "@gqk.QuickKey"})
    ku.call("kk", K_STR, "EqualEqual_StriStri", inp={"A": "@kds.ReturnValue", "B": "@qks.ReturnValue"}); ku.branch("bk", "@kk.ReturnValue")
    ku.get("gm", "Manager"); ku.call("qc", MGR, "Quick Cancel", inp={"self": "@gm.Manager"}); ku.get("gm2", "Manager"); ku.call("qr", MGR, "Quick Release", inp={"self": "@gm2.Manager"})
    ku.call("h", K_WBL, "Handled"); ku.link("h.ReturnValue", "return.ReturnValue")
    ku.chain("entry", "be", "qc", "return"); ku.chain("be:else", "bk", "qr", "return"); ku.chain("bk:else", "return")
    kd = G(); kd.call("h", K_WBL, "Handled"); kd.link("h.ReturnValue", "return.ReturnValue"); kd.chain("entry", "return")
    mu = G(); mu.call("btn", K_IN, "PointerEvent_GetEffectingButton", inp={"Input": "@entry.MouseEvent"}); mu.call("isl", K_IN, "EqualEqual_KeyKey", inp={"A": "@btn.ReturnValue", "B": "LeftMouseButton"})
    mu.branch("b", "@isl.ReturnValue"); mu.get("gm", "Manager"); mu.call("qr", MGR, "Quick Release", inp={"self": "@gm.Manager"})
    mu.call("h", K_WBL, "Handled"); mu.link("h.ReturnValue", "return.ReturnValue"); mu.chain("entry", "b", "qr", "return"); mu.chain("b:else", "return")
    md = G(); md.call("h", K_WBL, "Handled"); md.link("h.ReturnValue", "return.ReturnValue"); md.chain("entry", "return")
    return blueprint(W_QUICK, E_USERWIDGET, variables=[var("Manager", "object:" + MGR)],
                     functions=[fn("Init Center", graph=ic), fn("Set Center", [param("text", "text")], graph=sc), fn("Clear Sectors", graph=cl), fn("Add Sector", [param("widget", "object:" + E_WIDGET)], graph=ad),
                                fn("OnMouseMove", override=True, graph=mm), fn("OnKeyUp", override=True, graph=ku), fn("OnKeyDown", override=True, graph=kd),
                                fn("OnMouseButtonUp", override=True, graph=mu), fn("OnMouseButtonDown", override=True, graph=md)],
                     widget_tree=tree, defaults={"bIsFocusable": "true"})


W_PLAYH = M + "/W_PlayHeight"; PLAYH_ARROW = 36; PLAYH_GAP = 14; PLAYH_FAR = 26; PLAYH_NEAR = 48; PLAYH_TILT = 40


def show_mode_graph():
    """W_PlayHeight.Show Mode: the group of the running mode shown, the others collapsed."""
    sm = G(); sm.chain("entry", "b0")
    for i, (box, mode) in enumerate((("Arrows", 1), ("DistArrows", 2), ("TiltArrows", 3))):
        sm.call("eq%d" % i, K_MATH, "EqualEqual_IntInt", inp={"A": "@entry.mode", "B": str(mode)}); sm.branch("b%d" % i, "@eq%d.ReturnValue" % i)
        sm.get("gv%d" % i, box); sm.call("v%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gv%d.%s" % (i, box), "InVisibility": "HitTestInvisible"})
        sm.get("gc%d" % i, box); sm.call("c%d" % i, E_WIDGET, "SetVisibility", inp={"self": "@gc%d.%s" % (i, box), "InVisibility": "Collapsed"})
        sm.chain("b%d" % i, "v%d" % i); sm.chain("b%d:else" % i, "c%d" % i)
        if i < 2: sm.chain("v%d" % i, "b%d" % (i + 1)); sm.chain("c%d" % i, "b%d" % (i + 1))   # no outputs: no return node, the last ones just end
    return sm


W_SHOTF = M + "/W_ShotFrame"; SHOT_DIM = "(R=0,G=0,B=0,A=0.55)"


def w_shot_frame():
    """The frame of a free cam photo (Manager.Defer Shot): the screen darkened around a free rectangle of the photo's shape, the hint
    below it. Shows only - the click and Esc go through BP_CamInput. Tick keeps the rectangle at Manager.Shot Frame (window size)."""
    def dim(name, slot, children=None):
        return w(E_BORDER, name, props={"BrushColor": SHOT_DIM, "HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Top",
                                        "Padding": "(Left=0,Top=%d,Right=0,Bottom=0)" % sz(12)}, slot=slot, children=children or [])
    fill = {"Size": "(SizeRule=Fill,Value=1)", "HorizontalAlignment": "HAlign_Fill", "VerticalAlignment": "VAlign_Fill"}
    tree = w(U_VBOX, "Root", props={"Visibility": "HitTestInvisible"}, children=[
        dim("Top", fill),
        w(U_HBOX, "Mid", slot={"HorizontalAlignment": "HAlign_Fill"}, children=[
            dim("Left", fill), w(U_SIZE, "Hole", props={"bOverride_WidthOverride": True, "WidthOverride": 100.0, "bOverride_HeightOverride": True, "HeightOverride": 100.0}),
            dim("Right", fill)]),
        dim("Bottom", fill, [text("Hint", "", 14, WHITE, center=True)])])
    ini = G(); ini.set("sa", "Aspect", inp={"Aspect": "@entry.aspect"}); ini.get("gh", "Hint")
    ini.call("st", E_TEXT, "SetText", inp={"self": "@gh.Hint", "InText": mt(ini, "mh", "Hint_ShotFrame")}); ini.chain("entry", "sa", "st")
    tk = G(); tk.get("gm", "Manager"); tk.get("ga", "Aspect"); tk.call("fr", MGR, "Shot Frame", inp={"self": "@gm.Manager", "aspect": "@ga.Aspect"})
    tk.get("gh1", "Hole"); tk.call("sw", U_SIZE, "SetWidthOverride", inp={"self": "@gh1.Hole", "InWidthOverride": "@fr.w"})
    tk.get("gh2", "Hole"); tk.call("sh", U_SIZE, "SetHeightOverride", inp={"self": "@gh2.Hole", "InHeightOverride": "@fr.h"})
    tk.chain("entry", "sw", "sh")
    sh = G(); sh.get("gh", "Hint"); sh.call("st", E_TEXT, "SetText", inp={"self": "@gh.Hint", "InText": "@entry.hint"}); sh.chain("entry", "st")   # after Init: a hint of its own (map picture)
    return blueprint(W_SHOTF, E_USERWIDGET, variables=[var("Manager", "object:" + MGR), var("Aspect", "float", default="1")], widget_tree=tree,
                     functions=[fn("Init", [param("aspect", "float")], graph=ini), fn("Tick", override=True, graph=tk), fn("Set Hint", [param("hint", "text")], graph=sh)])


def w_play_height():
    """Wheel mode of the quick menu (camera height / distance / tilt): half-transparent white arrows in the middle of the screen, one
    group per mode, Show Mode shows the running one. Shows only - the wheel, the left click and Esc go through the manager (Play Zoom,
    BP_HeightInput). Height: up above down. Distance: a small arrow into the depth above a big one towards you. Tilt: curved arrows
    turning left and right, side by side."""
    def arrow(name, tex, size, pad):
        return w(E_IMAGE, name, props={"Brush": "(ResourceObject=Texture2D'%s.%s',ImageSize=(X=%d,Y=%d),DrawAs=Image)" % (tex, tex.rsplit("/", 1)[-1], size, size),
                                       "ColorAndOpacity": "(R=1,G=1,B=1,A=0.5)"}, slot={"HorizontalAlignment": "HAlign_Center", "VerticalAlignment": "VAlign_Center", "Padding": pad})
    mid = "(Anchors=(Minimum=(X=0.5,Y=0.5),Maximum=(X=0.5,Y=0.5)),Offsets=(Left=0,Top=0,Right=0,Bottom=0),Alignment=(X=0.5,Y=0.5))"
    g2 = PLAYH_GAP // 2; g1 = PLAYH_GAP - g2
    tree = w(U_CANVAS, "Root", props={"Visibility": "HitTestInvisible"}, children=[
        w(U_VBOX, "Arrows", slot={"LayoutData": mid, "bAutoSize": True}, children=[
            arrow("Up", M + "/T_ArrowUp", PLAYH_ARROW, "(Left=0,Top=0,Right=0,Bottom=%d)" % g2),
            arrow("Down", M + "/T_ArrowDown", PLAYH_ARROW, "(Left=0,Top=%d,Right=0,Bottom=0)" % g1)]),
        w(U_VBOX, "DistArrows", props={"Visibility": "Collapsed"}, slot={"LayoutData": mid, "bAutoSize": True}, children=[
            arrow("Far", M + "/T_ArrowFar", PLAYH_FAR, "(Left=0,Top=0,Right=0,Bottom=%d)" % g2),
            arrow("Near", M + "/T_ArrowNear", PLAYH_NEAR, "(Left=0,Top=%d,Right=0,Bottom=0)" % g1)]),
        w(U_HBOX, "TiltArrows", props={"Visibility": "Collapsed"}, slot={"LayoutData": mid, "bAutoSize": True}, children=[
            arrow("TiltL", M + "/T_TiltLeft", PLAYH_TILT, "(Left=0,Top=0,Right=%d,Bottom=0)" % g2),
            arrow("TiltR", M + "/T_TiltRight", PLAYH_TILT, "(Left=%d,Top=0,Right=0,Bottom=0)" % g1)])])
    return blueprint(W_PLAYH, E_USERWIDGET, widget_tree=tree, functions=[fn("Show Mode", [param("mode", "int")], graph=show_mode_graph())])


assets = [w_shot_frame(), w_play_height(), w_quick_row(), w_quick_sector(), w_quick_wheel(), w_tooltip(), w_group_header(), w_value_row(), w_content_section(), w_slot_tab(), w_clothes_button(), w_sub_tab(), w_top_tab(), w_list_head(), w_vrow(), w_outfit_button(), w_look_button(scale_fn="Look Scale"), w_look_button(W_FACEBTN, "On Face Clicked", "On Face Context", "Set Face Name", "Btn_SaveFace", (104, 164), (88, 88)), w_look_button(W_MODPRESETBTN, "On Mod Preset Clicked", "On Mod Preset Context", "Set Mod Preset Name", "Btn_SaveModPreset", (104, 164), (88, 88)),
          w_look_button(W_BODYPRESETBTN, "On Body Preset Clicked", "On Body Preset Context", "Set Body Preset Name", "Btn_SaveBodyPreset", (104, 164), (88, 88)),
          w_look_button(W_KODEXTILE, "Kodex Tile Clicked", "Kodex Tile Clicked", "Kodex Noop Rename", "Btn_SaveLook", (136, 236), (120, 180)),
          w_look_button(W_RAGTILE, "Rag Kind Clicked", "Rag Kind Clicked", "Kodex Noop Rename", "Btn_SaveLook", (104, 196), (88, 132), scale_fn="Rag Scale", links=True),
          w_look_button(W_ENEMYTILE, "Enemy Kind Clicked", "Enemy Kind Clicked", "Kodex Noop Rename", "Btn_SaveLook", (104, 196), (88, 132), scale_fn="Rag Scale", links=True), w_text_button(), w_map_slot(), w_link_row(), w_nav_row(), w_rag_card(), w_usage_row(), w_usage_card(), w_rag_poses(), w_name_row(), w_conflict_row(), w_fol_row(), w_kodex_lock_row(), w_manual_section(), w_hair_swatch(), w_mod_field(), w_mod_section(), w_face_row(), w_round_button(), w_menu_row(), w_menu_slider(), w_sheer_row(), w_link_slider(), w_menu_rand_row(), w_menu_amount(), w_context_menu(), w_color_swatch(), w_hex_bar(), w_version_warning(), w_nav_map(), w_map_menu(), w_mini_map(), w_map_leg_item(), w_panel()]
write(os.path.join(os.path.dirname(__file__), "..", "40_widgets.json"), assets)
