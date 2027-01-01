# -*- coding: utf-8 -*-
"""Integration tests for Phase 2: Highway Chase/Collision Proving Ground, Asset Mapping & Graphical UI."""
import json
import math
import pathlib
import re
import struct
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "module_system"
TOOLS_DIR = ROOT / "tools"
for _p in (str(MS_DIR), str(TOOLS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _read_brf_str(buf: bytes, off: int):
    ln = struct.unpack_from("<I", buf, off)[0]
    off += 4
    return buf[off : off + ln].decode("latin1", "replace"), off + ln


def _parse_brf_materials(path: pathlib.Path) -> dict:
    buf = path.read_bytes()
    off = 0
    tag, off = _read_brf_str(buf, off)
    if tag == "rfver ":
        off += 4
    else:
        off = 0
    mats = {}
    while off < len(buf):
        sec, off = _read_brf_str(buf, off)
        if sec == "end":
            break
        cnt = struct.unpack_from("<I", buf, off)[0]
        off += 4
        if sec == "material":
            for _ in range(cnt):
                name, off = _read_brf_str(buf, off)
                flags = struct.unpack_from("<I", buf, off)[0]
                off += 4
                shader, off = _read_brf_str(buf, off)
                d1, off = _read_brf_str(buf, off)
                d2, off = _read_brf_str(buf, off)
                bp, off = _read_brf_str(buf, off)
                env, off = _read_brf_str(buf, off)
                sp, off = _read_brf_str(buf, off)
                tail = struct.unpack_from("<4f", buf, off)
                off += 16
                mats[name] = {
                    "flags": flags,
                    "shader": shader,
                    "d1": d1,
                    "d2": d2,
                    "bp": bp,
                    "env": env,
                    "sp": sp,
                    "tail": tail,
                }
        elif sec == "texture":
            for _ in range(cnt):
                _, off = _read_brf_str(buf, off)
                off += 4
        else:
            break
    return mats


def _read_brf_body_prim(buf: bytes, off: int, body_name: str):
    ptype, off = _read_brf_str(buf, off)
    zs = []
    if ptype == "composite":
        nsub = struct.unpack_from("<I", buf, off)[0]
        off += 4
        for _ in range(nsub):
            sub_zs, off = _read_brf_body_prim(buf, off, body_name)
            zs.extend(sub_zs)
    elif ptype == "manifold":
        npts = struct.unpack_from("<I", buf, off)[0]
        off += 4
        for i in range(npts):
            _, _, z = struct.unpack_from("<3f", buf, off + i * 12)
            zs.append(z)
        off += npts * 12
        nfaces = struct.unpack_from("<I", buf, off)[0]
        off += 4
        for _ in range(nfaces):
            off += 8
            nfv = struct.unpack_from("<I", buf, off)[0]
            off += 4 + nfv * 4
    elif ptype == "sphere":
        r, _cx, _cy, cz, _fl = struct.unpack_from("<4fI", buf, off)
        off += 20
        zs.extend((cz - r, cz + r))
    elif ptype == "capsule":
        r, _ax, _ay, az, _bx, _by, bz, _fl = struct.unpack_from("<7fI", buf, off)
        off += 32
        zs.extend((min(az, bz) - r, max(az, bz) + r))
    elif ptype == "face":
        npts = struct.unpack_from("<I", buf, off)[0]
        off += 4
        for i in range(npts):
            _, _, z = struct.unpack_from("<3f", buf, off + i * 12)
            zs.append(z)
        off += npts * 12 + 4
    else:
        raise AssertionError(f"Unsupported BRF body primitive {ptype!r} in {body_name}")
    return zs, off


def _parse_brf_meshes_and_bodies(path: pathlib.Path):
    buf = path.read_bytes()
    off = 0
    tag, off = _read_brf_str(buf, off)
    if tag == "rfver ":
        off += 4
    else:
        off = 0
    meshes = {}
    bodies = {}
    while off < len(buf):
        sec, off = _read_brf_str(buf, off)
        if sec == "end":
            break
        cnt = struct.unpack_from("<I", buf, off)[0]
        off += 4
        if sec == "mesh":
            for _ in range(cnt):
                name, off = _read_brf_str(buf, off)
                off += 4  # flags
                _mat, off = _read_brf_str(buf, off)
                npos = struct.unpack_from("<I", buf, off)[0]
                off += 4
                pts = [struct.unpack_from("<3f", buf, off + i * 12) for i in range(npos)]
                off += npos * 12
                nb = struct.unpack_from("<I", buf, off)[0]
                off += 4
                for _ in range(nb):
                    _, nw = struct.unpack_from("<II", buf, off)
                    off += 8 + nw * 8
                nef = struct.unpack_from("<I", buf, off)[0]
                off += 4
                for _ in range(nef):
                    _, nv = struct.unpack_from("<II", buf, off)
                    off += 8 + nv * 12
                    nn = struct.unpack_from("<I", buf, off)[0]
                    off += 4 + nn * 12
                nvtx = struct.unpack_from("<I", buf, off)[0]
                off += 4
                v_pi, v_nrm = [], []
                for i in range(nvtx):
                    pi, _col, nx, ny, nz = struct.unpack_from("<II3f", buf, off + i * 36)
                    v_pi.append(pi)
                    v_nrm.append((nx, ny, nz))
                off += nvtx * 36
                ntris = struct.unpack_from("<I", buf, off)[0]
                off += 4
                tris = [struct.unpack_from("<3I", buf, off + i * 12) for i in range(ntris)]
                off += ntris * 12
                meshes[name] = {"pts": pts, "v_pi": v_pi, "v_nrm": v_nrm, "tris": tris}
        elif sec == "body":
            for _ in range(cnt):
                bname, off = _read_brf_str(buf, off)
                zs, off = _read_brf_body_prim(buf, off, bname)
                bodies[bname] = {"min_z": min(zs), "max_z": max(zs), "n_pts": len(zs)}
        else:
            break
    return meshes, bodies


def _parse_sco(sco_path: pathlib.Path) -> dict:
    raw = sco_path.read_bytes()
    magic, ver, nobj = struct.unpack_from("<iii", raw, 0)
    off = 12
    objs = []
    for _ in range(nobj):
        ot, sid = struct.unpack_from("<ii", raw, off)
        off += 8
        _mflag, *mvals = struct.unpack_from("<I12f", raw, off)
        off += 52
        slen = struct.unpack_from("<i", raw, off)[0]
        off += 4
        sname = raw[off : off + slen].decode("latin1", "replace")
        off += slen
        v1, v2 = struct.unpack_from("<ii", raw, off)
        off += 8
        scale = struct.unpack_from("<3f", raw, off)
        off += 12
        objs.append((ot, sid, mvals, sname, v1, v2, scale))
    ai_len = struct.unpack_from("<I", raw, off)[0]
    off += 4
    ai_start = off
    ai_verts = []
    ai_edges = []
    if ai_len > 0:
        nv = struct.unpack_from("<I", raw, off)[0]
        off += 4
        for _ in range(nv):
            ai_verts.append(struct.unpack_from("<3f", raw, off))
            off += 12
        ne = struct.unpack_from("<I", raw, off)[0]
        off += 4
        for _ in range(ne):
            ai_edges.append(struct.unpack_from("<5I", raw, off))
            off += 20
    gp_bytes = raw[ai_start + ai_len :]
    return {
        "magic": magic,
        "ver": ver,
        "objs": objs,
        "ai_len": ai_len,
        "ai_verts": ai_verts,
        "ai_edges": ai_edges,
        "ground_paint": gp_bytes,
    }


def test_highway_asset_mapping_and_brf_pack_complete():
    # All highway BRF packs exist and are registered in module.ini (CI-safe, no build/ report required)
    ini_text = (ROOT / "module.ini").read_text(encoding="utf-8", errors="replace")
    required_brfs = [
        "Resource/yakuza_hw_materials.brf",
        "Resource/yakuza_hw_textures.brf",
        "Resource/yakuza_hw_vehicles.brf",
        "Resource/yakuza_vehicle_anim.brf",
    ]
    for brf_rel in required_brfs:
        p = ROOT / brf_rel
        assert p.is_file() and p.stat().st_size > 100, f"Missing or empty BRF: {brf_rel}"
        assert f"load_mod_resource = {p.stem}" in ini_text, f"Unregistered BRF in module.ini: {p.stem}"

    # Validate local build_highway_assets.py mapping report when present
    report_path = ROOT / "build" / "reports" / "highway_asset_mapping.json"
    if not report_path.is_file():
        pytest.skip("Optional local build/reports/highway_asset_mapping.json not present")

    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert len(data["new_yakuza_assets_vehicles"]) == 7
    assert len(data["legacy_openbrf_vehicles"]) == 5
    assert len(data["highway_props"]) == 6

    # All new vehicle dimensions must be normalized to realistic 1:1 meters
    for v in data["new_yakuza_assets_vehicles"]:
        dims = v["dims_m"]
        assert 4.0 <= dims["length_y"] <= 10.0, f"Abnormal length for {v['mesh_name']}: {dims}"
        assert 1.5 <= dims["width_x"] <= 3.0, f"Abnormal width for {v['mesh_name']}: {dims}"
        assert 1.0 <= dims["height_z"] <= 3.8, f"Abnormal height for {v['mesh_name']}: {dims}"
        assert v["collision_boxes"] >= 1
        for tex_rel in v["textures"].values():
            assert (ROOT / tex_rel).is_file(), f"Missing copied DDS texture {tex_rel}"

    for brf_rel in data["brf_outputs"]:
        p = ROOT / brf_rel
        assert p.is_file() and p.stat().st_size > 100
        assert f"load_mod_resource = {p.stem}" in ini_text


def test_proving_ground_sco_binary_valid():
    sco_path = ROOT / "SceneObj" / "scn_osaka_highway_proving_ground.sco"
    assert sco_path.is_file()
    raw = sco_path.read_bytes()
    magic, ver, nobj = struct.unpack_from("<iii", raw, 0)
    assert magic == -717
    assert ver == 4
    assert nobj >= 4
    assert len(raw) > 20000  # includes connected 20x20 AIMesh


def test_compiled_ids_contain_all_12_vehicles_ui_presentations_and_proving_ground():
    items_src = (MS_DIR / "ID_items.py").read_text(encoding="utf-8")
    for itm in (
        "itm_hw_car_cressida_x80",
        "itm_hw_car_silvia_s13",
        "itm_hw_car_skyline_r32",
        "itm_hw_car_cargo_truck",
        "itm_hw_car_hiace_1996",
        "itm_hw_car_osaka_bus",
        "itm_hw_car_city_bus",
        "itm_hw_car_legacy_01",
        "itm_hw_car_legacy_sedan2",
        "itm_hw_car_legacy_van3",
        "itm_hw_car_legacy_pickup",
        "itm_hw_car_legacy_ford",
    ):
        assert f"{itm} =" in items_src

    props_src = (MS_DIR / "ID_scene_props.py").read_text(encoding="utf-8")
    for spr in (
        "spr_hw_veh_cressida_x80",
        "spr_hw_veh_silvia_s13",
        "spr_hw_veh_skyline_r32",
        "spr_hw_veh_cargo_truck",
        "spr_hw_veh_hiace_1996",
        "spr_hw_veh_osaka_bus",
        "spr_hw_veh_city_bus",
        "spr_hw_veh_legacy_car_01",
        "spr_hw_veh_legacy_car_2",
        "spr_hw_veh_legacy_car_3",
        "spr_hw_veh_legacy_utility_truck",
        "spr_hw_veh_legacy_fordminera",
        "spr_ykz_hw_road_segment",
        "spr_ykz_hw_steel_barrier",
        "spr_ykz_hw_toll_barrier",
    ):
        assert f"{spr} =" in props_src

    prsnts_src = (MS_DIR / "ID_presentations.py").read_text(encoding="utf-8")
    for prsnt in ("prsnt_osaka_garage_ui", "prsnt_osaka_custom_build_ui", "prsnt_osaka_highway_hud"):
        assert f"{prsnt} =" in prsnts_src

    mt_src = (MS_DIR / "ID_mission_templates.py").read_text(encoding="utf-8")
    assert "mt_osaka_highway_proving_ground =" in mt_src
    # Existing sandbox combat templates remain intact!
    assert "mt_ship_battle =" in mt_src
    assert "mt_ship_battle_reversed =" in mt_src

    scn_src = (MS_DIR / "ID_scenes.py").read_text(encoding="utf-8")
    assert "scn_osaka_highway_proving_ground =" in scn_src


def test_garage_and_camp_menus_expose_graphical_ui_and_proving_ground():
    buy_ship_src = (MS_DIR / "module_game_menus.py").read_text(encoding="utf-8")
    idx = buy_ship_src.index('"buy_ship",0,')
    snippet = buy_ship_src[idx : idx + 2500]
    assert 'prsnt_osaka_garage_ui' in snippet
    assert 'mt_osaka_kanjo_loop_chase' in snippet
    assert 'mt_osaka_highway_proving_ground' in snippet

    mp_menus_src = (MS_DIR / "systems/world/yakuza_motorpool_game_menus.py").read_text(encoding="utf-8")
    assert 'camp_osaka_kanjo_loop' in mp_menus_src
    assert 'hw_camp_kanjo_loop' in mp_menus_src
    assert 'camp_osaka_highway_proving_ground' in mp_menus_src
    assert 'hw_camp_proving' in mp_menus_src


def test_kanjo_loop_2370m_circuit_assets_sco_and_compiled_ids():
    report_path = ROOT / "build/reports/highway_asset_mapping.json"
    if report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        kc = report["kanjo_loop_circuit"]
        assert 2300.0 <= kc["perimeter_m"] <= 2600.0
        assert kc["lane_width_m"] >= 20.0
    assert (ROOT / "Textures/ykz_hw_asphalt_diff.dds").is_file()
    assert (ROOT / "Textures/ykz_hw_guardrail_diff.dds").is_file()

    sco_path = ROOT / "SceneObj/scn_osaka_kanjo_loop.sco"
    assert sco_path.is_file()
    raw = sco_path.read_bytes()
    magic, ver, nobj = struct.unpack_from("<iii", raw, 0)
    assert magic == -717 and ver == 4 and nobj >= 100
    assert len(raw) > 40000  # 384-quad annular AIMesh + 131 scene objects

    assert "scn_osaka_kanjo_loop =" in (MS_DIR / "ID_scenes.py").read_text(encoding="utf-8")
    assert "mt_osaka_kanjo_loop_chase =" in (MS_DIR / "ID_mission_templates.py").read_text(encoding="utf-8")
    props_src = (MS_DIR / "ID_scene_props.py").read_text(encoding="utf-8")
    assert "spr_ykz_kanjo_track_surface =" in props_src
    assert "spr_ykz_kanjo_guardrails =" in props_src


def test_runtime_stability_fixes_no_flying_cars_no_wse_opcode_clean_linux_shaders_and_troop_tree_ui():
    # 1. Zero Windows-only missing shaders left in yakuza_prv_materials.brf
    prv_mat = (ROOT / "Resource/yakuza_prv_materials.brf").read_bytes()
    assert b"interior_shader" not in prv_mat
    assert b"specular_shader_noskin_nobump_high" not in prv_mat

    # 2. All new highway BRF materials use tangentless Linux-safe nobump shader
    hw_mat = (ROOT / "Resource/yakuza_hw_materials.brf").read_bytes()
    assert b"standart_shader_bump_nospec" not in hw_mat
    assert b"standart_shader_nobump_nospec" in hw_mat

    # 3. Vehicles attach natively (agent_set_attached_scene_prop), no dynamic physics explosion, no WSE opcode 3313
    hw_scripts = (MS_DIR / "systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    assert "agent_set_attached_scene_prop" in hw_scripts
    assert "(agent_set_horse," not in hw_scripts
    assert "hw_snap_kanjo_world_to_ground" in hw_scripts

    hw_props_code = "\n".join(
        line.split("#", 1)[0]
        for line in (MS_DIR / "systems/world/yakuza_highway_battle_scene_props.py")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    assert "sokf_dynamic_physics" not in hw_props_code

    troops_ids = (MS_DIR / "ID_troops.py").read_text(encoding="utf-8")
    assert "trp_kanjo_driver_s13 =" in troops_ids
    assert "trp_kanjo_driver_hiace =" in troops_ids

    # 4. Troop tree viewer uses stride=20 (no 10-slot overflow on Outlaws), initializes ALL roots, centers X/Y & scrolls
    trees_src = (MS_DIR / "trees_scripts.py").read_text(encoding="utf-8")
    assert '(troop_get_slot, ":root_cnt", "trp_temp_array_a", 500)' in trees_src
    assert '(assign, ":left_x"' in trees_src or '(store_sub, ":left_x"' in trees_src
    assert "tf_scrollable" in trees_src


def test_strict_ic_ramp_no_roadside_disembark_no_horses_and_alexander_driving_port():
    from core import shared_constants as sc

    # 1. Strict IC-ramp-only exit: game_on_disembark blocks roadside landing unconditionally
    scripts_src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8")
    gd_idx = scripts_src.index('("game_on_disembark",')
    gd_body = scripts_src[gd_idx : gd_idx + 1200]
    assert 'jump_to_menu, "mnu_disembark"' not in gd_body
    assert 'jump_to_menu, "mnu_auto_return"' in gd_body

    menus_src = (MS_DIR / "module_game_menus.py").read_text(encoding="utf-8")
    dy_idx = menus_src.index('("disembark_yes",')
    dy_body = menus_src[dy_idx : dy_idx + 900]
    assert "script_osaka_check_near_ic_ramp" in dy_body
    assert "map_get_land_position_around_position" not in dy_body
    assert sc.IC_RAMP_RIGHT_CLICK_EXIT_RADIUS <= 10

    # 2. Zero non-vehicle horses in shops/troops (horse skeleton & riding anims preserved for bicycles)
    items_txt = (ROOT / "item_kinds1.txt").read_text(encoding="utf-8", errors="ignore").splitlines()
    banned_horse_indices = set()
    idx = 0
    for line in items_txt[2:]:
        s = line.strip()
        if s.startswith("itm_"):
            toks = s.split()
            iid = toks[0]
            mcnt = int(toks[3])
            flags = int(toks[4 + mcnt * 2])
            if (flags & 0xFF) == 1 and not iid.startswith("itm_hw_car_"):
                assert (flags & 0x10000) == 0, f"Non-vehicle horse {iid} still has itp_merchandise"
                banned_horse_indices.add(idx)
            idx += 1

    troops_txt = (ROOT / "troops.txt").read_text(encoding="utf-8", errors="ignore").splitlines()
    i = 2
    allowed_drivers = {"trp_kanjo_driver_s13", "trp_kanjo_driver_hiace"}
    while i < len(troops_txt):
        s = troops_txt[i].strip()
        if s.startswith("trp_"):
            toks = s.split()
            tid = toks[0]
            flags = int(toks[4])
            inv = [int(x) for x in troops_txt[i + 1].split()]
            eq_horses = [inv[j] for j in range(0, len(inv), 2) if inv[j] in banned_horse_indices]
            if tid not in allowed_drivers:
                assert (flags & 0x00000400) == 0, f"{tid} still has tf_mounted"
                assert (flags & 0x01000000) == 0, f"{tid} still has tf_guarantee_horse"
                assert not eq_horses, f"{tid} still carries horse items {eq_horses}"
            i += 7
        else:
            i += 1

    # Horse & riding animations preserved for future bicycles
    anims_ids = (MS_DIR / "ID_animations.py").read_text(encoding="utf-8")
    for anim in (
        "anim_horse_stand =",
        "anim_horse_pace_1 =",
        "anim_ride_0 =",
        "anim_bike_rider =",
        "anim_car_driver_left =",
        "anim_truck_apc_driver =",
        "anim_car_enter_left =",
        "anim_car_passenger_sit =",
        "anim_veh_deck_stand =",
        "anim_modern_engine_idle =",
        "anim_modern_engine_drive =",
    ):
        assert anim in anims_ids, f"Missing {anim} in ID_animations.py"

    # 3. Ported Alexander_test vehicle anim BRF, engine sounds, seated pose & muted hoofbeats
    assert (ROOT / "Resource/yakuza_vehicle_anim.brf").exists()
    assert "load_mod_resource = yakuza_vehicle_anim" in (ROOT / "module.ini").read_text(encoding="utf-8")
    for wav in ("veh_car_loop.ogg", "veh_apc_loop.ogg", "veh_explosion.wav", "chariot_crash_1.ogg", "chariot_grind_1.ogg"):
        assert (ROOT / "Sounds" / wav).exists(), f"Missing Sounds/{wav}"

    snd_ids = (MS_DIR / "ID_sounds.py").read_text(encoding="utf-8")
    for snd in ("snd_veh_car_loop =", "snd_veh_apc_loop =", "snd_veh_explosion =", "snd_veh_crash =", "snd_veh_grind ="):
        assert snd in snd_ids, f"Missing {snd} in ID_sounds.py"

    hw_scripts = (MS_DIR / "systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    assert "anim_modern_engine_idle" in hw_scripts
    assert "anim_modern_engine_drive" in hw_scripts
    assert "prop_instance_play_sound" in hw_scripts
    assert "prop_instance_stop_sound" in hw_scripts
    assert "anim_car_passenger_sit" in hw_scripts
    assert "slot_hw_veh_driver_anim" in hw_scripts


def test_kanjo_loop_840m_flat_road_winding_gantry_scale_moveable_and_upright_skyline():
    # 1. True 840x840m zero-hill zero-tree flat terrain code (seg2=0x000d2348 -> 840x840m, s3..s5=0)
    scenes_src = (MS_DIR / "systems/world/yakuza_highway_battle_scenes.py").read_text(encoding="utf-8")
    assert "0x0000000030000500000d2348000000000000000000000000" in scenes_src

    # 2. All snapped track/guardrail/gantry/skyline props carry sokf_moveable so ground snapping works
    hw_props = (MS_DIR / "systems/world/yakuza_highway_battle_scene_props.py").read_text(encoding="utf-8")
    for prop in ("ykz_kanjo_track_surface", "ykz_kanjo_guardrails", "ykz_hw_overhead_sign"):
        assert f'("{prop}",' in hw_props and "sokf_moveable" in hw_props.split(f'("{prop}",')[1].splitlines()[0]

    b2_props = (MS_DIR / "systems/world/yakuza_batch2_scene_props.py").read_text(encoding="utf-8")
    for prop in ("b2o_tsutenkaku_tower", "b2o_danchi_a", "b2o_utility_pole", "b2o_koban", "b2o_konbini_front"):
        assert f"('{prop}', sokf_moveable," in b2_props

    # 3. Verify BRF track/guardrail 100% outward CCW winding & 29m gantry scale (not 121m giant!)
    meshes, _ = _parse_brf_meshes_and_bodies(ROOT / "Resource/yakuza_hw_vehicles.brf")

    def _inspect_mesh(name: str):
        assert name in meshes, f"Missing {name} in yakuza_hw_vehicles.brf"
        m = meshes[name]
        pts, v_pi, v_nrm, tris = m["pts"], m["v_pi"], m["v_nrm"], m["tris"]
        ccw = cw = 0
        for t0, t1, t2 in tris:
            p0, p1, p2 = pts[v_pi[t0]], pts[v_pi[t1]], pts[v_pi[t2]]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nx, ny, nz = v_nrm[t0]
            if cx * nx + cy * ny + cz * nz >= 0:
                ccw += 1
            else:
                cw += 1
        xs = [p[0] for p in pts]
        zs = [p[2] for p in pts]
        return max(xs) - min(xs), max(zs) - min(zs), ccw, cw

    _, _, t_ccw, t_cw = _inspect_mesh("ykz_kanjo_track_surface")
    assert t_ccw == 192 and t_cw == 0
    _, _, g_ccw, g_cw = _inspect_mesh("ykz_kanjo_guardrails")
    assert g_ccw == 1152 and g_cw == 0
    gw, gh, _, _ = _inspect_mesh("ykz_hw_overhead_sign")
    assert 25.0 <= gw <= 33.0 and 7.0 <= gh <= 10.5

    # 4. Verify all Y-up b2o_* skyline props in scn_osaka_kanjo_loop.sco stand upright (r1.z == 1.0)
    sco = _parse_sco(ROOT / "SceneObj/scn_osaka_kanjo_loop.sco")
    yup_count = 0
    for _ot, _sid, m, sname, _v1, _v2, _sc in sco["objs"]:
        assert sname != "spr_ykz_hw_bridge_overpass", "Diagonal clutter overpass must be removed"
        if sname.startswith("spr_b2o_"):
            assert abs(m[5] - 1.0) < 1e-4, f"{sname} is lying sideways instead of upright!"
            yup_count += 1
    assert yup_count >= 80


def test_kanjo_loop_cw_direction_straightaway_gantries_flush_z_guardrails_and_boost_cd():
    from build_highway_assets import (
        KANJO_CENTER_X,
        KANJO_CENTER_Y,
        KANJO_CORNER_R,
        KANJO_HALF_SPAN,
        kanjo_loop_point,
    )

    # 1. Clockwise (CW) loop direction: signed shoelace area < 0, South straight moves West (-X)
    pts = [kanjo_loop_point(i / 64.0) for i in range(64)]
    area2 = sum(
        pts[i][0] * pts[(i + 1) % 64][1] - pts[(i + 1) % 64][0] * pts[i][1]
        for i in range(64)
    )
    assert area2 < 0.0, f"Kanjo loop must be clockwise (area2 < 0), got {area2}"
    assert pts[0][2] == -1.0 and pts[0][3] == 0.0, f"South straight must face West (-X), got {pts[0][2:4]}"

    # 2. All 8 overhead gantry signs in scn_osaka_kanjo_loop.sco sit strictly on straightaways (0 on corners)
    sco = _parse_sco(ROOT / "SceneObj/scn_osaka_kanjo_loop.sco")
    assert sco["magic"] == -717 and sco["ver"] == 4
    inner = KANJO_HALF_SPAN - KANJO_CORNER_R
    gantry_coords = [
        (mvals[9], mvals[10])
        for ot, _sid, mvals, sname, _v1, _v2, _sc in sco["objs"]
        if ot == 0 and sname == "spr_ykz_hw_overhead_sign"
    ]
    assert len(gantry_coords) == 8, f"Expected 8 overhead gantries, found {len(gantry_coords)}"
    for gx, gy in gantry_coords:
        dx, dy = abs(gx - KANJO_CENTER_X), abs(gy - KANJO_CENTER_Y)
        on_straight = (dx <= inner + 1.0 and abs(dy - KANJO_HALF_SPAN) < 1.0) or (
            dy <= inner + 1.0 and abs(dx - KANJO_HALF_SPAN) < 1.0
        )
        assert on_straight, f"Gantry at ({gx:.1f}, {gy:.1f}) sits on a corner arc instead of a straightaway"

    # 3. Flush Z snapping (no +22cm offset burying wheels), O(1) guardrail containment & Shift cooldown retention
    hw_src = (MS_DIR / "systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    assert '(assign, ":road_z", ":ground_z")' in hw_src
    assert '(assign, ":guard_z", ":ground_z")' in hw_src
    assert '("hw_enforce_kanjo_guardrails",' in hw_src
    assert '(call_script, "script_hw_enforce_kanjo_guardrails",' in hw_src
    assert '(store_add, ":cd_end", ":boost_end", 8)' in hw_src


def test_kanjo_loop_aimesh_adjacency_elevation_pole_mounted_neon_and_se_tsutenkaku():
    sco = _parse_sco(ROOT / "SceneObj/scn_osaka_kanjo_loop.sco")
    assert sco["magic"] == -717 and sco["ver"] == 4
    poles, neons, tsutenkaku = [], [], []
    for ot, _sid, mvals, sname, _v1, _v2, _sc in sco["objs"]:
        if ot == 0:
            x, y = mvals[9], mvals[10]
            if sname == "spr_b2o_utility_pole":
                poles.append((x, y))
            elif sname.startswith("spr_b2o_neon_"):
                neons.append((x, y))
            elif sname == "spr_b2o_tsutenkaku_tower":
                tsutenkaku.append((x, y))

    # 1. Tsutenkaku sits outside SE corner (Shinsekai/Ebisucho), inside 840x840 bounds
    assert len(tsutenkaku) == 1
    tx, ty = tsutenkaku[0]
    assert tx > 720.0 and ty < 120.0, f"Tsutenkaku should be outside SE corner, got {(tx, ty)}"

    # 2. Every neon sign is pole-mounted within 1.0m horizontally of a utility pole (no open-air floating)
    assert len(neons) == 16
    for nx, ny in neons:
        min_d = min(math.hypot(nx - px, ny - py) for px, py in poles)
        assert min_d <= 1.0, f"Neon sign at {(nx, ny)} is {min_d:.2f}m from nearest support pole"

    # 3. AIMesh vertices sit at Z ~= 1.8m and interior edges carry valid (f0, f1) face adjacency
    assert sco["ai_len"] > 0
    zs = [v[2] for v in sco["ai_verts"]]
    assert all(1.5 <= z <= 2.2 for z in zs), f"AIMesh Z should match flat plain (~1.8m), got range {min(zs)}..{max(zs)}"

    shared_edges = 0
    boundary_edges = 0
    orphan_edges = 0
    for _ef, _v0, _v1, f0, f1 in sco["ai_edges"]:
        if f0 == 0xFFFFFFFF and f1 == 0xFFFFFFFF:
            orphan_edges += 1
        elif f0 != 0xFFFFFFFF and f1 != 0xFFFFFFFF:
            shared_edges += 1
        else:
            boundary_edges += 1
    assert orphan_edges == 0, f"Found {orphan_edges} AIMesh edges with no adjacent face"
    assert shared_edges >= 600, f"Expected >= 600 shared interior AIMesh edges, got {shared_edges}"
    assert boundary_edges == 256, f"Expected 256 inner+outer loop boundary edges, got {boundary_edges}"


def test_vehicle_camera_modes_and_collision_rendering_fixes():
    """Verify V-key 3-mode driving camera, true binary bo_* z_hi<=1.35m for all 12 vehicles,
    legacy +Y-forward orientation, exact BRF material record fix, and non-overexposed DXT1 textures."""
    from systems.world.yakuza_highway_battle_scene_props import HIGHWAY_VEHICLE_PROPS

    mt_src = (ROOT / "module_system/systems/world/yakuza_highway_battle_mission_templates.py").read_text(encoding="utf-8")
    sc_src = (ROOT / "module_system/systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    assert "_HW_CAMERA_TOGGLE_TRIGGER" in mt_src
    assert "(key_clicked, key_v)" in mt_src
    assert "HW_CAM_MODE_CHASE" in sc_src and "HW_CAM_MODE_COCKPIT" in sc_src
    assert "(mission_cam_set_mode, 1)" in sc_src and "(mission_cam_set_position, pos47)" in sc_src
    assert "_HW_CAMERA_DISMOUNT_TRIGGER" in mt_src and "_HW_CAMERA_DEATH_TRIGGER" in mt_src

    # 1. Real binary parse of yakuza_hw_vehicles.brf: verify ALL 12 vehicle bo_* capped at z_hi <= 1.35m
    meshes, bodies = _parse_brf_meshes_and_bodies(ROOT / "Resource/yakuza_hw_vehicles.brf")
    assert len(HIGHWAY_VEHICLE_PROPS) == 12
    for prop_id, _mesh_name, body_name, *_rest in HIGHWAY_VEHICLE_PROPS:
        assert body_name in bodies, f"Missing collision body {body_name} for {prop_id} in yakuza_hw_vehicles.brf"
        b = bodies[body_name]
        assert b["max_z"] <= 1.35 + 1e-4, f"{body_name} exceeds camera-safe z_hi=1.35m: {b['max_z']:.3f}m"
        assert b["min_z"] < b["max_z"], f"{body_name} has degenerate Z bounds: {b}"

    # 2. Verify rebuilt legacy vehicle meshes are oriented +Y-forward (length_y > width_x)
    for legacy_mesh in ("ykz_legacy_car_2", "ykz_legacy_utility_truck"):
        assert legacy_mesh in meshes, f"Missing {legacy_mesh} in yakuza_hw_vehicles.brf"
        pts = meshes[legacy_mesh]["pts"]
        span_x = max(p[0] for p in pts) - min(p[0] for p in pts)
        span_y = max(p[1] for p in pts) - min(p[1] for p in pts)
        assert span_y > span_x, f"{legacy_mesh} is sideways (span_x={span_x:.2f} >= span_y={span_y:.2f})"

    # 3. Real BRF material record parse of yakuza_prv_materials.brf (exact record boundaries)
    prv_mats = _parse_brf_materials(ROOT / "Resource/yakuza_prv_materials.brf")
    assert "pcz_car_01_mat" in prv_mats
    assert prv_mats["pcz_car_01_mat"]["shader"] == "standart_shader_nobump_nospec"
    assert prv_mats["pcz_car_01_mat"]["bp"] == "none"

    # 4. Check rebuilt DXT1 textures are not overexposed flat white
    tex_names = ("ykz_hw_cargo_truck_diff.dds", "ykz_hw_skyline_r32_gtr_diff.dds", "ykz_hw_silvia_s13_dlux_diff.dds")
    missing_tex = [t for t in tex_names if not (ROOT / "Textures" / t).is_file()]
    if missing_tex:
        pytest.skip(f"Optional local DDS textures absent: {missing_tex}")
    for tex in tex_names:
        p = ROOT / "Textures" / tex
        raw = p.read_bytes()
        assert raw[:4] == b"DDS " and raw[84:88] == b"DXT1", f"{tex} must be DXT1 DDS"
        h, w = struct.unpack_from("<II", raw, 12)
        mips = struct.unpack_from("<I", raw, 28)[0]
        assert mips >= 5, f"{tex} missing mipmaps: {mips}"
        nblocks = (w // 4) * (h // 4)
        lums = []
        for bi in range(0, nblocks, 16):
            c0, c1 = struct.unpack_from("<HH", raw, 128 + bi * 8)
            for c in (c0, c1):
                r = ((c >> 11) & 31) * (255.0 / 31.0)
                g = ((c >> 5) & 63) * (255.0 / 63.0)
                b = (c & 31) * (255.0 / 31.0)
                lums.append((r + g + b) / 3.0)
        mean_l = sum(lums) / len(lums)
        spread = max(lums) - min(lums)
        assert mean_l < 175.0, f"{tex} still overexposed: mean_lum={mean_l:.1f}"
        assert spread >= 80.0, f"{tex} lacks contrast: max-min={spread:.1f}"


def test_vehicle_dismount_driver_and_passenger_zero_wse2():
    """Verify drivers and passengers can always dismount cleanly (G key and native F) without WSE2."""

    # 1. Driver animations must stay strictly below amf_priority_mount so native dismount_horse can interrupt
    anims_src = (MS_DIR / "module_animations.py").read_text(encoding="utf-8")
    for anim_name in ("bike_rider", "truck_apc_driver", "car_driver_left"):
        m = re.search(rf'\["{anim_name}",[^\n]+\]', anims_src)
        assert m, f"Missing animation {anim_name}"
        line = m.group(0)
        assert "amf_priority_mount+5" not in line, f"{anim_name} priority exceeds amf_priority_mount!"
        assert "(amf_priority_mount - 1)|amf_keep" in line, f"{anim_name} must stay below amf_priority_mount"

    # 2. Pure vanilla Warband 1.174 driver dismount script (no WSE2 agent_set_horse) + stop_flee park logic
    sc_src = (MS_DIR / "systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    assert '("hw_dismount_driver",' in sc_src
    assert '(agent_start_running_away, ":horse")' in sc_src
    assert '(agent_stop_running_away, ":horse")' in sc_src
    assert "slot_agent_hw_stop_flee" in sc_src
    assert "(agent_set_horse," not in sc_src
    # 0.10s driver loop must not overwrite native mount/dismount/fall animations
    assert '(this_or_next|eq, ":cur_drv", "anim_dismount_horse")' in sc_src
    assert '(eq, ":cur_drv", "anim_mount_horse")' in sc_src

    # 3. Unified G-key dismount trigger handles both gunner passengers and mounted drivers in both highway templates
    mt_src = (MS_DIR / "systems/world/yakuza_highway_battle_mission_templates.py").read_text(encoding="utf-8")
    assert "_HW_DISMOUNT_TRIGGER = (" in mt_src
    assert 'script_hw_dismount_driver' in mt_src
    assert 'script_hw_disembark_passenger' in mt_src
    assert mt_src.count("_HW_DISMOUNT_TRIGGER,") == 2

    # 4. Compiled scripts ID includes script_hw_dismount_driver
    ids_src = (MS_DIR / "ID_scripts.py").read_text(encoding="utf-8")
    assert "script_hw_dismount_driver =" in ids_src


def test_kanjo_loop_sco_topology_and_guardrail_audit():
    """Verify scn_osaka_kanjo_loop.sco flatness, 32 EP centerline/tangent precision,
    every-frame unconditional guardrail containment, and shared pure-geometry SDF helper."""
    from build_highway_assets import KANJO_CENTER_X, KANJO_CENTER_Y, KANJO_CORNER_R, KANJO_HALF_SPAN

    sco = _parse_sco(ROOT / "SceneObj/scn_osaka_kanjo_loop.sco")
    assert sco["magic"] == -717 and sco["ver"] == 4
    assert sco["ground_paint"] == b"\x00\x00\x00\x00", (
        f"SCO has unexpected terrain/ground_paint edits: {sco['ground_paint'][:16].hex()}"
    )

    eps = {
        v1: (mvals[9], mvals[10], mvals[11], mvals[3], mvals[4], mvals[5])
        for ot, _sid, mvals, _sname, v1, _v2, _sc in sco["objs"]
        if ot == 1
    }
    inner = KANJO_HALF_SPAN - KANJO_CORNER_R
    zs = []
    for ep_id in range(10, 42):
        assert ep_id in eps, f"Missing Kanjo waypoint EP {ep_id}"
        ox, oy, oz, fx, fy, _fz = eps[ep_id]
        zs.append(oz)
        dx, dy = ox - KANJO_CENTER_X, oy - KANJO_CENTER_Y
        qx = max(-inner, min(inner, dx))
        qy = max(-inner, min(inner, dy))
        vx, vy = dx - qx, dy - qy
        dist = math.hypot(vx, vy)
        assert abs(dist - KANJO_CORNER_R) <= 0.05, f"EP {ep_id} lateral error {dist - KANJO_CORNER_R:.4f}m > 0.05m"
        tx, ty = vy / dist, -vx / dist
        dot = max(-1.0, min(1.0, fx * tx + fy * ty))
        ang_err = math.degrees(math.acos(dot))
        assert ang_err <= 0.5, f"EP {ep_id} CW tangent error {ang_err:.2f}deg > 0.5deg"
    assert max(zs) - min(zs) <= 0.001, f"EP 10..41 Z delta too large: {max(zs) - min(zs):.4f}m"

    sc_src = (MS_DIR / "systems/world/yakuza_highway_battle_scripts.py").read_text(encoding="utf-8")
    sync_start = sc_src.index('("hw_sync_vehicles_and_passengers",')
    sync_end = sc_src.index('("hw_update_vehicle_camera",')
    sync_body = sc_src[sync_start:sync_end]
    assert "script_hw_enforce_kanjo_guardrails" in sync_body, (
        "Guardrail containment must run every frame in hw_sync_vehicles_and_passengers"
    )

    tick_start = sc_src.index('("hw_tick_collision_physics",')
    tick_end = sc_src.index('("hw_ai_chase_tactics",')
    tick_body = sc_src[tick_start:tick_end]
    assert "script_hw_enforce_kanjo_guardrails" not in tick_body, (
        "Guardrail containment must not be speed-gated in hw_tick_collision_physics"
    )
    assert "script_hw_clamp_pos_to_kanjo_corridor" in tick_body
    assert '("hw_clamp_pos_to_kanjo_corridor",' in sc_src
