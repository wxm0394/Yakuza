# -*- coding: utf-8 -*-
"""Regression & integrity tests for Yakuza C7K-Style Gore/Decapitation & Firearm Headshot Blood Mist."""
import pathlib
import re
import struct

MOD_DIR = pathlib.Path(__file__).resolve().parent.parent
RES_DIR = MOD_DIR / "Resource"
TEX_DIR = MOD_DIR / "Textures"
MS_DIR = MOD_DIR / "module_system"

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


def _parse_brf_names(brf_path: pathlib.Path):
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

    out = {"textures": [], "materials": [], "meshes": [], "bodies": []}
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
        elif sec == "body":
            # Extract length-prefixed body names in remaining body section
            rem = data[pos : len(data) - 7]
            if b"bo_yakusa_decap_head" in rem:
                out["bodies"].append("bo_yakusa_decap_head")
            break
    return out


def test_gore_assets_and_lods():
    """Verify DDS textures, Linux-safe BRF materials, 40 meshes (cut caps + LOD1..4), and collision body."""
    for fn in [
        "yakusa_head_bloody_m.dds",
        "yakusa_head_bloody_f.dds",
        "yakusa_neck_cut.dds",
        "yakusa_neck_cut_s.dds",
    ]:
        p = TEX_DIR / fn
        assert p.is_file(), f"Missing gore texture: {fn}"
        assert fn == fn.lower(), f"Texture must be lowercase for Linux: {fn}"
        assert p.read_bytes()[:4] == b"DDS ", f"Invalid DDS magic in {fn}"

    tex_brf = _parse_brf_names(RES_DIR / "yakuza_gore_textures.brf")
    mat_brf = _parse_brf_names(RES_DIR / "yakuza_gore_materials.brf")
    msh_brf = _parse_brf_names(RES_DIR / "yakuza_gore_meshes.brf")

    assert set(tex_brf["textures"]) >= {
        "yakusa_head_bloody_m.dds",
        "yakusa_head_bloody_f.dds",
        "yakusa_neck_cut.dds",
    }
    assert len(mat_brf["materials"]) == 3
    for name, shader, _d1 in mat_brf["materials"]:
        assert shader == "standart_shader_nobump_nospec", f"Unsafe Linux shader on {name}: {shader}"

    mesh_map = {m[0]: m for m in msh_brf["meshes"]}
    assert len(mesh_map) == 40, f"Expected 40 gore meshes (4 models x 2 submeshes x 5 LODs), got {len(mesh_map)}"
    for base in [
        "yakusa_decap_head_m",
        "yakusa_decap_head_f",
        "yakusa_neck_stump_m",
        "yakusa_neck_stump_f",
    ]:
        for suffix in ["", ".1", ".lod1", ".lod1.1", ".lod2", ".lod2.1", ".lod3", ".lod3.1", ".lod4", ".lod4.1"]:
            full = base + suffix
            assert full in mesh_map, f"Missing mesh/LOD {full}"
            _n, fl, _mat, npos, nfaces = mesh_map[full]
            assert fl == 0 and npos > 0 and nfaces > 0

    assert "bo_yakusa_decap_head" in msh_brf["bodies"]


def test_module_ini_load_order():
    """Ensure textures -> materials -> meshes BRF load order in module.ini."""
    ini = (MOD_DIR / "module.ini").read_text(encoding="latin1")
    t_idx = ini.index("load_mod_resource = yakuza_gore_textures")
    m_idx = ini.index("load_mod_resource = yakuza_gore_materials")
    g_idx = ini.index("load_mod_resource = yakuza_gore_meshes")
    assert t_idx < m_idx < g_idx


