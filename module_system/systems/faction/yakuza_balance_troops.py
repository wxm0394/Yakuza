# -*- coding: utf-8 -*-
"""1993 Osaka Strategic Balance & Custom Battle Commanders ModMerger layer."""
from header_troops import *

# 1. Strategic balance tweaks:
#    - Raise kingdom_3 (Nishinari Kamagasaki Union) troop levels to compensate for removing medieval steppe horses in Autocalc.
#    - Raise kingdom_4 (Osaka Bay Bosozoku) mid-tier firearm ratio (44% -> 67%) for live manual gunfight parity.
#    - Restore Athletics (3-5) on dismounted ex-cavalry lines (K1/K2/K3/K6) so foot combat mobility is parity-balanced.
BALANCE_ATTRIBS = {
    "khergit_skirmisher":           str_10|agi_10|int_6|cha_6|level(12),
    "khergit_horseman":             str_12|agi_12|int_6|cha_6|level(18),
    "khergit_horse_archer":         str_14|agi_14|int_8|cha_6|level(21),
    "khergit_lancer":               str_16|agi_15|int_8|cha_8|level(25),
    "khergit_veteran_horse_archer": str_17|agi_16|int_8|cha_8|level(27),
}

# skl_athletics = 25 -> 4-bit nibble at bit shift 100 in troop skills bitmask
_ATHLETICS_SHIFT = 25 * 4
BALANCE_ATHLETICS = {
    # K1 Osaka Police (ex-Swadian cavalry line)
    "swadian_man_at_arms":          3,
    "swadian_knight":               5,
    # K2 Naniwa-kai (ex-Vaegir cavalry line)
    "vaegir_horseman":              4,
    "vaegir_knight":                5,
    # K3 Nishinari Kamagasaki Union (ex-Khergit line)
    "khergit_tribesman":            2,
    "khergit_skirmisher":           3,
    "khergit_horseman":             4,
    "khergit_horse_archer":         4,
    "khergit_lancer":               5,
    "khergit_veteran_horse_archer": 5,
    # K6 Kobe Port Syndicate (ex-Sarranid cavalry line)
    "sarranid_horseman":            4,
    "sarranid_mamluke":             5,
}

