"""Plan Task 4 (preview) + Task 5 (writer): the model's angles -> AltUI's Ext_<bone> rotators (UE component space, ModifyBone Additive,
parent first - GRABS_RULES R53 / R71, LongerGrabs ledger Task 5 v0.10). Directions checked on vectors in UE mesh space:
she faces +Y, her right = -X, up = +Z (GRABS_RULES R53)."""
import numpy as np
from flight_funcs import pytest
import flight_ext as E

DOWN, FWD, RIGHT, UP = np.array([0, 0, -1.0]), np.array([0, 1.0, 0]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0])


def zero_out():
    return {"uf": [0.0] * 4, "us": [0.0] * 4, "lf": [0.0] * 4, "ls": [0.0] * 4, "toe": [0.0, 0.0],
            "sp_pitch": 0.0, "sp_roll": 0.0, "head_pitch": 0.0, "head_roll": 0.0, "alpha": 1.0}


def test_zero_gives_zero():
    for b, r in E.ext_rotators(zero_out()).items():
        assert np.allclose(r, 0.0, atol=1e-9), b


def test_all_19_bones():
    assert len(E.BONES) == 19 and set(E.ext_rotators(zero_out())) == set(E.BONES)


@pytest.mark.parametrize("k,bone", [(0, "upperarm_l"), (1, "upperarm_r"), (2, "thigh_l"), (3, "thigh_r")])
def test_upper_forward_and_outward(k, bone):
    o = zero_out(); o["uf"][k] = 30.0
    v = E.ue_matrix(*E.ext_rotators(o)[bone]) @ DOWN
    assert v @ FWD == pytest.approx(np.sin(np.radians(30)), abs=1e-6)          # the END swings forward
    o = zero_out(); o["us"][k] = 20.0
    v = E.ue_matrix(*E.ext_rotators(o)[bone]) @ DOWN
    side = -1.0 if k in (0, 2) else 1.0                                          # outward = her left for the left limbs
    assert v @ RIGHT * side == pytest.approx(np.sin(np.radians(20)), abs=1e-6)


def test_lower_bend_is_relative_to_the_upper():
    """Elbow bend 40 with the upper arm swung forward 60: the forearm ends 100 deg forward of straight down (parent first)."""
    o = zero_out(); o["uf"][0] = 60.0; o["lf"][0] = 40.0
    R = E.ext_rotators(o)
    total = E.ue_matrix(*R["lowerarm_l"]) @ E.ue_matrix(*R["upperarm_l"])          # what reaches the forearm (parent first)
    v = total @ DOWN
    assert np.degrees(np.arctan2(v @ FWD, -(v @ UP))) == pytest.approx(100.0, abs=1e-4)
    o = zero_out(); o["us"][1] = 30.0; o["lf"][1] = 40.0                          # sideways upper: the bend still in its own plane
    R = E.ext_rotators(o)
    u = E.ue_matrix(*R["upperarm_r"]) @ DOWN
    f = E.ue_matrix(*R["lowerarm_r"]) @ E.ue_matrix(*R["upperarm_r"]) @ DOWN
    assert np.degrees(np.arccos(np.clip(u @ f, -1, 1))) == pytest.approx(40.0, abs=1e-4)


def test_feet_point_down_and_knees_back():
    o = zero_out(); o["toe"] = [25.0, 25.0]; o["lf"][2] = -30.0
    R = E.ext_rotators(o)
    toes = E.ue_matrix(*R["foot_l"]) @ E.ue_matrix(*R["calf_l"]) @ FWD
    shin = E.ue_matrix(*R["calf_l"]) @ DOWN
    assert toes @ UP < -0.3 and shin @ FWD < -0.3


def test_torso_lean_and_head():
    o = zero_out(); o["sp_pitch"] = 20.0; o["sp_roll"] = 10.0; o["head_pitch"] = -10.0
    R = E.ext_rotators(o)
    m = np.eye(3)
    for b in ("spine_01", "spine_02", "spine_03"): m = E.ue_matrix(*R[b]) @ m
    top = m @ UP
    assert top @ FWD == pytest.approx(np.sin(np.radians(20)), abs=0.02) and top @ RIGHT > 0.1
    h = E.ue_matrix(*R["head"]) @ E.ue_matrix(*R["neck_01"]) @ m @ UP
    assert h @ FWD < top @ FWD                                                    # the head comes back toward level


def _torso(R):
    m = np.eye(3)
    for b in ("spine_01", "spine_02", "spine_03"): m = E.ue_matrix(*R[b]) @ m
    return m


@pytest.mark.parametrize("sp", [(40.0, 0.0), (40.0, 20.0), (-25.0, -20.0)])
def test_arm_angles_count_from_the_torso(sp):
    """Round 3 (P35): whatever her torso does, "out 60" is 60 deg out to the side of HER TORSO, "forward 30" forward of it; the elbow bends
    in the arm's own plane. Exact for a pure lean, within 3.5 deg
    when she also leans 20 deg sideways (the spine shares the turn over 3 bones; her own torso curve is 5 / 8 deg: far below 1)."""
    o = zero_out(); o["sp_pitch"], o["sp_roll"] = sp; o["us"][0] = 60.0; o["uf"][1] = 30.0; o["lf"][0] = 40.0
    R = E.ext_rotators(o); T = _torso(R); tol = 1e-6 if sp[1] == 0 else 0.061
    l = T.T @ E.ue_matrix(*R["upperarm_l"]) @ T @ DOWN; r = T.T @ E.ue_matrix(*R["upperarm_r"]) @ T @ DOWN
    assert l @ -RIGHT == pytest.approx(np.sin(np.radians(60)), abs=tol) and abs(l @ FWD) < max(tol, 1e-6)
    assert r @ FWD == pytest.approx(np.sin(np.radians(30)), abs=tol)
    fore = T.T @ E.ue_matrix(*R["lowerarm_l"]) @ E.ue_matrix(*R["upperarm_l"]) @ T @ DOWN
    assert np.degrees(np.arccos(np.clip(l @ fore, -1, 1))) == pytest.approx(40.0, abs=0.5)


def test_legs_do_not_turn_with_the_torso():
    o = zero_out(); o["sp_pitch"] = 40.0; o["us"][2] = 20.0; a = E.ext_rotators(o); o["sp_pitch"] = 0.0
    assert np.allclose(a["thigh_l"], E.ext_rotators(o)["thigh_l"])


def test_alpha_scales_nothing_here():
    """AExt carries the weight (the writer sets AExt = alpha); the rotators are the full angles."""
    o = zero_out(); o["uf"][0] = 30.0; o["alpha"] = 0.2
    assert np.allclose(E.ext_rotators(o)["upperarm_l"], E.ext_rotators(dict(o, alpha=1.0))["upperarm_l"])


def test_rotator_roundtrip():
    rng = np.random.default_rng(1)
    for _ in range(200):
        p, y, r = rng.uniform(-80, 80), rng.uniform(-170, 170), rng.uniform(-170, 170)
        assert np.allclose(E.ue_matrix(*E.rotator(E.ue_matrix(p, y, r))), E.ue_matrix(p, y, r), atol=1e-9)


import sys  # noqa: E402
import flight_funcs  # noqa: E402
load_tests = flight_funcs.load_functions(sys.modules[__name__])
