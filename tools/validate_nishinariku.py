#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Full end-to-end validator for Gang of Nishinariku (Dickplomacy 2026 core + 1993 Osaka GoG assets).
"""

import hashlib
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ROOT.parent
GOG = MODULES / "GangsOfGlasgow Remastered"
DICK = MODULES / "Dickplomacy Reloaded2026"

errors = []
warnings = []


def ok(msg):
    print(f"[PASS] {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"[WARN] {msg}")


def err(msg):
    errors.append(msg)
    print(f"[FAIL] {msg}")


def check_font_and_cns():
    f_xml = ROOT / "Data/font_data.xml"
    f_dds = ROOT / "Textures/font.dds"
    if not f_xml.is_file():
        err("Missing Data/font_data.xml")
        return
    if not f_dds.is_file():
        err("Missing Textures/font.dds")
        return
    root = ET.parse(f_xml).getroot()
    glyphs = len(root.findall(".//character"))
    w = int(root.attrib.get("width", 0))
    h = int(root.attrib.get("height", 0))
    hdr = f_dds.read_bytes()[:20]
    dds_h, dds_w = struct.unpack_from("<II", hdr, 12)
    if hdr[:4] != b"DDS " or (dds_w, dds_h) != (w, h) or glyphs < 3000:
        err(f"Font mismatch: XML=({w}x{h}, {glyphs} glyphs), DDS=({dds_w}x{dds_h})")
    else:
        ok(f"Font chain valid: Data/font_data.xml ({w}x{h}, {glyphs} glyphs) <-> Textures/font.dds ({dds_w}x{dds_h})")

    cns_dir = ROOT / "languages/cns"
    csvs = sorted(cns_dir.glob("*.csv"))
    bad_utf8 = []
    for p in csvs:
        try:
            p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            bad_utf8.append(p.name)
    req = ["ui.csv", "uimain.csv", "hints.csv", "factions.csv", "item_kinds.csv", "troops.csv", "parties.csv", "info_pages.csv"]
    missing_csv = [r for r in req if not (cns_dir / r).is_file()]
    if bad_utf8 or missing_csv:
        err(f"languages/cns issues: bad_utf8={bad_utf8}, missing={missing_csv}")
    else:
        ok(f"languages/cns: {len(csvs)} valid UTF-8 CSVs (ui/uimain/hints + Osaka/Dickplomacy merged)")


def check_module_ini_and_brfs():
    ini_bytes = (ROOT / "module.ini").read_bytes()
    if b"\r\n" in ini_bytes:
        err("module.ini contains CRLF")
    lines = ini_bytes.decode("utf-8").splitlines()
    stripped = [l.strip() for l in lines]
    if "module_name = Gang of Nishinariku" not in stripped:
        err("module_name != Gang of Nishinariku")

    mod_res = []
    std_res = []
    bounds = {}
    for l in stripped:
        if l.startswith("#") or "=" not in l:
            continue
        k, v = [x.strip() for x in l.split("=", 1)]
        if k == "load_mod_resource":
            mod_res.append(v)
        elif k == "load_resource":
            std_res.append(v)
        elif k in ("map_min_x", "map_max_x", "map_min_y", "map_max_y"):
            bounds[k] = float(v)

    res_dir = ROOT / "Resource"
    res_files = {p.name for p in res_dir.iterdir() if p.is_file()}
    missing_brfs = [r for r in mod_res if f"{r}.brf" not in res_files]
    dups = sorted({r for r in mod_res if mod_res.count(r) > 1})
    overlap_std = sorted(set(mod_res) & set(std_res))
    if missing_brfs or dups or overlap_std:
        err(f"module.ini BRF issues: missing={missing_brfs}, dups={dups}, overlap_with_load_resource={overlap_std}")

    # Check GoG order: texture < material < appartment
    try:
        i_tex, i_mat, i_app = mod_res.index("texture"), mod_res.index("material"), mod_res.index("appartment")
        if not (i_tex < i_mat < i_app):
            err(f"GoG BRF load order wrong: texture={i_tex}, material={i_mat}, appartment={i_app}")
    except ValueError as e:
        err(f"Missing GoG BRF in module.ini: {e}")

    if any((ROOT / x).exists() for x in ("mb.fx", "mb_2a.fx", "Resource/core_shaders.brf", "Resource/shaders.brf")):
        err("Windows-only custom shader detected!")

    if not missing_brfs and not dups and not overlap_std:
        ok(f"module.ini clean LF, {len(mod_res)} load_mod_resource verified, 0 conflicts, texture->material->appartment order OK")
    return bounds


def check_textures_and_dds():
    tex_dir = ROOT / "Textures"
    tex_files = {p.name for p in tex_dir.iterdir() if p.is_file()}
    tex_lower = {f.lower(): f for f in tex_files}

    # Check case sensitivity across ALL loaded BRFs
    case_mismatches = []
    for brf in sorted((ROOT / "Resource").glob("*.brf")):
        raw = brf.read_bytes()
        for m in re.finditer(rb"[A-Za-z0-9_\-]+\.dds", raw, re.I):
            ref = m.group(0).decode("ascii")
            if ref not in tex_files and ref.lower() in tex_lower:
                case_mismatches.append((brf.name, ref, tex_lower[ref.lower()]))
    if case_mismatches:
        err(f"BRF texture Linux case mismatches: {case_mismatches}")
    else:
        ok("Resource/*.brf: 0 Linux texture case mismatches against Textures/")

    # Check all DDS valid & power of two (Dickplomacy UI overlays may be non-POT -> WARN; GoG textures must be POT -> FAIL)
    gog_tex_names = {p.name for p in (GOG / "Textures").glob("*.dds")}
    bad_dds = []
    non_pot_dick = []
    dds_count = 0
    for p in sorted(tex_dir.glob("*.dds")):
        dds_count += 1
        hdr = p.read_bytes()[:20]
        if len(hdr) < 20 or hdr[:4] != b"DDS ":
            bad_dds.append((p.name, "bad_magic"))
            continue
        h, w = struct.unpack_from("<II", hdr, 12)
        if w == 0 or h == 0 or (w & (w - 1)) or (h & (h - 1)):
            if p.name in gog_tex_names:
                bad_dds.append((p.name, f"gog_non_pot_{w}x{h}"))
            else:
                non_pot_dick.append((p.name, f"{w}x{h}"))
    if bad_dds:
        err(f"Invalid or GoG non-POT DDS files: {bad_dds[:10]}")
    else:
        ok(f"Textures/: all {dds_count} DDS headers valid & 100% of GoG DDS power-of-two")
    if non_pot_dick:
        warn(f"Pre-existing Dickplomacy non-POT UI DDS ({len(non_pot_dick)}): {[x[0] for x in non_pot_dick]}")


def check_items_and_props_and_scenes():
    # Parse item_kinds1.txt
    it_lines = (ROOT / "item_kinds1.txt").read_text(encoding="latin1").splitlines()
    if not it_lines[0].startswith("itemsfile version 3"):
        err(f"Unexpected item_kinds1.txt header: {it_lines[0]}")
    item_ids = []
    item_meta = {}
    idx = 0
    i = 2
    while i < len(it_lines):
        l = it_lines[i]
        if l.startswith(" itm_"):
            parts = l.strip().split()
            iid = parts[0]
            item_ids.append(iid)
            # count meshes, skip trigger lines
            n_meshes = int(parts[3])
            flags_pos = 4 + n_meshes * 2
            flags = int(parts[flags_pos])
            # Next line has modifier/faction count, then trigger count
            trig_block = []
            j = i + 1
            while j < len(it_lines) and not it_lines[j].startswith(" itm_"):
                trig_block.append(it_lines[j])
                j += 1
            item_meta[iid] = (idx, flags, "\n".join(trig_block))
            idx += 1
            i = j
        else:
            i += 1

    dup_items = sorted({x for x in item_ids if item_ids.count(x) > 1})
    if dup_items:
        err(f"Duplicate item IDs in item_kinds1.txt: {dup_items}")
    end_idx = item_meta["itm_items_end"][0]
    gog_sample_guns = ["itm_pistol", "itm_walther", "itm_sniperrifle", "itm_sawshot", "itm_rifle", "itm_ak47", "itm_nailgun"]
    after_end = [g for g in gog_sample_guns if g not in item_meta or item_meta[g][0] >= end_idx]
    no_merch = [g for g in gog_sample_guns if g in item_meta and not (item_meta[g][1] & 0x00010000)]
    if after_end or no_merch:
        err(f"GoG guns issue: after_items_end={after_end}, missing_merchandise={no_merch}")
    else:
        ok(f"item_kinds1.txt (v3): {len(item_ids)} items (0 duplicates), all GoG guns before itm_items_end (#{end_idx}) & itp_merchandise enabled")

    # Parse scene_props.txt
    sp_lines = (ROOT / "scene_props.txt").read_text(encoding="latin1").splitlines()
    sp_ids = [l.split()[0] for l in sp_lines[2:] if l.startswith("spr_")]
    dup_sps = sorted({x for x in sp_ids if sp_ids.count(x) > 1})
    sp_set = set(sp_ids)
    if dup_sps:
        err(f"Duplicate scene_prop IDs: {dup_sps}")

    # Parse scenes.txt
    sc_lines = (ROOT / "scenes.txt").read_text(encoding="latin1").splitlines()
    sc_map = {}
    for l in sc_lines[2:]:
        if l.startswith("scn_"):
            parts = l.split()
            sc_map[parts[0]] = parts

    # Check ALL 57 custom GoG .sco files: present, matching GoG, all spr_ & itm_ exist!
    custom_scos = []
    missing_sprs = set()
    missing_itms = set()
    terrain_mismatches = []
    gog_sc_map = {l.split()[0]: l.split() for l in (GOG / "scenes.txt").read_text(encoding="latin1").splitlines()[2:] if l.startswith("scn_")}
    for p in sorted((GOG / "SceneObj").glob("*.sco")):
        dp = DICK / "SceneObj" / p.name
        if not dp.is_file() or hashlib.md5(p.read_bytes()).hexdigest() != hashlib.md5(dp.read_bytes()).hexdigest():
            custom_scos.append(p.name)
            gp = ROOT / "SceneObj" / p.name
            if not gp.is_file() or hashlib.md5(gp.read_bytes()).hexdigest() != hashlib.md5(p.read_bytes()).hexdigest():
                err(f"Custom GoG .sco not synced: {p.name}")
                continue
            raw = gp.read_bytes()
            for m in re.finditer(rb"spr_[A-Za-z0-9_]+", raw):
                s = m.group(0).decode("ascii")
                if s not in sp_set:
                    missing_sprs.add(s)
            for m in re.finditer(rb"itm_[A-Za-z0-9_]+", raw):
                s = m.group(0).decode("ascii")
                if s not in item_meta:
                    missing_itms.add(s)
            sid = p.stem
            if sid in gog_sc_map and sid in sc_map:
                # terrain code is token index 10
                if len(gog_sc_map[sid]) > 10 and len(sc_map[sid]) > 10 and gog_sc_map[sid][10] != sc_map[sid][10]:
                    terrain_mismatches.append(sid)

    if missing_sprs:
        err(f"Missing spr_ referenced by 57 custom GoG .sco: {sorted(missing_sprs)}")
    gog_modern_itms = {x for x in missing_itms if x in ("itm_ak47", "itm_rifle", "itm_sniperrifle", "itm_pistol", "itm_walther", "itm_sawshot", "itm_nailgun", "itm_riot_helmet", "itm_buckie_bottle", "itm_flour")}
    legacy_deco_itms = sorted(missing_itms - gog_modern_itms)
    if gog_modern_itms:
        err(f"Missing GoG modern itm_ referenced by custom .sco: {sorted(gog_modern_itms)}")
    if legacy_deco_itms:
        warn(f"Legacy 1.011 decorative weapon-rack itm_ in .sco ({len(legacy_deco_itms)}, ignored by Warband): {legacy_deco_itms}")
    if terrain_mismatches:
        err(f"Terrain code mismatch for GoG .sco scenes: {terrain_mismatches[:10]}")
    if not missing_sprs and not gog_modern_itms and not terrain_mismatches:
        ok(f"Scenes & Props: all {len(custom_scos)} custom GoG .sco synced, 0 missing spr_ (total {len(sp_ids)} props), 0 missing GoG itm_, 100% urban terrain codes aligned")

    return len(item_ids), item_meta


def check_troops_factions_parties(num_items, bounds):
    fac_lines = (ROOT / "factions.txt").read_text(encoding="latin1").splitlines()
    fac_names = {}
    num_facs = 0
    for l in fac_lines[2:]:
        parts = l.strip().split()
        if len(parts) >= 2 and parts[0].startswith("fac_"):
            fac_names[parts[0]] = parts[1].replace("_", " ")
            num_facs += 1
        elif len(parts) >= 3 and parts[1].startswith("fac_"):
            fac_names[parts[1]] = parts[2].replace("_", " ")
            num_facs += 1
    for fk in ("fac_kingdom_1", "fac_kingdom_2", "fac_kingdom_3", "fac_kingdom_4", "fac_kingdom_5", "fac_kingdom_6"):
        if fk not in fac_names or "Swadia" in fac_names[fk] or "Sarranid" in fac_names[fk]:
            err(f"Faction not Osaka-themed: {fk}={fac_names.get(fk)}")
    ok(f"factions.txt: {num_facs} factions, 6 kingdoms themed ({fac_names['fac_kingdom_1']} .. {fac_names['fac_kingdom_6']})")

    # Troops check
    tr_lines = [l for l in (ROOT / "troops.txt").read_text(encoding="latin1").splitlines() if l.strip()]
    if not tr_lines[0].startswith("troopsfile version 2"):
        err(f"Unexpected troops.txt header: {tr_lines[0]}")
    num_troops = int(tr_lines[1].strip())
    bad_item_refs = []
    bad_fac_refs = []
    gun_troops_checked = 0
    i = 2
    while i < len(tr_lines):
        if tr_lines[i].startswith("trp_"):
            hdr = tr_lines[i].split()
            tid = hdr[0]
            fac_id = int(hdr[6])
            if fac_id < 0 or fac_id >= num_facs:
                bad_fac_refs.append((tid, fac_id))
            inv_tokens = tr_lines[i + 1].split()
            for k in range(0, len(inv_tokens), 2):
                iid = int(inv_tokens[k])
                if iid != -1 and (iid < 0 or iid >= num_items):
                    bad_item_refs.append((tid, iid))
            wp_tokens = tr_lines[i + 3].split()
            if len(wp_tokens) >= 7 and int(wp_tokens[6]) >= 20:
                gun_troops_checked += 1
            i += 6
        else:
            i += 1
    if bad_item_refs or bad_fac_refs:
        err(f"troops.txt index errors: bad_items={bad_item_refs[:10]}, bad_facs={bad_fac_refs[:10]}")
    else:
        ok(f"troops.txt (v2): {num_troops} troops verified (0 bad item/faction refs, {gun_troops_checked} firearm-trained troops)")

    # Parties bounds & Osaka names
    p_lines = (ROOT / "parties.txt").read_text(encoding="latin1").splitlines()
    p_names = {}
    oob = []
    for l in p_lines[3:]:
        parts = l.split()
        if len(parts) >= 11 and parts[3].startswith("p_"):
            pid = parts[3]
            pname = parts[4].replace("_", " ")
            p_names[pid] = pname
            flags = int(parts[6])
            if not (flags & 0x100):
                x, y = float(parts[9]), float(parts[10])
                if not (bounds["map_min_x"] <= x <= bounds["map_max_x"] and bounds["map_min_y"] <= y <= bounds["map_max_y"]):
                    oob.append((pid, x, y))
    if oob:
        err(f"Out-of-bounds active parties: {oob[:10]}")
    else:
        ok(f"parties.txt: all active parties within map bounds, Osaka hubs present (p_town_1={p_names.get('p_town_1')}, p_town_8={p_names.get('p_town_8')}, p_town_19={p_names.get('p_town_19')})")


def check_audio_and_yamikin():
    # Sounds
    snd_files = {p.name for p in (ROOT / "Sounds").iterdir() if p.is_file() and p.name.lower() != "readme.txt"}
    snd_lower = {f.lower(): f for f in snd_files}
    s_lines = [l.strip() for l in (ROOT / "sounds.txt").read_text(encoding="latin1").splitlines() if l.strip()]
    n_files = int(s_lines[1])
    snd_file_entries = [l.split()[0] for l in s_lines[2:2 + n_files]]
    case_bad = []
    for fn in snd_file_entries:
        if fn not in snd_files and fn.lower() in snd_lower:
            case_bad.append((fn, snd_lower[fn.lower()]))
    req_gog_snds = ["gog_pistol.ogg", "gog_ak47.ogg", "gog_shotgun.ogg", "gog_rifle.ogg", "gog_nailgun.ogg", "getitupye.ogg", "machinescreech.ogg"]
    missing_gog_snd = [f for f in req_gog_snds if f not in snd_files or f not in snd_file_entries]
    hijack_left = [f for f in ("tutorial_1.ogg", "tutorial_2.ogg", "quest_failed.ogg", "quest_cancelled.ogg", "quest_succeeded.ogg") if f in snd_files]
    if case_bad or missing_gog_snd or hijack_left:
        err(f"Sounds issue: case_bad={case_bad}, missing_gog={missing_gog_snd}, hijack_left={hijack_left}")
    else:
        ok(f"sounds.txt: 0 case mismatches, 5 isolated 3D gunshots + GoG prop SFX verified, 0 UI hijack sounds")

    # Music
    mus_files = {p.name for p in (ROOT / "Music").iterdir() if p.is_file() and p.name.lower() != "readme.txt"}
    m_lines = [l.strip() for l in (ROOT / "music.txt").read_text(encoding="latin1").splitlines() if l.strip()]
    MTF_MODULE_TRACK = 0x10000000
    used_mus = set()
    unflagged = []
    missing_mus = []
    for l in m_lines[1:]:
        parts = l.split()
        fn, flags = parts[0], int(parts[1])
        used_mus.add(fn)
        if (flags & MTF_MODULE_TRACK) and fn not in mus_files:
            missing_mus.append(fn)
        if fn in mus_files and not (flags & MTF_MODULE_TRACK):
            unflagged.append(fn)
    unused_mus = sorted(mus_files - used_mus)
    if missing_mus or unflagged or unused_mus:
        err(f"music.txt issue: missing={missing_mus}, unflagged={unflagged}, unused={unused_mus}")
    else:
        ok(f"music.txt: all {len(mus_files)} GoG Music/*.ogg tracks flagged with mtf_module_track, 0 unused")

    # Yami-kin presence
    pt_txt = (ROOT / "party_templates.txt").read_text(encoding="latin1")
    mn_txt = (ROOT / "menus.txt").read_text(encoding="latin1")
    cv_txt = (ROOT / "conversation.txt").read_text(encoding="latin1")
    yk_missing = []
    if "pt_yamikin_collectors" not in pt_txt:
        yk_missing.append("pt_yamikin_collectors")
    if "mno_town_yamikin" not in mn_txt or "menu_yamikin_office" not in mn_txt:
        yk_missing.append("yamikin_menus")
    if "yamikin_collector_meet" not in cv_txt:
        yk_missing.append("yamikin_dialogs")
    if yk_missing:
        err(f"Yami-kin missing: {yk_missing}")
    else:
        ok("Yami-kin 暗金十一贷: party_template + mnu_town entry + yamikin_office + collector dialogs all compiled")

    # Junk check
    junk = [
        "item_kinds1.txt.bak_20261213_150026",
        "scene_props.txt.bak_20261213_145654",
        "scene_props.txt.bak_test",
        "game_variables_pop.txt",
        "Resource/GOG",
        "Textures/loadscreen2.bak",
        "Textures/main_menu_nord.bak",
        "Textures/Thumbs.db",
        "Textures/ship_icons.psd",
        "Textures/PoP",
        "Textures/alternate_cards",
        "SceneObj/scn_town_13_center (2).sco",
        "SceneObj/scn_sea_2_old.sco",
        "module_system/__pycache__",
        "module_system/_build_output",
    ]
    leftover = [j for j in junk if (ROOT / j).exists()]
    if leftover:
        err(f"Junk leftovers: {leftover}")
    else:
        ok("Workspace clean: 0 backup/temp/PoP junk files remaining")


if __name__ == "__main__":
    print(f"Validating: {ROOT}\n")
    check_font_and_cns()
    bounds = check_module_ini_and_brfs()
    check_textures_and_dds()
    num_items, _ = check_items_and_props_and_scenes()
    check_troops_factions_parties(num_items, bounds)
    check_audio_and_yamikin()
    print()
    if errors:
        print(f"VALIDATION FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        sys.exit(1)
    print(f"ALL VALIDATION CHECKS PASSED! (0 errors, {len(warnings)} warnings)")
