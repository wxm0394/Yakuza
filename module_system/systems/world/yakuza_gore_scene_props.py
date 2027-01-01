# -*- coding: utf-8 -*-
"""Yakuza Gore & Decapitation — China Seven Kingdoms-Style Dynamic Flying Head Props.

Appended strictly at the tail of `scene_props` (preserving `spr_physics_head` index
for full save-game compatibility). Each prop uses a multi-mesh flying head with:
  - Main bloody head mesh (`yakusa_decap_head_m` / `yakusa_decap_head_f`)
  - Seamless anatomical cross-section cap submesh (`.1` with carotids, trachea & cervical vertebra)
  - 4-tier LODs (`.lod1`..`.lod4` & `.lod1.1`..`.lod4.1`)
  - Closed manifold collision shell (`bo_yakusa_decap_head`)
  - `ti_on_init_scene_prop` physics launch (mass/friction, random spin omega, upward+lateral impulse)
"""
from header_common import *
from header_operations import *
from header_scene_props import *
from header_triggers import *


def _make_flying_head_init_triggers(z_impulse_max):
    return [
        (ti_on_init_scene_prop, [
            (store_trigger_param_1, ":inst"),
            (scene_prop_set_prune_time, ":inst", 60),
            (set_fixed_point_multiplier, 100),

            # Mass (10.0) & friction (0.80) — matches C7K dynamic flying head physics
            (position_set_x, pos0, 1000),
            (position_set_y, pos0, 80),
            (position_set_z, pos0, 0),
            (prop_instance_dynamics_set_properties, ":inst", pos0),

            # Tumbling 3-axis angular velocity (rad/s * 100)
            (store_random_in_range, ":rnd", -2000, 2000),
            (position_set_x, pos0, ":rnd"),
            (store_random_in_range, ":rnd", -2000, 2000),
            (position_set_y, pos0, ":rnd"),
            (store_random_in_range, ":rnd", -2000, 2000),
            (position_set_z, pos0, ":rnd"),
            (prop_instance_dynamics_set_omega, ":inst", pos0),

            # Upward + lateral launch impulse so severed head arcs off the shoulders
            (store_random_in_range, ":rnd", -1800, 1800),
            (position_set_x, pos0, ":rnd"),
            (store_random_in_range, ":rnd", -1800, 1800),
            (position_set_y, pos0, ":rnd"),
            (store_random_in_range, ":rnd", 150, z_impulse_max),
            (position_set_z, pos0, ":rnd"),
            (prop_instance_dynamics_apply_impulse, ":inst", pos0),
        ]),
    ]


YAKUZA_GORE_SCENE_PROPS = [
    (
        "yakuza_head_dynamic_male",
        sokf_moveable | sokf_dynamic_physics,
        "yakusa_decap_head_m",
        "bo_yakusa_decap_head",
        _make_flying_head_init_triggers(950),
    ),
    (
        "yakuza_head_dynamic_female",
        sokf_moveable | sokf_dynamic_physics,
        "yakusa_decap_head_f",
        "bo_yakusa_decap_head",
        _make_flying_head_init_triggers(800),
    ),
]


def modmerge(var_set):
    orig = var_set.get("scene_props")
    if orig is None:
        return
    existing = {sp[0] for sp in orig}
    for sp in YAKUZA_GORE_SCENE_PROPS:
        if sp[0] not in existing:
            orig.append(sp)
            existing.add(sp[0])
