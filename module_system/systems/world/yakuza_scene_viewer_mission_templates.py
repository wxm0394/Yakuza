# -*- coding: utf-8 -*-
# Dedicated clean Scene Viewer mission template (ported/enhanced from Meio1493)
from header_common import *
from header_operations import *
from header_mission_templates import *
from header_triggers import *

# 3-row showcase layout for the 16 Phase-3 Japanese dojo & interior props in scn_camp_scene_horse_track
# (prop_id, forward_cm, right_cm) relative to entry point 0
YAKUZA_GEAR_SHOWCASE_PROPS = [
    # Row 1 (6m ahead, small/medium furniture & indoor decor, spaced 3.5m)
    ("spr_ykz_shogun_chess_table", 600, -1225),
    ("spr_ykz_mk_writingdesk",     600,  -875),
    ("spr_ykz_mk_cabinets",        600,  -525),
    ("spr_ykz_mk_taiko_drum",      600,  -175),
    ("spr_ykz_mk_cochin",          600,   175),
    ("spr_ykz_shogun_lamp1",       600,   525),
    ("spr_ykz_j_antiq1",           600,   875),
    ("spr_ykz_j_antiq2",           600,  1225),
    # Row 2 (13m ahead, larger shrine/buddha/scroll/streetlamps/partitions, spaced 5.0m)
    ("spr_ykz_mk_shrine",         1300, -1500),
    ("spr_ykz_buddha",            1300, -1000),
    ("spr_ykz_mk_wallscroll_1",   1300,  -500),
    ("spr_ykz_j_cityfonar1",      1300,     0),
    ("spr_ykz_j_cityfonar2",      1300,   500),
    ("spr_ykz_jcastl_ins7",       1300,  1000),
    ("spr_ykz_jcastl_ins9",       1300,  1500),
    # Row 3 (26m ahead, centered large dojo interior structure)
    ("spr_ykz_gekokujo_interior_dojo.6", 2600, 0),
]

def _build_showcase_ops():
    ops = [
        (store_current_scene, ":cur_scn"),
        (try_begin),
          (eq, ":cur_scn", "scn_camp_scene_horse_track"),
          (entry_point_get_position, pos1, 0),
    ]
    for prop_id, fwd, right in YAKUZA_GEAR_SHOWCASE_PROPS:
        ops += [
            (copy_position, pos2, pos1),
            (position_move_y, pos2, fwd),
            (position_move_x, pos2, right),
            (position_set_z_to_ground_level, pos2),
            (position_rotate_z, pos2, 180),
            (set_spawn_position, pos2),
            (spawn_scene_prop, prop_id),
        ]
    ops += [
          (display_message, "@Spawned 16 Yakuza Gear Japanese dojo & interior props in 3 showcase rows ahead of spawn.", 0x88FFAA),
        (try_end),
    ]
    return ops

scene_viewer_mission_templates = [
  (
    "scene_viewer", 0, -1,
    "Scene Viewer",
    [
      (0, mtef_scene_source|mtef_team_0, af_override_horse, 0, 1, []),
    ],
    [
      (ti_after_mission_start, 0, 0, [],
       [
         (display_message, "@Scene Viewer: Press Tab to return to the scene list (Ctrl+E for Edit Mode).", 0xFFDDAA),
       ] + _build_showcase_ops()),
      (ti_tab_pressed, 0, 0, [],
       [
         (set_trigger_result, 1),
       ]),
      (ti_inventory_key_pressed, 0, 0, [],
       [
         (set_trigger_result, 1),
       ]),
    ]
  ),
]

def modmerge(var_set):
    try:
        var_name_1 = "mission_templates"
        orig = var_set[var_name_1]
        existing = set(m[0] for m in orig)
        for m in scene_viewer_mission_templates:
            if m[0] not in existing:
                orig.append(m)
    except KeyError:
        errstring = "Variable set does not contain expected variable: \"%s\"." % var_name_1
        raise ValueError(errstring)
