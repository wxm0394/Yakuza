#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate SceneObj/scn_osaka_kanjo_loop.sco — 2.37 km Hanshin Expressway Route 1 Closed Circuit.

Features:
  - Centered at (420, 420) inside an 840x840m flat zero-tree Warband plain
  - Seamless 24m-wide 4-lane asphalt loop (`spr_ykz_kanjo_track_surface`) +
    192-segment continuous inner/outer steel guardrail walls (`spr_ykz_kanjo_guardrails`)
  - EP 0 player starting grid on South Straight (facing -X West, Clockwise Hanshin Route 1)
  - 32 clockwise-ordered loop waypoints (EP 10..41) spaced every ~74m for endless AI chases
  - 1993 Osaka skyline: Tsutenkaku Tower center landmark, Danchi apartment towers,
    16 Osaka neon signs, overhead highway gantry signs, overpass bridge, utility poles, koban & konbini
  - 384-quad connected annular AIMesh covering the entire 2.37 km x 22m driving corridor
"""

import math
import pathlib
import re
import struct
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
MOD_DIR = TOOLS_DIR.parent
ID_PROPS_PATH = MOD_DIR / "module_system" / "ID_scene_props.py"
OUT_SCO = MOD_DIR / "SceneObj" / "scn_osaka_kanjo_loop.sco"

sys.path.insert(0, str(TOOLS_DIR))
from build_highway_assets import (  # noqa: E402
    KANJO_CENTER_X,
    KANJO_CENTER_Y,
    KANJO_HALF_WIDTH,
    kanjo_loop_perimeter,
    kanjo_loop_point,
)


def load_prop_ids(path: pathlib.Path):
    exact = {}
    lower = {}
    pat = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(\d+)")
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = pat.match(line.strip())
        if m:
            name, idx = m.group(1), int(m.group(2))
            exact[name] = idx
            lower[name.lower()] = (name, idx)
    return exact, lower


def make_mat(x: float, y: float, z: float, yaw_deg: float = 0.0) -> bytes:
    """Right-handed Z-up placement matrix for native Warband Z-up meshes (vehicles, track, gantries)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    return struct.pack("<I12f", 0, ca, sa, 0.0, -sa, ca, 0.0, 0.0, 0.0, 1.0, x, y, z)


def make_mat_yup(x: float, y: float, z: float, yaw_deg: float = 0.0) -> bytes:
    """Right-handed upright placement matrix for Y-up meshes (yakuza_osaka90s_meshes.brf b2o_* props).

    Maps local +Y (mesh height 0..H) to world +Z (straight up), local +X to horizontal right,
    and local +Z to horizontal depth with det=+1 (zero mirrored normals).
    """
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    # r0 = (ca, sa, 0), r1 = (0, 0, 1), r2 = (sa, -ca, 0) -> r0 x r1 = r2 (det = +1)
    return struct.pack("<I12f", 0, ca, sa, 0.0, 0.0, 0.0, 1.0, sa, -ca, 0.0, x, y, z)


def tangent_to_yaw_deg(tx: float, ty: float) -> float:
    """Convert world tangent (tx, ty) to Warband +Y-forward yaw degrees."""
    return math.degrees(math.atan2(-tx, ty))


def make_prop(props_lower, name: str, x: float, y: float, z: float, yaw_deg: float = 0.0, sx=1.0, sy=1.0, sz=1.0, y_up: bool = False):
    hit = props_lower.get(name.lower())
    assert hit is not None, f"Missing prop {name!r} in ID_scene_props.py"
    exact_name, sid = hit
    mat = make_mat_yup(x, y, z, yaw_deg) if y_up else make_mat(x, y, z, yaw_deg)
    return [0, sid, mat, exact_name, 0, 0, struct.pack("<3f", sx, sy, sz)]


def make_ep(ep_no: int, x: float, y: float, z: float, yaw_deg: float = 0.0):
    return [1, 0, make_mat(x, y, z, yaw_deg), "", ep_no, 0, struct.pack("<3f", 1.0, 1.0, 1.0)]


