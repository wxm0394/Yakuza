# -*- coding: utf-8 -*-
"""Yakuza Gear Pack (Phase 3): 16 Japanese interior/dojo scene props from review/yakuza-gear-pack."""

yakuza_gear_scene_props = [
    ('ykz_mk_wallscroll_1', 0, 'mk_arena_wallscroll_1', '0', []),
    ('ykz_mk_shrine', 0, 'mk_arena_shrine', 'bo_mk_arena_shrine', []),
    ('ykz_mk_taiko_drum', 0, 'mk_arena_taikodrum', 'bo_mk_arena_taikodrum', []),
    ('ykz_mk_cochin', 0, 'mk_arena_chochin', '0', []),
    ('ykz_mk_writingdesk', 0, 'mk_arena_writingdesk', 'bo_mk_arena_writingdesk', []),
    ('ykz_mk_cabinets', 0, 'mk_arena_backroomcabinets', 'bo_mk_arena_backroomcabinets', []),
    ('ykz_gekokujo_interior_dojo.6', 0, 'gekokujo_interior_dojo.6', '0', []),
    ('ykz_shogun_chess_table', 0, 'chess_table', 'bo_chess_table', []),
    ('ykz_jcastl_ins7', 0, 'jcastl_ins7.1', '0', []),
    ('ykz_jcastl_ins9', 0, 'jcastl_ins9', 'bo_jcastl_ins9', []),
    ('ykz_shogun_lamp1', 0, 'shogun_lamp1', 'bo_shogun_lamp1', []),
    ('ykz_j_antiq1', 0, 'j_antiq1', 'bo_j_antiq1', []),
    ('ykz_j_antiq2', 0, 'j_antiq2', 'bo_j_antiq2', []),
    ('ykz_j_cityfonar1', 0, 'j_cityfonar1', '0', []),
    ('ykz_j_cityfonar2', 0, 'j_cityfonar2', '0', []),
    ('ykz_buddha', 0, 'buddha', 'bo_buddha', []),
]

def modmerge_scene_props(orig_scene_props):
    existing = set(x[0] for x in orig_scene_props)
    for sp in yakuza_gear_scene_props:
        if sp[0] not in existing:
            orig_scene_props.append(sp)

def modmerge(var_set):
    try:
        orig_sp = var_set["scene_props"]
        modmerge_scene_props(orig_sp)
    except KeyError:
        pass
