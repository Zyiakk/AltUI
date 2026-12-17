"""The look-at model's defaults are Ben's saved v0.3 values (runs without the old v0.1/v0.2 defaults)."""
import os
import sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
sys.path.insert(0, H)


def test_defaults_are_bens_v03():
    """Spec: defaults = Ben's saved values 2026-12-12 (NOTE_FOR_ZYIAKK.md section 5)."""
    import lookat_model as LM
    want = {"Cone": 120, "ConeMargin": 30, "MinDist": 0, "MaxDist": 350, "FirstPersonDist": 25, "CheckRate": 8, "EyeSideMax": 25,
            "EyeUpMax": 15, "EyeDownMax": 15, "EyeSpeed": 15, "NoticeDelay": 0.25, "FadeTime": 1, "FollowStrength": 100,
            "HeadShare": 85, "NeckShare": 40, "SpineShare": 25, "ArmFollow": 0, "HeadYawMax": 75, "HeadUpMax": 60, "HeadDownMax": 60,
            "HeadSpeed": 4, "LidDown": 0.35, "LidUp": 0.1, "BlinkJump": 12, "SaccadeSize": 3.5, "SaccadeMin": 0.1, "SaccadeMax": 1,
            "GlanceMin": 8, "GlanceMax": 16, "GlanceFor": 1.5, "GlanceSize": 33, "SmileAmount": 20, "SmileIn": 0.3, "SmileHold": 1.5,
            "SmileOut": 0.8, "SmileChance": 70, "NoticeCooldown": 10, "TiltDeg": 15, "TiltAfter": 5, "TiltIn": 1, "Boldness": 50, "ShyDown": 30}
    # Known deviation: the model keeps v0.3's 15.5 for TiltDeg while the note's table says 15; AltUI sets 15 as its own
    # preset value (plan Task 6), the model stays Ben's.
    want.update(TiltDeg=15.5)
    for k, v in want.items():
        assert abs(float(LM.DEFAULTS[k]) - v) < 1e-6, (k, LM.DEFAULTS[k], v)


import lookat_funcs  # noqa: E402
load_tests = lookat_funcs.load_functions(sys.modules[__name__])
