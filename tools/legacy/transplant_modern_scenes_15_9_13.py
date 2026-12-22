#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) — 15 Towns / 9 Castles / 13 Villages Zero-Duplication
Modern Scene & 1993 Kansai/Osaka Settlement Transplant Script.

What this script does:
1. Locates (or auto-extracts from archives/) HOTD_Warband_Release and The Godfather.
2. Copies & overwrites SceneObj/*.sco for all 37 modernized settlements:
   - 5 existing GoG Osaka towns (keeps exteriors; upgrades store/prison/arena/castle/tavern to modern)
   - 10 newly modernized 1993 Kansai towns (10 unique non-duplicate outdoor scenes + modern interiors)
   - 4 existing GoG Osaka castles (keeps exteriors; upgrades interior/prison to modern)
   - 5 newly modernized 1993 Kansai castles (GoG castle_20 Shin-Osaka Station + 4 unique HOTD scenes)
   - 8 existing GoG Osaka villages (kept intact)
   - 5 newly modernized 1993 Kansai villages (5 unique HOTD/Godfather scenes)
3. Keeps all remaining medieval Calradia settlements enabled on the map with original Native names:
   - 8 remaining towns (town_15..18, town_20..23)
   - 61 remaining castles (castle_6..11, 13..17, 19, 21..34, 36..70)
   - 99 remaining villages (village_10..15, 17..21, 23..65, 67..84, 86..112)
4. Syncs module_system/gog_parties.py and module_system/gog_scenes.py (exact flags, mesh,
   body, bounds, water_level, terrain_code, outer_terrain from source scenes.txt).
5. Optionally compiles module_system/compile.py (PyPy 2.7 / Python 2.7) and verifies outputs.

Usage:
  python3 transplant_modern_scenes_15_9_13.py --repo /path/to/Yakuza
"""

import argparse
import os
import pprint
import shutil
import subprocess
import sys
import tempfile
import zipfile


# ---------------------------------------------------------------------------
# 1. 1993 Kansai/Osaka Settlement Renames (37 Modernized Settlements + Landmarks)
# ---------------------------------------------------------------------------
PARTY_RENAME = {
    # --- Existing 5 GoG Osaka Towns ---
    "town_1": "Umeda",
    "town_4": "Namba (Dotonbori)",
    "town_6": "Otemae (Police HQ)",
    "town_8": "Nishinari",
    "town_19": "Tennoji (Shinsekai)",
    # --- 10 Newly Modernized 1993 Kansai Towns ---
    "town_2": "Kobe (Sannomiya)",
    "town_3": "Suita (Senri)",
    "town_5": "Ashiya (Rokurokuso)",
    "town_7": "Honmachi (Midosuji)",
    "town_9": "Sakai (Higashi)",
    "town_10": "Nagai (Sumiyoshi)",
    "town_11": "Amagasaki",
    "town_12": "Higashiosaka (Fuse)",
    "town_13": "Kyoto (Gion)",
    "town_14": "Wakayama (Port)",
    # --- Existing 4 GoG Osaka Castles ---
    "castle_5": "Juso",
    "castle_12": "Kyobashi",
    "castle_18": "Osaka Port (Tempozan)",
    "castle_35": "Kitashinchi",
    # --- 5 Newly Modernized 1993 Kansai Castles ---
    "castle_20": "Shin-Osaka Station",
    "castle_1": "Nishinomiya",
    "castle_2": "Sakai Docks",
    "castle_3": "Kishiwada Honke",
    "castle_4": "Yodogawa Bridge",
    # --- Existing 8 GoG Osaka Villages ---
    "village_1": "Hozenji Yokocho",
    "village_2": "Kuromon Market",
    "village_3": "Amerikamura",
    "village_4": "Tsuruhashi",
    "village_16": "Janjan Yokocho",
    "village_22": "Nakazakicho",
    "village_66": "Tenjinbashisuji",
    "village_85": "Shinsaibashi",
    # --- 5 Newly Modernized 1993 Kansai Villages ---
    "village_5": "Kujo Shotengai",
    "village_6": "Moriguchi IC",
    "village_7": "Tengachaya",
    "village_8": "Daito Danchi",
    "village_9": "Yao Suburb",
    # --- Existing Osaka Landmarks ---
    "salt_mine": "Maishima Abandoned Plant",
    "training_ground_1": "Naniwa Dojo",
}


# ---------------------------------------------------------------------------
# 2. Scene Transplant Mapping: target_scene_id -> (source_mod, source_scene_id)
#    source_mod in {"hotd", "gf", "gog"}
# ---------------------------------------------------------------------------
SCENE_MAP = {
    # =========================================================================
    # A. Existing 5 GoG Osaka Towns — Modernize Interiors / Store / Prison / Arena
    #    (Their center / walls / alley GoG outdoor .sco files are preserved.)
    # =========================================================================
    # town_1 (Umeda)
    "town_1_castle": ("gf", "town_1_castle"),
    "town_1_tavern": ("gf", "town_1_tavern"),
    "town_1_store": ("hotd", "town_6_store"),
    "town_1_prison": ("hotd", "town_6_prison"),
    "town_1_arena": ("hotd", "town_6_arena"),
    # town_4 (Namba / Dotonbori)
    "town_4_castle": ("gf", "town_1_castle"),
    "town_4_tavern": ("gf", "town_1_tavern"),
    "town_4_store": ("gf", "town_2_tavern"),
    "town_4_prison": ("hotd", "town_6_prison"),
    "town_4_arena": ("gf", "town_1_arena"),
    # town_6 (Otemae / Police HQ)
    "town_6_castle": ("hotd", "town_6_castle"),
    "town_6_tavern": ("hotd", "town_6_tavern"),
    "town_6_store": ("hotd", "town_6_store"),
    "town_6_prison": ("hotd", "town_6_prison"),
    "town_6_arena": ("hotd", "town_6_arena"),
    # town_8 (Nishinari)
    "town_8_castle": ("gf", "town_1_castle"),
    "town_8_tavern": ("gf", "town_22_tavern"),
    "town_8_store": ("hotd", "town_6_store"),
    "town_8_prison": ("hotd", "town_6_prison"),
    "town_8_arena": ("gf", "town_1_arena"),
    # town_19 (Tennoji / Shinsekai)
    "town_19_castle": ("gf", "town_1_castle"),
    "town_19_tavern": ("gf", "town_3_tavern"),
    "town_19_store": ("gf", "town_2_tavern"),
    "town_19_prison": ("hotd", "town_6_prison"),
    "town_19_arena": ("hotd", "town_6_arena"),

    # =========================================================================
    # B. 10 Newly Modernized 1993 Kansai Towns (10 Unique Outdoor Layouts)
    # =========================================================================
    # 1. town_2 — Kobe (Sannomiya) <- HOTD town_6 (Police HQ Modern Lobby)
    "town_2_center": ("hotd", "town_6_center"),
    "town_2_alley": ("hotd", "town_6_alley"),
    "town_2_walls": ("hotd", "town_6_walls"),
    "town_2_castle": ("hotd", "town_6_castle"),
    "town_2_tavern": ("hotd", "town_6_tavern"),
    "town_2_store": ("hotd", "town_6_store"),
    "town_2_prison": ("hotd", "town_6_prison"),
    "town_2_arena": ("hotd", "town_6_arena"),
    # 2. town_3 — Suita (Senri) <- HOTD town_15 (Sakura High School)
    "town_3_center": ("hotd", "town_15_center"),
    "town_3_alley": ("hotd", "town_15_alley"),
    "town_3_walls": ("hotd", "town_15_walls"),
    "town_3_castle": ("hotd", "town_15_castle"),
    "town_3_tavern": ("hotd", "town_15_tavern"),
    "town_3_store": ("hotd", "town_15_store"),
    "town_3_prison": ("hotd", "town_15_prison"),
    "town_3_arena": ("hotd", "town_15_arena"),
    # 3. town_5 — Ashiya (Rokurokuso) <- HOTD town_12 (Takagi Japanese Mansion)
    "town_5_center": ("hotd", "town_12_center"),
    "town_5_alley": ("hotd", "town_12_alley"),
    "town_5_walls": ("hotd", "town_12_walls"),
    "town_5_castle": ("gf", "town_1_castle"),
    "town_5_tavern": ("gf", "town_3_tavern"),
    "town_5_store": ("hotd", "town_6_store"),
    "town_5_prison": ("hotd", "town_12_prison"),
    "town_5_arena": ("gf", "town_1_arena"),
    # 4. town_7 — Honmachi (Midosuji) <- HOTD town_10 (Subway Station)
    "town_7_center": ("hotd", "town_10_center"),
    "town_7_alley": ("hotd", "town_10_alley"),
    "town_7_walls": ("hotd", "town_10_walls"),
    "town_7_castle": ("hotd", "town_10_castle"),
    "town_7_tavern": ("hotd", "town_10_tavern"),
    "town_7_store": ("hotd", "town_10_store"),
    "town_7_prison": ("hotd", "town_6_prison"),
    "town_7_arena": ("hotd", "town_10_arena"),
    # 5. town_9 — Sakai (Higashi) <- Godfather town_1 (Modern Commercial Street)
    "town_9_center": ("gf", "town_1_center"),
    "town_9_alley": ("gf", "town_1_alley"),
    "town_9_walls": ("hotd", "town_6_walls"),
    "town_9_castle": ("gf", "town_1_castle"),
    "town_9_tavern": ("gf", "town_1_tavern"),
    "town_9_store": ("gf", "town_2_tavern"),
    "town_9_prison": ("hotd", "town_6_prison"),
    "town_9_arena": ("gf", "town_1_arena"),
    # 6. town_10 — Nagai (Sumiyoshi) <- Godfather town_4 (Open Stadium / Plaza)
    "town_10_center": ("gf", "town_4_center"),
    "town_10_alley": ("gf", "town_1_alley"),
    "town_10_walls": ("hotd", "town_10_walls"),
    "town_10_castle": ("gf", "town_1_castle"),
    "town_10_tavern": ("gf", "town_22_tavern"),
    "town_10_store": ("hotd", "town_6_store"),
    "town_10_prison": ("hotd", "town_6_prison"),
    "town_10_arena": ("gf", "town_1_arena"),
    # 7. town_11 — Amagasaki <- GoG four_ways_inn (Overpass Apartment Block)
    "town_11_center": ("gog", "four_ways_inn"),
    "town_11_alley": ("gog", "four_ways_inn"),
    "town_11_walls": ("hotd", "town_11_walls"),
    "town_11_castle": ("gf", "town_1_castle"),
    "town_11_tavern": ("gf", "town_1_tavern"),
    "town_11_store": ("hotd", "town_6_store"),
    "town_11_prison": ("hotd", "town_6_prison"),
    "town_11_arena": ("gf", "town_1_arena"),
    # 8. town_12 — Higashiosaka (Fuse) <- GoG quick_battle_5 (Dense Urban Block)
    "town_12_center": ("gog", "quick_battle_5"),
    "town_12_alley": ("gog", "quick_battle_5"),
    "town_12_walls": ("hotd", "town_6_walls"),
    "town_12_castle": ("hotd", "town_6_tavern"),
    "town_12_tavern": ("gf", "town_3_tavern"),
    "town_12_store": ("gf", "town_2_tavern"),
    "town_12_prison": ("hotd", "town_6_prison"),
    "town_12_arena": ("hotd", "town_6_arena"),
    # 9. town_13 — Kyoto (Gion) <- GoG quick_battle_7 (Dense City District)
    "town_13_center": ("gog", "quick_battle_7"),
    "town_13_alley": ("gog", "quick_battle_7"),
    "town_13_walls": ("hotd", "town_10_walls"),
    "town_13_castle": ("gf", "town_1_castle"),
    "town_13_tavern": ("gf", "town_3_tavern"),
    "town_13_store": ("gf", "town_2_tavern"),
    "town_13_prison": ("hotd", "town_6_prison"),
    "town_13_arena": ("gf", "town_1_arena"),
    # 10. town_14 — Wakayama (Port) <- HOTD village_71 (Sandbagged Koban District)
    "town_14_center": ("hotd", "village_71"),
    "town_14_alley": ("hotd", "village_71"),
    "town_14_walls": ("hotd", "town_11_walls"),
    "town_14_castle": ("hotd", "town_6_castle"),
    "town_14_tavern": ("hotd", "town_6_tavern"),
    "town_14_store": ("hotd", "town_6_store"),
    "town_14_prison": ("hotd", "town_6_prison"),
    "town_14_arena": ("hotd", "town_6_arena"),

    # =========================================================================
    # C. Existing 4 GoG Osaka Castles — Modernize Interiors & Prisons
    #    (Their exterior GoG .sco files are preserved.)
    # =========================================================================
    "castle_5_interior": ("hotd", "town_6_tavern"),
    "castle_5_prison": ("hotd", "castle_35_prison"),
    "castle_12_interior": ("gf", "town_1_castle"),
    "castle_12_prison": ("hotd", "castle_35_prison"),
    "castle_18_interior": ("hotd", "town_6_castle"),
    "castle_18_prison": ("hotd", "castle_35_prison"),
    "castle_35_interior": ("gf", "town_1_castle"),
    "castle_35_prison": ("hotd", "castle_35_prison"),

    # =========================================================================
    # D. 5 Newly Modernized 1993 Kansai Castles (5 Unique Outdoor Layouts)
    # =========================================================================
    # castle_20 — Shin-Osaka Station (GoG Queen Street Station exterior already in repo!)
    "castle_20_exterior": ("gog", "castle_20_exterior"),
    "castle_20_interior": ("hotd", "town_6_tavern"),
    "castle_20_prison": ("hotd", "castle_35_prison"),
    # castle_1 — Nishinomiya <- HOTD castle_35 (Blockaded Brown Apartments)
    "castle_1_exterior": ("hotd", "castle_35_exterior"),
    "castle_1_interior": ("gf", "town_1_castle"),
    "castle_1_prison": ("hotd", "castle_35_prison"),
    # castle_2 — Sakai Docks <- HOTD castle_39 (Police/Warehouse Barricade Stronghold)
    "castle_2_exterior": ("hotd", "castle_39_exterior"),
    "castle_2_interior": ("hotd", "town_6_castle"),
    "castle_2_prison": ("hotd", "castle_39_prison"),
    # castle_3 — Kishiwada Honke <- HOTD castle_41 (Traditional Japanese Compound)
    "castle_3_exterior": ("hotd", "castle_41_exterior"),
    "castle_3_interior": ("hotd", "castle_41_interior"),
    "castle_3_prison": ("hotd", "castle_41_prison"),
    # castle_4 — Yodogawa Bridge <- HOTD multi_hotd_city_bridge (Skyscraper Bridge)
    "castle_4_exterior": ("hotd", "multi_hotd_city_bridge"),
    "castle_4_interior": ("hotd", "town_6_tavern"),
    "castle_4_prison": ("hotd", "castle_35_prison"),

    # =========================================================================
    # E. 5 Newly Modernized 1993 Kansai Villages (5 Unique Outdoor Layouts)
    #    (Existing 8 GoG Osaka villages 1, 2, 3, 4, 16, 22, 66, 85 preserved.)
    # =========================================================================
    "village_5": ("hotd", "village_2"),      # Kujo Shotengai (Japanese Residential Street)
    "village_6": ("hotd", "village_6"),      # Moriguchi IC (Urban Gas Station)
    "village_7": ("hotd", "village_32"),     # Tengachaya (Police Koban Street)
    "village_8": ("hotd", "village_40"),     # Daito Danchi (Large Flat Blockade)
    "village_9": ("gf", "village_81"),       # Yao Suburb (1990s Streetlight Suburb)
}


def parse_scenes_txt(path):
    """Parse Warband scenes.txt -> dict[scene_id] = (flags, mesh, body, min_pos, max_pos, water_level, terrain_code, outer_terrain)."""
    out = {}
    lines = open(path, "r", encoding="utf-8", errors="replace").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("scn_"):
            ps = line.split()
            sid = ps[0][4:]  # strip scn_
            flags = int(ps[2])
            mesh = ps[3]
            body = ps[4]
            min_pos = (float(ps[5]), float(ps[6]))
            max_pos = (float(ps[7]), float(ps[8]))
            water = float(ps[9])
            terrain = ps[10]
            outer = "0"
            if i + 3 < len(lines):
                outer_tok = lines[i + 3].strip().split()
                if outer_tok:
                    outer = outer_tok[0]
            # Normalize clean ints where exact
            min_pos = (int(min_pos[0]) if min_pos[0].is_integer() else min_pos[0],
                       int(min_pos[1]) if min_pos[1].is_integer() else min_pos[1])
            max_pos = (int(max_pos[0]) if max_pos[0].is_integer() else max_pos[0],
                       int(max_pos[1]) if max_pos[1].is_integer() else max_pos[1])
            water = int(water) if water.is_integer() else water
            if outer == "outer_terrain__plain":
                outer = "outer_terrain_plain"
            out[sid] = (flags, mesh, body, min_pos, max_pos, water, terrain, outer)
            i += 4
        else:
            i += 1
    return out


def find_mod_root(base_dir, marker_file="scenes.txt"):
    for root, dirs, files in os.walk(base_dir):
        if marker_file in files and "SceneObj" in dirs:
            return root
    return None


def locate_or_extract_sources(repo_dir, hotd_arg, gf_arg):
    temp_dirs = []
    # 1. HOTD
    hotd_dir = hotd_arg
    if not hotd_dir:
        for cand in [
            "/tmp/yakuza_archives/hotd/HOTD Warband Release/HOTD Warband",
            os.path.join(repo_dir, "archives", "hotd_extracted"),
        ]:
            if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "scenes.txt")):
                hotd_dir = cand
                break
    if not hotd_dir:
        rar_path = os.path.join(repo_dir, "archives", "HOTD_Warband_Release.rar")
        if not os.path.exists(rar_path):
            sys.exit(f"[ERROR] HOTD archive not found at {rar_path}. Pass --hotd-dir.")
        td = tempfile.mkdtemp(prefix="hotd_extract_")
        temp_dirs.append(td)
        print(f"[INFO] Extracting {rar_path} -> {td} ...")
        for cmd in [["unrar", "x", "-y", rar_path, td + "/"], ["7z", "x", "-y", f"-o{td}", rar_path]]:
            if shutil.which(cmd[0]):
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
                break
        else:
            sys.exit("[ERROR] Neither unrar nor 7z found to extract HOTD_Warband_Release.rar. Extract manually and pass --hotd-dir.")
        hotd_dir = find_mod_root(td)
        if not hotd_dir:
            sys.exit("[ERROR] Could not locate scenes.txt + SceneObj/ inside extracted HOTD archive.")

    # 2. The Godfather
    gf_dir = gf_arg
    if not gf_dir:
        for cand in [
            "/tmp/yakuza_archives/godfather/The Godfather",
            os.path.join(repo_dir, "archives", "godfather_extracted"),
        ]:
            if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "scenes.txt")):
                gf_dir = cand
                break
    if not gf_dir:
        zip_path = os.path.join(repo_dir, "archives", "MountandBlade.The_Godfather.zip")
        if not os.path.exists(zip_path):
            sys.exit(f"[ERROR] Godfather archive not found at {zip_path}. Pass --gf-dir.")
        td = tempfile.mkdtemp(prefix="gf_extract_")
        temp_dirs.append(td)
        print(f"[INFO] Extracting {zip_path} -> {td} ...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(td)
        gf_dir = find_mod_root(td)
        if not gf_dir:
            sys.exit("[ERROR] Could not locate scenes.txt + SceneObj/ inside extracted Godfather archive.")

    return hotd_dir, gf_dir, temp_dirs


def load_existing_gog_scenes(gog_scenes_py):
    ns = {}
    with open(gog_scenes_py, "r", encoding="utf-8") as f:
        exec(compile(f.read(), gog_scenes_py, "exec"), ns)
    return dict(ns.get("GOG_SCENE_OVERRIDES", {}))


def write_gog_parties(path):
    content = (
        "# -*- coding: utf-8 -*-\n"
        '"""Gang of Nishinariku ModMerger: 1993 Osaka/Kansai names for 15 towns / 9 castles / 13 villages\n'
        '(preserving all Dickplomacy map coords and keeping remaining medieval settlements with Native names)."""\n\n'
        f"PARTY_RENAME = {pprint.pformat(PARTY_RENAME, width=100, sort_dicts=True)}\n\n"
        "def modmerge(var_set):\n"
        '    parties = var_set["parties"]\n'
        "    for idx, p in enumerate(parties):\n"
        "        pid = p[0]\n"
        "        if pid in PARTY_RENAME:\n"
        "            pl = list(p)\n"
        "            pl[1] = PARTY_RENAME[pid]\n"
        "            parties[idx] = tuple(pl)\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def write_gog_scenes(path, overrides):
    content = (
        "# -*- coding: utf-8 -*-\n"
        '"""Gang of Nishinariku ModMerger: terrain codes, interior meshes & outer terrain for\n'
        '15 modernized towns, 9 modernized castles, 13 modernized villages + GoG utility scenes."""\n\n'
        f"GOG_SCENE_OVERRIDES = {pprint.pformat(overrides, width=110, sort_dicts=True)}\n\n"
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
        "            # preserve Dickplomacy passages sc_list[8] and chest_troops sc_list[9]\n"
        '            if ov[7] and ov[7] != "0":\n'
        "                if len(sc_list) > 10:\n"
        "                    sc_list[10] = ov[7]\n"
        "                else:\n"
        "                    sc_list.append(ov[7])\n"
        "            elif len(sc_list) > 10:\n"
        "                sc_list = sc_list[:10]\n"
        "            scenes[idx] = tuple(sc_list)\n"
    )
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    ap = argparse.ArgumentParser(description="Transplant 15/9/13 zero-duplication modern scenes into Yakuza.")
    ap.add_argument("--repo", default=".", help="Path to Yakuza repository root (default: current directory)")
    ap.add_argument("--hotd-dir", default=None, help="Path to extracted HOTD Warband module dir (optional)")
    ap.add_argument("--gf-dir", default=None, help="Path to extracted The Godfather module dir (optional)")
    ap.add_argument("--pypy", default=None, help="Path to pypy/python2 binary for compile.py (optional)")
    ap.add_argument("--no-compile", action="store_true", help="Skip running module_system/compile.py")
    args = ap.parse_args()

    repo_dir = os.path.abspath(args.repo)
    ms_dir = os.path.join(repo_dir, "module_system")
    sco_dst_dir = os.path.join(repo_dir, "SceneObj")
    gog_parties_py = os.path.join(ms_dir, "gog_parties.py")
    gog_scenes_py = os.path.join(ms_dir, "gog_scenes.py")

    if not os.path.isdir(ms_dir) or not os.path.isdir(sco_dst_dir):
        sys.exit(f"[ERROR] {repo_dir} does not look like a Yakuza repo root (missing module_system/ or SceneObj/).")

    hotd_dir, gf_dir, temp_dirs = locate_or_extract_sources(repo_dir, args.hotd_dir, args.gf_dir)
    try:
        print(f"[INFO] Repo: {repo_dir}")
        print(f"[INFO] HOTD: {hotd_dir}")
        print(f"[INFO] GF:   {gf_dir}")

        hotd_scenes = parse_scenes_txt(os.path.join(hotd_dir, "scenes.txt"))
        gf_scenes = parse_scenes_txt(os.path.join(gf_dir, "scenes.txt"))
        gog_overrides = load_existing_gog_scenes(gog_scenes_py)
        # Fix GoG typo outer_terrain__plain if present
        for k, v in list(gog_overrides.items()):
            if v[7] == "outer_terrain__plain":
                gog_overrides[k] = v[:7] + ("outer_terrain_plain",)

        src_dirs = {
            "hotd": os.path.join(hotd_dir, "SceneObj"),
            "gf": os.path.join(gf_dir, "SceneObj"),
            "gog": sco_dst_dir,
        }
        src_meta = {
            "hotd": hotd_scenes,
            "gf": gf_scenes,
            "gog": gog_overrides,
        }

        copied = 0
        kept_in_place = 0
        for dst_sid, (mod_key, src_sid) in sorted(SCENE_MAP.items()):
            src_sco = os.path.join(src_dirs[mod_key], f"scn_{src_sid}.sco")
            dst_sco = os.path.join(sco_dst_dir, f"scn_{dst_sid}.sco")
            if not os.path.exists(src_sco):
                sys.exit(f"[ERROR] Missing source .sco: {src_sco} (for {dst_sid})")
            if os.path.abspath(src_sco) != os.path.abspath(dst_sco):
                shutil.copyfile(src_sco, dst_sco)
                copied += 1
            else:
                kept_in_place += 1

            if src_sid not in src_meta[mod_key]:
                sys.exit(f"[ERROR] Missing scene metadata for {mod_key}:{src_sid} (for {dst_sid})")
            ov = src_meta[mod_key][src_sid]
            if ov[7] == "outer_terrain__plain":
                ov = ov[:7] + ("outer_terrain_plain",)
            gog_overrides[dst_sid] = ov

        print(f"[OK] .sco transplanted: {copied} copied/overwritten, {kept_in_place} verified in-place (total {len(SCENE_MAP)} scene slots).")

        write_gog_parties(gog_parties_py)
        write_gog_scenes(gog_scenes_py, gog_overrides)
        print(f"[OK] Updated {gog_parties_py} ({len(PARTY_RENAME)} renamed parties) and {gog_scenes_py} ({len(gog_overrides)} scene overrides).")

        if not args.no_compile:
            py2 = args.pypy
            if not py2:
                for cand in ["/tmp/pypy2/bin/pypy", shutil.which("pypy"), shutil.which("pypy2"), shutil.which("python2")]:
                    if cand and os.path.exists(cand):
                        py2 = cand
                        break
            if not py2:
                print("[WARN] No pypy/python2 found; skipping compile.py. Run compile.py manually to rebuild parties.txt & scenes.txt.")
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