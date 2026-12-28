# -*- coding: utf-8 -*-
"""1993 Osaka Highway Modern Vehicle Audio (ported from Alexander_test)."""
from header_sounds import *

highway_battle_sounds = [
    ("veh_car_loop", sf_priority_10 | sf_vol_9, ["veh_car_loop.ogg"]),
    ("veh_apc_loop", sf_priority_10 | sf_vol_10, ["veh_apc_loop.ogg"]),
    ("veh_explosion", sf_priority_12 | sf_vol_12, ["veh_explosion.wav"]),
    ("veh_crash", sf_priority_12 | sf_vol_12, ["chariot_crash_1.ogg", "chariot_crash_2.ogg"]),
    ("veh_grind", sf_priority_10 | sf_vol_10, ["chariot_grind_1.ogg", "chariot_grind_2.ogg"]),
]


def modmerge(var_set):
    orig = var_set.get("sounds")
    if orig is None:
        return
    existing = {s[0] for s in orig}
    for s in highway_battle_sounds:
        if s[0] not in existing:
            orig.append(s)
            existing.add(s[0])
