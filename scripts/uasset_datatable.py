#!/usr/bin/env python3
"""New cooked DataTables from Python values: the generic writer (new_datatable / *_prop / finish_table) and make_mod_table
(TKA_Mod_Table, the table the game lists a mod pak by). Byte layout and import/preload patterns follow the sample mod tables."""
import struct, os
from uasset_pkg import Package, Export, write_fstr

STRUCTS = {
    "DLC_Struct": "/Game/Project/Tables/DLC_Struct",
    "ClothesGroupStruct": "/Game/Project/Clothes/ClothesGroupStruct",
    "ClothesStruct": "/Game/Project/Clothes/ClothesStruct",
    "SkinStruct": "/Game/Project/Tables/SkinStruct",
}
T = {  # property tag names (struct GUID suffixes of game version 0.6.x)
    "Caption": "Caption_2_CF40F849410064585CC285AFBAD051F2", "Desc": "Desc_19_4AD3659040D04182C7F9D9AD8B806911",
    "Version": "Version_22_F42E252047240C6B9DE76395F37B9ED2", "Tables": "Tables_21_CE3E42574FF40670AE5465BCDC6ABBCB",
    "GroupName": "GroupName_7_8AA0AAEA40546BF0AD7B10B1731CEFB1", "Owning": "Owning_11_3A6836014E272C16301F7F8FAC7D5CC4",
    "icon": "icon_8_4C4B98104788963F3C3C0AAA93BA7643", "diffusetexture": "diffusetexture_5_444E164149587AAB9A4CDA82DA6B8F27",
    "normaltexture": "normaltexture_7_0DB866674611FAB2B77D06A399E20AAB",
}


def _fn(pkg, s):
    return struct.pack("<ii", pkg.name_index(s), 0)


def _tag(pkg, name, typ, size, extra=b""):
    return _fn(pkg, name) + _fn(pkg, typ) + struct.pack("<ii", size, 0) + extra + b"\0"


def text_prop(pkg, tag, s):
    v = struct.pack("<Ibi", 2, -1, 1) + write_fstr(s)
    return _tag(pkg, tag, "TextProperty", len(v)) + v


def bool_prop(pkg, tag, v):
    return _fn(pkg, tag) + _fn(pkg, "BoolProperty") + struct.pack("<ii", 0, 0) + (b"\1" if v else b"\0") + b"\0"


def float_prop(pkg, tag, v):
    return _tag(pkg, tag, "FloatProperty", 4) + struct.pack("<f", v)


def int_prop(pkg, tag, v):
    return _tag(pkg, tag, "IntProperty", 4) + struct.pack("<i", v)


def name_prop(pkg, tag, value):
    return _tag(pkg, tag, "NameProperty", 8) + _fn(pkg, value)


def vector_prop(pkg, tag, xyz):
    """StructProperty Vector: tag + struct name + zero struct GUID, then 3 floats (native serialisation)."""
    v = struct.pack("<fff", *xyz)
    return _tag(pkg, tag, "StructProperty", len(v), _fn(pkg, "Vector") + b"\0" * 16) + v


def name_array_prop(pkg, tag, values):
    v = struct.pack("<i", len(values)) + b"".join(_fn(pkg, x) for x in values)
    return _tag(pkg, tag, "ArrayProperty", len(v), _fn(pkg, "NameProperty")) + v


def object_prop(pkg, tag, import_index):
    refs = pkg.__dict__.setdefault("_row_refs", [])
    if import_index < 0 and import_index not in refs and tag != "RowStruct":
        refs.append(import_index)
    return _tag(pkg, tag, "ObjectProperty", 4) + struct.pack("<i", import_index)


def end_props(pkg):
    return _fn(pkg, "None")


def new_datatable(package_path, object_name, struct_package, struct_name):
    pkg = Package()
    pkg.guid = os.urandom(16)
    eng = pkg.add_import("/Script/CoreUObject", "Package", 0, "/Script/Engine")
    cls = pkg.add_import("/Script/CoreUObject", "Class", eng, "DataTable")
    cdo = pkg.add_import("/Script/Engine", "DataTable", eng, "Default__DataTable")
    spkg = pkg.add_import("/Script/CoreUObject", "Package", 0, struct_package)
    sidx = pkg.add_import("/Script/Engine", "UserDefinedStruct", spkg, struct_name)
    pkg.name_index(package_path); pkg.name_index("/Script/CoreUObject")
    pkg.exports.append(Export(cls, 0, cdo, 0, object_name, 0, 0xb, b""))
    pkg.depends = [[]]
    pkg.generations = [(1, 0)]
    return pkg, sidx


def split_fname(s):
    """(base, number) of a name the way the engine stores it: a trailing "_<digits>" becomes the number + 1 ("Skin_0" -> ("Skin", 1)),
    except digits with a leading zero ("Tex_01") or none at all. The game's SkinTable carries its icons /Game/.../Icon/Skin_0..4 so;
    an import written as plain "Skin_0" (number 0) is a different name and the engine does not find the texture (no picture on the
    skin tile, play test 2026-12-18)."""
    base, sep, digits = s.rpartition("_")
    if not sep or not base or not digits.isdigit() or (len(digits) > 1 and digits[0] == "0"):
        return s, 0
    return base, int(digits) + 1


