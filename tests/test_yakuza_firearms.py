# -*- coding: utf-8 -*-
"""Regression & integrity tests for Yakuza Unified Firearms FX, 3D Shell Ejection, Full-Auto & Recoil Camera."""
import pathlib
import re
import struct

MOD_DIR = pathlib.Path(__file__).resolve().parent.parent
RES_DIR = MOD_DIR / "Resource"
TEX_DIR = MOD_DIR / "Textures"

TARGET_COMBAT_TEMPLATES = [
    "lead_charge",
    "village_attack_bandits",
    "village_raid",
    "besiege_inner_battle_castle",
    "castle_attack_walls_defenders_sally",
    "castle_attack_walls_belfry",
    "castle_attack_walls_ladder",
    "besiege_inner_battle_town_center",
    "bandits_at_night",
    "back_alley_kill_local_merchant",
    "back_alley_revolt",
    "sneak_caught_fight",
    "bandit_lair",
    "alley_fight",
    "town_fight",
    "ship_battle",
    "ship_battle_reversed",
    "quick_battle_battle",
    "quick_battle_siege",
    "osaka_highway_proving_ground",
    "osaka_kanjo_loop_chase",
    "osaka_underground_arena",
    "osaka_club_defense",
]


def _parse_brf_summary(brf_path: pathlib.Path):
    data = brf_path.read_bytes()
    pos = 0

    def u32():
        nonlocal pos
        v = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        return v

    def rstr():
        ln = u32()
        nonlocal pos
        s = data[pos : pos + ln].decode("latin1")
        pos += ln
        return s

    out = {"textures": [], "materials": [], "meshes": []}
    while pos < len(data):
        sec = rstr()
        if sec == "end":
            break
        if sec == "rfver ":
            u32()
            continue
        cnt = u32()
        if sec == "texture":
            for _ in range(cnt):
                out["textures"].append(rstr())
                u32()
        elif sec == "material":
            for _ in range(cnt):
                name = rstr()
                u32()
                shader = rstr()
                d1 = rstr()
                for _ in range(4):
                    rstr()
                pos += 16
                out["materials"].append((name, shader, d1))
        elif sec == "mesh":
            for _ in range(cnt):
                name = rstr()
                fl = u32()
                mat = rstr()
                npos = u32()
                pos += npos * 12
                nrig = u32()
                for _ in range(nrig):
                    pos += 4
                    nc = u32()
                    pos += nc * 8
                nframes = u32()
                for _ in range(nframes):
                    pos += 4
                    npf = u32()
                    pos += npf * 12
                    nnf = u32()
                    pos += nnf * 12
                nverts = u32()
                pos += nverts * 36
                nfaces = u32()
                pos += nfaces * 12
                out["meshes"].append((name, fl, mat, npos, nfaces))
    return out


def test_shell_casing_assets_and_ini_order():
    dds = TEX_DIR / "yakusa_shell_casings.dds"
    assert dds.is_file()
    assert dds.read_bytes()[:4] == b"DDS "

    tb = _parse_brf_summary(RES_DIR / "yakuza_firearms_textures.brf")
    mb = _parse_brf_summary(RES_DIR / "yakuza_firearms_materials.brf")
    sb = _parse_brf_summary(RES_DIR / "yakuza_firearms_meshes.brf")

    assert "yakusa_shell_casings.dds" in tb["textures"]
    assert mb["materials"] == [("yakusa_shell_casings", "standart_shader_nobump_nospec", "yakusa_shell_casings")]
    meshes = {m[0]: m for m in sb["meshes"]}
    for name in ("ykz_shell_pistol", "ykz_shell_rifle", "ykz_shell_shotgun"):
        assert name in meshes
        _n, fl, _mat, npos, nfaces = meshes[name]
        assert fl == 0 and npos >= 40 and nfaces >= 80

    ini = (MOD_DIR / "module.ini").read_text(encoding="latin1")
    t_i = ini.index("load_mod_resource = yakuza_firearms_textures")
    m_i = ini.index("load_mod_resource = yakuza_firearms_materials")
    s_i = ini.index("load_mod_resource = yakuza_firearms_meshes")
    assert t_i < m_i < s_i


