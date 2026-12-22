# -*- coding: utf-8 -*-
"""Batch 3 + Batch 4 Siege Belfry Safety Hook: clear slot_center_siege_with_belfry
for castles whose exteriors were rebound to modern 1990s Kansai scenes."""
from header_common import *
from header_operations import *
from module_constants import *

BATCH34_CLEAR_BELFRY_OPS = [
    (party_set_slot, "p_castle_7", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_8", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_9", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_11", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_13", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_21", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_25", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_34", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_38", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_40", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_41", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_42", slot_center_siege_with_belfry, 0),
    (party_set_slot, "p_castle_43", slot_center_siege_with_belfry, 0),
]


def modmerge(var_set):
    scripts = var_set.get("scripts")
    if scripts is None or not BATCH34_CLEAR_BELFRY_OPS:
        return
    for idx, sc in enumerate(scripts):
        if sc[0] == "game_start":
            body = list(sc[1])
            body.extend(BATCH34_CLEAR_BELFRY_OPS)
            scripts[idx] = (sc[0], body)
            break
