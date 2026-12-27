# -*- coding: utf-8 -*-
"""1993 Osaka Highway Tactical Chase — Native Warband 1.174 Mounted Vehicle Drivers.

Replaces WSE-only `agent_set_horse` (opcode 3313) by giving rival Kanjozoku pursuit
drivers their vehicle engine mount items (`itm_hw_car_silvia_s13` / `itm_hw_car_hiace_1996`)
directly in native troop inventory with `tf_mounted|tf_guarantee_horse`.
"""
from header_troops import *
from header_skills import *
from header_items import *
from module_troops import *

HIGHWAY_DRIVER_TROOPS = [
    [
        "kanjo_driver_s13",
        "Kanjozoku S13 Driver",
        "Kanjozoku S13 Drivers",
        tf_mounted | tf_guarantee_boots | tf_guarantee_armor | tf_guarantee_horse | tf_guarantee_ranged,
        0,
        0,
        fac_outlaws,
        [itm_hw_car_silvia_s13, itm_glock, itm_bullets, itm_leather_jacket, itm_leather_boots],
        def_attrib | level(16),
        wp(110) | wp_firearm(130),
        knows_riding_6 | knows_ironflesh_3 | knows_athletics_3,
        bandit_face1,
        bandit_face2,
    ],
    [
        "kanjo_driver_hiace",
        "Syndicate HiAce Driver",
        "Syndicate HiAce Drivers",
        tf_mounted | tf_guarantee_boots | tf_guarantee_armor | tf_guarantee_horse | tf_guarantee_ranged,
        0,
        0,
        fac_outlaws,
        [itm_hw_car_hiace_1996, itm_glock, itm_bullets, itm_leather_jacket, itm_leather_boots],
        def_attrib | level(18),
        wp(110) | wp_firearm(135),
        knows_riding_5 | knows_ironflesh_4 | knows_athletics_3,
        bandit_face1,
        bandit_face2,
    ],
]


def modmerge(var_set):
    orig = var_set.get("troops")
    if orig is None:
        return
    existing = {t[0] for t in orig}
    marker_idx = None
    for idx, t in enumerate(orig):
        if t[0] == "troops_end":
            marker_idx = idx
            break
    to_add = [t for t in HIGHWAY_DRIVER_TROOPS if t[0] not in existing]
    if not to_add:
        return
    if marker_idx is not None:
        orig[marker_idx:marker_idx] = to_add
    else:
        orig.extend(to_add)