def test_compiled_items_props_particles_save_compat():
    """Verify save-compatible indices for itm_untitled / spr_physics_head and new gore entries."""
    ik_txt = (MOD_DIR / "item_kinds1.txt").read_text(encoding="latin1")
    item_ids = re.findall(r"^\s*(itm_\S+)", ik_txt, re.M)
    assert "itm_untitled" in item_ids
    assert "itm_items_end" in item_ids
    assert "itm_decap_neck_stump_male" in item_ids
    assert "itm_decap_neck_stump_female" in item_ids
    # Appended strictly AFTER itm_items_end -> zero index shift & never in shops
    end_idx = item_ids.index("itm_items_end")
    assert item_ids.index("itm_untitled") < end_idx
    assert item_ids.index("itm_decap_neck_stump_male") > end_idx
    assert item_ids.index("itm_decap_neck_stump_female") > end_idx

    # Verify neck stump items carry itp_covers_hair (0x8000000000) | itp_covers_head | itp_covers_beard
    for stump in ("itm_decap_neck_stump_male", "itm_decap_neck_stump_female"):
        m = re.search(rf"^\s*{stump}\s+\S+\s+\S+\s+1\s+\S+\s+0\s+(\d+)", ik_txt, re.M)
        assert m, f"Could not parse flags for {stump}"
        flags = int(m.group(1))
        assert flags & 0x0000008000000000, f"{stump} missing itp_covers_hair"
        assert flags & 0x0000000080000000, f"{stump} missing itp_covers_head"

    sp_txt = (MOD_DIR / "scene_props.txt").read_text(encoding="latin1")
    prop_ids = re.findall(r"^\s*(spr_\S+)", sp_txt, re.M)
    assert prop_ids[1032] == "spr_physics_head", "spr_physics_head index shifted!"
    assert "spr_yakuza_head_dynamic_male" in prop_ids
    assert "spr_yakuza_head_dynamic_female" in prop_ids
    assert prop_ids.index("spr_yakuza_head_dynamic_male") > 1032
    for sp_name in ("spr_yakuza_head_dynamic_male", "spr_yakuza_head_dynamic_female"):
        m = re.search(rf"^{sp_name}\s+(\d+)\s+0\s+(\S+)\s+(\S+)\s+(\d+)", sp_txt, re.M)
        assert m, f"Missing compiled scene_prop {sp_name}"
        assert int(m.group(1)) & 0x40000, f"{sp_name} missing sokf_dynamic_physics"
        assert m.group(3) == "bo_yakusa_decap_head"
        assert int(m.group(4)) >= 1, f"{sp_name} missing ti_on_init_scene_prop physics trigger"

    ps_txt = (MOD_DIR / "particle_systems.txt").read_text(encoding="latin1")
    ps_ids = re.findall(r"^\s*(psys_\S+)", ps_txt, re.M)
    assert ps_ids[2] == "psys_game_blood"
    assert ps_ids[3] == "psys_game_blood_2"
    for ps in ("psys_blood_decapitation", "psys_blood_headshot_mist", "psys_blood_headshot_spray"):
        assert ps in ps_ids, f"Missing compiled particle system {ps}"


def test_vc_decap_bugs_fixed_and_scripts_compiled():
    """Verify legacy try_begin swallowing bug & trp_player bug are fixed, and new scripts exist."""
    ms_src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8", errors="ignore")
    s_chk = ms_src.index('("cf_vc_decap_check_if_possible"')
    e_chk = ms_src.index('("cf_vc_decap_probability"', s_chk)
    chk_body = ms_src[s_chk:e_chk]
    assert "(try_begin)" not in chk_body, "cf_vc_decap_check_if_possible must NOT wrap checks in try_begin!"

    e_prob = ms_src.index('("vc_decap_special_effects"', e_chk)
    prob_body = ms_src[e_chk:e_prob]
    assert '(store_attribute_level, ":skill", "trp_player", ca_strength)' in prob_body
    assert '(store_attribute_level, ":skill", ":player", ca_strength)' not in prob_body

    sc_txt = (MOD_DIR / "scripts.txt").read_text(encoding="latin1")
    for sc in ("yakuza_gore_on_agent_hit", "yakuza_gore_execute_decapitation", "yakuza_gore_bleed_pulse"):
        assert re.search(rf"^{sc}\s+-1\b", sc_txt, re.M), f"Missing compiled script {sc}"


def test_all_23_combat_templates_wired_once():
    """Verify all 23 combat mission templates invoke gore hit + bleed pulse exactly once (no double-firing)."""
    sc_txt = (MOD_DIR / "scripts.txt").read_text(encoding="latin1")
    script_names = re.findall(r"^([A-Za-z0-9_]+)\s+-1\b", sc_txt, re.M)
    hit_sc_id = script_names.index("yakuza_gore_on_agent_hit")
    bleed_sc_id = script_names.index("yakuza_gore_bleed_pulse")

    mt_txt = (MOD_DIR / "mission_templates.txt").read_text(encoding="latin1")
    blocks = re.split(r"(?=^mst_)", mt_txt, flags=re.M)
    mt_map = {}
    for b in blocks:
        m = re.match(r"^mst_(\S+)", b)
        if m:
            mt_map[m.group(1)] = b

    hit_pat = re.compile(rf"\b1\s+\d+\s+{hit_sc_id}\b")
    bleed_pat = re.compile(rf"\b1\s+1\s+{bleed_sc_id}\b")

    for name in TARGET_COMBAT_TEMPLATES:
        assert name in mt_map, f"Missing mission template mst_{name}"
        hits = hit_pat.findall(mt_map[name])
        bleeds = bleed_pat.findall(mt_map[name])
        assert len(hits) == 1, f"mst_{name}: expected 1 gore hit trigger, found {len(hits)}"
        assert len(bleeds) == 1, f"mst_{name}: expected 1 gore bleed pulse trigger, found {len(bleeds)}"
