#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix vehicle BRF collision bodies, legacy +Y orientations, black-model materials,
and overexposed DDS diffuse textures (cargo_truck, skyline_r32, silvia_s13).
"""
import math
import pathlib
import struct
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES_DIR = ROOT / "Resource"
TEX_DIR = ROOT / "Textures"


def pack_tag(s: str) -> bytes:
    b = s.encode("latin1")
    return struct.pack("<I", len(b)) + b


def read_str(buf: bytes, off: int) -> Tuple[str, int]:
    ln = struct.unpack_from("<I", buf, off)[0]
    off += 4
    return buf[off : off + ln].decode("latin1"), off + ln


def make_box_body_raw(
    body_name: str, boxes: List[Tuple[float, float, float, float, float, float]]
) -> bytes:
    out = bytearray()
    if len(boxes) > 1:
        out += pack_tag("composite") + struct.pack("<I", len(boxes))
    quads = [
        (0, 1, 5, 4),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
        (1, 2, 6, 5),
        (3, 2, 1, 0),
        (4, 5, 6, 7),
    ]
    for (x0, x1, y0, y1, z0, z1) in boxes:
        pts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        out += pack_tag("manifold") + struct.pack("<I", 8)
        for p in pts:
            out += struct.pack("<3f", *p)
        out += struct.pack("<I", 6)
        for q in quads:
            out += struct.pack("<iiI4i", -1, 0, 4, *q)
    return pack_tag(body_name) + bytes(out)


def compact_vehicle_box(
    bbox: Tuple[float, float, float, float, float, float]
) -> List[Tuple[float, float, float, float, float, float]]:
    """Compact chassis collision hull: narrow for easy door mounting, capped at Z<=1.35m
    so Warband's native third-person camera ray never clips into truck/bus roofs."""
    x0, x1, y0, y1, z0, z1 = bbox
    w, l, h = x1 - x0, y1 - y0, z1 - z0
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    hw = max(0.35, min(0.75, w * 0.28))
    hl = max(0.80, l * 0.36)
    z_lo = max(0.25, z0 + 0.25)
    z_hi = min(z1, min(1.35, max(z_lo + 0.65, z0 + h * 0.58)))
    return [(cx - hw, cx + hw, cy - hl, cy + hl, z_lo, z_hi)]


# ---------------------------------------------------------------------------
# 1. Patch Resource/yakuza_prv_materials.brf (fix Linux OpenGL black car_01)
# ---------------------------------------------------------------------------
def patch_prv_materials() -> None:
    path = RES_DIR / "yakuza_prv_materials.brf"
    buf = path.read_bytes()
    off = 0
    ver_tag, off = read_str(buf, off)
    ver = struct.unpack_from("<I", buf, off)[0]
    off += 4

    out = [pack_tag(ver_tag), struct.pack("<I", ver)]
    fixed = []
    while off < len(buf):
        sec, off = read_str(buf, off)
        if sec == "end":
            break
        cnt = struct.unpack_from("<I", buf, off)[0]
        off += 4
        if sec == "material":
            recs = []
            for _ in range(cnt):
                name, off = read_str(buf, off)
                flags = struct.unpack_from("<I", buf, off)[0]
                off += 4
                shader, off = read_str(buf, off)
                d1, off = read_str(buf, off)
                d2, off = read_str(buf, off)
                bp, off = read_str(buf, off)
                env, off = read_str(buf, off)
                sp, off = read_str(buf, off)
                coeff, r, g, b = struct.unpack_from("<4f", buf, off)
                off += 16

                if name == "pcz_car_01_mat":
                    # Tangentless mesh (has_tan=False) MUST NOT use bump shader on Linux OpenGL
                    shader = "standart_shader_nobump_nospec"
                    bp = "none"
                    fixed.append(f"{name}: bump->nobump")
                elif name == "pcz_zombie_utility_truck" and (r == 0.0 and g == 0.0 and b == 0.0):
                    r, g, b = 0.45, 0.45, 0.45
                    coeff = max(coeff, 8.0)
                    fixed.append(f"{name}: spec_rgb (0,0,0)->(0.45,0.45,0.45)")

                recs.append(
                    b"".join([
                        pack_tag(name),
                        struct.pack("<I", flags),
                        pack_tag(shader),
                        pack_tag(d1),
                        pack_tag(d2),
                        pack_tag(bp),
                        pack_tag(env),
                        pack_tag(sp),
                        struct.pack("<4f", coeff, r, g, b),
                    ])
                )
            out.append(pack_tag(sec))
            out.append(struct.pack("<I", len(recs)))
            out.extend(recs)
        else:
            raise RuntimeError(f"Unexpected section {sec} in yakuza_prv_materials.brf")
    out.append(pack_tag("end"))
    path.write_bytes(b"".join(out))
    print("[prv_materials] patched:", fixed)


