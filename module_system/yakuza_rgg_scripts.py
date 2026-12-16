# -*- coding: utf-8 -*-
"""Initialize RGG wandering boss globals & 1993 Osaka one-hegemon diplomatic tensions."""
from header_common import *
from header_operations import *
from module_constants import *

RGG_INIT_OPS = [
    (assign, "$g_shakedown_bank", 15000),
    (assign, "$g_shakedown_stolen_from_player", 0),
    (assign, "$g_amon_cooldown_hours", 0),
    (assign, "$g_rgg_active_boss_type", 0),
    # 1993 Post-Bubble Kansai diplomatic baseline (Anti-Boryokudan Law & bad-debt friction vs K2 hegemon)
    (call_script, "script_set_player_relation_with_faction", "fac_kingdom_1", 0),
    (set_relation, "fac_kingdom_1", "fac_kingdom_2", -30),
    (set_relation, "fac_kingdom_5", "fac_kingdom_2", -20),
    (set_relation, "fac_kingdom_3", "fac_kingdom_2", -15),
]


def modmerge(var_set):
    scripts = var_set["scripts"]
    for idx, sc in enumerate(scripts):
        if sc[0] == "game_start":
            body = list(sc[1])
            body.extend(RGG_INIT_OPS)
            scripts[idx] = (sc[0], body)
            break