class AIMeshBuilder:
    def __init__(self):
        self.verts = []
        self.vert_map = {}
        self.edges = []
        self.edge_map = {}
        self.faces = []

    def add_vert(self, x: float, y: float, z: float) -> int:
        key = (round(x * 20), round(y * 20), round(z * 20))
        idx = self.vert_map.get(key)
        if idx is not None:
            return idx
        idx = len(self.verts)
        self.verts.append((float(x), float(y), float(z)))
        self.vert_map[key] = idx
        return idx

    def add_edge(self, v0: int, v1: int, face_idx: int) -> int:
        key = (v0, v1) if v0 < v1 else (v1, v0)
        idx = self.edge_map.get(key)
        if idx is not None:
            e = self.edges[idx]
            if e[3] == 0xFFFFFFFF:
                self.edges[idx] = (e[0], e[1], e[2], face_idx, e[4])
            elif e[4] == 0xFFFFFFFF and e[3] != face_idx:
                self.edges[idx] = (e[0], e[1], e[2], e[3], face_idx)
            return idx
        idx = len(self.edges)
        self.edges.append((0xFFFFFFFF, v0, v1, face_idx, 0xFFFFFFFF))
        self.edge_map[key] = idx
        return idx

    def add_quad(self, p0, p1, p2, p3):
        ax, ay = p1[0] - p0[0], p1[1] - p0[1]
        bx, by = p2[0] - p0[0], p2[1] - p0[1]
        if ax * by - ay * bx < 0:
            p1, p3 = p3, p1
        vs = [self.add_vert(*p) for p in (p0, p1, p2, p3)]
        if len(set(vs)) < 4:
            return
        face_idx = len(self.faces)
        es = [
            self.add_edge(vs[0], vs[1], face_idx),
            self.add_edge(vs[1], vs[2], face_idx),
            self.add_edge(vs[2], vs[3], face_idx),
            self.add_edge(vs[3], vs[0], face_idx),
        ]
        self.faces.append((4, tuple(vs), tuple(es), 1, 0))

    def pack(self) -> bytes:
        out = bytearray()
        out.extend(struct.pack("<I", len(self.verts)))
        for x, y, z in self.verts:
            out.extend(struct.pack("<3f", x, y, z))
        out.extend(struct.pack("<I", len(self.edges)))
        for e in self.edges:
            out.extend(struct.pack("<5I", *e))
        out.extend(struct.pack("<I", len(self.faces)))
        for n, vs, es, f_unk, f_extra in self.faces:
            out.extend(struct.pack("<I", n))
            out.extend(struct.pack(f"<{n}I", *vs))
            out.extend(struct.pack(f"<{n}I", *es))
            out.extend(struct.pack("<2I", f_unk, f_extra))
        return bytes(out)


def write_sco(path: pathlib.Path, objs: list, tail: bytes):
    out = bytearray()
    out.extend(struct.pack("<iii", -717, 4, len(objs)))
    for ot, sid, em, sname, v1, v2, sc in objs:
        out.extend(struct.pack("<ii", ot, sid))
        out.extend(em)
        sb = sname.encode("latin1")
        out.extend(struct.pack("<i", len(sb)))
        out.extend(sb)
        out.extend(struct.pack("<ii", v1, v2))
        out.extend(sc)
    out.extend(tail)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(out))


