# -*- coding: utf-8 -*-
"""1993 Osaka Diplomacy ModMerger: Japanize & modernize Diplomacy staff (Treasurer, Security Chief, Foreign Affairs, Courier, Spotter, Recruiter)."""
from header_troops import *

DPLMC_STAFF = {
    "dplmc_chamberlain": {
        "name": "Kaikei-bucho Kurokawa (Treasurer)",
        "plural": "Kaikei-bucho Kurokawa",
        "items": ["itm_armani_fixer_suit", "itm_hirano_glasses", "itm_business_shoes", "itm_shoulder_phone"],
        "firearm_wp": 80,
    },
    "dplmc_constable": {
        "name": "Wakagashira-hosa Harada (Security)",
        "plural": "Wakagashira-hosa Harada",
        "items": ["itm_bubble_double_suit", "itm_mojing1", "itm_business_shoes", "itm_gloves_black", "itm_yakuzakatana", "itm_sigsauer", "itm_cartridges_10"],
        "firearm_wp": 150,
    },
    "dplmc_chancellor": {
        "name": "Shogai-bucho Arai (Foreign Affairs)",
        "plural": "Shogai-bucho Arai",
        "items": ["itm_business_suit_a", "itm_coat_gray", "itm_mr_shido_glasses", "itm_business_shoes", "itm_glock", "itm_cartridges_10"],
        "firearm_wp": 120,
    },
    "dplmc_messenger": {
        "name": "Syndicate Courier",
        "plural": "Syndicate Couriers",
        "items": ["itm_suitb", "itm_business_shoes", "itm_coltpistol", "itm_cartridges_10"],
        "firearm_wp": 100,
    },
    "dplmc_scout": {
        "name": "Street Spotter",
        "plural": "Street Spotters",
        "items": ["itm_hoodedthug", "itm_workboots", "itm_switchblade", "itm_glock", "itm_cartridges_10"],
        "firearm_wp": 115,
    },
    "dplmc_recruiter": {
        "name": "Turf Recruiter",
        "plural": "Turf Recruiters",
        "items": ["itm_dokajan_jacket", "itm_workboots", "itm_baseballbat", "itm_coltpistol", "itm_cartridges_10"],
        "firearm_wp": 95,
    },
}


def modmerge(var_set):
    troops = var_set["troops"]
    for idx, tr in enumerate(troops):
        tid = tr[0]
        if tid not in DPLMC_STAFF:
            continue
        spec = DPLMC_STAFF[tid]
        tr_list = list(tr)
        tr_list[1] = spec["name"]
        tr_list[2] = spec["plural"]
        tr_list[7] = list(spec["items"])
        tr_list[3] = tr_list[3] & ~(tf_mounted | tf_guarantee_horse)
        fwp = spec.get("firearm_wp", 0)
        if fwp > 0:
            wp_cur = tr_list[9] & ~((0x3FF) << firearm_bits)
            tr_list[9] = wp_cur | wp_firearm(fwp)
        troops[idx] = tr_list
