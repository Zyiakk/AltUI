#!/usr/bin/env python3
"""ABP_BodyScale: post-process AnimBlueprint that scales bone groups of Jodi's skeleton (Body Shape sliders for converted bodies)."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
from bpdsl import animblueprint, animsequence_stub, var, write
import bodyscale_groups as bg
import footik
import face_shape as fsh
import pose_bones as pb
import ext_bones as eb
import hold_legs as hl
import lookat

SKELETON = "/Game/Project/Character/Jodi/Body/Female_Skeleton"
EYE_CLOSED = "/Game/Project/Character/Jodi/Animations/Female_EyeClosed"   # the game's blink (additive, Jodi_Anim "blink blend"); a stub in the kit
# per lid 0 open (the game blinks as always) .. 1 closed - Face tab "Eyes closed" / "Left eye closed" / "Right eye closed" (max of both).
# Female_EyeClosed turns only Eye_L / Eye_R (the lids): one additive per lid, limited to its bone
EYE_VARS = [("EyeClosedL", "Eye_L"), ("EyeClosedR", "Eye_R")]
assets = [animsequence_stub(EYE_CLOSED, SKELETON, additive=True),
          animblueprint(bg.ABP_PATH, SKELETON,
                        variables=[var(v, "struct:/Script/CoreUObject.Vector", default="(X=1,Y=1,Z=1)") for v, _, _ in bg.ALL_GROUPS]
                                  + [var(v, "struct:/Script/CoreUObject.Vector", default="(X=0,Y=0,Z=0)") for v, _ in bg.SHIFTS + bg.LATE_SHIFTS]
                                  + [var(v, "struct:/Script/CoreUObject.Rotator", default="(P=0,Y=0,R=0)") for v, _ in bg.ROTATIONS]
                                  + [var(v, "float", default="0.0") for v, _ in EYE_VARS]
                                  + [var(n, t, default=d) for n, t, d in fsh.ABP_VARS]
                                  + [var(n, t, default=d) for n, t, d in footik.ABP_VARS]
                                  + [var(n, t, default=d) for n, t, d in pb.ABP_VARS]
                                  + [var(n, t, default=d) for n, t, d in hl.ABP_VARS]
                                  + [var(n, t, default=d) for n, t, d in eb.ABP_VARS]
                                  + [var(n, t, **({"default": d} if d is not None else {})) for n, t, d in lookat.ABP_VARS],
                        additive=[(EYE_CLOSED, v, 1.0, [b]) for v, b in EYE_VARS],   # its last frame (eyes shut), as Jodi_Anim's evaluator
                        # floor compensation first (root / foot translation, component space), then the scale nodes, the leg shift
                        # (thigh translation, see bg.LATE_SHIFTS), then the additive rotations (breast / glutes angle; the game's
                        # physics may override them while it simulates), then Foot IK, which reads the scaled and shifted pose
                        # In front of all of them the custom pose (pose_bones.py): it replaces the body's rotations, alpha APose;
                        # right behind it the held legs + hips for other mods (hold_legs.py), alpha AHoldLegs, then
                        # the additive rotations for other mods (ext_bones.py), alpha AExt - AltUI never writes either
                        # then BenenG47's look-at (head chain and lids, after Ext so Scoot / Flight lean and she looks; nothing after it
                        # turns spine_03 / neck_01 / head)
                        # the held upper body for other mods right after the held legs (hold_legs.upper_nodes, alphas AHoldUpper / AHoldArmR:
                        # fed with the mod's own riding pose, so Ext and the look-at still act on top)
                        nodes=pb.abp_nodes() + hl.abp_nodes() + hl.upper_nodes() + eb.abp_nodes() + lookat.abp_nodes()
                              + [{"bone": b, "kind": "translate", "var": v} for v, bs in bg.SHIFTS for b in bs]
                              + [{"bone": b, "mode": m, "var": v} for v, bs, m in bg.ALL_GROUPS for b in bs]
                              + [{"bone": b, "kind": "translate", "var": v} for v, bs in bg.LATE_SHIFTS for b in bs]
                              + [{"bone": b, "kind": "rotate", "var": v} for v, bs in bg.ROTATIONS for b in bs]
                              + fsh.abp_nodes()   # face shape: the lid bones follow the eye sliders (face_shape.py)
                              + footik.abp_nodes()
                              + eb.hand_nodes())]   # other mods' hand targets: last, on the finished pose
write(os.path.join(os.path.dirname(__file__), "..", "25_bodyscale.json"), assets)
