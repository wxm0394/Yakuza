#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Safely patch Windows-only shaders in Resource/yakuza_prv_materials.brf for Linux OpenGL Warband 1.174.

Uses exact length-prefixed binary replacement (per warband-linux-shader-fix SOP) so BRF
string chunks stay 100% valid with zero heap corruption.
"""
import pathlib
import struct

MOD_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET_BRF = MOD_DIR / "Resource" / "yakuza_prv_materials.brf"

SHADER_MAP = {
    "interior_shader": "standart_shader_nobump_nospec",
    "specular_shader_noskin_nobump_high": "specular_shader",
}


def replace_brf_string_safely(data: bytes, old_str: str, new_str: str):
    old_b = old_str.encode("ascii")
    new_b = new_str.encode("ascii")
    old_pat = struct.pack("<I", len(old_b)) + old_b
    new_pat = struct.pack("<I", len(new_b)) + new_b
    count = data.count(old_pat)
    if count:
        data = data.replace(old_pat, new_pat)
    return data, count


def main():
    assert TARGET_BRF.is_file(), f"Missing {TARGET_BRF}"
    raw = TARGET_BRF.read_bytes()
    total = 0
    for old_s, new_s in SHADER_MAP.items():
        raw, cnt = replace_brf_string_safely(raw, old_s, new_s)
        total += cnt
        print(f"[ShaderFix] {old_s} -> {new_s}: {cnt} replacement(s)")
    if total > 0:
        bak = TARGET_BRF.with_suffix(".brf.bak_shader")
        if not bak.exists():
            bak.write_bytes(TARGET_BRF.read_bytes())
        TARGET_BRF.write_bytes(raw)
        print(f"[OK] Patched {TARGET_BRF.name} ({total} total shader replacements)")
    else:
        print(f"[OK] {TARGET_BRF.name} already clean (0 Windows-only shaders left)")


if __name__ == "__main__":
    main()
