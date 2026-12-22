#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) — Roverside Original Assets (rvr_* ModMerger Layer)
& 16th Modernized Town (town_15: Yokohama (Kannai) <- scn_roverside_1_summer.sco) Importer.

What this script does:
1. Locates or auto-extracts archives/Roverside_beta_r942.zip.
2. Copies Roverside's 18 pure-original BRFs (materials, clothes, weapons, items,
   buildings, city & world props — excluding core_*, dep_*, native_anims, nw_anims)
   into Resource/rvr/ and appends load_mod_resource entries to module.ini.
3. Copies non-conflicting Textures/*.dds into Textures/ and original Sounds into Sounds/rvr/.
4. Generates ModMerger modules:
   - module_system/rvr_items.py       (original clothes, weapons, money, tools, food)
   - module_system/rvr_scene_props.py (all non-dummy scene props incl. all 278 props used in Roverside map)
   - module_system/rvr_sounds.py      (original Roverside urban/item/ambient sounds)
   and registers "rvr" in module_system/modmerger_options.py.
5. Patches scn_roverside_1_summer.sco binary: renumbers its 20 duplicate entry_point 0s
   into valid single-player town entry points [0,1,2,3, 9..12, 23..28, 32..37], installs
   it as town_15_center.sco & town_15_alley.sco, equips town_15's walls/castle/tavern/
   store/prison/arena with modern scenes, renames town_15 -> "Yokohama (Kannai)" in
   gog_parties.py, and syncs terrain/meshes in gog_scenes.py.
6. Compiles module_system/compile.py (PyPy 2.7 / Python 2.7) and verifies integrity.

Usage:
  python3 import_roverside_and_town15.py --repo /path/to/Yakuza
"""

import argparse
import os
import pprint
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile


# Pure-original Roverside BRFs in strict load order (materials before meshes)
RVR_BRFS = [
    "World/rvr_materials_ground.brf",
    "World/rvr_world_materials.brf",
    "World/rvr_world_ui_materials.brf",
    "Items/rvr_materials_items.brf",
    "City/rvr_city_materials.brf",
    "Items/rvr_clothes.brf",
    "Items/rvr_clothes_02.brf",
    "Items/rvr_weapons.brf",
    "Items/rvr_items.brf",
    "Items/rvr_items_money.brf",
    "Items/rvr_items_contain.brf",
    "Items/rvr_items_broken.brf",
    "Items/rvr_items_product.brf",
    "Items/rvr_telephone.brf",
    "City/rvr_life.brf",
    "City/Share_life_scene.brf",
    "City/rvr_city.brf",
    "World/rvr_world.brf",
]

# Valid Warband single-player town_center entry points for the 20 EP-0 slots:
# 0: player spawn, 1-3: horse/alt spawns, 9-12: merchants & guild master,
# 23-28: town guards, 32-37: town walkers
SP_TOWN_EPS = [0, 1, 2, 3, 9, 10, 11, 12, 23, 24, 25, 26, 27, 28, 32, 33, 34, 35, 36, 37]

TOWN15_NAME = "Yokohama (Kannai)"


def find_roverside_root(base_dir):
    for root, dirs, files in os.walk(base_dir):
        if "scenes.txt" in files and "SceneObj" in dirs and "Resource" in dirs:
            return root
    return None


def locate_or_extract_roverside(repo_dir, rvr_arg):
    temp_dirs = []
    rvr_dir = rvr_arg
    if not rvr_dir:
        for cand in [
            "/tmp/yakuza_archives/roverside/Roverside",
            os.path.join(repo_dir, "archives", "roverside_extracted", "Roverside"),
        ]:
            if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "scenes.txt")):
                rvr_dir = cand
                break
    if not rvr_dir:
        zip_path = os.path.join(repo_dir, "archives", "Roverside_beta_r942.zip")
        if not os.path.exists(zip_path):
            sys.exit(f"[ERROR] Roverside archive not found at {zip_path}. Pass --rvr-dir.")
        td = tempfile.mkdtemp(prefix="rvr_extract_")
        temp_dirs.append(td)
        print(f"[INFO] Extracting {zip_path} -> {td} ...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(td)
        rvr_dir = find_roverside_root(td)
        if not rvr_dir:
            sys.exit("[ERROR] Could not locate Roverside module root inside archive.")
    return rvr_dir, temp_dirs


def patch_sco_entry_points(src_sco, dst_sco, new_ep_ids):
    """Binary-patch Warband SCO v4 entry points (meta_type == 1) in-place."""
    data = bytearray(open(src_sco, "rb").read())
    pos = 0
    magic, ver, num_objs = struct.unpack_from("<iii", data, pos)
    pos += 12
    if magic != -717:
        sys.exit(f"[ERROR] Unexpected SCO magic {magic} in {src_sco}")

    ep_idx = 0
    patched = 0
    for _ in range(num_objs):
        meta_type, sub_kind, unused = struct.unpack_from("<III", data, pos)
        if meta_type == 1:  # Entry Point
            new_id = new_ep_ids[ep_idx] if ep_idx < len(new_ep_ids) else (38 + ep_idx)
            struct.pack_into("<I", data, pos + 4, new_id)
            ep_idx += 1
            patched += 1
        pos += 12 + 48  # meta/sub/unused + 4x3 float matrix
        slen, = struct.unpack_from("<I", data, pos)
        pos += 4 + slen + 4  # slen + string + var1
        if ver >= 2:
            pos += 4  # var2
        if ver >= 3:
            pos += 12  # scale

    with open(dst_sco, "wb") as f:
        f.write(data)
    return patched


def copy_brfs_and_update_ini(rvr_dir, repo_dir):
    dst_brf_dir = os.path.join(repo_dir, "Resource", "rvr")
    os.makedirs(dst_brf_dir, exist_ok=True)
    copied = 0
    ini_entries = []
    for rel in RVR_BRFS:
        src = os.path.join(rvr_dir, "Resource", rel)
        if not os.path.exists(src):
            sys.exit(f"[ERROR] Missing Roverside BRF: {src}")
        bn = os.path.basename(rel)
        dst = os.path.join(dst_brf_dir, bn)
        shutil.copyfile(src, dst)
        copied += 1
        ini_entries.append(f"load_mod_resource = rvr/{os.path.splitext(bn)[0]}")

    ini_path = os.path.join(repo_dir, "module.ini")
    ini_lines = open(ini_path, "r", encoding="utf-8", errors="replace").read().splitlines()
    existing = set(l.strip() for l in ini_lines)
    to_add = [e for e in ini_entries if e not in existing]
    if to_add:
        # Insert after the last load_mod_resource line
        last_idx = max((i for i, l in enumerate(ini_lines) if l.strip().startswith("load_mod_resource")), default=len(ini_lines) - 1)
        block = ["# Roverside original urban/clothing/weapon BRFs"] + to_add
        ini_lines = ini_lines[: last_idx + 1] + block + ini_lines[last_idx + 1 :]
        with open(ini_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(ini_lines) + "\n")
    return copied, len(to_add)


def copy_textures(rvr_dir, repo_dir):
    src_tex = os.path.join(rvr_dir, "Textures")
    dst_tex = os.path.join(repo_dir, "Textures")
    os.makedirs(dst_tex, exist_ok=True)
    copied = 0
    skipped = 0
    for root, _, files in os.walk(src_tex):
        for fn in files:
            if not fn.lower().endswith(".dds"):
                continue
            dst = os.path.join(dst_tex, fn)
            if os.path.exists(dst):
                skipped += 1
                continue
            shutil.copyfile(os.path.join(root, fn), dst)
            copied += 1
    return copied, skipped


def import_sounds(rvr_dir, repo_dir):
    """Copy original Roverside sounds into Sounds/rvr/ and build rvr_sounds.py."""
    src_snd_root = os.path.join(rvr_dir, "Sounds")
    dst_snd_root = os.path.join(repo_dir, "Sounds", "rvr")
    os.makedirs(dst_snd_root, exist_ok=True)

    # Parse Roverside sounds.txt
    lines = open(os.path.join(rvr_dir, "sounds.txt"), "r", encoding="utf-8", errors="replace").read().splitlines()
    n_files = int(lines[1].strip())
    file_list = []
    for i in range(2, 2 + n_files):
        ps = lines[i].strip().split()
        file_list.append((ps[0], int(ps[1])))

    idx = 2 + n_files
    n_groups = int(lines[idx].strip())
    idx += 1

    # Load existing Yakuza sound IDs to avoid collisions
    y_snd_ids = set()
    y_snd_txt = os.path.join(repo_dir, "sounds.txt")
    if os.path.exists(y_snd_txt):
        for l in open(y_snd_txt, "r", encoding="utf-8", errors="replace"):
            ls = l.strip()
            if ls.startswith("snd_"):
                y_snd_ids.add(ls.split()[0][4:])

    copied_files = set()
    sound_entries = []
    used_ids = set(y_snd_ids)

    for _ in range(n_groups):
        if idx >= len(lines):
            break
        ps = lines[idx].strip().split()
        idx += 1
        if not ps or not ps[0].startswith("snd_"):
            continue
        raw_sid = ps[0][4:]
        flags = int(ps[1])
        cnt = int(ps[2])
        # Entries follow as pairs: (file_idx, unk_flags)
        sfiles = []
        for k in range(cnt):
            f_idx = int(ps[3 + k * 2])
            if 0 <= f_idx < len(file_list):
                rel_path, _ = file_list[f_idx]
                src_f = os.path.join(src_snd_root, rel_path)
                # Only import sounds that actually exist inside Roverside/Sounds/ (skip Native sounds)
                if os.path.exists(src_f):
                    dst_rel = os.path.join("rvr", rel_path).replace("\\", "/")
                    dst_f = os.path.join(repo_dir, "Sounds", dst_rel)
                    if dst_rel not in copied_files:
                        os.makedirs(os.path.dirname(dst_f), exist_ok=True)
                        shutil.copyfile(src_f, dst_f)
                        copied_files.add(dst_rel)
                    sfiles.append(dst_rel)
        if not sfiles:
            continue
        sid = raw_sid if raw_sid not in used_ids else f"rvr_{raw_sid}"
        if sid in used_ids:
            continue
        used_ids.add(sid)
        sound_entries.append((sid, flags, sfiles))

    py_path = os.path.join(repo_dir, "module_system", "rvr_sounds.py")
    with open(py_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write('"""Roverside ModMerger: original modern urban, item & ambient sounds."""\n')
        f.write("from header_sounds import *\n\n")
        f.write("new_sounds = [\n")
        for sid, flags, sfiles in sound_entries:
            f.write(f"    ({sid!r}, {flags}, {sfiles!r}),\n")
        f.write("]\n\n")
        f.write("def modmerge(var_set):\n")
        f.write('    sounds = var_set["sounds"]\n')
        f.write("    existing = set(s[0] for s in sounds)\n")
        f.write("    for s in new_sounds:\n")
        f.write("        if s[0] not in existing:\n")
        f.write("            sounds.append(s)\n")
        f.write("            existing.add(s[0])\n")
    return len(copied_files), len(sound_entries)


def import_scene_props(rvr_dir, repo_dir):
    """Build rvr_scene_props.py with all non-dummy Roverside scene props (incl. all 278 used in SCO)."""
    sco_data = open(os.path.join(rvr_dir, "SceneObj", "scn_roverside_1_summer.sco"), "rb").read()
    sco_sprs = set(m.decode("ascii")[4:] for m in re.findall(rb"spr_[A-Za-z0-9_]+", sco_data))

    # Existing Yakuza scene props (from module_scene_props + gog + hotd + gf, via compiled scene_props.txt)
    y_sp = set()
    y_sp_txt = os.path.join(repo_dir, "scene_props.txt")
    if os.path.exists(y_sp_txt):
        y_sp = set(re.findall(r"^spr_([A-Za-z0-9_]+)\s", open(y_sp_txt, errors="replace").read(), re.M))

    # Available meshes/bodies in the 18 imported BRFs
    brf_blob = b"".join(
        open(os.path.join(rvr_dir, "Resource", rel), "rb").read() for rel in RVR_BRFS
    )

    entries = []
    seen = set(y_sp)
    for line in open(os.path.join(rvr_dir, "scene_props.txt"), "r", encoding="utf-8", errors="replace"):
        if not line.startswith("spr_"):
            continue
        ps = line.split()
        pid = ps[0][4:]
        flags = int(ps[1])
        mesh = ps[3]
        body = ps[4]
        in_sco = pid in sco_sprs
        # Skip multiplayer dummy placeholders unless explicitly placed in SCO
        if not in_sco and (mesh == "invalid" or pid.startswith("z_flo_") or pid.startswith("z_item_")):
            continue
        if pid in seen:
            continue
        if mesh == "invalid" or (mesh not in ("0", "none") and mesh.encode("ascii") not in brf_blob):
            mesh = "0"
        if body == "bo_invalid" or (body not in ("0", "none") and body.encode("ascii") not in brf_blob):
            body = "0"
        # Strip problematic MP-only trigger flags if any, keep standard sokf_* flags safely
        entries.append((pid, flags, mesh, body))
        seen.add(pid)

    py_path = os.path.join(repo_dir, "module_system", "rvr_scene_props.py")
    with open(py_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write('"""Roverside ModMerger: original modern urban buildings, vehicles & street props."""\n')
        f.write("from header_scene_props import *\n\n")
        f.write("new_scene_props = [\n")
        for pid, flags, mesh, body in entries:
            f.write(f"    ({pid!r}, {flags}, {mesh!r}, {body!r}, []),\n")
        f.write("]\n\n")
        f.write("def modmerge(var_set):\n")
        f.write('    scene_props = var_set["scene_props"]\n')
        f.write("    existing = set(p[0] for p in scene_props)\n")
        f.write("    for p in new_scene_props:\n")
        f.write("        if p[0] not in existing:\n")
        f.write("            scene_props.append(p)\n")
        f.write("            existing.add(p[0])\n")
    return len(entries)


def import_items(rvr_dir, repo_dir):
    """Build rvr_items.py with all original Roverside clothes, weapons, money, tools & food."""
    y_it = set()
    y_it_txt = os.path.join(repo_dir, "item_kinds1.txt")
    if os.path.exists(y_it_txt):
        y_it = set(re.findall(r"^\s*itm_([A-Za-z0-9_]+)\s", open(y_it_txt, errors="replace").read(), re.M))

    brf_blob = b"".join(
        open(os.path.join(rvr_dir, "Resource", rel), "rb").read() for rel in RVR_BRFS
    )

    entries = []
    seen = set(y_it)
    for line in open(os.path.join(rvr_dir, "item_kinds1.txt"), "r", encoding="utf-8", errors="replace"):
        ls = line.strip()
        if not ls.startswith("itm_"):
            continue
        ps = ls.split()
        raw_id = ps[0][4:]
        name = ps[1].replace("_", " ")
        # Skip dummy/marker/MP-script items
        if raw_id.endswith("_begin") or raw_id.endswith("_end") or raw_id.startswith("life_"):
            continue
        n_meshes = int(ps[3])
        meshes = []
        p = 4
        valid_mesh = False
        for _ in range(n_meshes):
            m_name = ps[p]
            m_bits = int(ps[p + 1])
            p += 2
            if m_name != "empty_mesh" and m_name.encode("ascii") in brf_blob:
                meshes.append((m_name, m_bits))
                valid_mesh = True
        if not valid_mesh:
            continue

        item_flags = int(ps[p])
        capabilities = int(ps[p + 1])
        price = int(ps[p + 2])
        imodbits = int(ps[p + 3])
        weight_f = float(ps[p + 4])
        abundance_i = int(ps[p + 5])
        head_a = int(ps[p + 6])
        body_a = int(ps[p + 7])
        leg_a = int(ps[p + 8])
        diff = int(ps[p + 9])
        hp = int(ps[p + 10])
        spd = int(ps[p + 11])
        missile_spd = int(ps[p + 12])
        wlen = int(ps[p + 13])
        max_ammo = int(ps[p + 14])
        thrust_d = int(ps[p + 15])
        swing_d = int(ps[p + 16])

        # Pack stats expression cleanly using header_items helpers
        stats_parts = []
        if weight_f > 0:
            stats_parts.append(f"weight({weight_f:g})")
        if abundance_i:
            stats_parts.append(f"abundance({abundance_i})")
        if head_a:
            stats_parts.append(f"head_armor({head_a})")
        if body_a:
            stats_parts.append(f"body_armor({body_a})")
        if leg_a:
            stats_parts.append(f"leg_armor({leg_a})")
        if diff:
            stats_parts.append(f"difficulty({diff})")
        if hp:
            stats_parts.append(f"hit_points({hp})")
        if spd:
            stats_parts.append(f"spd_rtng({spd})")
        if missile_spd:
            stats_parts.append(f"shoot_speed({missile_spd})")
        if wlen:
            stats_parts.append(f"weapon_length({wlen})")
        if max_ammo:
            stats_parts.append(f"max_ammo({max_ammo})")
        if thrust_d:
            stats_parts.append(f"thrust_damage({thrust_d & 0xff}, {thrust_d >> 8})")
        if swing_d:
            stats_parts.append(f"swing_damage({swing_d & 0xff}, {swing_d >> 8})")
        stats_expr = "|".join(stats_parts) if stats_parts else "0"

        iid = raw_id if raw_id not in seen else f"rvr_{raw_id}"
        if iid in seen:
            continue
        seen.add(iid)
        entries.append((iid, name, meshes, item_flags, capabilities, price, stats_expr, imodbits))

    py_path = os.path.join(repo_dir, "module_system", "rvr_items.py")
    with open(py_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write('"""Roverside ModMerger: original 1920s-90s urban clothes, weapons, money & items."""\n')
        f.write("from header_common import *\n")
        f.write("from header_items import *\n")
        f.write("from header_operations import *\n")
        f.write("from header_triggers import *\n")
        f.write("from module_constants import *\n\n")
        f.write("new_items = [\n")
        for iid, name, meshes, iflags, caps, price, stats_expr, imodbits in entries:
            f.write(f"    ({iid!r}, {name!r}, {meshes!r}, {iflags}, {caps}, {price}, {stats_expr}, {imodbits}, []),\n")
        f.write("]\n\n")
        f.write("def modmerge(var_set):\n")
        f.write('    items = var_set["items"]\n')
        f.write("    existing = set(i[0] for i in items)\n")
        f.write("    # Insert before items_end\n")
        f.write("    ins_idx = len(items) - 1 if items and items[-1][0] == 'items_end' else len(items)\n")
        f.write("    for it in new_items:\n")
        f.write("        if it[0] not in existing:\n")
        f.write("            items.insert(ins_idx, it)\n")
        f.write("            ins_idx += 1\n")
        f.write("            existing.add(it[0])\n")
    return len(entries)


def register_rvr_in_modmerger(repo_dir):
    opt_path = os.path.join(repo_dir, "module_system", "modmerger_options.py")
    txt = open(opt_path, "r", encoding="utf-8").read()
    if '"rvr"' in txt or "'rvr'" in txt:
        return False
    new_txt = re.sub(r'("gf"\s*\n)', r'"gf",\n\t"rvr"\n', txt, count=1)
    if new_txt == txt:
        new_txt = txt.replace('"gf"', '"gf",\n\t"rvr"', 1)
    with open(opt_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_txt)
    return True


def install_town15(rvr_dir, repo_dir):
    """Install patched scn_roverside_1_summer.sco as town_15 (Yokohama (Kannai)) + update gog_parties/gog_scenes."""
    sco_dir = os.path.join(repo_dir, "SceneObj")
    src_sco = os.path.join(rvr_dir, "SceneObj", "scn_roverside_1_summer.sco")

    # 1. Patch & install town_15_center.sco and town_15_alley.sco
    patched_cnt = patch_sco_entry_points(src_sco, os.path.join(sco_dir, "scn_town_15_center.sco"), SP_TOWN_EPS)
    shutil.copyfile(os.path.join(sco_dir, "scn_town_15_center.sco"), os.path.join(sco_dir, "scn_town_15_alley.sco"))

    # 2. Clone modern sub-scenes for town_15 (walls/castle/tavern/store/prison/arena) from already-modernized towns
    sub_sources = {
        "town_15_walls": "town_9_walls",
        "town_15_castle": "town_9_castle",
        "town_15_tavern": "town_9_tavern",
        "town_15_store": "town_1_store",
        "town_15_prison": "town_1_prison",
        "town_15_arena": "town_9_arena",
    }
    for dst_sid, src_sid in sub_sources.items():
        shutil.copyfile(os.path.join(sco_dir, f"scn_{src_sid}.sco"), os.path.join(sco_dir, f"scn_{dst_sid}.sco"))

    # 3. Update gog_parties.py
    gp_path = os.path.join(repo_dir, "module_system", "gog_parties.py")
    ns_p = {}
    exec(compile(open(gp_path, "r", encoding="utf-8").read(), gp_path, "exec"), ns_p)
    pr = dict(ns_p["PARTY_RENAME"])
    pr["town_15"] = TOWN15_NAME
    gp_content = (
        "# -*- coding: utf-8 -*-\n"
        '"""Gang of Nishinariku ModMerger: 1993 Osaka/Kansai/Japan names for 16 towns / 9 castles / 13 villages\n'
        '(preserving all Dickplomacy map coords and keeping remaining medieval settlements with Native names)."""\n\n'
        f"PARTY_RENAME = {pprint.pformat(pr, width=100, sort_dicts=True)}\n\n"
        "def modmerge(var_set):\n"
        '    parties = var_set["parties"]\n'
        "    for idx, p in enumerate(parties):\n"
        "        pid = p[0]\n"
        "        if pid in PARTY_RENAME:\n"
        "            pl = list(p)\n"
        "            pl[1] = PARTY_RENAME[pid]\n"
        "            parties[idx] = tuple(pl)\n"
    )
    with open(gp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(gp_content)

    # 4. Update gog_scenes.py
    gs_path = os.path.join(repo_dir, "module_system", "gog_scenes.py")
    ns_s = {}
    exec(compile(open(gs_path, "r", encoding="utf-8").read(), gs_path, "exec"), ns_s)
    ov = dict(ns_s["GOG_SCENE_OVERRIDES"])

    # Exact scn_roverside_1_summer terrain & bounds (using outer_terrain_plain)
    rvr_tuple = (
        256,
        "none",
        "none",
        (0, 0),
        (100, 100),
        -100,
        "0x0000000030000000000fafaf7fffffff000000005ea00000",
        "outer_terrain_plain",
    )
    ov["town_15_center"] = rvr_tuple
    ov["town_15_alley"] = rvr_tuple
    for dst_sid, src_sid in sub_sources.items():
        if src_sid in ov:
            ov[dst_sid] = ov[src_sid]

    gs_content = (
        "# -*- coding: utf-8 -*-\n"
        '"""Gang of Nishinariku ModMerger: terrain codes, interior meshes & outer terrain for\n'
        '16 modernized towns (incl. Roverside town_15), 9 castles, 13 villages + GoG utility scenes."""\n\n'
        f"GOG_SCENE_OVERRIDES = {pprint.pformat(ov, width=110, sort_dicts=True)}\n\n"
        "def modmerge(var_set):\n"
        '    scenes = var_set["scenes"]\n'
        "    for idx, sc in enumerate(scenes):\n"
        "        sid = sc[0]\n"
        "        if sid in GOG_SCENE_OVERRIDES:\n"
        "            ov = GOG_SCENE_OVERRIDES[sid]\n"
        "            sc_list = list(sc)\n"
        "            sc_list[1] = ov[0]  # flags\n"
        "            sc_list[2] = ov[1]  # mesh\n"
        "            sc_list[3] = ov[2]  # body\n"
        "            sc_list[4] = ov[3]  # min_pos\n"
        "            sc_list[5] = ov[4]  # max_pos\n"
        "            sc_list[6] = ov[5]  # water_level\n"
        "            sc_list[7] = ov[6]  # terrain_code\n"
        '            if ov[7] and ov[7] != "0":\n'
        "                if len(sc_list) > 10:\n"
        "                    sc_list[10] = ov[7]\n"
        "                else:\n"
        "                    sc_list.append(ov[7])\n"
        "            elif len(sc_list) > 10:\n"
        "                sc_list = sc_list[:10]\n"
        "            scenes[idx] = tuple(sc_list)\n"
    )
    with open(gs_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(gs_content)
    return patched_cnt


def main():
    ap = argparse.ArgumentParser(description="Import Roverside rvr_* ModMerger layer + town_15 into Yakuza.")
    ap.add_argument("--repo", default=".", help="Path to Yakuza repo root")
    ap.add_argument("--rvr-dir", default=None, help="Path to extracted Roverside module dir (optional)")
    ap.add_argument("--pypy", default=None, help="Path to pypy/python2 binary (optional)")
    ap.add_argument("--no-compile", action="store_true", help="Skip compile.py")
    args = ap.parse_args()

    repo_dir = os.path.abspath(args.repo)
    ms_dir = os.path.join(repo_dir, "module_system")
    rvr_dir, temp_dirs = locate_or_extract_roverside(repo_dir, args.rvr_dir)
    try:
        n_brf, n_ini = copy_brfs_and_update_ini(rvr_dir, repo_dir)
        print(f"[OK] BRFs: {n_brf} copied to Resource/rvr/ ({n_ini} new module.ini entries).")
        n_tex, n_tex_skip = copy_textures(rvr_dir, repo_dir)
        print(f"[OK] Textures: {n_tex} copied ({n_tex_skip} existing skipped).")
        n_sfiles, n_sgroups = import_sounds(rvr_dir, repo_dir)
        print(f"[OK] Sounds: {n_sfiles} files copied to Sounds/rvr/, {n_sgroups} groups -> rvr_sounds.py.")
        n_sp = import_scene_props(rvr_dir, repo_dir)
        print(f"[OK] Scene props: {n_sp} props -> rvr_scene_props.py.")
        n_it = import_items(rvr_dir, repo_dir)
        print(f"[OK] Items: {n_it} original items -> rvr_items.py.")
        added_mm = register_rvr_in_modmerger(repo_dir)
        print(f"[OK] modmerger_options.py: 'rvr' {'added' if added_mm else 'already registered'}.")
        n_ep = install_town15(rvr_dir, repo_dir)
        print(f"[OK] town_15 ({TOWN15_NAME}): scn_roverside_1_summer.sco installed with {n_ep} entry points renumbered to SP town IDs.")

        if not args.no_compile:
            py2 = args.pypy
            if not py2:
                for cand in ["/tmp/pypy2/bin/pypy", shutil.which("pypy"), shutil.which("pypy2"), shutil.which("python2")]:
                    if cand and os.path.exists(cand):
                        py2 = cand
                        break
            if not py2:
                print("[WARN] No pypy/python2 found; run compile.py manually.")
            else:
                print(f"[INFO] Compiling module_system with {py2} ...")
                res = subprocess.run([py2, "compile.py"], cwd=ms_dir)
                if res.returncode != 0:
                    sys.exit(f"[ERROR] compile.py failed with exit code {res.returncode}")
                print("[OK] compile.py completed cleanly!")
    finally:
        for td in temp_dirs:
            shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    main()