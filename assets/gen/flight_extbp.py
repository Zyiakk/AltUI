# From BenenG47's Jodi's Flight v0.08; spec internal design notes
"""Jodi's Flight - the Ext conversion (flight_ext.ext_rotators) in RESTRICTED style, compiled to Blueprint (Fly_rmat, Fly_mmul,
Fly_rot_of, Fly_ext_vals) by py2bp with flight_model (FLIGHT_RULES R1: the game runs what the tests check).

ext_vals(s) reads the model's outputs (s.o_uf / o_us / o_lf / o_ls, s.toe, s.sp_*, s.head_*) and fills s.ext (57 floats):
s.ext[3 i + 0 / 1 / 2] = pitch / yaw / roll of flight_ext.BONES[i]. The writer (flight_bp.ExtWrite) only copies them into AltUI's
Ext_<bone> rotators. Matrices are 9 floats, row-major, column-vector convention (v' = R v) as flight_ext.ue_matrix.
Restricted style (py2bp): no module constants inside the functions, never reassign a parameter, tuples unpacked, `for k in range_(N)`.
"""
from flight_model import dcos, dsin, datan2, sqrt, trunc_, range_  # noqa: F401  (py2bp maps these names to Blueprint nodes)


def rmat(p, y, r):
    """flight_ext.ue_matrix(p, y, r) as 9 floats (row-major)."""
    sp = dsin(p)
    cp = dcos(p)
    sy = dsin(y)
    cy = dcos(y)
    sr = dsin(r)
    cr = dcos(r)
    return (cp * cy, sr * sp * cy - cr * sy, 0.0 - (cr * sp * cy + sr * sy),
            cp * sy, sr * sp * sy + cr * cy, cy * sr - cr * sp * sy,
            sp, 0.0 - sr * cp, cr * cp)


def mmul(a0, a1, a2, a3, a4, a5, a6, a7, a8, b0, b1, b2, b3, b4, b5, b6, b7, b8):
    """A x B (row-major 3x3)."""
    return (a0 * b0 + a1 * b3 + a2 * b6, a0 * b1 + a1 * b4 + a2 * b7, a0 * b2 + a1 * b5 + a2 * b8,
            a3 * b0 + a4 * b3 + a5 * b6, a3 * b1 + a4 * b4 + a5 * b7, a3 * b2 + a4 * b5 + a5 * b8,
            a6 * b0 + a7 * b3 + a8 * b6, a6 * b1 + a7 * b4 + a8 * b7, a6 * b2 + a7 * b5 + a8 * b8)


def rot_of(m0, m1, m2, m3, m4, m5, m6, m7, m8):
    """flight_ext.rotator: (pitch, yaw, roll) of a matrix."""
    sp = max(-1.0, min(1.0, m6))
    pitch = datan2(sp, sqrt(max(0.0, 1.0 - sp * sp)))
    yaw = datan2(m3, m0)
    roll = datan2(0.0 - m7, m8)
    return pitch, yaw, roll


