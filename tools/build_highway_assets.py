#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build Linux OpenGL-safe Warband 1.174 Highway Vehicles & Expressway Assets Pack
===============================================================================
Ingests pre-baked OBJ + DDS assets from `/agent_data/Projects/Yakuza_Assets/warband_ready/`
and maps them alongside existing OpenBRF cars (`scn_prop_car_01`, `scn_prop_car_2`,
`scn_prop_car_3`, `scn_prop_zombie_utility_truck`, `fordminera`) for the Yakuza
Hanshin Expressway tactical chase & collision physics proving ground.

Outputs:
  - Textures/ykz_hw_<asset>_{diff,norm,spec}.dds (all lowercase, Linux-safe)
  - Resource/yakuza_hw_textures.brf
  - Resource/yakuza_hw_materials.brf (standart_shader_bump_nospec / nobump_nospec)
  - Resource/yakuza_hw_vehicles.brf  (normalized +Y-forward meshes + composite box/hull bo_* + ykz_horse_modern_engine)
  - module.ini (idempotent load_mod_resource block)
  - build/reports/highway_asset_mapping.json
"""

import json
import math
import pathlib
import random
import re
import shutil
import struct
import subprocess
from typing import Dict, List, Optional, Tuple

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
MOD_DIR = TOOLS_DIR.parent
ASSETS_ROOT = pathlib.Path("/agent_data/Projects/Yakuza_Assets/warband_ready")
OUT_RES = MOD_DIR / "Resource"
OUT_TEX = MOD_DIR / "Textures"
OUT_REPORT = MOD_DIR / "build" / "reports" / "highway_asset_mapping.json"
MODULE_INI = MOD_DIR / "module.ini"

INI_BEGIN = "# === YAKUZA HIGHWAY VEHICLES PACK ==="
INI_END = "# === END YAKUZA HIGHWAY VEHICLES PACK ==="


def pack_tag(s: str) -> bytes:
    b = s.encode("latin1")
    return struct.pack("<I", len(b)) + b


def make_tex_raw(name: str, flags: int = 0) -> bytes:
    return pack_tag(name) + struct.pack("<I", flags)


def make_mat_raw(
    name: str,
    flags: int,
    shader: str,
    d1: str,
    bp: str = "none",
    sp: str = "none",
) -> bytes:
    # Standard Warband material tail16: spec_coef=1.0, r=0.5, g=0.5, b=0.5
    tail16 = struct.pack("<4f", 8.0, 0.45, 0.45, 0.45)
    return b"".join([
        pack_tag(name),
        struct.pack("<I", flags),
        pack_tag(shader),
        pack_tag(d1 or "none"),
        pack_tag("none"),
        pack_tag(bp or "none"),
        pack_tag("none"),
        pack_tag(sp or "none"),
        tail16,
    ])


def write_brf(path: pathlib.Path, sections: List[Tuple[str, List[bytes]]]) -> None:
    out = [pack_tag("rfver "), struct.pack("<I", 1)]
    for sec_name, recs in sections:
        if not recs:
            continue
        out.append(pack_tag(sec_name))
        out.append(struct.pack("<I", len(recs)))
        out.extend(recs)
    out.append(pack_tag("end"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"".join(out))


def pack_mesh_full(m: dict) -> bytes:
    out = bytearray()
    out += pack_tag(m["name"])
    out += struct.pack("<I", m["flags"])
    out += pack_tag(m["mat"])
    out += struct.pack("<I", len(m["pos"]))
    for p in m["pos"]:
        out += struct.pack("<3f", *p)
    out += struct.pack("<I", len(m["bones"]))
    for bid, entries in m["bones"]:
        out += struct.pack("<iI", bid, len(entries))
        for vi, wt in entries:
            out += struct.pack("<if", vi, wt)
    out += struct.pack("<I", m["ef_cnt"])
    out += m["ef_bytes"]
    out += struct.pack("<I", len(m["vtx_raw"]))
    for vr in m["vtx_raw"]:
        out += vr
    out += struct.pack("<I", len(m["tris"]))
    for a, b, c in m["tris"]:
        out += struct.pack("<3I", a, b, c)
    return bytes(out)


def make_micro_engine_horse(name: str, mat: str) -> dict:
    """1-millimeter rigged micro-triangle on bone 0 of skel_horse (zero shadow, full physics capsule)."""
    return {
        "name": name,
        "flags": 0,
        "mat": mat,
        "pos": [(0.0, 0.0, 0.20), (0.001, 0.0, 0.20), (0.0, 0.001, 0.20)],
        "bones": [(0, [(0, 1.0), (1, 1.0), (2, 1.0)])],
        "ef_cnt": 0,
        "ef_bytes": b"",
        "vtx_raw": [
            struct.pack("<II3f4f", i, 0xFFFFFFFF, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0)
            for i in range(3)
        ],
        "tris": [(0, 1, 2)],
    }


def make_box_body_raw(body_name: str, boxes: List[Tuple[float, float, float, float, float, float]]) -> bytes:
    """Build single or composite outward-CCW manifold box collision body."""
    assert boxes, f"Empty box list for {body_name}"
    out = bytearray()
    if len(boxes) > 1:
        out += pack_tag("composite") + struct.pack("<I", len(boxes))
    quads = [
        (0, 1, 5, 4),  # -Y
        (2, 3, 7, 6),  # +Y
        (3, 0, 4, 7),  # -X
        (1, 2, 6, 5),  # +X
        (3, 2, 1, 0),  # -Z
        (4, 5, 6, 7),  # +Z
    ]
    for (x0, x1, y0, y1, z0, z1) in boxes:
        assert x0 < x1 and y0 < y1 and z0 < z1, f"Bad box in {body_name}: {(x0, x1, y0, y1, z0, z1)}"
        pts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        out += pack_tag("manifold") + struct.pack("<I", len(pts))
        for p in pts:
            out += struct.pack("<3f", *p)
        out += struct.pack("<I", len(quads))
        for q in quads:
            out += struct.pack("<iiI4i", -1, 0, 4, *q)
    return pack_tag(body_name) + bytes(out)


def parse_obj_to_brf_mesh(
    obj_path: pathlib.Path,
    mesh_name: str,
    mat_name: str,
    yaw_deg: float = 0.0,
    target_length_y: Optional[float] = None,
    uniform_scale: Optional[float] = None,
    flip_v: bool = True,
) -> Tuple[dict, Tuple[float, float, float, float, float, float]]:
    """Load triangulated/polygon OBJ, rotate yaw, center XY, ground Z=0, scale, and pack BRF mesh dict."""
    raw_v: List[Tuple[float, float, float]] = []
    raw_vt: List[Tuple[float, float]] = []
    raw_vn: List[Tuple[float, float, float]] = []
    faces: List[List[Tuple[int, int, int]]] = []

    for ln in obj_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("v "):
            parts = s.split()
            raw_v.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif s.startswith("vt "):
            parts = s.split()
            raw_vt.append((float(parts[1]), float(parts[2])))
        elif s.startswith("vn "):
            parts = s.split()
            raw_vn.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif s.startswith("f "):
            toks = s.split()[1:]
            poly = []
            for tok in toks:
                comps = tok.split("/")
                vi = int(comps[0])
                vi = vi - 1 if vi > 0 else len(raw_v) + vi
                ti = -1
                if len(comps) > 1 and comps[1]:
                    ti = int(comps[1])
                    ti = ti - 1 if ti > 0 else len(raw_vt) + ti
                ni = -1
                if len(comps) > 2 and comps[2]:
                    ni = int(comps[2])
                    ni = ni - 1 if ni > 0 else len(raw_vn) + ni
                poly.append((vi, ti, ni))
            if len(poly) >= 3:
                for k in range(1, len(poly) - 1):
                    faces.append([poly[0], poly[k], poly[k + 1]])

    assert raw_v and faces, f"Empty OBJ geometry in {obj_path}"

    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot_xy(x: float, y: float, z: float) -> Tuple[float, float, float]:
        return (x * ca - y * sa, x * sa + y * ca, z)

    rot_v = [rot_xy(*p) for p in raw_v]
    rot_vn = [rot_xy(*n) for n in raw_vn] if raw_vn else []

    xs = [p[0] for p in rot_v]
    ys = [p[1] for p in rot_v]
    zs = [p[2] for p in rot_v]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    min_z = min(zs)
    cur_len_y = max(ys) - min(ys)

    scale = 1.0
    if uniform_scale is not None:
        scale = uniform_scale
    elif target_length_y is not None and cur_len_y > 1e-4:
        scale = target_length_y / cur_len_y

    pos = [((x - cx) * scale, (y - cy) * scale, (z - min_z) * scale) for (x, y, z) in rot_v]

    # Compute smooth fallback normals if OBJ lacked vn
    if not rot_vn:
        acc = [[0.0, 0.0, 0.0] for _ in pos]
        for tri in faces:
            p0, p1, p2 = pos[tri[0][0]], pos[tri[1][0]], pos[tri[2][0]]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            for vi, _, _ in tri:
                acc[vi][0] += nx
                acc[vi][1] += ny
                acc[vi][2] += nz
        fallback_n = []
        for nx, ny, nz in acc:
            ln_n = math.sqrt(nx * nx + ny * ny + nz * nz)
            fallback_n.append((nx / ln_n, ny / ln_n, nz / ln_n) if ln_n > 1e-9 else (0.0, 0.0, 1.0))
    else:
        fallback_n = None

    vtx_map: Dict[Tuple[int, int, int], int] = {}
    vtx_raw: List[bytes] = []
    tris: List[Tuple[int, int, int]] = []

    for tri in faces:
        t_idx = []
        for vi, ti, ni in tri:
            key = (vi, ti, ni)
            idx = vtx_map.get(key)
            if idx is None:
                idx = len(vtx_raw)
                vtx_map[key] = idx
                if ti >= 0 and ti < len(raw_vt):
                    u, v = raw_vt[ti]
                else:
                    u, v = 0.0, 0.0
                if flip_v:
                    v = 1.0 - v
                if ni >= 0 and ni < len(rot_vn):
                    nx, ny, nz = rot_vn[ni]
                    ln_n = math.sqrt(nx * nx + ny * ny + nz * nz)
                    if ln_n > 1e-9:
                        nx, ny, nz = nx / ln_n, ny / ln_n, nz / ln_n
                    else:
                        nx, ny, nz = 0.0, 0.0, 1.0
                else:
                    nx, ny, nz = fallback_n[vi]
                vtx_raw.append(struct.pack("<II3f4f", vi, 0xFFFFFFFF, nx, ny, nz, u, v, u, v))
            t_idx.append(idx)
        tris.append((t_idx[0], t_idx[1], t_idx[2]))

    assert len(pos) < 65535 and len(vtx_raw) < 65535, f"Mesh {mesh_name} exceeds Warband 65535 cap"

    px = [p[0] for p in pos]
    py = [p[1] for p in pos]
    pz = [p[2] for p in pos]
    bbox = (min(px), max(px), min(py), max(py), min(pz), max(pz))

    mesh_dict = {
        "name": mesh_name,
        "flags": 0,
        "mat": mat_name,
        "pos": pos,
        "bones": [],
        "ef_cnt": 0,
        "ef_bytes": b"",
        "vtx_raw": vtx_raw,
        "tris": tris,
    }
    return mesh_dict, bbox


def make_vehicle_composite_boxes(bbox: Tuple[float, float, float, float, float, float], style: str):
    """Build a compact central chassis collision hull (narrower than visual doors) so the
    player can easily walk up to either side door to mount the driver seat, while keeping
    crisp front/rear hit detection for gunshots and crashes."""
    x0, x1, y0, y1, z0, z1 = bbox
    w = x1 - x0
    l = y1 - y0
    h = z1 - z0
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    hw = max(0.35, w * 0.28)
    hl = max(0.80, l * 0.36)
    z_lo = max(0.25, z0 + 0.25)
    z_hi = min(z1, min(1.35, max(z_lo + 0.65, z0 + h * 0.58)))
    return [(cx - hw, cx + hw, cy - hl, cy + hl, z_lo, z_hi)]


# ---------------------------------------------------------------------------
# Master Mapping: Yakuza_Assets -> Warband BRF + Motorpool Vehicle Classes
# ---------------------------------------------------------------------------
VEHICLE_SPECS = [
    {
        "mesh_name": "ykz_veh_cressida_x80",
        "body_name": "bo_ykz_veh_cressida_x80",
        "prop_id": "hw_veh_cressida_x80",
        "item_id": "hw_car_cressida_x80",
        "veh_type": 1,
        "veh_class": "VEH_TYPE_SEDAN",
        "display_name": "1990 Toyota Cressida X80 (Yakuza Sedan)",
        "obj": ASSETS_ROOT / "vehicles/meshes/cressida_x80.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/cressida_x80",
        "yaw_deg": 0.0,
        "target_length_y": 4.65,
        "box_style": "sedan",
        "seat_profile": 0,
    },
    {
        "mesh_name": "ykz_veh_silvia_s13",
        "body_name": "bo_ykz_veh_silvia_s13",
        "prop_id": "hw_veh_silvia_s13",
        "item_id": "hw_car_silvia_s13",
        "veh_type": 2,
        "veh_class": "VEH_TYPE_COUPE",
        "display_name": "Nissan Silvia S13 (Stock Coupe)",
        "obj": ASSETS_ROOT / "vehicles/meshes/silvia_s13_dlux.lod2.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/silvia_s13_dlux",
        "yaw_deg": 0.0,
        "target_length_y": 4.50,
        "box_style": "coupe",
        "seat_profile": 0,
    },
    {
        "mesh_name": "ykz_veh_skyline_r32",
        "body_name": "bo_ykz_veh_skyline_r32",
        "prop_id": "hw_veh_skyline_r32",
        "item_id": "hw_car_skyline_r32",
        "veh_type": 2,
        "veh_class": "VEH_TYPE_COUPE (Tuned)",
        "display_name": "Nissan Skyline GT-R R32 (Tuned Wangan Coupe)",
        "obj": ASSETS_ROOT / "vehicles/meshes/skyline_r32_gtr.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/skyline_r32_gtr",
        "yaw_deg": 0.0,
        "target_length_y": 4.55,
        "box_style": "coupe",
        "seat_profile": 0,
    },
    {
        "mesh_name": "ykz_veh_cargo_truck",
        "body_name": "bo_ykz_veh_cargo_truck",
        "prop_id": "hw_veh_cargo_truck",
        "item_id": "hw_car_cargo_truck",
        "veh_type": 3,
        "veh_class": "VEH_TYPE_TRUCK",
        "display_name": "Osaka Syndicate 4t Box Truck",
        "obj": ASSETS_ROOT / "vehicles/meshes/cargo_truck.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/cargo_truck",
        "yaw_deg": 90.0,
        "target_length_y": 6.60,
        "box_style": "truck",
        "seat_profile": 2,
    },
    {
        "mesh_name": "ykz_veh_hiace_1996",
        "body_name": "bo_ykz_veh_hiace_1996",
        "prop_id": "hw_veh_hiace_1996",
        "item_id": "hw_car_hiace_1996",
        "veh_type": 4,
        "veh_class": "VEH_TYPE_VAN",
        "display_name": "1996 Toyota HiAce Gang Van",
        "obj": ASSETS_ROOT / "vehicles/meshes/hiace_1996.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/hiace_1996",
        "yaw_deg": 90.0,
        "target_length_y": 4.75,
        "box_style": "van",
        "seat_profile": 1,
    },
    {
        "mesh_name": "ykz_veh_osaka_bus",
        "body_name": "bo_ykz_veh_osaka_bus",
        "prop_id": "hw_veh_osaka_bus",
        "item_id": "hw_car_osaka_bus",
        "veh_type": 6,
        "veh_class": "VEH_TYPE_BUS",
        "display_name": "Osaka Clan Charter Bus (Type A)",
        "obj": ASSETS_ROOT / "split/buses/bus_01.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/service_bus_pack",
        "yaw_deg": 0.0,
        "target_length_y": 9.20,
        "box_style": "bus",
        "seat_profile": 3,
    },
    {
        "mesh_name": "ykz_veh_city_bus",
        "body_name": "bo_ykz_veh_city_bus",
        "prop_id": "hw_veh_city_bus",
        "item_id": "hw_car_city_bus",
        "veh_type": 6,
        "veh_class": "VEH_TYPE_BUS (Variant)",
        "display_name": "Osaka Municipal Express Bus (Type B)",
        "obj": ASSETS_ROOT / "split/buses/bus_02.obj",
        "tex_prefix": ASSETS_ROOT / "vehicles/textures/service_bus_pack",
        "yaw_deg": 0.0,
        "target_length_y": 9.20,
        "box_style": "bus",
        "seat_profile": 3,
    },
]

HIGHWAY_PROP_SPECS = [
    {
        "mesh_name": "ykz_hw_road_segment",
        "body_name": "bo_ykz_hw_road_segment",
        "prop_id": "ykz_hw_road_segment",
        "obj": ASSETS_ROOT / "highway/meshes/low_poly_highway.obj",
        "tex_prefix": ASSETS_ROOT / "highway/textures/low_poly_highway",
        "yaw_deg": 90.0,
        "uniform_scale": 1.0,
        "collision_mode": "deck_box",
    },
    {
        "mesh_name": "ykz_hw_bridge_overpass",
        "body_name": "bo_ykz_hw_bridge_overpass",
        "prop_id": "ykz_hw_bridge_overpass",
        "obj": ASSETS_ROOT / "highway/meshes/bridge_and_highway.obj",
        "tex_prefix": ASSETS_ROOT / "highway/textures/bridge_and_highway",
        "yaw_deg": 0.0,
        "uniform_scale": 1.0,
        "collision_mode": "full_box",
    },
    {
        "mesh_name": "ykz_hw_steel_barrier",
        "body_name": "bo_ykz_hw_steel_barrier",
        "prop_id": "ykz_hw_steel_barrier",
        "obj": ASSETS_ROOT / "highway/meshes/steel_road_barrier.obj",
        "tex_prefix": ASSETS_ROOT / "highway/textures/steel_road_barrier",
        "yaw_deg": 0.0,
        "uniform_scale": 1.0,
        "collision_mode": "full_box",
    },
    {
        "mesh_name": "ykz_hw_toll_barrier",
        "body_name": "bo_ykz_hw_toll_barrier",
        "prop_id": "ykz_hw_toll_barrier",
        "obj": ASSETS_ROOT / "highway/meshes/toll_road_barrier.obj",
        "tex_prefix": ASSETS_ROOT / "highway/textures/toll_road_barrier",
        "yaw_deg": 0.0,
        "uniform_scale": 2.2,
        "collision_mode": "full_box",
    },
    {
        "mesh_name": "ykz_hw_parking_bar",
        "body_name": "bo_ykz_hw_parking_bar",
        "prop_id": "ykz_hw_parking_bar",
        "obj": ASSETS_ROOT / "highway/meshes/parking_bar.obj",
        "tex_prefix": ASSETS_ROOT / "highway/textures/parking_bar",
        "yaw_deg": 0.0,
        "uniform_scale": 0.22,
        "collision_mode": "full_box",
    },
    {
        "mesh_name": "ykz_hw_overhead_sign",
        "body_name": "bo_ykz_hw_overhead_sign",
        "prop_id": "ykz_hw_overhead_sign",
        "obj": ASSETS_ROOT / "props/meshes/highway_sign_0.obj",
        "tex_prefix": ASSETS_ROOT / "props/textures/highway_sign_0",
        "yaw_deg": 0.0,
        "uniform_scale": 0.24,  # 121m raw -> 29.0m span x 8.6m tall cleanly straddling 24m 4-lane expressway
        "collision_mode": "gantry_pillars",
    },
]

LEGACY_OPENBRF_VEHICLES = [
    {
        "prop_id": "hw_veh_legacy_car_01",
        "item_id": "hw_car_legacy_01",
        "veh_type": 1,
        "veh_class": "VEH_TYPE_SEDAN (Legacy Compact)",
        "display_name": "Legacy Compact Hatchback (scn_prop_car_01)",
        "mesh_name": "pcz_scn_prop_car_01",
        "body_name": "pcz_bo_car_01",
        "source_brf": "Resource/yakuza_prv_meshes_cz.brf (Chile_Zombie_MD/scene_props.brf)",
        "seat_profile": 0,
    },
    {
        "prop_id": "hw_veh_legacy_car_2",
        "item_id": "hw_car_legacy_sedan2",
        "veh_type": 1,
        "veh_class": "VEH_TYPE_SEDAN (Legacy 90s Patrol)",
        "display_name": "Legacy 90s Sedan / Patrol Car (scn_prop_car_2)",
        "mesh_name": "pcz_scn_prop_car_2",
        "body_name": "pcz_bo_scn_prop_car_2",
        "source_brf": "Resource/yakuza_prv_meshes_cz.brf (Chile_Zombie_MD/scene_props_2.brf)",
        "seat_profile": 0,
    },
    {
        "prop_id": "hw_veh_legacy_car_3",
        "item_id": "hw_car_legacy_van3",
        "veh_type": 5,
        "veh_class": "VEH_TYPE_ARMORED_VAN (Primary)",
        "display_name": "Reinforced Box Van (scn_prop_car_3)",
        "mesh_name": "pcz_scn_prop_car_3",
        "body_name": "pcz_bo_scn_prop_car_3",
        "source_brf": "Resource/yakuza_prv_meshes_cz.brf (Chile_Zombie_MD/scene_props_2.brf)",
        "seat_profile": 1,
    },
    {
        "prop_id": "hw_veh_legacy_utility_truck",
        "item_id": "hw_car_legacy_pickup",
        "veh_type": 3,
        "veh_class": "VEH_TYPE_TRUCK (Light Utility Pickup)",
        "display_name": "Modern Light Utility Pickup (scn_prop_zombie_utility_truck)",
        "mesh_name": "pcz_scn_prop_zombie_utility_truck",
        "body_name": "pcz_bo_scn_prop_zombie_utility_truck",
        "source_brf": "Resource/yakuza_prv_meshes_cz.brf (Chile_Zombie_MD/zombie_house.brf)",
        "seat_profile": 2,
    },
    {
        "prop_id": "hw_veh_legacy_fordminera",
        "item_id": "hw_car_legacy_ford",
        "veh_type": 3,
        "veh_class": "VEH_TYPE_TRUCK (Heavy Pickup)",
        "display_name": "Ford Heavy Utility Pickup (fordminera)",
        "mesh_name": "pcz_fordminera",
        "body_name": "pcz_bo_fordminera",
        "source_brf": "Resource/yakuza_prv_meshes_cz.brf (Chile_Zombie_MD/baseball.brf)",
        "seat_profile": 2,
    },
]


# Base paint tints used to rescue Cycles metallic=1 diffuse bakes that baked dark/black
_PAINT_RESCUE_RGB = {
    "cargo_truck":        (198, 202, 206),  # Japanese 4t industrial off-white box truck
    "service_bus_pack":   ( 62, 128, 108),  # 1990s Osaka municipal teal-green & cream bus
    "skyline_r32_gtr":    (128, 138, 152),  # Iconic Gun Gray Metallic R32 GT-R
    "silvia_s13_dlux":    (186, 194, 204),  # Pearl silver-white S13 street coupe
    "cressida_x80":       ( 96, 102, 114),  # Executive dark metallic slate sedan
    "hiace_1996":         (190, 194, 198),  # Classic white HiAce gang van
    "steel_road_barrier": (158, 164, 170),  # Galvanized highway steel guardrail
    "low_poly_highway":   ( 92,  95, 100),  # Expressway gray asphalt
    "bridge_and_highway": (118, 120, 124),  # Concrete highway overpass
    "parking_bar":        (206, 168,  48),  # Yellow/black barrier arm
    "toll_road_barrier":  (186,  62,  54),  # Red/white toll arm
    "highway_sign_0":     ( 38, 124,  78),  # Japanese expressway green overhead sign
}


def _rescue_and_write_diffuse_dds(src_diff: pathlib.Path, src_spec: pathlib.Path, dst_dds: pathlib.Path, short_key: str) -> None:
    """Ensure every Linux OpenGL diffuse DDS has visible, non-black albedo (rescuing dark
    Cycles metallic bakes by blending with specular luminance + authentic 1993 base paint)."""
    from PIL import Image

    im_d = Image.open(src_diff).convert("RGB")
    w, h = im_d.size
    d_bytes = im_d.tobytes()
    n_px = w * h
    avg_lum = sum(d_bytes) / (3.0 * n_px)

    s_bytes = None
    if src_spec.is_file():
        im_s = Image.open(src_spec).convert("L").resize((w, h))
        s_bytes = im_s.tobytes()

    base_r, base_g, base_b = _PAINT_RESCUE_RGB.get(short_key, (140, 144, 150))
    out = bytearray(len(d_bytes))

    if avg_lum < 38.0:
        # Cycles metallic=1 diffuse bake was black/near-black: lift dark pixels using spec shading + base paint
        for i in range(n_px):
            o = i * 3
            r, g, b = d_bytes[o], d_bytes[o + 1], d_bytes[o + 2]
            spec_l = (s_bytes[i] / 255.0) if s_bytes is not None else 0.5
            # Modulate base paint smoothly with specular detail (0.68..1.18) so body contours pop
            shade = 0.68 + 0.50 * spec_l
            if r + g + b < 45:
                nr = int(min(255, base_r * shade + r * 0.9))
                ng = int(min(255, base_g * shade + g * 0.9))
                nb = int(min(255, base_b * shade + b * 0.9))
            else:
                # Preserve bright taillights / headlights / decals / windows while lifting gamma
                nr = int(min(255, ((r / 255.0) ** 0.65) * 255.0))
                ng = int(min(255, ((g / 255.0) ** 0.65) * 255.0))
                nb = int(min(255, ((b / 255.0) ** 0.65) * 255.0))
            out[o] = nr
            out[o + 1] = ng
            out[o + 2] = nb
    else:
        # Healthy bake: gentle gamma lift + fill pure-black UV padding with muted base tint
        for i in range(n_px):
            o = i * 3
            r, g, b = d_bytes[o], d_bytes[o + 1], d_bytes[o + 2]
            if r + g + b < 18:
                out[o] = int(base_r * 0.55)
                out[o + 1] = int(base_g * 0.55)
                out[o + 2] = int(base_b * 0.55)
            else:
                out[o] = int(min(255, ((r / 255.0) ** 0.78) * 255.0))
                out[o + 1] = int(min(255, ((g / 255.0) ** 0.78) * 255.0))
                out[o + 2] = int(min(255, ((b / 255.0) ** 0.78) * 255.0))

    tmp_png = dst_dds.with_suffix(".tmp.png")
    Image.frombytes("RGB", (w, h), bytes(out)).save(tmp_png)
    subprocess.run(
        ["magick", str(tmp_png), "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=5", str(dst_dds)],
        check=True,
    )
    tmp_png.unlink(missing_ok=True)


def register_textures_and_material(
    tex_prefix: pathlib.Path,
    short_key: str,
    tex_seen: Dict[str, bytes],
    mat_seen: Dict[str, bytes],
) -> Tuple[str, Dict[str, str]]:
    """Build Linux OpenGL-safe nobump material (never uses bump shaders on tangentless meshes)."""
    mat_name = f"ykz_hw_mat_{short_key}"
    copied: Dict[str, str] = {}
    if mat_name in mat_seen:
        return mat_name, copied

    OUT_TEX.mkdir(parents=True, exist_ok=True)
    d1_name = "none"
    src_diff = pathlib.Path(f"{tex_prefix}_diff.dds")
    src_spec = pathlib.Path(f"{tex_prefix}_spec.dds")
    if src_diff.is_file():
        dst_stem = f"ykz_hw_{short_key}_diff".lower()
        dst = OUT_TEX / f"{dst_stem}.dds"
        _rescue_and_write_diffuse_dds(src_diff, src_spec, dst, short_key)
        tex_seen[dst_stem] = make_tex_raw(f"{dst_stem}.dds", 0)
        copied["diffuse"] = str(dst.relative_to(MOD_DIR))
        d1_name = dst_stem

    # CRITICAL Linux OpenGL rule: static OBJ->BRF meshes without 0x10000 tangent vectors
    # MUST use standart_shader_nobump_nospec (bp=none), otherwise OpenGL renders pure black!
    mat_seen[mat_name] = make_mat_raw(mat_name, 0x00000000, "standart_shader_nobump_nospec", d1_name, "none", "none")
    return mat_name, copied


def patch_module_ini() -> None:
    text = MODULE_INI.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(re.escape(INI_BEGIN) + r".*?" + re.escape(INI_END) + r"\r?\n?", flags=re.S)
    text = re.sub(pat, "", text).rstrip()
    block = "\n".join([
        "",
        "",
        INI_BEGIN,
        "load_mod_resource = yakuza_hw_textures",
        "load_mod_resource = yakuza_hw_materials",
        "load_mod_resource = yakuza_hw_vehicles",
        "load_mod_resource = yakuza_vehicle_anim",
        INI_END,
        "",
    ])
    MODULE_INI.write_text(text + block, encoding="utf-8")


# ---------------------------------------------------------------------------
# Hanshin Expressway Route 1 (Kanjo Loop) Shared Geometry Math (~2.37 km loop)
# ---------------------------------------------------------------------------
KANJO_CENTER_X = 420.0
KANJO_CENTER_Y = 420.0
KANJO_HALF_SPAN = 320.0   # world X, Y in [100..740] inside 840x840m flat terrain
KANJO_CORNER_R = 110.0    # smooth 110m radius corners for high-speed cornering
KANJO_HALF_WIDTH = 12.0   # 24m wide 4-6 lane expressway


def kanjo_loop_point(s_norm: float) -> Tuple[float, float, float, float, float]:
    """Evaluate closed Clockwise (CW) rounded-square Hanshin Route 1 Kanjo Loop at s_norm in [0, 1).

    Matches real Osaka Hanshin Expressway Route 1 clockwise one-way flow:
    Starts on South straight moving -X (West), turns North -> East -> South -> West.
    Returns (x, y, tx, ty, arc_len_m) in local loop coordinates centered at (0, 0).
    """
    straight = 2.0 * (KANJO_HALF_SPAN - KANJO_CORNER_R)  # 420m per side
    arc = 0.5 * math.pi * KANJO_CORNER_R                 # ~172.79m per corner
    total = 4.0 * (straight + arc)
    d = (s_norm % 1.0) * total
    inner = KANJO_HALF_SPAN - KANJO_CORNER_R             # 210m
    R = KANJO_CORNER_R

    # 8 CW segments: South straight (-X), SW arc, West straight (+Y), NW arc,
    #                North straight (+X), NE arc, East straight (-Y), SE arc
    if d < straight:
        x = inner - d
        y = -KANJO_HALF_SPAN
        return x, y, -1.0, 0.0, d
    d -= straight
    if d < arc:
        ang = -0.5 * math.pi - d / R
        return -inner + R * math.cos(ang), -inner + R * math.sin(ang), math.sin(ang), -math.cos(ang), s_norm * total
    d -= arc
    if d < straight:
        return -KANJO_HALF_SPAN, -inner + d, 0.0, 1.0, s_norm * total
    d -= straight
    if d < arc:
        ang = math.pi - d / R
        return -inner + R * math.cos(ang), inner + R * math.sin(ang), math.sin(ang), -math.cos(ang), s_norm * total
    d -= arc
    if d < straight:
        return -inner + d, KANJO_HALF_SPAN, 1.0, 0.0, s_norm * total
    d -= straight
    if d < arc:
        ang = 0.5 * math.pi - d / R
        return inner + R * math.cos(ang), inner + R * math.sin(ang), math.sin(ang), -math.cos(ang), s_norm * total
    d -= arc
    if d < straight:
        return KANJO_HALF_SPAN, inner - d, 0.0, -1.0, s_norm * total
    d -= straight
    ang = 0.0 - d / R
    return inner + R * math.cos(ang), -inner + R * math.sin(ang), math.sin(ang), -math.cos(ang), s_norm * total


def kanjo_loop_perimeter() -> float:
    straight = 2.0 * (KANJO_HALF_SPAN - KANJO_CORNER_R)
    return 4.0 * straight + 2.0 * math.pi * KANJO_CORNER_R


def generate_kanjo_procedural_textures(tex_seen: Dict[str, bytes], mat_seen: Dict[str, bytes]) -> Tuple[str, str]:
    """Generate crisp 512x512 DXT1 DDS textures for 4-lane Hanshin asphalt & steel guardrails."""
    from PIL import Image, ImageDraw

    OUT_TEX.mkdir(parents=True, exist_ok=True)
    tmp_dir = MOD_DIR / "build" / "tmp_kanjo_tex"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. 4-Lane Osaka Expressway Asphalt (U across road width, V along travel direction)
    W, H = 512, 512
    img = Image.new("RGB", (W, H), (64, 67, 74))
    px = img.load()
    rng = random.Random(199301)
    for y in range(H):
        for x in range(W):
            n = rng.randint(-10, 10)
            # Subtle tire wear tracks on 4 lanes
            px[x, y] = (max(28, min(255, 64 + n)), max(28, min(255, 67 + n)), max(28, min(255, 74 + n)))
    dr = ImageDraw.Draw(img)
    # Shoulder concrete curbs (left & right edges)
    dr.rectangle([0, 0, 18, H - 1], fill=(156, 160, 166))
    dr.rectangle([W - 19, 0, W - 1, H - 1], fill=(156, 160, 166))
    # Bright yellow outer solid lines
    dr.rectangle([22, 0, 31, H - 1], fill=(242, 196, 46))
    dr.rectangle([W - 32, 0, W - 23, H - 1], fill=(242, 196, 46))
    # Center double yellow median lines
    dr.rectangle([247, 0, 253, H - 1], fill=(245, 200, 48))
    dr.rectangle([258, 0, 264, H - 1], fill=(245, 200, 48))
    # Crisp dashed white lane dividers (left inner & right inner lanes)
    for y0 in range(0, H, 128):
        dr.rectangle([134, y0 + 16, 144, y0 + 84], fill=(242, 244, 248))
        dr.rectangle([367, y0 + 16, 377, y0 + 84], fill=(242, 244, 248))

    asphalt_png = tmp_dir / "ykz_hw_asphalt_diff.png"
    asphalt_dds = OUT_TEX / "ykz_hw_asphalt_diff.dds"
    img.save(asphalt_png)
    subprocess.run(
        ["magick", str(asphalt_png), "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=5", str(asphalt_dds)],
        check=True,
    )

    # 2. Steel Expressway Guardrail Texture (W-beam steel + red/white reflector chevrons)
    gimg = Image.new("RGB", (256, 256), (138, 144, 152))
    gdr = ImageDraw.Draw(gimg)
    gdr.rectangle([0, 0, 255, 255], fill=(112, 118, 126))
    # Concrete Jersey base lower half
    gdr.rectangle([0, 155, 255, 255], fill=(92, 95, 100))
    # Metallic W-beam top ribs
    gdr.rectangle([0, 32, 255, 58], fill=(172, 178, 184))
    gdr.rectangle([0, 62, 255, 76], fill=(96, 102, 110))
    gdr.rectangle([0, 80, 255, 108], fill=(168, 174, 180))
    # Red/white Japanese expressway reflector strip
    for x0 in range(0, 256, 64):
        gdr.rectangle([x0 + 6, 120, x0 + 30, 140], fill=(215, 48, 42))
        gdr.rectangle([x0 + 34, 120, x0 + 58, 140], fill=(236, 236, 236))
    guard_png = tmp_dir / "ykz_hw_guardrail_diff.png"
    guard_dds = OUT_TEX / "ykz_hw_guardrail_diff.dds"
    gimg.save(guard_png)
    subprocess.run(
        ["magick", str(guard_png), "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=4", str(guard_dds)],
        check=True,
    )
    shutil.rmtree(tmp_dir, ignore_errors=True)

    tex_seen["ykz_hw_asphalt_diff"] = make_tex_raw("ykz_hw_asphalt_diff.dds", 0)
    tex_seen["ykz_hw_guardrail_diff"] = make_tex_raw("ykz_hw_guardrail_diff.dds", 0)
    mat_asphalt = "ykz_hw_mat_kanjo_asphalt"
    mat_guard = "ykz_hw_mat_kanjo_guardrail"
    mat_seen[mat_asphalt] = make_mat_raw(mat_asphalt, 0x00000000, "standart_shader_nobump_nospec", "ykz_hw_asphalt_diff")
    mat_seen[mat_guard] = make_mat_raw(mat_guard, 0x00000000, "standart_shader_nobump_nospec", "ykz_hw_guardrail_diff")
    return mat_asphalt, mat_guard


def _make_oriented_manifold_prism(pts: List[Tuple[float, float, float]]) -> bytes:
    """Pack a single 8-vertex outward-CCW hexahedron manifold (0..3 bottom CCW, 4..7 top CCW)."""
    quads = [
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
        (3, 2, 1, 0),  # bottom (-Z)
        (4, 5, 6, 7),  # top (+Z)
    ]
    out = bytearray()
    out += pack_tag("manifold") + struct.pack("<I", 8)
    for p in pts:
        out += struct.pack("<3f", *p)
    out += struct.pack("<I", len(quads))
    for q in quads:
        out += struct.pack("<iiI4i", -1, 0, 4, *q)
    return bytes(out)


def build_kanjo_loop_meshes_and_body(
    mat_asphalt: str,
    mat_guard: str,
    include_guard_body: bool = False,
) -> Tuple[dict, dict, bytes]:
    """Build seamless 2.37 km closed Kanjo Loop visual asphalt mesh + inner/outer guardrails mesh (& optional body)."""
    N = 96
    perim = kanjo_loop_perimeter()
    ring = [kanjo_loop_point(i / N) for i in range(N)]

    # 1. Asphalt Road Surface Ribbon (ground-hugging Z=0.05m, zero collision so cars ride native flat terrain)
    r_pos: List[Tuple[float, float, float]] = []
    r_vtx: List[bytes] = []
    r_tris: List[Tuple[int, int, int]] = []
    z_road = 0.05
    tile_m = 16.0  # repeat asphalt texture every 16 meters
    for i in range(N + 1):
        cx, cy, tx, ty, _ = ring[i % N]
        rx, ry = -ty, tx  # outward left normal for CW loop
        s_m = (i / N) * perim
        v_uv = s_m / tile_m
        p_in = (cx - rx * KANJO_HALF_WIDTH, cy - ry * KANJO_HALF_WIDTH, z_road)
        p_out = (cx + rx * KANJO_HALF_WIDTH, cy + ry * KANJO_HALF_WIDTH, z_road)
        idx0 = len(r_pos)
        r_pos.append(p_in)
        r_pos.append(p_out)
        r_vtx.append(struct.pack("<II3f4f", idx0, 0xFFFFFFFF, 0.0, 0.0, 1.0, 0.0, v_uv, 0.0, v_uv))
        r_vtx.append(struct.pack("<II3f4f", idx0 + 1, 0xFFFFFFFF, 0.0, 0.0, 1.0, 1.0, v_uv, 1.0, v_uv))
        if i > 0:
            a, b = (i - 1) * 2, (i - 1) * 2 + 1
            c, d = i * 2, i * 2 + 1
            # Upward-facing (+Z) CCW winding for CW loop traversal
            r_tris.append((a, d, b))
            r_tris.append((a, c, d))

    road_mesh = {
        "name": "ykz_kanjo_track_surface",
        "flags": 0,
        "mat": mat_asphalt,
        "pos": r_pos,
        "bones": [],
        "ef_cnt": 0,
        "ef_bytes": b"",
        "vtx_raw": r_vtx,
        "tris": r_tris,
    }

    # 2. Inner & Outer Continuous Steel Guardrail Walls (visual mesh + composite manifold collision body)
    g_pos: List[Tuple[float, float, float]] = []
    g_vtx: List[bytes] = []
    g_tris: List[Tuple[int, int, int]] = []
    body_prisms: List[bytes] = []
    z0, z1 = 0.0, 1.25
    wall_thick = 0.75

    def add_quad_visual(p0, p1, p2, p3, nrm, u_len):
        base = len(g_pos)
        g_pos.extend([p0, p1, p2, p3])
        uvs = [(0.0, 1.0), (u_len, 1.0), (u_len, 0.0), (0.0, 0.0)]
        for k in range(4):
            u, v = uvs[k]
            g_vtx.append(struct.pack("<II3f4f", base + k, 0xFFFFFFFF, nrm[0], nrm[1], nrm[2], u, v, u, v))
        # Enforce outward CCW winding matching nrm (eliminates OpenGL back-face culling)
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        if cx * nrm[0] + cy * nrm[1] + cz * nrm[2] >= 0.0:
            g_tris.append((base, base + 1, base + 2))
            g_tris.append((base, base + 2, base + 3))
        else:
            g_tris.append((base, base + 2, base + 1))
            g_tris.append((base, base + 3, base + 2))

    for side in (-1.0, 1.0):  # -1 = inner wall, +1 = outer wall
        r_near = side * (KANJO_HALF_WIDTH + 0.15)
        r_far = side * (KANJO_HALF_WIDTH + 0.15 + wall_thick)
        for i in range(N):
            cx0, cy0, tx0, ty0, _ = ring[i]
            cx1, cy1, tx1, ty1, _ = ring[(i + 1) % N]
            rx0, ry0 = -ty0, tx0
            rx1, ry1 = -ty1, tx1

            a0 = (cx0 + rx0 * r_near, cy0 + ry0 * r_near)
            a1 = (cx1 + rx1 * r_near, cy1 + ry1 * r_near)
            b1 = (cx1 + rx1 * r_far, cy1 + ry1 * r_far)
            b0 = (cx0 + rx0 * r_far, cy0 + ry0 * r_far)

            if include_guard_body:
                # Ensure bottom quad (p0,p1,p2,p3) is CCW in XY so outward normals point outside prism
                area2 = (
                    (a1[0] - a0[0]) * (b1[1] - a0[1]) - (a1[1] - a0[1]) * (b1[0] - a0[0])
                )
                if area2 >= 0:
                    q_xy = [a0, a1, b1, b0]
                else:
                    q_xy = [a0, b0, b1, a1]
                pts = [(p[0], p[1], z0) for p in q_xy] + [(p[0], p[1], z1) for p in q_xy]
                body_prisms.append(_make_oriented_manifold_prism(pts))

            seg_len = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
            u_rep = max(1.0, seg_len / 6.0)
            # Track-facing vertical wall, outer vertical wall, and top cap
            nx, ny = -side * (rx0 + rx1) * 0.5, -side * (ry0 + ry1) * 0.5
            nln = math.hypot(nx, ny) or 1.0
            nx, ny = nx / nln, ny / nln
            if side > 0:
                # Outer wall facing inward toward track
                add_quad_visual((a0[0], a0[1], z0), (a1[0], a1[1], z0), (a1[0], a1[1], z1), (a0[0], a0[1], z1), (nx, ny, 0.0), u_rep)
                add_quad_visual((b1[0], b1[1], z0), (b0[0], b0[1], z0), (b0[0], b0[1], z1), (b1[0], b1[1], z1), (-nx, -ny, 0.0), u_rep)
                add_quad_visual((a0[0], a0[1], z1), (a1[0], a1[1], z1), (b1[0], b1[1], z1), (b0[0], b0[1], z1), (0.0, 0.0, 1.0), u_rep)
            else:
                # Inner wall facing outward toward track
                add_quad_visual((a1[0], a1[1], z0), (a0[0], a0[1], z0), (a0[0], a0[1], z1), (a1[0], a1[1], z1), (nx, ny, 0.0), u_rep)
                add_quad_visual((b0[0], b0[1], z0), (b1[0], b1[1], z0), (b1[0], b1[1], z1), (b0[0], b0[1], z1), (-nx, -ny, 0.0), u_rep)
                add_quad_visual((b0[0], b0[1], z1), (b1[0], b1[1], z1), (a1[0], a1[1], z1), (a0[0], a0[1], z1), (0.0, 0.0, 1.0), u_rep)

    guard_mesh = {
        "name": "ykz_kanjo_guardrails",
        "flags": 0,
        "mat": mat_guard,
        "pos": g_pos,
        "bones": [],
        "ef_cnt": 0,
        "ef_bytes": b"",
        "vtx_raw": g_vtx,
        "tris": g_tris,
    }
    guard_body = b""
    if include_guard_body:
        guard_body = (
            pack_tag("bo_ykz_kanjo_guardrails")
            + pack_tag("composite")
            + struct.pack("<I", len(body_prisms))
            + b"".join(body_prisms)
        )
    return road_mesh, guard_mesh, guard_body


def build_all() -> None:
    tex_seen: Dict[str, bytes] = {}
    mat_seen: Dict[str, bytes] = {}
    mesh_recs: List[bytes] = []
    body_recs: List[bytes] = []
    mapping_report = {
        "new_yakuza_assets_vehicles": [],
        "legacy_openbrf_vehicles": LEGACY_OPENBRF_VEHICLES,
        "highway_props": [],
        "brf_outputs": [
            "Resource/yakuza_hw_textures.brf",
            "Resource/yakuza_hw_materials.brf",
            "Resource/yakuza_hw_vehicles.brf",
        ],
    }

    # 1. Micro invisible engine horse for Warband modern vehicle locomotion
    engine_mat = "ykz_hw_mat_engine"
    mat_seen[engine_mat] = make_mat_raw(engine_mat, 0x00000000, "standart_shader_nobump_nospec", "none")
    mesh_recs.append(pack_mesh_full(make_micro_engine_horse("ykz_horse_modern_engine", engine_mat)))

    # 2. New vehicles from Yakuza_Assets
    for spec in VEHICLE_SPECS:
        short_key = pathlib.Path(spec["tex_prefix"]).name.lower()
        mat_name, copied_tex = register_textures_and_material(spec["tex_prefix"], short_key, tex_seen, mat_seen)
        mesh_dict, bbox = parse_obj_to_brf_mesh(
            spec["obj"],
            spec["mesh_name"],
            mat_name,
            yaw_deg=spec["yaw_deg"],
            target_length_y=spec["target_length_y"],
            flip_v=True,
        )
        mesh_recs.append(pack_mesh_full(mesh_dict))
        boxes = make_vehicle_composite_boxes(bbox, spec["box_style"])
        body_recs.append(make_box_body_raw(spec["body_name"], boxes))
        mapping_report["new_yakuza_assets_vehicles"].append({
            "prop_id": f"spr_{spec['prop_id']}",
            "item_id": f"itm_{spec['item_id']}",
            "veh_type": spec["veh_type"],
            "veh_class": spec["veh_class"],
            "display_name": spec["display_name"],
            "source_obj": str(spec["obj"]),
            "mesh_name": spec["mesh_name"],
            "body_name": spec["body_name"],
            "material": mat_name,
            "verts": len(mesh_dict["vtx_raw"]),
            "tris": len(mesh_dict["tris"]),
            "dims_m": {
                "width_x": round(bbox[1] - bbox[0], 2),
                "length_y": round(bbox[3] - bbox[2], 2),
                "height_z": round(bbox[5] - bbox[4], 2),
            },
            "collision_boxes": len(boxes),
            "textures": copied_tex,
        })

    # 3. Highway infrastructure & collision barriers from Yakuza_Assets
    for spec in HIGHWAY_PROP_SPECS:
        short_key = pathlib.Path(spec["tex_prefix"]).name.lower()
        mat_name, copied_tex = register_textures_and_material(spec["tex_prefix"], short_key, tex_seen, mat_seen)
        mesh_dict, bbox = parse_obj_to_brf_mesh(
            spec["obj"],
            spec["mesh_name"],
            mat_name,
            yaw_deg=spec["yaw_deg"],
            uniform_scale=spec["uniform_scale"],
            flip_v=True,
        )
        mesh_recs.append(pack_mesh_full(mesh_dict))
        x0, x1, y0, y1, z0, z1 = bbox
        if spec["collision_mode"] == "deck_box":
            # Thin flat road deck surface for smooth driving
            deck_top = min(z0 + 0.18, z1)
            boxes = [(x0, x1, y0, y1, z0 - 0.15, deck_top)]
        elif spec["collision_mode"] == "gantry_pillars":
            # Two slim outer support pillars only — leaves full 24m roadway completely open underneath
            pw = min(1.4, (x1 - x0) * 0.08)
            py0, py1 = max(y0, -1.2), min(y1, 1.2)
            if py0 >= py1:
                py0, py1 = y0, y1
            boxes = [
                (x0, x0 + pw, py0, py1, z0, max(z1, z0 + 1.0)),
                (x1 - pw, x1, py0, py1, z0, max(z1, z0 + 1.0)),
            ]
        else:
            boxes = [(x0, x1, y0, y1, z0, max(z1, z0 + 0.25))]
        body_recs.append(make_box_body_raw(spec["body_name"], boxes))
        mapping_report["highway_props"].append({
            "prop_id": f"spr_{spec['prop_id']}",
            "source_obj": str(spec["obj"]),
            "mesh_name": spec["mesh_name"],
            "body_name": spec["body_name"],
            "material": mat_name,
            "verts": len(mesh_dict["vtx_raw"]),
            "tris": len(mesh_dict["tris"]),
            "dims_m": {
                "width_x": round(x1 - x0, 2),
                "length_y": round(y1 - y0, 2),
                "height_z": round(z1 - z0, 2),
            },
            "textures": copied_tex,
        })

    # 4. Seamless 2.37 km Hanshin Kanjo Loop visual asphalt + continuous inner/outer guardrails
    # NOTE: Guardrail uses visual mesh only (no 192-box monolithic broadphase collider that tanks FPS);
    # lane containment is enforced in O(1) by highway battle scripts.
    mat_asphalt, mat_guard = generate_kanjo_procedural_textures(tex_seen, mat_seen)
    road_mesh, guard_mesh, _ = build_kanjo_loop_meshes_and_body(mat_asphalt, mat_guard, include_guard_body=False)
    mesh_recs.append(pack_mesh_full(road_mesh))
    mesh_recs.append(pack_mesh_full(guard_mesh))
    mapping_report["kanjo_loop_circuit"] = {
        "perimeter_m": round(kanjo_loop_perimeter(), 1),
        "lane_width_m": round(KANJO_HALF_WIDTH * 2.0, 1),
        "track_mesh": "ykz_kanjo_track_surface",
        "guardrail_mesh": "ykz_kanjo_guardrails",
        "guardrail_body": "0",
        "track_verts": len(road_mesh["vtx_raw"]),
        "guardrail_verts": len(guard_mesh["vtx_raw"]),
    }

    write_brf(OUT_RES / "yakuza_hw_textures.brf", [("texture", list(tex_seen.values()))])
    write_brf(OUT_RES / "yakuza_hw_materials.brf", [("material", list(mat_seen.values()))])
    write_brf(OUT_RES / "yakuza_hw_vehicles.brf", [("mesh", mesh_recs), ("body", body_recs)])
    patch_module_ini()

    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps(mapping_report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[OK] Textures BRF:  {len(tex_seen)} DDS textures -> Resource/yakuza_hw_textures.brf")
    print(f"[OK] Materials BRF: {len(mat_seen)} OpenGL-safe materials -> Resource/yakuza_hw_materials.brf")
    print(f"[OK] Vehicles BRF:  {len(mesh_recs)} meshes, {len(body_recs)} collision bodies -> Resource/yakuza_hw_vehicles.brf")
    print(f"[OK] Mapping JSON:  {OUT_REPORT}")


if __name__ == "__main__":
    build_all()