def build_kanjo_sco():
    _, props_lower = load_prop_ids(ID_PROPS_PATH)
    CX, CY = KANJO_CENTER_X, KANJO_CENTER_Y
    objs = []

    # 1. Core seamless 2.37 km track ribbon & continuous inner/outer guardrails
    objs.append(make_prop(props_lower, "spr_ykz_kanjo_track_surface", CX, CY, 0.0, 0.0))
    objs.append(make_prop(props_lower, "spr_ykz_kanjo_guardrails", CX, CY, 0.0, 0.0))

    # 2. EP 0: Player spawn on South Straight start grid, facing West (-X, Clockwise Hanshin Route 1)
    lx0, ly0, tx0, ty0, _ = kanjo_loop_point(0.0)
    objs.append(make_ep(0, CX + lx0, CY + ly0, 0.14, tangent_to_yaw_deg(tx0, ty0)))

    # 3. 32 Loop Waypoints (EP 10..41) evenly spaced around the 2.37 km closed circuit
    for wi in range(32):
        lx, ly, tx, ty, _ = kanjo_loop_point(wi / 32.0)
        objs.append(make_ep(10 + wi, CX + lx, CY + ly, 0.14, tangent_to_yaw_deg(tx, ty)))

    # 4. 8 Overhead Highway Gantry Signs placed strictly on the 4 straightaways (2 per straight, 0 on corners)
    # Each quarter spans 0.25 with straightaway in [q*0.25, q*0.25 + 0.1771]; 0.059 & 0.118 sit cleanly
    # at 1/3 and 2/3 of each 420m straightaway, also clear of 1/32 utility poles.
    for q in range(4):
        for frac in (0.059, 0.118):
            lx, ly, tx, ty, _ = kanjo_loop_point(q * 0.25 + frac)
            objs.append(make_prop(props_lower, "spr_ykz_hw_overhead_sign", CX + lx, CY + ly, 0.0, tangent_to_yaw_deg(tx, ty), 1.0, 1.0, 1.0))

    # 5. Upright Roadside Utility Light Poles & 1993 Osaka Neon Signs (b2o_* meshes are Y-up -> y_up=True)
    for pi in range(32):
        lx, ly, tx, ty, _ = kanjo_loop_point(pi / 32.0)
        rx, ry = -ty, tx
        yaw = tangent_to_yaw_deg(tx, ty)
        # Outer flank utility pole (10.5m tall, standing upright just outside outer guardrail at 14.5m)
        objs.append(make_prop(props_lower, "spr_b2o_utility_pole", CX + lx + rx * 14.5, CY + ly + ry * 14.5, 0.0, yaw, 1.1, 1.1, 1.1, y_up=True))
        # Pole-mounted upright neon signs along outer/inner flanks (never floating in open air)
        if pi % 2 == 0:
            neon_idx = (pi // 2) % 16 + 1
            side = 1.0 if (pi % 4 == 0) else -1.0
            if side < 0:
                # Add dedicated inner support pole right underneath each inner neon sign
                objs.append(make_prop(props_lower, "spr_b2o_utility_pole", CX + lx - rx * 14.5, CY + ly - ry * 14.5, 0.0, yaw + 180.0, 1.1, 1.1, 1.1, y_up=True))
            nx = CX + lx + rx * (side * 14.8)
            ny = CY + ly + ry * (side * 14.8)
            objs.append(make_prop(props_lower, f"spr_b2o_neon_{neon_idx:02d}", nx, ny, 4.0, yaw + (90.0 if side > 0 else -90.0), 1.6, 1.6, 1.6, y_up=True))

    # 6. Upright 1993 Osaka Urban Skyline (Tsutenkaku at SE exterior Shinsekai/Ebisucho + Danchi + Koban/Konbini)
    # Real Osaka geography: Tsutenkaku sits outside the SE corner of Hanshin Route 1 (Shinsekai), not inside Semba
    objs.append(make_prop(props_lower, "spr_b2o_tsutenkaku_tower", 765.0, 75.0, 0.0, 0.0, 2.2, 2.2, 2.2, y_up=True))

    danchi_types = ("spr_b2o_danchi_a", "spr_b2o_danchi_b", "spr_b2o_danchi_c")
    # Outer city ring (~44m outside centerline, safe 22m+ clearance beyond guardrails) + inner ring (~48m inside)
    for bi in range(24):
        lx, ly, tx, ty, _ = kanjo_loop_point(bi / 24.0)
        rx, ry = -ty, tx
        yaw = tangent_to_yaw_deg(tx, ty)
        b_prop = danchi_types[bi % 3]
        # Outer high-rise danchi block (28m wide x 19.6m tall raw -> 1.35x = 26.5m tall upright)
        ox = CX + lx + rx * 44.0
        oy = CY + ly + ry * 44.0
        if 40.0 <= ox <= 800.0 and 40.0 <= oy <= 800.0:
            # yaw + 90 aligns 28.2m wide front (local X) parallel to expressway with facade (+Z) facing road
            objs.append(make_prop(props_lower, b_prop, ox, oy, 0.0, yaw + 90.0, 1.3, 1.35, 1.3, y_up=True))
        # Inner high-rise danchi block
        if bi % 2 == 1:
            ix = CX + lx - rx * 48.0
            iy = CY + ly - ry * 48.0
            objs.append(make_prop(props_lower, danchi_types[(bi + 1) % 3], ix, iy, 0.0, yaw - 90.0, 1.25, 1.3, 1.25, y_up=True))

    # Upright Koban police box & Konbini storefront flanking the South Straight starting grid (yaw=180 faces North toward road)
    objs.append(make_prop(props_lower, "spr_b2o_koban", CX + lx0 - 24.0, CY + ly0 - 28.0, 0.0, 180.0, 1.25, 1.25, 1.25, y_up=True))
    objs.append(make_prop(props_lower, "spr_b2o_konbini_front", CX + lx0 + 26.0, CY + ly0 - 28.0, 0.0, 180.0, 1.25, 1.25, 1.25, y_up=True))

    # 7. Connected 128 x 3 = 384-quad Annular AIMesh covering the full 2.37 km x 22m driving surface
    ai = AIMeshBuilder()
    N_SEG = 128
    lane_offsets = (-11.0, -3.6, 3.6, 11.0)
    rings = []
    for i in range(N_SEG):
        lx, ly, tx, ty, _ = kanjo_loop_point(i / N_SEG)
        rx, ry = -ty, tx
        row = [(CX + lx + rx * off, CY + ly + ry * off, 1.8) for off in lane_offsets]
        rings.append(row)
    for i in range(N_SEG):
        r0 = rings[i]
        r1 = rings[(i + 1) % N_SEG]
        for lane in range(3):
            ai.add_quad(r0[lane], r0[lane + 1], r1[lane + 1], r1[lane])

    ai_bytes = ai.pack()
    tail = struct.pack("<I", len(ai_bytes)) + ai_bytes + b"\x00\x00\x00\x00"
    write_sco(OUT_SCO, objs, tail)
    print(
        f"[OK] Wrote {OUT_SCO.name}: perimeter={kanjo_loop_perimeter():.1f}m, "
        f"{len(objs)} objs (33 EPs + Osaka skyline), ai_mesh={len(ai_bytes)} B ({len(ai.faces)} connected loop quads)"
    )


if __name__ == "__main__":
    build_kanjo_sco()
