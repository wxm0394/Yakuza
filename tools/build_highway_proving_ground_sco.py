#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate SceneObj/scn_osaka_highway_proving_ground.sco (500x500m flat arena + 20x20 connected AIMesh).

Exact byte-compatible Warband 1.174 SCO binary layout (verified against Alexander_test):
  - Header: magic=-717, ver=4, nobj
  - Entry Points (ot == 1): sid == 0, EP index in v1
  - Tail: uint32(len(ai_bytes)) + ai_mesh_bytes + uint32(0) (empty ground paint)
"""

import math
import pathlib
import struct

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
MOD_DIR = TOOLS_DIR.parent
OUT_SCO = MOD_DIR / "SceneObj" / "scn_osaka_highway_proving_ground.sco"


def make_mat(x: float, y: float, z: float, yaw_deg: float = 0.0) -> bytes:
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    return struct.pack("<I12f", 0, ca, sa, 0.0, -sa, ca, 0.0, 0.0, 0.0, 1.0, x, y, z)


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

    def add_edge(self, v0: int, v1: int) -> int:
        key = (v0, v1) if v0 < v1 else (v1, v0)
        idx = self.edge_map.get(key)
        if idx is not None:
            return idx
        idx = len(self.edges)
        self.edges.append((0xFFFFFFFF, v0, v1, 0xFFFFFFFF, 0xFFFFFFFF))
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
        es = [
            self.add_edge(vs[0], vs[1]),
            self.add_edge(vs[1], vs[2]),
            self.add_edge(vs[2], vs[3]),
            self.add_edge(vs[3], vs[0]),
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


def build_sco():
    CX, CY = 250.0, 90.0
    objs = [
        make_ep(0, CX, CY, 0.14, 0.0),
        make_ep(1, CX, CY + 120.0, 0.14, 180.0),
        make_ep(2, CX - 20.0, CY + 120.0, 0.14, 180.0),
        make_ep(3, CX + 20.0, CY + 120.0, 0.14, 180.0),
    ]
    ai = AIMeshBuilder()
    xs = [60.0 + i * 19.0 for i in range(21)]   # 60..440 (380m)
    ys = [50.0 + i * 19.0 for i in range(21)]   # 50..430 (380m)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            ai.add_quad(
                (xs[i], ys[j], 0.0),
                (xs[i + 1], ys[j], 0.0),
                (xs[i + 1], ys[j + 1], 0.0),
                (xs[i], ys[j + 1], 0.0),
            )
    ai_bytes = ai.pack()
    tail = struct.pack("<I", len(ai_bytes)) + ai_bytes + b"\x00\x00\x00\x00"
    write_sco(OUT_SCO, objs, tail)
    print(f"[OK] Wrote {OUT_SCO} ({OUT_SCO.stat().st_size} B, {len(objs)} EPs, ai_mesh={len(ai_bytes)} B, {len(ai.faces)} quads)")


if __name__ == "__main__":
    build_sco()