# ---------------------------------------------------------------------------
# 2. Extract 5 legacy vehicles from yakuza_prv_meshes_cz.brf (+Y forward)
# ---------------------------------------------------------------------------
def extract_legacy_mesh(
    buf: bytes, src_name: str, dst_name: str, yaw_deg: float
) -> Tuple[bytes, Tuple[float, float, float, float, float, float]]:
    needle = struct.pack("<I", len(src_name)) + src_name.encode("latin1")
    pos_idx = 0
    found_off = -1
    while True:
        i = buf.find(needle, pos_idx)
        if i < 0:
            break
        o = i + len(needle)
        flags = struct.unpack_from("<I", buf, o)[0]
        mln = struct.unpack_from("<I", buf, o + 4)[0]
        if 1 <= mln <= 64 and flags in (0, 0x20000, 0x10000, 0x30000):
            npos = struct.unpack_from("<I", buf, o + 8 + mln)[0]
            if 10 <= npos <= 65000:
                found_off = o
                break
        pos_idx = i + 1
    assert found_off >= 0, f"Could not find mesh {src_name}"

    off = found_off
    flags = struct.unpack_from("<I", buf, off)[0]
    off += 4
    mat, off = read_str(buf, off)
    npos = struct.unpack_from("<I", buf, off)[0]
    off += 4
    raw_pos = [struct.unpack_from("<3f", buf, off + 12 * k) for k in range(npos)]
    off += 12 * npos

    nbones = struct.unpack_from("<I", buf, off)[0]
    off += 4
    assert nbones == 0, f"Expected static mesh for {src_name}"
    nef = struct.unpack_from("<I", buf, off)[0]
    off += 4
    assert nef == 0, f"Expected 0 extra frames for {src_name}"

    nvtx = struct.unpack_from("<I", buf, off)[0]
    off += 4
    stride = 28 if (flags & 0x20000) else 36
    raw_vtx = []
    for k in range(nvtx):
        vo = off + k * stride
        vi, col = struct.unpack_from("<II", buf, vo)
        nx, ny, nz = struct.unpack_from("<3f", buf, vo + 8)
        u1, v1 = struct.unpack_from("<2f", buf, vo + 20)
        raw_vtx.append((vi, col, nx, ny, nz, u1, v1))
    off += nvtx * stride

    ntri = struct.unpack_from("<I", buf, off)[0]
    off += 4
    tris = [struct.unpack_from("<3I", buf, off + 12 * k) for k in range(ntri)]

    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot_xy(x: float, y: float, z: float) -> Tuple[float, float, float]:
        return (x * ca - y * sa, x * sa + y * ca, z)

    rpos = [rot_xy(*p) for p in raw_pos]
    xs = [p[0] for p in rpos]
    ys = [p[1] for p in rpos]
    zs = [p[2] for p in rpos]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    min_z = min(zs)
    npos_list = [(x - cx, y - cy, z - min_z) for (x, y, z) in rpos]
    bbox = (
        min(xs) - cx, max(xs) - cx,
        min(ys) - cy, max(ys) - cy,
        0.0, max(zs) - min_z,
    )

    out = bytearray()
    out += pack_tag(dst_name)
    out += struct.pack("<I", 0)  # standard 36-byte vertex format
    out += pack_tag(mat)
    out += struct.pack("<I", len(npos_list))
    for p in npos_list:
        out += struct.pack("<3f", *p)
    out += struct.pack("<I", 0)  # bones
    out += struct.pack("<I", 0)  # extra frames
    out += struct.pack("<I", len(raw_vtx))
    for (vi, col, nx, ny, nz, u1, v1) in raw_vtx:
        rnx, rny, rnz = rot_xy(nx, ny, nz)
        out += struct.pack("<II3f4f", vi, 0xFFFFFFFF, rnx, rny, rnz, u1, v1, u1, v1)
    out += struct.pack("<I", len(tris))
    for a, b, c in tris:
        out += struct.pack("<3I", a, b, c)
    return bytes(out), bbox


