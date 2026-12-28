# -*- coding: utf-8 -*-
"""Batch 2 Procedural 1990s Osaka Architectural Props (36 props, zero triggers)."""
from header_scene_props import sokf_moveable

yakuza_batch2_scene_props = [
    ('b2o_neon_01', sokf_moveable, 'b2o_neon_01', 'bo_b2o_neon_01', []),
    ('b2o_neon_02', sokf_moveable, 'b2o_neon_02', 'bo_b2o_neon_02', []),
    ('b2o_neon_03', sokf_moveable, 'b2o_neon_03', 'bo_b2o_neon_03', []),
    ('b2o_neon_04', sokf_moveable, 'b2o_neon_04', 'bo_b2o_neon_04', []),
    ('b2o_neon_05', sokf_moveable, 'b2o_neon_05', 'bo_b2o_neon_05', []),
    ('b2o_neon_06', sokf_moveable, 'b2o_neon_06', 'bo_b2o_neon_06', []),
    ('b2o_neon_07', sokf_moveable, 'b2o_neon_07', 'bo_b2o_neon_07', []),
    ('b2o_neon_08', sokf_moveable, 'b2o_neon_08', 'bo_b2o_neon_08', []),
    ('b2o_neon_09', sokf_moveable, 'b2o_neon_09', 'bo_b2o_neon_09', []),
    ('b2o_neon_10', sokf_moveable, 'b2o_neon_10', 'bo_b2o_neon_10', []),
    ('b2o_neon_11', sokf_moveable, 'b2o_neon_11', 'bo_b2o_neon_11', []),
    ('b2o_neon_12', sokf_moveable, 'b2o_neon_12', 'bo_b2o_neon_12', []),
    ('b2o_neon_13', sokf_moveable, 'b2o_neon_13', 'bo_b2o_neon_13', []),
    ('b2o_neon_14', sokf_moveable, 'b2o_neon_14', 'bo_b2o_neon_14', []),
    ('b2o_neon_15', sokf_moveable, 'b2o_neon_15', 'bo_b2o_neon_15', []),
    ('b2o_neon_16', sokf_moveable, 'b2o_neon_16', 'bo_b2o_neon_16', []),
    ('b2o_arcade_straight_10m', 0, 'b2o_arcade_straight_10m', 'bo_b2o_arcade_straight_10m', []),
    ('b2o_arcade_straight_20m', 0, 'b2o_arcade_straight_20m', 'bo_b2o_arcade_straight_20m', []),
    ('b2o_arcade_cross', 0, 'b2o_arcade_cross', 'bo_b2o_arcade_cross', []),
    ('b2o_arcade_gate', 0, 'b2o_arcade_gate', 'bo_b2o_arcade_gate', []),
    ('b2o_vending_red', 0, 'b2o_vending_red', 'bo_b2o_vending_red', []),
    ('b2o_vending_blue', 0, 'b2o_vending_blue', 'bo_b2o_vending_blue', []),
    ('b2o_vending_white', 0, 'b2o_vending_white', 'bo_b2o_vending_white', []),
    ('b2o_ntt_phone_booth', 0, 'b2o_ntt_phone_booth', 'bo_b2o_ntt_phone_booth', []),
    ('b2o_utility_pole', sokf_moveable, 'b2o_utility_pole', 'bo_b2o_utility_pole', []),
    ('b2o_powerlines_20m', 0, 'b2o_powerlines_20m', '0', []),
    ('b2o_koban', sokf_moveable, 'b2o_koban', 'bo_b2o_koban', []),
    ('b2o_konbini_front', sokf_moveable, 'b2o_konbini_front', 'bo_b2o_konbini_front', []),
    ('b2o_noren_red', 0, 'b2o_noren_red', '0', []),
    ('b2o_noren_navy', 0, 'b2o_noren_navy', '0', []),
    ('b2o_danchi_a', sokf_moveable, 'b2o_danchi_a', 'bo_b2o_danchi_a', []),
    ('b2o_danchi_b', sokf_moveable, 'b2o_danchi_b', 'bo_b2o_danchi_b', []),
    ('b2o_danchi_c', sokf_moveable, 'b2o_danchi_c', 'bo_b2o_danchi_c', []),
    ('b2o_hanshin_viaduct_20m', 0, 'b2o_hanshin_viaduct_20m', 'bo_b2o_hanshin_viaduct_20m', []),
    ('b2o_hanshin_ramp_20m', 0, 'b2o_hanshin_ramp_20m', 'bo_b2o_hanshin_ramp_20m', []),
    ('b2o_tsutenkaku_tower', sokf_moveable, 'b2o_tsutenkaku_tower', 'bo_b2o_tsutenkaku_tower', []),
]

def modmerge(var_set):
    orig = var_set.get("scene_props")
    if orig is None:
        return
    existing = set(x[0] for x in orig)
    for sp in yakuza_batch2_scene_props:
        if sp[0] not in existing:
            orig.append(sp)
            existing.add(sp[0])