BALANCE_GEAR = {
    "nord_trained_footman": {
        "items": ["itm_blackthug", "itm_anarchy_headband", "itm_crohighbootsblack", "itm_gloves_knuckles", "itm_ironpipe", "itm_machete", "itm_coltpistol", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 105,
    },
    "nord_warrior": {
        "items": ["itm_whitecrohighoutfit", "itm_metal_plate_headband", "itm_crohighbootswhite", "itm_gloves_knuckles", "itm_katana_machete", "itm_sawnoffshotgun", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 120,
    },
    "nord_champion": {
        "items": ["itm_tokko_fuku", "itm_metal_plate_experienced_headband", "itm_mojing2", "itm_crohighbootswhite", "itm_gloves_knuckles", "itm_yakuzakatana", "itm_firemanaxe", "itm_beretta", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 155,
    },
    "nord_veteran_archer": {
        "items": ["itm_tokko_fuku", "itm_urban_camo_headband", "itm_crohighbootsblack", "itm_gloves_black", "itm_combat_knife", "itm_mp5_cqc", "itm_scopedshotgun", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 165,
    },
}

# 2. Overhaul all 11 Custom Battle commanders into 1993 Osaka figures synced with singleplayer sandbox gear
QB_COMMANDERS = {
    "quick_battle_troop_1": {
        "name": "Aniki Kenji (Nishinari)",
        "items": ["itm_bubble_double_suit", "itm_mojing1", "itm_business_shoes", "itm_gloves_black", "itm_yakuzakatana", "itm_coltpistol", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 185,
    },
    "quick_battle_troop_2": {
        "name": "Reiko Kanzaki (Kobe Port)",
        "items": ["itm_hongqun", "itm_yuriko_takagi_high_heels", "itm_white_takagi_gloves", "itm_shikomizue", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 190,
    },
    "quick_battle_troop_3": {
        "name": "Inspector Watanabe (Marubo)",
        "items": ["itm_marubo_trench", "itm_policeleader", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_mp5", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 195,
    },
    "quick_battle_troop_4": {
        "name": "Wakagashira Taniguchi (Naniwa-kai)",
        "items": ["itm_coat_black", "itm_mojing3", "itm_heixue", "itm_gloves_black", "itm_yakuzakatana", "itm_smithandwessonm500", "itm_tompson1928", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 200,
    },
    "quick_battle_troop_5": {
        "name": "Socho Takahashi (Bosozoku)",
        "items": ["itm_tokko_fuku", "itm_metal_plate_experienced_headband", "itm_crohighbootswhite", "itm_gloves_knuckles", "itm_katana_machete", "itm_sawnoffshotgun", "itm_mp5_cqc", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 175,
    },
    "quick_battle_troop_6": {
        "name": "Union Boss Nishimura (Kamagasaki)",
        "items": ["itm_dokajan_jacket", "itm_workmanhelmet", "itm_workboots", "itm_gloves_hobo", "itm_ironpipe", "itm_mossberg930", "itm_browningcynergy", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 180,
    },
    "quick_battle_troop_7": {
        "name": "Director Fujimoto (Kansai Bank)",
        "items": ["itm_armani_fixer_suit", "itm_hirano_glasses", "itm_business_shoes", "itm_white_takagi_gloves", "itm_usp", "itm_ar10_rifle_sniper_scope", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 205,
    },
    "quick_battle_troop_8": {
        "name": "Boss Takeda (Kobe Syndicate)",
        "items": ["itm_coat_gangster", "itm_hat_40s_cool", "itm_heixue2", "itm_gloves_black", "itm_shikomizue", "itm_m16_rifle", "itm_m1911a1", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 200,
    },
    "quick_battle_troop_9": {
        "name": "SAT Captain Sato (Osaka Police)",
        "items": ["itm_police_long_sleeve_blue_knife_vest", "itm_riot_police_helmet", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_combat_knife", "itm_mk12spr", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 210,
    },
    "quick_battle_troop_10": {
        "name": "Mama-san Yuriko (Kitashinchi)",
        "items": ["itm_shiminf", "itm_yuriko_takagi_high_heels", "itm_white_takagi_gloves", "itm_switchblade", "itm_beretta", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 170,
    },
    "quick_battle_troop_11": {
        "name": "Kurogane Chief Collector",
        "items": ["itm_armani_fixer_suit", "itm_mojing2", "itm_business_shoes", "itm_gloves_black", "itm_shoulder_phone", "itm_ak47", "itm_cartridges_10", "itm_cartridges_10"],
        "firearm_wp": 195,
    },
}


def modmerge(var_set):
    troops = var_set["troops"]
    for idx, tr in enumerate(troops):
        tid = tr[0]
        changed = False
        tr_list = list(tr)

        if tid in BALANCE_ATTRIBS:
            tr_list[8] = BALANCE_ATTRIBS[tid]
            changed = True

        if tid in BALANCE_ATHLETICS:
            ath_lvl = BALANCE_ATHLETICS[tid]
            skl_cur = tr_list[10] & ~(0xF << _ATHLETICS_SHIFT)
            tr_list[10] = skl_cur | (ath_lvl << _ATHLETICS_SHIFT)
            changed = True

        if tid in BALANCE_GEAR:
            spec = BALANCE_GEAR[tid]
            tr_list[7] = list(spec["items"])
            if spec.get("has_gun"):
                tr_list[3] = tr_list[3] | tf_guarantee_ranged
            fwp = spec.get("firearm_wp", 0)
            if fwp > 0:
                wp_cur = tr_list[9] & ~((0x3FF) << firearm_bits)
                tr_list[9] = wp_cur | wp_firearm(fwp)
            changed = True

        if tid in QB_COMMANDERS:
            spec = QB_COMMANDERS[tid]
            tr_list[1] = spec["name"]
            tr_list[2] = spec["name"]
            tr_list[7] = list(spec["items"])
            tr_list[3] = (tr_list[3] & ~(tf_mounted | tf_guarantee_horse)) | tf_guarantee_ranged
            wp_cur = tr_list[9] & ~((0x3FF) << firearm_bits)
            tr_list[9] = wp_cur | wp_firearm(spec["firearm_wp"])
            changed = True

        if changed:
            troops[idx] = tr_list
