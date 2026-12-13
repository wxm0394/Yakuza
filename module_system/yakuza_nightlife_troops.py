# -*- coding: utf-8 -*-
"""1993 Osaka Nightlife ModMerger: modern outfits & names for Club Mama-san & Cabaret Hostesses."""
from header_troops import *

NIGHTLIFE_TROOPS = {
    "brothel_madam": {
        "name": "Club Mama-san",
        "plural": "Club Mama-sans",
        "items": ["itm_hongqun", "itm_yuriko_takagi_high_heels", "itm_white_takagi_gloves"],
    },
    "prostitute": {
        "name": "Cabaret Hostess",
        "plural": "Cabaret Hostesses",
        "items": ["itm_shiminf", "itm_hongqun", "itm_shiminfs", "itm_yuriko_takagi_high_heels", "itm_switchblade"],
    },
    "courtesan": {
        "name": "Tobita VIP Hostess",
        "plural": "Tobita VIP Hostesses",
        "items": ["itm_hongqun", "itm_shiminf", "itm_yuriko_takagi_high_heels", "itm_white_takagi_gloves", "itm_switchblade"],
    },
}


def modmerge(var_set):
    troops = var_set["troops"]
    for idx, tr in enumerate(troops):
        tid = tr[0]
        if tid not in NIGHTLIFE_TROOPS:
            continue
        spec = NIGHTLIFE_TROOPS[tid]
        tr_list = list(tr)
        if not tr_list[1].startswith("{!}"):
            tr_list[1] = spec["name"]
        if not tr_list[2].startswith("{!}"):
            tr_list[2] = spec["plural"]
        tr_list[7] = list(spec["items"])
        troops[idx] = tr_list