# ---------------------------------------------------------------------------
# 3. Patch Resource/yakuza_hw_vehicles.brf (lower bo_* + add normalized legacy)
# ---------------------------------------------------------------------------
def patch_hw_vehicles_brf() -> Dict[str, dict]:
    hw_path = RES_DIR / "yakuza_hw_vehicles.brf"
    buf = hw_path.read_bytes()
    off = 0
    ver_tag, off = read_str(buf, off)
    ver = struct.unpack_from("<I", buf, off)[0]
    off += 4

    mesh_recs: Dict[str, bytes] = {}
    mesh_order: List[str] = []
    mesh_data: Dict[str, dict] = {}
    body_recs: Dict[str, bytes] = {}
    body_order: List[str] = []

    while off < len(buf):
        sec, off = read_str(buf, off)
        if sec == "end":
            break
        cnt = struct.unpack_from("<I", buf, off)[0]
        off += 4
        if sec == "mesh":
            for _ in range(cnt):
                start = off
                name, off = read_str(buf, off)
                flags = struct.unpack_from("<I", buf, off)[0]
                off += 4
                mat, off = read_str(buf, off)
                npos = struct.unpack_from("<I", buf, off)[0]
                off += 4
                pos = [struct.unpack_from("<3f", buf, off + 12 * k) for k in range(npos)]
                off += 12 * npos
                nbones = struct.unpack_from("<I", buf, off)[0]
                off += 4
                for _b in range(nbones):
                    _bid, nent = struct.unpack_from("<iI", buf, off)
                    off += 8 + 8 * nent
                nef = struct.unpack_from("<I", buf, off)[0]
                off += 4
                for _e in range(nef):
                    off += 4
                    nfp = struct.unpack_from("<I", buf, off)[0]
                    off += 4 + 12 * nfp
                    nfn = struct.unpack_from("<I", buf, off)[0]
                    off += 4 + 12 * nfn
                nvtx = struct.unpack_from("<I", buf, off)[0]
                off += 4
                stride = 28 if (flags & 0x20000) else 36
                vtx = []
                for k in range(nvtx):
                    vo = off + k * stride
                    vi, col = struct.unpack_from("<II", buf, vo)
                    nx, ny, nz = struct.unpack_from("<3f", buf, vo + 8)
                    u1, v1 = struct.unpack_from("<2f", buf, vo + 20)
                    vtx.append((vi, nx, ny, nz, u1, v1))
                off += nvtx * stride
                ntri = struct.unpack_from("<I", buf, off)[0]
                off += 4
                tris = [struct.unpack_from("<3I", buf, off + 12 * k) for k in range(ntri)]
                off += 12 * ntri

                raw_rec = buf[start:off]
                if not name.startswith("ykz_legacy_"):
                    mesh_recs[name] = raw_rec
                    mesh_order.append(name)
                xs = [p[0] for p in pos]
                ys = [p[1] for p in pos]
                zs = [p[2] for p in pos]
                mesh_data[name] = {
                    "pos": pos,
                    "vtx": vtx,
                    "tris": tris,
                    "bbox": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
                }
        elif sec == "body":
            for _ in range(cnt):
                start = off
                name, off = read_str(buf, off)
                kind, off = read_str(buf, off)

                def skip_shape(k: str, o: int) -> int:
                    if k == "composite":
                        nb = struct.unpack_from("<I", buf, o)[0]
                        o += 4
                        for _ in range(nb):
                            sk, o = read_str(buf, o)
                            o = skip_shape(sk, o)
                        return o
                    if k == "manifold":
                        np_ = struct.unpack_from("<I", buf, o)[0]
                        o += 4 + 12 * np_
                        nf = struct.unpack_from("<I", buf, o)[0]
                        o += 4
                        for _ in range(nf):
                            _a, _b, nv = struct.unpack_from("<iiI", buf, o)
                            o += 12 + 4 * nv
                        return o
                    raise RuntimeError(f"Unexpected body shape {k}")

                off = skip_shape(kind, off)
                if not name.startswith("bo_ykz_legacy_"):
                    body_recs[name] = buf[start:off]
                    body_order.append(name)
        else:
            raise RuntimeError(f"Unexpected section {sec} in yakuza_hw_vehicles.brf")

    # Lower z_hi on all 7 new vehicle collision bodies
    for mname in list(mesh_order):
        if mname.startswith("ykz_veh_"):
            bname = f"bo_{mname}"
            boxes = compact_vehicle_box(mesh_data[mname]["bbox"])
            body_recs[bname] = make_box_body_raw(bname, boxes)
            print(f"[hw_vehicles] updated {bname}: {tuple(round(v, 2) for v in boxes[0])}")

    # Extract & normalize 5 legacy vehicles (+Y forward, grounded Z=0, compact bo_*)
    cz_buf = (RES_DIR / "yakuza_prv_meshes_cz.brf").read_bytes()
    legacy_specs = [
        ("pcz_scn_prop_car_01",               "ykz_legacy_car_01",         "bo_ykz_legacy_car_01",          0.0),
        ("pcz_scn_prop_car_2",                "ykz_legacy_car_2",          "bo_ykz_legacy_car_2",         -90.0),
        ("pcz_scn_prop_car_3",                "ykz_legacy_car_3",          "bo_ykz_legacy_car_3",           0.0),
        ("pcz_scn_prop_zombie_utility_truck", "ykz_legacy_utility_truck",  "bo_ykz_legacy_utility_truck",  90.0),
    ]
    for src, dst, bname, yaw in legacy_specs:
        mraw, bbox = extract_legacy_mesh(cz_buf, src, dst, yaw)
        mesh_recs[dst] = mraw
        mesh_order.append(dst)
        boxes = compact_vehicle_box(bbox)
        body_recs[bname] = make_box_body_raw(bname, boxes)
        body_order.append(bname)
        print(
            f"[hw_vehicles] added {dst} (yaw={yaw:+.0f}°): "
            f"bbox={tuple(round(v, 2) for v in bbox)} bo={tuple(round(v, 2) for v in boxes[0])}"
        )
    # pcz_fordminera is a 27-submesh vehicle already +Y-forward; keep visual mesh pcz_fordminera
    # and only provide a compact camera-safe chassis collision body.
    ford_box = [(-0.55, 0.55, -1.65, 1.65, 0.25, 1.25)]
    body_recs["bo_ykz_legacy_fordminera"] = make_box_body_raw("bo_ykz_legacy_fordminera", ford_box)
    body_order.append("bo_ykz_legacy_fordminera")
    print(f"[hw_vehicles] added bo_ykz_legacy_fordminera (multi-submesh visual kept): bo={ford_box[0]}")

    out = [
        pack_tag(ver_tag),
        struct.pack("<I", ver),
        pack_tag("mesh"),
        struct.pack("<I", len(mesh_order)),
        *[mesh_recs[k] for k in mesh_order],
        pack_tag("body"),
        struct.pack("<I", len(body_order)),
        *[body_recs[k] for k in body_order],
        pack_tag("end"),
    ]
    hw_path.write_bytes(b"".join(out))
    return mesh_data


