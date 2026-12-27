"""Light on placed objects (internal design notes): the numbers and rules the prop actor
(gen_prop.py), the manager (gen_manager_ui.py, section "Objects tab: light") and the panel (gen_widgets.py) follow, written once
in Python so the tests can check them. The light belongs to the object (BP_AltUIProp.Light: S_PropLight); a scene or a position
keeps a copy of it (S_PropObj.Light / S_PropPlace.Light)."""

S_PROPLIGHT = "/Game/Mod/AltUI/S_PropLight"
MAX_LM = 5000.0              # lumens at 100 % (inverse squared falloff as the game's lamps); to be matched against Lamp_F in ui-test-253
BRIGHT_DEFAULT = 0.3         # a room lamp
RANGE_MIN, RANGE_MAX, RANGE_DEFAULT = 100.0, 3000.0, 800.0   # cm: 1-30 m, 8 m
CONE_MIN, CONE_MAX, CONE_DEFAULT = 10.0, 80.0, 45.0          # degrees, outer cone of the spot
INNER = 0.8                  # inner cone = 80 % of the outer
START_Z = 0.8                # start offset: middle of the bounds in X/Y, 80 % of their height
COLOR_DEFAULT = "(R=1.0,G=0.693,B=0.392,A=1.0)"   # warm white #FFD9A8 as linear colour (the palette is linear; SetLightColor bSRGB=true stores a linear colour correctly)
COLOR_MODE = "PropLight"     # ColorMode of the palette while it colours the selected object's light


def lumens(brightness):
    """Slider 0..1 -> intensity in lumens."""
    return brightness * MAX_LM


def start_offset(center, extent):
    """Mesh-space bounds (centre, half sizes) -> where the light starts: bottom + START_Z x height = centre + (2 START_Z - 1) x half height."""
    return (center[0], center[1], center[2] + (2.0 * START_Z - 1.0) * extent[2])


def is_empty(range_cm):
    """An S_PropLight never filled (an object saved before this feature): Range is 0."""
    return range_cm <= 0.0


def slider_to(v, lo, hi):
    return lo + v * (hi - lo)


def to_slider(x, lo, hi):
    return (x - lo) / (hi - lo)