def ext_vals(s):
    # trunk: a lean shared 0.4 / 0.35 / 0.25 over spine_01..03, the head's 0.5 / 0.5 over neck_01 / head - rotator (roll x w, 0, pitch x w)
    s.ext[0] = s.sp_roll * 0.4
    s.ext[1] = 0.0
    s.ext[2] = s.sp_pitch * 0.4
    s.ext[3] = s.sp_roll * 0.35
    s.ext[4] = 0.0
    s.ext[5] = s.sp_pitch * 0.35
    s.ext[6] = s.sp_roll * 0.25
    s.ext[7] = 0.0
    s.ext[8] = s.sp_pitch * 0.25
    s.ext[9] = s.head_roll * 0.5
    s.ext[10] = 0.0
    s.ext[11] = s.head_pitch * 0.5
    s.ext[12] = s.head_roll * 0.5
    s.ext[13] = 0.0
    s.ext[14] = s.head_pitch * 0.5
    for c in range_(6):                                  # clavicles (5, 6) and hands (11, 12) stay 0
        s.ext[15 + c] = 0.0
        s.ext[33 + c] = 0.0
    t0, t1, t2, t3, t4, t5, t6, t7, t8 = rmat(s.sp_roll, 0.0, s.sp_pitch)      # her torso's whole turn: the arms count from it (P35)
    for k in range_(4):
        leg = 1.0 if k > 1.5 else 0.0
        side = 2.0 * (k - 2.0 * trunc_(k * 0.5)) - 1.0     # l = -1, r = +1
        ui = 3.0 * (7.0 + k + 4.0 * leg)                # upperarm_l / _r = 7 / 8, thigh_l / _r = 13 / 14
        li = 3.0 * (9.0 + k + 4.0 * leg)                # lowerarm 9 / 10, calf 15 / 16
        u0, u1, u2, u3, u4, u5, u6, u7, u8 = rmat(0.0 - side * s.o_us[k], 0.0, 0.0 - s.o_uf[k])
        r0, r1, r2, r3, r4, r5, r6, r7, r8 = rmat(0.0 - side * s.o_ls[k], 0.0, 0.0 - s.o_lf[k])
        if leg < 0.5:
            a0, a1, a2, a3, a4, a5, a6, a7, a8 = mmul(t0, t1, t2, t3, t4, t5, t6, t7, t8, u0, u1, u2, u3, u4, u5, u6, u7, u8)
            b0, b1, b2, b3, b4, b5, b6, b7, b8 = mmul(a0, a1, a2, a3, a4, a5, a6, a7, a8, t0, t3, t6, t1, t4, t7, t2, t5, t8)
            up, uy, ur = rot_of(b0, b1, b2, b3, b4, b5, b6, b7, b8)
        else:
            a0 = u0
            a1 = u1
            a2 = u2
            a3 = u3
            a4 = u4
            a5 = u5
            a6 = u6
            a7 = u7
            a8 = u8
            up, uy, ur = rot_of(u0, u1, u2, u3, u4, u5, u6, u7, u8)
        c0, c1, c2, c3, c4, c5, c6, c7, c8 = mmul(a0, a1, a2, a3, a4, a5, a6, a7, a8, r0, r1, r2, r3, r4, r5, r6, r7, r8)
        w0, w1, w2, w3, w4, w5, w6, w7, w8 = mmul(c0, c1, c2, c3, c4, c5, c6, c7, c8, a0, a3, a6, a1, a4, a7, a2, a5, a8)
        s.ext[ui] = up
        s.ext[ui + 1.0] = uy
        s.ext[ui + 2.0] = ur
        lp, ly, lr = rot_of(w0, w1, w2, w3, w4, w5, w6, w7, w8)
        s.ext[li] = lp
        s.ext[li + 1.0] = ly
        s.ext[li + 2.0] = lr
        if leg > 0.5:
            fi = 3.0 * (15.0 + k)                       # foot_l / _r = 17 / 18
            f0, f1, f2, f3, f4, f5, f6, f7, f8 = rmat(0.0, 0.0, s.toe[k - 2.0])
            d0, d1, d2, d3, d4, d5, d6, d7, d8 = mmul(c0, c1, c2, c3, c4, c5, c6, c7, c8, f0, f1, f2, f3, f4, f5, f6, f7, f8)
            e0, e1, e2, e3, e4, e5, e6, e7, e8 = mmul(d0, d1, d2, d3, d4, d5, d6, d7, d8, c0, c3, c6, c1, c4, c7, c2, c5, c8)
            fp, fy, fr = rot_of(e0, e1, e2, e3, e4, e5, e6, e7, e8)
            s.ext[fi] = fp
            s.ext[fi + 1.0] = fy
            s.ext[fi + 2.0] = fr


COMPILED = (rmat, mmul, rot_of, ext_vals)