# ---------------------------------------------------------------------------
# 4. Pure-NumPy DXT1 DDS Encoder with Mipmaps (Warband OpenGL/DX9 native)
# ---------------------------------------------------------------------------
def encode_dxt1_level(rgb: np.ndarray) -> bytes:
    h, w, _ = rgb.shape
    bw, bh = max(1, w // 4), max(1, h // 4)
    if w < 4 or h < 4:
        pad = np.zeros((max(4, h), max(4, w), 3), dtype=np.uint8)
        pad[:h, :w] = rgb
        rgb = pad
        h, w = rgb.shape[:2]
        bw, bh = w // 4, h // 4

    blocks = rgb.reshape(bh, 4, bw, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3).astype(np.float32)
    # Luminance-based min/max endpoints per 4x4 block
    lum = blocks[:, :, 0] * 0.299 + blocks[:, :, 1] * 0.587 + blocks[:, :, 2] * 0.114
    i_min = np.argmin(lum, axis=1)
    i_max = np.argmax(lum, axis=1)
    ar = np.arange(blocks.shape[0])
    c0_f = blocks[ar, i_max]  # brighter
    c1_f = blocks[ar, i_min]  # darker

    def to565(c: np.ndarray) -> np.ndarray:
        r = np.clip(np.round(c[:, 0] * 31.0 / 255.0), 0, 31).astype(np.uint16)
        g = np.clip(np.round(c[:, 1] * 63.0 / 255.0), 0, 63).astype(np.uint16)
        b = np.clip(np.round(c[:, 2] * 31.0 / 255.0), 0, 31).astype(np.uint16)
        return (r << 11) | (g << 5) | b

    def from565(v: np.ndarray) -> np.ndarray:
        r = ((v >> 11) & 31).astype(np.float32) * (255.0 / 31.0)
        g = ((v >> 5) & 63).astype(np.float32) * (255.0 / 63.0)
        b = (v & 31).astype(np.float32) * (255.0 / 31.0)
        return np.stack([r, g, b], axis=-1)

    c0 = to565(c0_f)
    c1 = to565(c1_f)
    # Ensure c0 >= c1 for 4-color opaque DXT1 mode
    swap = c0 < c1
    c0, c1 = np.where(swap, c1, c0), np.where(swap, c0, c1)
    # If c0 == c1, nudge c0 up if possible so we stay in 4-color mode
    eq = c0 == c1
    c0 = np.where(eq & (c0 < 0xFFFF), c0 + 1, c0)

    p0 = from565(c0)
    p1 = from565(c1)
    p2 = (2.0 * p0 + p1) / 3.0
    p3 = (p0 + 2.0 * p1) / 3.0
    pal = np.stack([p0, p1, p2, p3], axis=1)  # (N, 4, 3)

    diff = blocks[:, :, None, :] - pal[:, None, :, :]  # (N, 16, 4, 3)
    dist2 = np.sum(diff * diff, axis=-1)               # (N, 16, 4)
    idx = np.argmin(dist2, axis=-1).astype(np.uint32)  # (N, 16)

    shifts = (np.arange(16, dtype=np.uint32) * 2)[None, :]
    bits = np.bitwise_or.reduce(idx << shifts, axis=1)

    out = np.empty(blocks.shape[0], dtype=np.dtype([("c0", "<u2"), ("c1", "<u2"), ("bits", "<u4")]))
    out["c0"] = c0
    out["c1"] = c1
    out["bits"] = bits
    return out.tobytes()


def save_dxt1_dds(im: Image.Image, dst: pathlib.Path, mip_levels: int = 6) -> None:
    im = im.convert("RGB")
    w, h = im.size
    levels = []
    cur = im
    for lvl in range(mip_levels):
        levels.append(encode_dxt1_level(np.asarray(cur, dtype=np.uint8)))
        nw, nh = max(1, cur.width // 2), max(1, cur.height // 2)
        if nw == cur.width and nh == cur.height:
            break
        cur = cur.resize((nw, nh), Image.Resampling.LANCZOS)

    # DDS header (128 bytes total)
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000  # CAPS|HEIGHT|WIDTH|PIXELFORMAT|MIPMAPCOUNT|LINEARSIZE
    linear_size = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 8
    header = bytearray(128)
    header[0:4] = b"DDS "
    struct.pack_into("<7I", header, 4, 124, flags, h, w, linear_size, 0, len(levels))
    # Pixel format at offset 76 (32 bytes): size=32, flags=DDPF_FOURCC(4), fourCC='DXT1'
    struct.pack_into("<2I4s5I", header, 76, 32, 0x4, b"DXT1", 0, 0, 0, 0, 0)
    # Caps at offset 108: COMPLEX|TEXTURE|MIPMAP
    struct.pack_into("<I", header, 108, 0x8 | 0x1000 | 0x400000)
    dst.write_bytes(bytes(header) + b"".join(levels))


# ---------------------------------------------------------------------------
# 5. Re-grade & 3D-UV-bake overexposed vehicle diffuse textures
# ---------------------------------------------------------------------------
def bake_cargo_truck_diffuse(m: dict) -> None:
    """Paint authentic 1993 Japanese 4t Box Truck albedo onto UV map using 3D geometry + normal map."""
    W, H = 1024, 1024
    # Base aluminum off-white canvas
    img = Image.new("RGB", (W, H), (178, 183, 188))
    dr = ImageDraw.Draw(img)

    pos, vtx, tris = m["pos"], m["vtx"], m["tris"]
    for a, b, c in tris:
        va, vb, vc = vtx[a], vtx[b], vtx[c]
        pa, pb, pc = pos[va[0]], pos[vb[0]], pos[vc[0]]
        mx = (pa[0] + pb[0] + pc[0]) / 3.0
        my = (pa[1] + pb[1] + pc[1]) / 3.0
        mz = (pa[2] + pb[2] + pc[2]) / 3.0
        anx = (va[1] + vb[1] + vc[1]) / 3.0
        any_ = (va[2] + vb[2] + vc[2]) / 3.0
        anz = (va[3] + vb[3] + vc[3]) / 3.0

        # Directional soft ambient occlusion + top light
        shade = 0.78 + 0.22 * max(-0.4, min(1.0, anz * 0.7 + 0.3))

        if mz < 0.78 and (abs(mx) > 0.72) and (my > 1.25 or (-2.65 < my < -0.75)):
            # Tires & wheel hubs
            if abs(mx) > 1.10 and 0.22 < mz < 0.62:
                base = (108, 114, 122)  # steel rim
            else:
                base = (32, 34, 38)     # dark rubber tire
        elif mz < 0.88:
            # Undercarriage / chassis rail / bumper
            if my > 2.95 and mz > 0.35:
                base = (62, 66, 72)     # front steel bumper
            elif my < -3.05 and abs(mx) > 0.65 and mz > 0.50:
                base = (196, 40, 36)    # rear red taillights
            else:
                base = (44, 48, 54)     # dark chassis
        elif my > 1.15:
            # Front Hino/Isuzu 1990s cab
            if 1.38 < mz < 2.25 and (any_ > 0.45 or abs(anx) > 0.55):
                base = (34, 46, 58)     # tinted windshield & cab side windows
            elif my > 2.85 and 0.88 <= mz <= 1.35:
                if abs(mx) > 0.78:
                    base = (232, 218, 168)  # warm halogen headlights
                else:
                    base = (38, 42, 48)     # dark front intake grille
            else:
                base = (76, 102, 128)   # classic Japanese syndicate/fleet slate-blue cab
        else:
            # Rear 4t aluminum cargo box
            if my < -3.15 and abs(mx) > 0.75 and 0.88 <= mz <= 1.25:
                base = (196, 40, 36)    # upper rear brake lights
            elif 1.75 < mz < 2.02 and abs(anx) > 0.6:
                base = (56, 76, 102)    # side fleet livery stripe
            else:
                base = (182, 186, 190)  # brushed off-white aluminum box

        col = tuple(int(max(12, min(245, ch * shade))) for ch in base)
        pts = [
            (int((va[4] % 1.0) * (W - 1)), int((va[5] % 1.0) * (H - 1))),
            (int((vb[4] % 1.0) * (W - 1)), int((vb[5] % 1.0) * (H - 1))),
            (int((vc[4] % 1.0) * (W - 1)), int((vc[5] % 1.0) * (H - 1))),
        ]
        dr.polygon(pts, fill=col, outline=col)

    # Blend subtle surface micro-detail from normal map blue/green channels
    norm_path = TEX_DIR / "ykz_hw_cargo_truck_norm.dds"
    arr = np.asarray(img, dtype=np.float32)
    if norm_path.is_file():
        narr = np.asarray(Image.open(norm_path).convert("RGB").resize((W, H)), dtype=np.float32)
        # Normal deviation from flat (128,128,255) creates subtle panel seams
        dev = np.sqrt(((narr[:, :, 0] - 128.0) / 128.0) ** 2 + ((narr[:, :, 1] - 128.0) / 128.0) ** 2)
        seam = np.clip(1.0 - dev * 0.45, 0.62, 1.0)
        arr *= seam[:, :, None]

    out_im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    save_dxt1_dds(out_im, TEX_DIR / "ykz_hw_cargo_truck_diff.dds", mip_levels=6)
    print(f"[dds] rebuilt ykz_hw_cargo_truck_diff.dds meanRGB={arr.mean(axis=(0,1)).round(1)}")


def regrade_jdm_diffuse(
    m: dict,
    dds_name: str,
    body_tint: Tuple[int, int, int],
    body_gain: float,
    roof_z_win: Tuple[float, float],
) -> None:
    """Restore contrast & dark tires/glass/trim on washed-out R32 GT-R and Silvia S13."""
    path = TEX_DIR / dds_name
    im = Image.open(path).convert("RGB")
    W, H = im.size
    arr = np.asarray(im, dtype=np.float32)

    # First tone down the over-lifted global gamma (p10 was 164-205!)
    # Remap [0..255] with gentle contrast curve targeting authentic paint luminance
    arr_norm = np.clip(arr / 255.0, 0.0, 1.0)
    regraded = np.power(arr_norm, 1.45) * 255.0 * body_gain
    # Blend subtly toward authentic paint hue while preserving original decals/lights
    tint = np.array(body_tint, dtype=np.float32)[None, None, :]
    sat_mask = (np.max(arr, axis=-1) - np.min(arr, axis=-1)) > 40.0  # preserve red taillights / amber signals
    blended = np.where(sat_mask[:, :, None], arr * 0.92, regraded * 0.65 + tint * 0.35)

    # Overlay 3D-geometry-accurate dark rubber tires, tinted cabin glass & dark chassis underside
    mask_im = Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(mask_im)
    pos, vtx, tris = m["pos"], m["vtx"], m["tris"]
    z_wlo, z_whi = roof_z_win
    for a, b, c in tris:
        va, vb, vc = vtx[a], vtx[b], vtx[c]
        pa, pb, pc = pos[va[0]], pos[vb[0]], pos[vc[0]]
        mx = (pa[0] + pb[0] + pc[0]) / 3.0
        my = (pa[1] + pb[1] + pc[1]) / 3.0
        mz = (pa[2] + pb[2] + pc[2]) / 3.0
        anz = (va[3] + vb[3] + vc[3]) / 3.0

        shade = 0.76 + 0.28 * max(-0.4, min(1.0, anz * 0.7 + 0.3))
        if mz < 0.42 and abs(mx) > 0.58 and (0.65 < abs(my) < 1.90):
            # Tire rubber treads & sidewalls
            override = (28, 30, 34)
        elif mz < 0.26 and anz < -0.2:
            # Dark underbody
            override = (24, 26, 30)
        elif z_wlo < mz < z_whi and abs(my) < 1.15 and abs(mx) < 0.82 and anz < 0.75:
            # Tinted glass windshield & side windows
            override = (30, 38, 48)
        elif abs(my) > 2.05 and 0.45 < mz < 0.78 and abs(mx) > 0.48:
            # Headlights (front -Y) / crimson taillights (rear +Y)
            override = (196, 36, 32) if my > 0 else (232, 224, 186)
        else:
            override = tuple(int(max(18, min(235, ch * shade))) for ch in body_tint)
        pts = [
            (int((va[4] % 1.0) * (W - 1)), int((va[5] % 1.0) * (H - 1))),
            (int((vb[4] % 1.0) * (W - 1)), int((vb[5] % 1.0) * (H - 1))),
            (int((vc[4] % 1.0) * (W - 1)), int((vc[5] % 1.0) * (H - 1))),
        ]
        dr.polygon(pts, fill=override, outline=override)

    save_dxt1_dds(mask_im, path, mip_levels=6)
    final_arr = np.asarray(mask_im, dtype=np.float32)
    print(f"[dds] regraded {dds_name} meanRGB={final_arr.mean(axis=(0,1)).round(1)}")


def main() -> None:
    patch_prv_materials()
    mesh_data = patch_hw_vehicles_brf()
    bake_cargo_truck_diffuse(mesh_data["ykz_veh_cargo_truck"])
    regrade_jdm_diffuse(
        mesh_data["ykz_veh_skyline_r32"],
        "ykz_hw_skyline_r32_gtr_diff.dds",
        body_tint=(88, 96, 110),   # Gun Gray Metallic R32 GT-R
        body_gain=0.72,
        roof_z_win=(0.82, 1.22),
    )
    regrade_jdm_diffuse(
        mesh_data["ykz_veh_silvia_s13"],
        "ykz_hw_silvia_s13_dlux_diff.dds",
        body_tint=(152, 160, 172), # Pearl Silver S13 Coupe
        body_gain=0.80,
        roof_z_win=(0.74, 1.08),
    )


if __name__ == "__main__":
    main()
