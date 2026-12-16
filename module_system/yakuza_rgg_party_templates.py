# -*- coding: utf-8 -*-
"""RGG-inspired wandering boss party templates: Mr. Shakedown & Amon Clan."""
from header_common import *
from header_parties import *
from ID_map_icons import *

yakuza_rgg_party_templates = [
    ("mr_shakedown", "Mr. Shakedown", icon_axeman|carries_goods(5), 0, "fac_outlaws", bandit_personality, [
        ("trp_mr_shakedown", 1, 1),
        ("trp_shakedown_enforcer", 1, 2),
    ]),
    ("amon_clan", "Amon Clan", icon_axeman|carries_goods(8), 0, "fac_outlaws", bandit_personality, [
        ("trp_amon_jo", 1, 1),
        ("trp_amon_assassin", 5, 7),
    ]),
]


def modmerge(var_set):
    orig = var_set["party_templates"]
    existing = set(pt[0] for pt in orig)
    for pt in yakuza_rgg_party_templates:
        if pt[0] not in existing:
            orig.append(pt)
