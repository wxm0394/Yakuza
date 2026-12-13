# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: Yami-kin Debt Collectors party template."""
from header_common import *
from header_parties import *
from ID_map_icons import *

party_templates = [
    ("yamikin_collectors", "Yami-kin Debt Collectors", icon_axeman|carries_goods(2), 0, "fac_outlaws", bandit_personality, [
        ("trp_rhodok_trained_spearman", 4, 8),
        ("trp_vaegir_veteran", 3, 6),
        ("trp_rhodok_trained_crossbowman", 2, 4),
    ]),
]

def modmerge(var_set):
    orig = var_set["party_templates"]
    existing = set(pt[0] for pt in orig)
    for pt in party_templates:
        if pt[0] not in existing:
            orig.append(pt)
