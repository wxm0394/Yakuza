# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: Kurogane Finance Hit Squad party template."""
from header_common import *
from header_parties import *
from ID_map_icons import *

yakuza_story_party_templates = [
    ("kurogane_hit_squad", "Kurogane Finance Hit Squad", icon_axeman|carries_goods(3), 0, "fac_outlaws", bandit_personality, [
        ("trp_vaegir_footman", 4, 6),
        ("trp_vaegir_veteran", 3, 4),
        ("trp_rhodok_trained_spearman", 3, 4),
        ("trp_vaegir_marksman", 2, 3),
    ]),
]


def modmerge(var_set):
    orig = var_set["party_templates"]
    existing = set(pt[0] for pt in orig)
    for pt in yakuza_story_party_templates:
        if pt[0] not in existing:
            orig.append(pt)
