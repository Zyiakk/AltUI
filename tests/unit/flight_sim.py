"""Jodi's Flight - offline preview data (plan Task 4): scripted flights -> flight_model -> per-frame angles + Ext rotators.

  python flight_sim.py all            (or path names: start dash turn rise_sink knock) [--out build\\sim]
Writes <out>\\<path>_<L>.json (L = Looseness 0 / 50 / 100; per frame: t, x, y, z (cm, z = her standing soles above the floor), yaw,
the model's outputs, the 19 Ext rotators) and <out>\\<path>.png (the main angles over time for the three L). The world: AltUI's flight
stops her at the floor (z >= 0); the model's "lift" moves her up (the Blueprint does the same); floor_gap = z - SOLE_DROP (the hang
pose's soles hang SOLE_DROP below her standing soles - build\\pose\\hang_pose.json)."""
import json, math, os, sys
import flight_model as M
import flight_ext as E

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
SOLE_DROP = 3.56
LOOSE = (0, 50, 100)
# Ben's own values (FLIGHT_RULES R21): his save of 2026-12-12 14:10, only the sliders that kept their name and meaning in round 3
# (their old lean / limb values were set against broken behaviour, spec section 5). --ben = previews with them.
def _ben():
    out = {}
    for k, v in json.load(open(os.path.join(HERE, "data", "flight_ben_r2.json"))).items():
        if k in M.DEFAULTS: out[k] = bool(v > 0.5) if k in M.BOOLS else round(float(v), 4)
    out.update(HairOut=3.0, ClothOut=3.0, ClothIn=0.05)          # carried over by page_bp (spec section 5)
    return out


BEN = _ben()
SET = {}          # --set Key=value,Key=value: slider values for every run (K3 at the largest slider values, P19)


def ramp(t, t0, t1, a, b):
    if t <= t0: return a
    if t >= t1: return b
    return a + (b - a) * (t - t0) / (t1 - t0)


# each path: (seconds, start z, f(t) -> dict(speed cm/s along yaw, vz, yaw_rate deg/s, flying, knock))
PATHS = {
    "start": (4.0, 0.0, lambda t: {"flying": 1.0 if t >= 0.5 else 0.0}),
    "dash": (6.0, 150.0, lambda t: {"speed": ramp(t, 1.0, 1.5, 0, 1000) if t < 3.0 else ramp(t, 3.0, 3.3, 1000, 0)}),
    "turn": (6.0, 150.0, lambda t: {"speed": ramp(t, 0.5, 1.0, 0, 800) if t < 4.8 else ramp(t, 4.8, 5.1, 800, 0),
                                    "yaw_rate": 90.0 if 1.5 <= t < 4.5 else 0.0}),
    "rise_sink": (7.0, 100.0, lambda t: {"vz": ramp(t, 0.5, 0.7, 0, 300) if t < 1.5 else ramp(t, 1.5, 1.7, 300, 0) if t < 2.5
                                         else ramp(t, 2.5, 2.7, 0, -300) if t < 6.0 else 0.0}),
    "cruise": (6.0, 150.0, lambda t: {"speed": ramp(t, 0.5, 1.2, 0, 900) if t < 4.5 else ramp(t, 4.5, 4.9, 900, 0)}),       # round 2: streamline
    "hover_long": (9.0, 150.0, lambda t: {}),                                                                              # treading air
    "land": (4.0, 120.0, lambda t: {"flying": 1.0 if t < 1.5 else 0.0}),                                                   # Fly off in the air
    "knock": (4.0, 150.0, lambda t: {"knock": 1.0 if abs(t - 1.5) < 0.5 / FPS else 0.0}),
}


def run(name, loose):
    sec, z, f = PATHS[name]
    P = dict(M.DEFAULTS); P.update(SET); P["Looseness"] = float(loose)
    s = M.new_state(); M.reset(s)
    x = y = yaw = fall = 0.0; dt = 1.0 / FPS; frames = []
    for i in range(int(round(sec * FPS))):
        t = i * dt; c = f(t)
        flying = c.get("flying", 1.0)
        yaw += c.get("yaw_rate", 0.0) * dt
        sp = c.get("speed", 0.0); vx, vy = sp * math.cos(math.radians(yaw)), sp * math.sin(math.radians(yaw))
        vz = c.get("vz", 0.0); air = flying < 0.5 and z > 0.0
        if name == "land" and air: fall -= 980.0 * dt; vz = fall          # Fly off: the game drops her
        if z <= 0.0 and vz < 0: vz = 0.0                       # held by the floor
        x += vx * dt; y += vy * dt; z = max(0.0, z + vz * dt)
        if air and z <= 0.0: air = False; vz = 0.0                # the game moves her first, then evaluates her animation
        inp = {"dt": dt, "vx": vx, "vy": vy, "vz": vz, "yaw": yaw, "flying": flying, "posing": 0.0,
               "floor_gap": z - SOLE_DROP * s.hang if flying > 0.5 else 1e9, "knock": c.get("knock", 0.0), "falling": 1.0 if name == "land" and air else 0.0}
        M.step(s, inp, P)
        o = M.outputs(s)
        z = max(0.0, z + o["lift"])
        frames.append({"t": round(t, 4), "x": x, "y": y, "z": round(z, 4), "yaw": yaw, "out": o,
                       "ext": {b: list(r) for b, r in E.ext_rotators(o).items()}})
    return {"path": name, "looseness": loose, "fps": FPS, "frames": frames}


def plot(name, runs, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    for L, d in runs.items():
        t = [f["t"] for f in d["frames"]]
        ax[0].plot(t, [f["out"]["uf"][0] for f in d["frames"]], label="arm fwd L%d" % L)
        ax[1].plot(t, [f["out"]["uf"][2] for f in d["frames"]], label="leg fwd L%d" % L)
        ax[2].plot(t, [f["out"]["sp_pitch"] for f in d["frames"]], label="lean L%d" % L)
        ax[3].plot(t, [f["out"]["us"][0] for f in d["frames"]], label="arm out L%d" % L)
    for a, lab in zip(ax, ("upper arm forward (deg)", "thigh forward (deg)", "torso lean (deg)", "upper arm outward (deg)")):
        a.set_ylabel(lab, fontsize=8); a.grid(alpha=0.3); a.legend(fontsize=7, loc="upper right")
    ax[-1].set_xlabel("s"); fig.suptitle(name); fig.tight_layout()
    fig.savefig(os.path.join(out, name + ".png"), dpi=80); plt.close(fig)


def main(argv):
    out = os.path.join(HERE, "build", "sim")
    if "--set" in argv:
        v = argv[argv.index("--set") + 1]; argv = [a for a in argv if a not in ("--set", v)]
        for kv in v.split(","):
            k, x = kv.split("="); assert k in M.RANGES, k; SET[k] = float(x)
    if "--ben" in argv:
        argv = [a for a in argv if a != "--ben"]; SET.update({k: v for k, v in BEN.items() if k not in SET})
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]; argv = [a for a in argv if a not in ("--out", out)]
    names = list(PATHS) if not argv or argv == ["all"] else argv
    os.makedirs(out, exist_ok=True)
    for n in names:
        runs = {L: run(n, L) for L in LOOSE}
        for L, d in runs.items():
            json.dump(d, open(os.path.join(out, "%s_%d.json" % (n, L)), "w"))
        plot(n, runs, out)
        print("SIM", n, "->", out)


if __name__ == "__main__":
    main(sys.argv[1:])
