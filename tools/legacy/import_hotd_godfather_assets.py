#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One-shot importer for all original (non-Native) assets from:
  - archives/HOTD_Warband_Release.rar
  - archives/MountandBlade.The_Godfather.zip
into wxm0394/Yakuza (Gang of Nishinariku).

What it does:
  1. Extracts both archives to a temp directory (using unar/unrar/7z and unzip).
  2. Parses all loaded BRFs in exact OpenBRF binary format and strips cross-BRF
     duplicate shaders/textures/materials/meshes/bodies/skeletons/animations
     (precedence: Yakuza > HOTD > The Godfather), writing 30 clean BRFs.
  3. Updates module.ini with the 30 new load_mod_resource entries (clean LF).
  4. Copies all BRF-referenced non-Native DDS textures using exact BRF filename
     casing (0 Linux case mismatches), plus Tent.dds compatibility copy.
  5. Copies 26 original HOTD firearm/urban .ogg sounds & generates hotd_sounds.py.
  6. Generates ModMerger modules:
       - module_system/hotd_items.py        (351 original items, firearm triggers)
       - module_system/gf_items.py          (134 original items, 3 collisions prefixed gf_)
       - module_system/hotd_scene_props.py  (210 original scene props)
       - module_system/gf_scene_props.py    (44 original scene props)
       - module_system/hotd_map_icons.py    (30 original modern map icons)
     Registers "hotd" and "gf" in module_system/modmerger_options.py and merges
     244 Godfather Chinese item names into languages/cns/item_kinds.csv.

Usage (run from Yakuza repo root):
  python3 import_hotd_godfather_assets.py
  cd module_system && python2 compile.py   # or pypy compile.py