def _import(pkg, class_package, class_name, outer, name):
    base, num = split_fname(name)
    k = pkg.find_import(class_name, base, outer, num)
    if k:
        return k
    k = pkg.add_import(class_package, class_name, outer, base); pkg.imports[-k - 1].object_number = num
    return k


def texture_import(pkg, package_path, object_name=None, class_name="Texture2D"):
    """Import of an asset in another package (a texture by default; a SoundCue / SoundWave for the sound table). Package and object
    names are split like the engine's (split_fname)."""
    p = _import(pkg, "/Script/CoreUObject", "Package", 0, package_path)
    return _import(pkg, "/Script/Engine", class_name, p, object_name or package_path.rsplit("/", 1)[1])


def finish_table(pkg, struct_index, rows):
    header = object_prop(pkg, "RowStruct", struct_index) + end_props(pkg) + struct.pack("<i", 0)
    body = struct.pack("<i", len(rows)) + b"".join(_fn(pkg, name) + data for name, data in rows)
    e = pkg.exports[0]
    e.data = header + body
    refs = [i for i in getattr(pkg, "_row_refs", []) if i != struct_index]   # collected by object_prop(), order = first occurrence
    e.deps_ser_before_ser = [struct_index]
    e.deps_create_before_ser = refs
    e.deps_ser_before_create = [pkg.find_import("Class", "DataTable"), pkg.find_import("DataTable", "Default__DataTable")]
    e.deps_create_before_create = []
    pkg.generations = [(1, len(pkg.names))]
    return pkg


def make_mod_table(package_dir, caption, desc, tables, version=1.0):
    pkg, s = new_datatable(package_dir + "/TKA_Mod_Table", "TKA_Mod_Table", STRUCTS["DLC_Struct"], "DLC_Struct")
    row = text_prop(pkg, T["Caption"], caption) + text_prop(pkg, T["Desc"], desc) + float_prop(pkg, T["Version"], version) \
        + name_array_prop(pkg, T["Tables"], tables) + end_props(pkg)
    return finish_table(pkg, s, [(package_dir.rsplit("/", 1)[1], row)])


def make_body_scale_table(package_dir, defaults, gaze=None):
    """Body_Scale (row struct S_BodyScale from AltUI.pak): one row 'Default' with the body's bone-scale defaults (ABP_BodyScale
    variables) and its gaze angles (gaze: {GazeLeftDeg, ...} from gazemeasure; None = not measured -> 0)."""
    import bodyscale_groups as bg
    pkg, s = new_datatable(package_dir + "/" + bg.TABLE_NAME, bg.TABLE_NAME, bg.STRUCT_PATH, "S_BodyScale")
    row = b"".join(vector_prop(pkg, internal, defaults[var]) if kind == "vector" else float_prop(pkg, internal, float((gaze or {}).get(var, 0.0)))
                   for var, internal, kind in bg.struct_members()) + end_props(pkg)
    return finish_table(pkg, s, [(bg.ROW_NAME, row)])


def make_face_morphs_table(package_dir, version, lid_rows):
    """Face_Morphs (row struct S_FaceMorph from AltUI.pak): row 'Default' carries the face morph version, one row per eye morph its lid move."""
    import facemorph as fm
    pkg, s = new_datatable(package_dir + "/" + fm.TABLE_NAME, fm.TABLE_NAME, fm.STRUCT_PATH, "S_FaceMorph")

    def row(vals):
        out = b""
        for i, (n, t) in enumerate(fm.MEMBERS):
            tag = fm.member_internal(i, n); v = vals.get(n)
            if t == "int": out += int_prop(pkg, tag, int(v or 0))
            elif t == "vector": out += vector_prop(pkg, tag, v or [0.0, 0.0, 0.0])
            else: out += float_prop(pkg, tag, float(v or 0.0))
        return out + end_props(pkg)
    rows = [(fm.ROW_DEFAULT, row({"Version": version}))] + [(k, row(v)) for k, v in sorted(lid_rows.items())]
    return finish_table(pkg, s, rows)


def make_skin_table(package_dir, rows, diffuse_obj=None, table_name="Mod_SkinTable"):
    """A table with the game's SkinStruct (icon, diffuse, normal): Mod_SkinTable (rows the game's loader merges into SkinTable) or a
    body chip's <chip>_Skins. rows = (row, icon package, icon object, diffuse package, normal package[, diffuse object[, normal
    object]]); an object name left out is the last part of its package path (diffuse_obj: the same diffuse object for every row)."""
    pkg, s = new_datatable(package_dir + "/" + table_name, table_name, STRUCTS["SkinStruct"], "SkinStruct")
    out = []
    for name, icon_pkg, icon_obj, diffuse_pkg, normal_pkg, *objs in rows:
        d_obj = objs[0] if objs else diffuse_obj
        n_obj = objs[1] if len(objs) > 1 else None
        data = object_prop(pkg, T["icon"], texture_import(pkg, icon_pkg, icon_obj)) \
            + object_prop(pkg, T["diffusetexture"], texture_import(pkg, diffuse_pkg, d_obj)) \
            + object_prop(pkg, T["normaltexture"], texture_import(pkg, normal_pkg, n_obj)) + end_props(pkg)
        out.append((name, data))
    return finish_table(pkg, s, out)
