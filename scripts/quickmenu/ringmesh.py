# Editor script (scripts/quickmenu/ringmesh.sh runs it through scripts/edtest.sh): the mesh of the rotation rings
# (assets/gen/rings.py). /Game/Mod/AltUI/Mesh/SM_Ring - a thin torus, major radius 50 cm, about the Z axis, no collision.
# The game ships no ring mesh. Built from an OBJ written here (no hand work, the same every time) and imported; the script
# then checks the result's bounds, because importers like to turn or scale what they read.
import math, os
import unreal
EAL = unreal.EditorAssetLibrary
PATH = "/Game/Mod/AltUI/Mesh/SM_Ring"
R, TUBE, SEG, SIDES = 50.0, 1.8, 64, 10   # cm; segments around the ring / around the tube


def torus_obj(axis="z"):
    """OBJ text of the torus about `axis`, with normals, quads split into triangles."""
    vs, ns, fs = [], [], []
    for i in range(SEG):
        a = 2 * math.pi * i / SEG; ca, sa = math.cos(a), math.sin(a)
        for j in range(SIDES):
            b = 2 * math.pi * j / SIDES; cb, sb = math.cos(b), math.sin(b)
            p = ((R + TUBE * cb) * ca, (R + TUBE * cb) * sa, TUBE * sb); n = (cb * ca, cb * sa, sb)
            if axis == "y": p, n = (p[0], p[2], -p[1]), (n[0], n[2], -n[1])
            vs.append(p); ns.append(n)
    for i in range(SEG):
        for j in range(SIDES):
            a, b = i * SIDES + j, ((i + 1) % SEG) * SIDES + j; c, d = ((i + 1) % SEG) * SIDES + (j + 1) % SIDES, i * SIDES + (j + 1) % SIDES
            fs += [(a, b, c), (a, c, d)]
    out = ["o SM_Ring"] + ["v %.5f %.5f %.5f" % p for p in vs] + ["vn %.5f %.5f %.5f" % n for n in ns] + ["vt 0 0"]
    out += ["f " + " ".join("%d/1/%d" % (k + 1, k + 1) for k in f) for f in fs]
    return "\n".join(out) + "\n"


def bounds(mesh):
    b = mesh.get_bounding_box(); return (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)


def import_obj(axis):
    f = os.path.join(unreal.Paths.project_saved_dir(), "SM_Ring.obj"); open(f, "w").write(torus_obj(axis))
    if EAL.does_asset_exist(PATH): EAL.delete_asset(PATH)
    t = unreal.AssetImportTask(); t.set_editor_property("filename", f); t.set_editor_property("destination_path", PATH.rsplit("/", 1)[0])
    t.set_editor_property("destination_name", "SM_Ring"); t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
    o = unreal.FbxImportUI(); o.set_editor_property("import_mesh", True); o.set_editor_property("import_as_skeletal", False); o.set_editor_property("import_materials", False)
    o.set_editor_property("import_textures", False); o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = o.static_mesh_import_data; sm.set_editor_property("auto_generate_collision", False); sm.set_editor_property("generate_lightmap_u_vs", False)
    sm.set_editor_property("combine_meshes", True); sm.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    t.set_editor_property("options", o)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return EAL.load_asset(PATH)


def main():
    mesh = None
    for axis in ("z", "y"):   # whichever way the importer turns it: the ring must end flat in Z
        mesh = import_obj(axis)
        if mesh is None: unreal.log_warning("EDTEST FAIL ring mesh: nothing imported"); return
        x, y, z = bounds(mesh); unreal.log_warning("EDTEST step ring mesh axis=%s bounds %.2f %.2f %.2f" % (axis, x, y, z))
        if z < 5.0: break
    x, y, z = bounds(mesh); want = 2 * (R + TUBE)
    ok = abs(x - want) < 0.5 and abs(y - want) < 0.5 and abs(z - 2 * TUBE) < 0.2
    EAL.save_asset(PATH)
    unreal.log_warning("EDTEST %s ring mesh %.2f x %.2f x %.2f cm (want %.2f x %.2f x %.2f)" % ("PASS" if ok else "FAIL", x, y, z, want, want, 2 * TUBE))


try:
    main()
except Exception:
    import traceback; unreal.log_warning("EDTEST FAIL exception: " + traceback.format_exc().replace("\n", " | "))
