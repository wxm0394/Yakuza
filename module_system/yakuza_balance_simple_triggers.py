# -*- coding: utf-8 -*-
"""1993 Osaka Diplomacy Balance: authentic post-bubble starting faction relations (prevents Swadian 4-front dogpile)."""
from header_common import *
from header_operations import *
from module_constants import *

yakuza_balance_simple_triggers = [
    # One-time initialization of 1993 Osaka geopolitical starting relations
    (0.1, [
        (eq, "$g_osaka_diplomacy_init", 0),
        (assign, "$g_osaka_diplomacy_init", 1),
        # Police (kingdom_1) & Kansai Urban Bank (kingdom_5) cooperate on foreclosures & order (+18)
        (set_relation, "fac_kingdom_1", "fac_kingdom_5", 18),
        # Police crackdown on Designated Yakuza (kingdom_2), Kobe Smugglers (kingdom_6), and Bosozoku (kingdom_4)
        (set_relation, "fac_kingdom_1", "fac_kingdom_2", -20),
        (set_relation, "fac_kingdom_1", "fac_kingdom_6", -20),
        (set_relation, "fac_kingdom_1", "fac_kingdom_4", -15),
        # Nishinari Kamagasaki Union (kingdom_3) fiercely opposes predatory Bank Liquidators (kingdom_5)
        (set_relation, "fac_kingdom_3", "fac_kingdom_5", -25),
        # Osaka vs Kobe syndicate turf rivalry
        (set_relation, "fac_kingdom_2", "fac_kingdom_6", -12),
        # Yakuza recruits from Bosozoku youth; Kamagasaki day-laborers share street ties with Bosozoku
        (set_relation, "fac_kingdom_2", "fac_kingdom_4", 10),
        (set_relation, "fac_kingdom_3", "fac_kingdom_4", 8),
    ]),
]


def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_balance_simple_triggers)