def test_firearm_particle_systems_compiled():
    ps_txt = (MOD_DIR / "particle_systems.txt").read_text(encoding="latin1")
    ps_ids = re.findall(r"^\s*(psys_\S+)", ps_txt, re.M)
    expected = [
        "psys_muzzle_flash_pistol",
        "psys_muzzle_flash_rifle",
        "psys_muzzle_flash_shotgun",
        "psys_muzzle_sparks_cone",
        "psys_gun_smoke_light",
        "psys_gun_smoke_heavy_trail",
        "psys_shell_eject_pistol",
        "psys_shell_eject_rifle",
        "psys_shell_eject_shotgun",
        "psys_bullet_impact_sparks",
        "psys_bullet_impact_dust",
    ]
    for name in expected:
        assert name in ps_ids, f"Missing compiled particle system {name}"

    # Verify 3D shell ejection particles use non-billboard 3D rotation (4096) & gravity > 1.0
    for shell_ps, mesh in [
        ("psys_shell_eject_pistol", "ykz_shell_pistol"),
        ("psys_shell_eject_rifle", "ykz_shell_rifle"),
        ("psys_shell_eject_shotgun", "ykz_shell_shotgun"),
    ]:
        m = re.search(rf"^{shell_ps}\s+(\d+)\s+(\S+)\s+\d+\s+[\d.]+\s+[\d.]+\s+([\d.]+)", ps_txt, re.M)
        assert m, f"Could not parse {shell_ps}"
        assert int(m.group(1)) == 4096, f"{shell_ps} must be 3D psf_randomize_rotation (4096)"
        assert m.group(2) == mesh
        assert float(m.group(3)) >= 1.0


def test_all_firearms_have_unified_triggers_and_bullets_have_impact_sparks():
    lines = (MOD_DIR / "item_kinds1.txt").read_text(encoding="latin1").splitlines()
    gun_count = 0
    bullet_count = 0
    silent_ykz_checked = set()
    ykz_targets = {
        "itm_ykz_pistol_desert_eagle",
        "itm_ykz_smg_uzi",
        "itm_ykz_smg_ap10",
        "itm_ykz_smg_tec9",
        "itm_ykz_smg_mp5a3",
        "itm_ykz_shotgun_maesen_spas12",
        "itm_ykz_smg_hk_mp5k",
        "itm_ykz__ARMAS_SMG_MP5SD2",
        "itm_ykz_pistol_walther_ppk_sil",
    }

    i = 2
    while i < len(lines):
        l = lines[i].strip()
        if not l.startswith("itm_"):
            i += 1
            continue
        toks = l.split()
        iid = toks[0]
        nmesh = int(toks[3])
        flags = int(toks[4 + nmesh * 2])
        itype = flags & 0xFF
        ntrig_toks = lines[i + 2].strip().split()
        ntrig = int(ntrig_toks[0]) if ntrig_toks else 0
        trig_lines = lines[i + 3 : i + 3 + ntrig]
        if itype in (16, 17):
            gun_count += 1
            assert ntrig >= 1, f"Firearm {iid} is missing ti_on_weapon_attack trigger!"
            assert any(tl.strip().startswith("-51.000000") for tl in trig_lines), f"{iid} missing -51.0 trigger"
            if iid in ykz_targets:
                silent_ykz_checked.add(iid)
        elif itype == 18:
            bullet_count += 1
            assert ntrig >= 1, f"Bullet item {iid} is missing ti_on_missile_hit trigger!"
            assert any(tl.strip().startswith("-52.000000") for tl in trig_lines), f"{iid} missing -52.0 trigger"
        i += 3 + ntrig

    assert gun_count >= 65, f"Expected >= 65 firearms, found {gun_count}"
    assert bullet_count >= 4, f"Expected >= 4 bullet items, found {bullet_count}"
    assert silent_ykz_checked == ykz_targets, f"Missing Yakuza Gear firearms: {ykz_targets - silent_ykz_checked}"


def test_firearm_scripts_and_all_23_mission_templates_wired_once():
    sc_txt = (MOD_DIR / "scripts.txt").read_text(encoding="latin1")
    script_names = re.findall(r"^([A-Za-z0-9_]+)\s+-1\b", sc_txt, re.M)
    for sc in (
        "yakuza_firearms_init_slots",
        "yakuza_firearm_on_shot_fired",
        "yakuza_firearm_autofire_fx",
        "yakuza_firearms_autofire_tick",
        "yakuza_firearms_recoil_cam_tick",
        "yakuza_firearm_on_missile_hit",
    ):
        assert sc in script_names, f"Missing compiled script {sc}"

    init_id = script_names.index("yakuza_firearms_init_slots")
    auto_id = script_names.index("yakuza_firearms_autofire_tick")
    cam_id = script_names.index("yakuza_firearms_recoil_cam_tick")

    mt_txt = (MOD_DIR / "mission_templates.txt").read_text(encoding="latin1")
    blocks = re.split(r"(?=^mst_)", mt_txt, flags=re.M)
    mt_map = {}
    for b in blocks:
        m = re.match(r"^mst_(\S+)", b)
        if m:
            mt_map[m.group(1)] = b

    for name in TARGET_COMBAT_TEMPLATES:
        assert name in mt_map, f"Missing mst_{name}"
        b = mt_map[name]
        assert len(re.findall(rf"\b1\s+1\s+{init_id}\b", b)) == 1, f"mst_{name}: init_slots count != 1"
        assert len(re.findall(rf"\b1\s+1\s+{auto_id}\b", b)) == 1, f"mst_{name}: autofire_tick count != 1"
        assert len(re.findall(rf"\b1\s+1\s+{cam_id}\b", b)) == 1, f"mst_{name}: recoil_cam_tick count != 1"