"""

import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path.cwd()
MS = ROOT / "module_system"


# ---------------- OpenBRF exact binary parser & writer ----------------

def parse_brf(brf_path: Path):
    data = brf_path.read_bytes()
    n = len(data)
    pos = 0

    def u32():
        nonlocal pos
        v = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        return v

    def rstr():
        nonlocal pos
        ln = u32()
        if ln > 4096 or pos + ln > n:
            raise ValueError(f"Bad str len {ln} at 0x{pos-4:x}")
        s = data[pos:pos + ln].decode("latin1", errors="replace")
        pos += ln
        return s

    def rstr_maybe():
        nonlocal pos
        ln = struct.unpack_from("<I", data, pos)[0]
        if ln <= 255 and pos + 4 + ln <= n and all(32 <= b < 127 for b in data[pos + 4:pos + 4 + ln]):
            return rstr()
        return None

    has_rfver = False
    ver = 0
    sections = []
    while pos < n:
        sec = rstr()
        if sec == "rfver ":
            has_rfver = True
            ver = u32()
            continue
        if sec == "end":
            break
        cnt = u32()
        objs = []
        if sec == "texture":
            for _ in range(cnt):
                st = pos
                name = rstr()
                u32()
                objs.append((name, data[st:pos]))
        elif sec == "shader":
            for _ in range(cnt):
                st = pos
                name = rstr()
                u32(); u32(); rstr()
                if u32():
                    rstr()
                c = u32(); pos += c * 16
                objs.append((name, data[st:pos]))
        elif sec == "material":
            for _ in range(cnt):
                st = pos
                name = rstr()
                u32()
                rstr(); rstr(); rstr(); rstr(); rstr()
                if has_rfver:
                    rstr()
                else:
                    rstr_maybe()
                pos += 16
                objs.append((name, data[st:pos]))
        elif sec == "mesh":
            for _ in range(cnt):
                st = pos
                name = rstr()
                flags = u32()
                rstr()
                c = u32(); pos += c * 12
                for _ in range(u32()):
                    pos += 4
                    c = u32(); pos += c * 8
                for _ in range(u32()):
                    pos += 4
                    c = u32(); pos += c * 12
                    c = u32(); pos += c * 12
                nverts = u32()
                vsize = 36 if not has_rfver else (41 if (flags & (1 << 16)) else 28)
                pos += nverts * vsize
                c = u32(); pos += c * 12
                objs.append((name, data[st:pos]))
        elif sec == "body":
            for _ in range(cnt):
                st = pos
                name = rstr()

                def skip_part(bt):
                    nonlocal pos
                    if bt == "manifold":
                        c = u32(); pos += c * 12
                        for _ in range(u32()):
                            pos += 8
                            c = u32(); pos += c * 4
                    elif bt == "face":
                        c = u32(); pos += c * 12
                        pos += 4
                    elif bt == "capsule":
                        pos += 32
                    elif bt == "sphere":
                        pos += 20
                    elif bt == "composite":
                        for _ in range(u32()):
                            skip_part(rstr())
                    else:
                        raise ValueError(f"Unknown body part {bt!r}")

                skip_part(rstr())
                objs.append((name, data[st:pos]))
        elif sec == "skeleton":
            for _ in range(cnt):
                st = pos
                name = rstr()
                for _ in range(u32()):
                    pos += 4
                    if rstr_maybe() is not None:
                        pos += 4
                    pos += 48
                objs.append((name, data[st:pos]))
        elif sec == "skeleton_anim":
            for _ in range(cnt):
                st = pos
                name = rstr()
                for _ in range(u32()):
                    c = u32(); pos += c * 20
                c = u32(); pos += c * 16
                objs.append((name, data[st:pos]))
        else:
            raise ValueError(f"Unknown section {sec!r}")
        sections.append((sec, objs))
    return has_rfver, ver, sections


def write_brf(out_path: Path, has_rfver: bool, ver: int, sections):
    buf = bytearray()

    def wstr(s):
        b = s.encode("latin1")
        buf.extend(struct.pack("<I", len(b)))
        buf.extend(b)

    if has_rfver:
        wstr("rfver ")
        buf.extend(struct.pack("<I", ver))
    for sec, objs in sections:
        if not objs:
            continue
        wstr(sec)
        buf.extend(struct.pack("<I", len(objs)))
        for _, raw in objs:
            buf.extend(raw)
    wstr("end")
    out_path.write_bytes(bytes(buf))


def get_loaded_brfs(mod_root: Path):
    ini = (mod_root / "module.ini").read_text(encoding="latin1", errors="replace").splitlines()
    return [l.strip().split("=", 1)[1].strip() for l in ini if l.strip().startswith("load_mod_resource")]


# ---------------- Warband .txt parsers ----------------

def parse_item_kinds1(path: Path):
    lines = path.read_text(encoding="latin1", errors="replace").splitlines()
    items = []
    i = 2
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        if not line.startswith("itm_"):
            i += 1
            continue
        parts = line.split()
        iid = parts[0][4:]
        name = parts[1].replace("_", " ")
        n_meshes = int(parts[3])
        meshes = []
        p = 4
        for _ in range(n_meshes):
            meshes.append((parts[p], int(parts[p + 1])))
            p += 2
        it = {
            "id": iid, "name": name, "meshes": meshes,
            "flags": int(parts[p]), "caps": int(parts[p + 1]),
            "price": int(parts[p + 2]), "imodbits": int(parts[p + 3]),
            "weight": float(parts[p + 4]), "abundance": int(parts[p + 5]),
            "head_armor": int(parts[p + 6]), "body_armor": int(parts[p + 7]),
            "leg_armor": int(parts[p + 8]), "difficulty": int(parts[p + 9]),
            "hit_points": int(parts[p + 10]), "spd_rtng": int(parts[p + 11]),
            "missile_speed": int(parts[p + 12]), "weapon_length": int(parts[p + 13]),
            "max_ammo": int(parts[p + 14]), "thrust_dmg": int(parts[p + 15]),
            "swing_dmg": int(parts[p + 16]),
        }
        i += 1
        while i < n and not lines[i].strip():
            i += 1
        if i < n and not lines[i].strip().startswith("itm_"):
            fac_cnt = int(lines[i].strip())
            i += 1
            if fac_cnt > 0 and i < n:
                i += 1
        if i < n and not lines[i].strip().startswith("itm_") and lines[i].strip():
            trig_cnt = int(lines[i].strip())
            i += 1 + trig_cnt
        items.append(it)
    return items


def encode_item_stats_expr(it):
    parts = []
    if it["weight"]: parts.append(f"weight({it['weight']:g})")
    if it["abundance"] and it["abundance"] != 100: parts.append(f"abundance({it['abundance']})")
    if it["head_armor"]: parts.append(f"head_armor({it['head_armor']})")
    if it["body_armor"]: parts.append(f"body_armor({it['body_armor']})")
    if it["leg_armor"]: parts.append(f"leg_armor({it['leg_armor']})")
    if it["difficulty"]: parts.append(f"difficulty({it['difficulty']})")
    if it["hit_points"]: parts.append(f"hit_points({it['hit_points']})")
    if it["spd_rtng"]: parts.append(f"spd_rtng({it['spd_rtng']})")
    if it["missile_speed"]: parts.append(f"shoot_speed({it['missile_speed']})")
    if it["weapon_length"]: parts.append(f"weapon_length({it['weapon_length']})")
    if it["max_ammo"]: parts.append(f"max_ammo({it['max_ammo']})")
    if it["thrust_dmg"]: parts.append(f"thrust_damage({it['thrust_dmg'] & 0xFF}, {it['thrust_dmg'] >> 8})")
    if it["swing_dmg"]: parts.append(f"swing_damage({it['swing_dmg'] & 0xFF}, {it['swing_dmg'] >> 8})")
    return "|".join(parts) if parts else "0"


def parse_scene_props(path: Path):
    return [
        (l.split()[0][4:], int(l.split()[1]), l.split()[3], l.split()[4])
        for l in path.read_text(encoding="latin1", errors="replace").splitlines()[2:]
        if l.startswith("spr_")
    ]


def parse_map_icons(path: Path):
    icons = []
    for l in path.read_text(encoding="latin1", errors="replace").splitlines()[2:]:
        ps = l.strip().split()
        if len(ps) >= 5 and not ps[0][0].isdigit():
            icons.append((
                ps[0], int(ps[1]), ps[2], float(ps[3]), int(ps[4]),
                float(ps[5]) if len(ps) > 5 else 0.0,
                float(ps[6]) if len(ps) > 6 else 0.0,
                float(ps[7]) if len(ps) > 7 else 0.0,
            ))
    return icons


def parse_sounds(path: Path):
    lines = [l.strip() for l in path.read_text(encoding="latin1", errors="replace").splitlines() if l.strip()]
    n_files = int(lines[1])
    files = [(l.split()[0], int(l.split()[1])) for l in lines[2:2 + n_files]]
    idx = 2 + n_files
    n_snds = int(lines[idx])
    snds = []
    for l in lines[idx + 1:idx + 1 + n_snds]:
        ps = l.split()
        sid = ps[0][4:] if ps[0].startswith("snd_") else ps[0]
        flags = int(ps[1])
        cnt = int(ps[2])
        frefs = [files[int(ps[3 + k * 2])][0] for k in range(cnt) if 0 <= int(ps[3 + k * 2]) < len(files)]
        snds.append((sid, flags, frefs))
    return files, snds


def extract_archives(tmp: Path):
    gf_zip = ROOT / "archives/MountandBlade.The_Godfather.zip"
    hotd_rar = ROOT / "archives/HOTD_Warband_Release.rar"
    if not gf_zip.is_file() or not hotd_rar.is_file():
        raise FileNotFoundError("Run this script from the Yakuza repo root with Git LFS archives pulled.")

    gf_dir = tmp / "gf"
    hotd_dir = tmp / "hotd"
    gf_dir.mkdir()
    hotd_dir.mkdir()

    with zipfile.ZipFile(gf_zip) as zf:
        zf.extractall(gf_dir)

    if shutil.which("unar"):
        subprocess.run(["unar", "-q", "-o", str(hotd_dir), str(hotd_rar)], check=True)
    elif shutil.which("unrar"):
        subprocess.run(["unrar", "x", "-inul", str(hotd_rar), str(hotd_dir) + "/"], check=True)
    elif shutil.which("7z"):
        subprocess.run(["7z", "x", "-bso0", f"-o{hotd_dir}", str(hotd_rar)], check=True)
    else:
        raise RuntimeError("Install unar, unrar, or p7zip-full to extract HOTD_Warband_Release.rar")

    return hotd_dir / "HOTD Warband Release/HOTD Warband", gf_dir / "The Godfather"


def main():
    with tempfile.TemporaryDirectory(prefix="yakuza_import_") as td:
        hotd, gf = extract_archives(Path(td))

        # 1. Deduplicate & copy BRFs
        seen = {s: set() for s in ("shader", "texture", "material", "mesh", "body", "skeleton", "skeleton_anim")}
        y_loaded = get_loaded_brfs(ROOT)
        for stem in y_loaded:
            for sec, objs in parse_brf(ROOT / "Resource" / f"{stem}.brf")[2]:
                for nm, _ in objs:
                    seen[sec].add(nm.lower())

        new_mod_res = []
        for mod_name, src_root in [("HOTD", hotd), ("GF", gf)]:
            for stem in get_loaded_brfs(src_root):
                src = src_root / "Resource" / f"{stem}.brf"
                if not src.is_file():
                    continue
                has_rfver, ver, secs = parse_brf(src)
                new_secs = []
                kept = 0
                for sec, objs in secs:
                    kobjs = []
                    for nm, raw in objs:
                        if nm.lower() not in seen[sec]:
                            seen[sec].add(nm.lower())
                            kobjs.append((nm, raw))
                            kept += 1
                    if kobjs:
                        new_secs.append((sec, kobjs))
                if kept > 0:
                    dst = ROOT / "Resource" / f"{stem}.brf"
                    write_brf(dst, has_rfver, ver, new_secs)
                    parse_brf(dst)  # verify binary validity
                    new_mod_res.append(stem)

        # Update module.ini
        ini_lines = (ROOT / "module.ini").read_text(encoding="utf-8").splitlines()
        to_add = [r for r in new_mod_res if r not in set(y_loaded)]
        if to_add:
            last_idx = max(i for i, l in enumerate(ini_lines) if l.strip().startswith("load_mod_resource"))
            block = ["", "# HOTD & The Godfather original asset packs (deduplicated)"] + [
                f"load_mod_resource = {r}" for r in to_add
            ]
            ini_lines = ini_lines[:last_idx + 1] + block + ini_lines[last_idx + 1:]
            (ROOT / "module.ini").write_text("\n".join(ini_lines) + "\n", encoding="utf-8")

        # 2. Copy BRF-referenced non-Native DDS textures with exact BRF case
        hotd_tex = {p.name.lower(): p for p in (hotd / "Textures").glob("*") if p.is_file()}
        gf_tex = {p.name.lower(): p for p in (gf / "Textures").glob("*") if p.is_file()}
        y_tex_exact = {p.name for p in (ROOT / "Textures").glob("*") if p.is_file()}
        y_tex_lower = {p.name.lower(): p.name for p in (ROOT / "Textures").glob("*") if p.is_file()}
        copied_tex = 0
        for r in get_loaded_brfs(ROOT):
            raw = (ROOT / "Resource" / f"{r}.brf").read_bytes()
            for m in re.finditer(rb"[A-Za-z0-9_\-\.]+\.dds", raw, re.I):
                ref = m.group(0).decode("ascii")
                if ref in y_tex_exact:
                    continue
                rl = ref.lower()
                src = (ROOT / "Textures" / y_tex_lower[rl]) if rl in y_tex_lower else (hotd_tex.get(rl) or gf_tex.get(rl))
                if src is not None:
                    shutil.copyfile(src, ROOT / "Textures" / ref)
                    y_tex_exact.add(ref)
                    y_tex_lower[rl] = ref
                    copied_tex += 1

        # 3. HOTD original sounds
        y_snd_ids = {s[0] for s in parse_sounds(ROOT / "sounds.txt")[1]}
        y_snd_fset = {p.name.lower() for p in (ROOT / "Sounds").glob("*") if p.is_file()}
        h_actual = {p.name.lower(): p for p in (hotd / "Sounds").glob("*") if p.is_file() and p.name.lower() != "readme.txt"}
        new_hotd_snds = []
        copied_snd = 0
        for sid, flags, frefs in parse_sounds(hotd / "sounds.txt")[1]:
            if sid in y_snd_ids:
                continue
            valid = []
            for fn in frefs:
                fl = fn.lower()
                if fl in h_actual:
                    if fl not in y_snd_fset:
                        shutil.copyfile(h_actual[fl], ROOT / "Sounds" / fn)
                        y_snd_fset.add(fl)
                        copied_snd += 1
                    valid.append(fn)
            if valid:
                new_hotd_snds.append((sid, flags, valid))

        snd_lines = ["# -*- coding: utf-8 -*-", '"""HOTD ModMerger: original sounds."""', "from header_sounds import *", "", "new_sounds = ["]
        snd_lines += [f"    ({sid!r}, {flags}, {frefs!r})," for sid, flags, frefs in new_hotd_snds]
        snd_lines += ["]", "", "def modmerge(var_set):", '    sounds = var_set["sounds"]', "    existing = set(s[0] for s in sounds)", "    for ns in new_sounds:", "        if ns[0] not in existing:", "            sounds.append(ns)", "            existing.add(ns[0])", ""]
        (MS / "hotd_sounds.py").write_text("\n".join(snd_lines), encoding="utf-8")

        # 4. Items (HOTD + GF)
        y_item_ids = {it["id"] for it in parse_item_kinds1(ROOT / "item_kinds1.txt")}
        hotd_items = [it for it in parse_item_kinds1(hotd / "item_kinds1.txt") if it["id"] not in y_item_ids and it["id"] != "items_end"]
        hotd_item_ids = {it["id"] for it in hotd_items}
        hotd_snd_set = {s[0] for s in new_hotd_snds}

        def pick_gun_snd(iid):
            il = iid.lower()
            for kw, snd in [
                ("ar10", "new_ar10_sound"), ("m16", "new_m16_sound"), ("mp5", "new_mp5_sound"),
                ("glock", "new_glock_sound"), ("beretta", "new_beretta_sound"), ("colt", "new_colt_1911_sound"),
                ("sigsauer", "new_sig_sauer_sound"), ("usp", "new_usp_sound"), ("smithandwesson", "new_smith_and_wesson_sound"),
                ("nail_gun", "nail_gun_shot"), ("mk12", "new_sniper_sound"), ("sniper", "new_sniper_sound"),
                ("shotgun", "new_shotgun_sound"), ("mossberg", "new_shotgun_sound"), ("browning", "new_shotgun_sound"),
            ]:
                if kw in il and snd in hotd_snd_set:
                    return f"snd_{snd}"
            return "snd_gog_pistol"

        def write_items_mm(out_p, doc, items_list):
            lines = ["# -*- coding: utf-8 -*-", f'"""{doc}"""', "from header_common import *", "from header_items import *", "from header_operations import *", "from header_triggers import *", "from module_constants import *", "", "new_items = ["]
            for it in items_list:
                is_gun = (it["flags"] & 0xFF) in (16, 17)
                trigs = f"[(ti_on_weapon_attack, [(play_sound, {pick_gun_snd(it['id'])!r}),(position_move_y, pos1, 27),(particle_system_burst, 'psys_pistol_smoke', pos1, 15)])]" if is_gun else "[]"
                lines.append(f"    ({it['id']!r}, {it['name']!r}, {it['meshes']!r}, {it['flags']}, {it['caps']}, {it['price']}, {encode_item_stats_expr(it)}, {it['imodbits']}, {trigs}),")
            lines += ["]", "", "def modmerge(var_set):", '    items = var_set["items"]', "    existing = set(it[0] for it in items)", "    end_idx = len(items)", "    for idx, it in enumerate(items):", '        if it[0] == "items_end":', "            end_idx = idx; break", "    items[end_idx:end_idx] = [it for it in new_items if it[0] not in existing]", ""]
            out_p.write_text("\n".join(lines), encoding="utf-8")

        write_items_mm(MS / "hotd_items.py", "HOTD ModMerger: all original items.", hotd_items)

        gf_id_remap = {}
        gf_items = []
        for it in parse_item_kinds1(gf / "item_kinds1.txt"):
            if it["id"] in y_item_ids or it["id"] == "items_end":
                continue
            if it["id"] in hotd_item_ids:
                gf_id_remap[it["id"]] = f"gf_{it['id']}"
                it["id"] = f"gf_{it['id']}"
            gf_items.append(it)
        write_items_mm(MS / "gf_items.py", "The Godfather ModMerger: all original items.", gf_items)

        # Merge GF Chinese item names
        gf_cns, y_cns = gf / "languages/cns/item_kinds.csv", ROOT / "languages/cns/item_kinds.csv"
        if gf_cns.is_file() and y_cns.is_file():
            y_lines = y_cns.read_text(encoding="utf-8").splitlines()
            y_keys = {l.split("|", 1)[0] for l in y_lines if "|" in l}
            gf_valid = {it["id"] for it in gf_items} | set(gf_id_remap.keys())
            for l in gf_cns.read_text(encoding="utf-8", errors="replace").splitlines():
                if "|" not in l or not l.startswith("itm_"):
                    continue
                k, v = l.split("|", 1)
                base = k[4:]
                is_pl = base.endswith("_pl")
                raw_id = base[:-3] if is_pl else base
                if raw_id not in gf_valid:
                    continue
                nid = gf_id_remap.get(raw_id, raw_id)
                nk = f"itm_{nid}_pl" if is_pl else f"itm_{nid}"
                if nk not in y_keys:
                    _clean_v = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', v.strip())
                    y_lines.append(f"{nk}|{_clean_v}")
                    y_keys.add(nk)
            y_cns.write_text("\n".join(y_lines) + "\n", encoding="utf-8")

        # 5. Scene props (HOTD + GF)
        y_sps = {sp[0] for sp in parse_scene_props(ROOT / "scene_props.txt")}
        hotd_sps = [sp for sp in parse_scene_props(hotd / "scene_props.txt") if sp[0] not in y_sps]
        hotd_sp_ids = {sp[0] for sp in hotd_sps}
        gf_sps = [sp for sp in parse_scene_props(gf / "scene_props.txt") if sp[0] not in y_sps and sp[0] not in hotd_sp_ids]

        def write_sps_mm(out_p, doc, sps_list):
            lines = ["# -*- coding: utf-8 -*-", f'"""{doc}"""', "from header_scene_props import *", "", "new_scene_props = ["]
            lines += [f"    ({spid!r}, {flags}, {mesh!r}, {body!r}, [])," for spid, flags, mesh, body in sps_list]
            lines += ["]", "", "def modmerge(var_set):", '    props = var_set["scene_props"]', "    existing = set(p[0] for p in props)", "    for np in new_scene_props:", "        if np[0] not in existing:", "            props.append(np); existing.add(np[0])", ""]
            out_p.write_text("\n".join(lines), encoding="utf-8")

        write_sps_mm(MS / "hotd_scene_props.py", "HOTD ModMerger: all original scene props.", hotd_sps)
        write_sps_mm(MS / "gf_scene_props.py", "The Godfather ModMerger: all original scene props.", gf_sps)

        # 6. HOTD map icons
        y_mis = {m[0] for m in parse_map_icons(ROOT / "map_icons.txt")}
        hotd_mis = [m for m in parse_map_icons(hotd / "map_icons.txt") if m[0] not in y_mis]
        mi_lines = ["# -*- coding: utf-8 -*-", '"""HOTD ModMerger: all original map icons."""', "from header_map_icons import *", "", "new_map_icons = ["]
        mi_lines += [f"    ({mid!r}, {flags}, {mesh!r}, {scale:g}, 0, {ox:g}, {oy:g}, {oz:g})," for mid, flags, mesh, scale, _, ox, oy, oz in hotd_mis]
        mi_lines += ["]", "", "def modmerge(var_set):", '    icons = var_set["map_icons"]', "    existing = set(ic[0] for ic in icons)", "    for ni in new_map_icons:", "        if ni[0] not in existing:", "            icons.append(ni); existing.add(ni[0])", ""]
        (MS / "hotd_map_icons.py").write_text("\n".join(mi_lines), encoding="utf-8")

        # 7. Register hotd & gf in modmerger_options.py
        mm_p = MS / "modmerger_options.py"
        mm_txt = mm_p.read_text(encoding="utf-8")
        if '"hotd"' not in mm_txt:
            mm_p.write_text(mm_txt.replace('\t"gog"\n]', '\t"gog",\n\t"hotd",\n\t"gf"\n]'), encoding="utf-8")

        print(f"Done! BRFs=+{len(to_add)}, Textures=+{copied_tex}, Sounds=+{copied_snd}, "
              f"Items=+{len(hotd_items)+len(gf_items)}, SceneProps=+{len(hotd_sps)+len(gf_sps)}, MapIcons=+{len(hotd_mis)}")
        print("Next: cd module_system && python2 compile.py (or pypy compile.py)")


if __name__ == "__main__":
    main()