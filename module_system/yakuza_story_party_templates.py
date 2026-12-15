# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: Kurogane Finance Hit Squad party template."""
from header_common import *
from header_parties import *
from ID_map_icons import *

yakuza_story_party_templates = [
    ("kurogane_hit_squad", "Kurogane Finance Hit Squad", icon_axeman|carries_goods(3), 0, "fac_outlaws", bandit_personality, [
        ("trp_rhodok_tribesman", 3, 4),   # 银行催收员 (T1)
        ("trp_vaegir_skirmisher", 2, 3),  # 暗巷混混 (T2)
        ("trp_vaegir_footman", 1, 2),     # 浪速会若众 (T2)
        ("trp_rhodok_spearman", 1, 1),    # 抵押物扣押保安 (T2)
    ]),
]


def modmerge(var_set):
    orig = var_set["party_templates"]
    existing = set(pt[0] for pt in orig)
    for pt in yakuza_story_party_templates:
        if pt[0] not in existing:
            orig.append(pt)
