# -*- coding: utf-8 -*-
"""Yakuza 1993 Osaka ModMerger: Full 6-faction (54 troops) modern gear overhaul using GoG + HOTD + GF + RVR assets."""
from header_troops import *

# Each entry:
#   items: list of verified itm_* IDs (clothing/armor, headgear, boots/pants, gloves, melee, firearm, ammo)
#   has_gun: bool -> sets tf_guarantee_ranged
#   firearm_wp: int -> sets firearm proficiency (bits 60..69)
#   strip_horse: bool -> clears tf_mounted and tf_guarantee_horse so street factions don't ride medieval steppe horses
OVERHAUL_TROOPS = {
    # =========================================================================
    # KINGDOM 1: Osaka Prefectural Police (Marubo / 大阪府警・暴力团对策课)
    # =========================================================================
    "swadian_recruit": {
        "items": ["itm_police_officer_blue_short_shirt", "itm_blue_police_hat", "itm_pants_police", "itm_workboots", "itm_policebaton"],
        "has_gun": False, "firearm_wp": 45, "strip_horse": True,
    },
    "swadian_militia": {
        "items": ["itm_police_officer_blue_long_shirt", "itm_blue_police_hat", "itm_pants_police", "itm_workboots", "itm_batton_cop", "itm_policebaton"],
        "has_gun": False, "firearm_wp": 65, "strip_horse": True,
    },
    "swadian_footman": {
        "items": ["itm_police_officer_white_long_shirt", "itm_white_police_hat", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_policebaton", "itm_smithandwesson", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 95, "strip_horse": True,
    },
    "swadian_infantry": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 125, "strip_horse": True,
    },
    "swadian_sergeant": {
        "items": ["itm_marubo_trench", "itm_policeleader", "itm_business_shoes", "itm_white_takagi_gloves", "itm_policebaton", "itm_glock", "itm_mp5_cqc", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 155, "strip_horse": True,
    },
    "swadian_skirmisher": {
        "items": ["itm_police_officer_with_jacket", "itm_white_police_hat", "itm_pants_police", "itm_workboots", "itm_policebaton", "itm_smithandwesson", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 105, "strip_horse": True,
    },
    "swadian_crossbowman": {
        "items": ["itm_police_short_sleeve_blue_knife_vest", "itm_blue_police_hat", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_glock", "itm_mp5", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 135, "strip_horse": True,
    },
    "swadian_sharpshooter": {
        "items": ["itm_police_long_sleeve_blue_knife_vest", "itm_riot_police_helmet", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_police_riot_shield", "itm_policebaton", "itm_mossberg930", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 145, "strip_horse": True,
    },
    "swadian_man_at_arms": {
        "items": ["itm_police_long_sleeve_white_knife_vest", "itm_hat_police", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_batton_cop", "itm_sigsauer", "itm_mp5_cqc", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 145, "strip_horse": True,
    },
    "swadian_knight": {
        "items": ["itm_police_long_sleeve_blue_knife_vest", "itm_riot_police_helmet", "itm_pants_police", "itm_workboots", "itm_gloves_black", "itm_combat_knife", "itm_mp5", "itm_mk12spr", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 175, "strip_horse": True,
    },

    # =========================================================================
    # KINGDOM 2: Naniwa-kai (Designated Yakuza / 浪速会・指定暴力团)
    # =========================================================================
    "vaegir_recruit": {
        "items": ["itm_vshirtbluejeans", "itm_workboots", "itm_baseballbat", "itm_2x4"],
        "has_gun": False, "firearm_wp": 40, "strip_horse": True,
    },
    "vaegir_footman": {
        "items": ["itm_suitb", "itm_business_shoes", "itm_baseballbat_1", "itm_switchblade", "itm_knuckles"],
        "has_gun": False, "firearm_wp": 60, "strip_horse": True,
    },
    "vaegir_skirmisher": {
        "items": ["itm_wenshen1", "itm_blackthugshoes", "itm_switchblade", "itm_combat_knife", "itm_xpearsethrowingknife"],
        "has_gun": False, "firearm_wp": 75, "strip_horse": True,
    },
    "vaegir_archer": {
        "items": ["itm_wenshen2", "itm_blackthugshoes", "itm_baseballbat_2", "itm_buckie_bottle", "itm_buckie_bottle", "itm_coltpistol", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 100, "strip_horse": True,
    },
    "vaegir_marksman": {
        "items": ["itm_suita", "itm_mojing1", "itm_business_shoes", "itm_switchblade", "itm_m1911", "itm_coltpistol", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 135, "strip_horse": True,
    },
    "vaegir_veteran": {
        "items": ["itm_bubble_double_suit", "itm_mojing2", "itm_business_shoes", "itm_gloves_black", "itm_baseballbat_3", "itm_ironpipe", "itm_sawnoffshotgun", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 115, "strip_horse": True,
    },
    "vaegir_infantry": {
        "items": ["itm_bubble_double_suit", "itm_hirano_glasses", "itm_business_shoes", "itm_gloves_black", "itm_shikomizue", "itm_yakuzakatana", "itm_usp", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 125, "strip_horse": True,
    },
    "vaegir_guard": {
        "items": ["itm_coat_black", "itm_xifu1", "itm_pants_black", "itm_gloves_black", "itm_yakuzakatana", "itm_saekos_sword", "itm_shikomizue"],
        "has_gun": False, "firearm_wp": 90, "strip_horse": True,
    },
    "vaegir_horseman": {
        "items": ["itm_xifu2", "itm_mojing3", "itm_heixue", "itm_gloves_black", "itm_combat_knife", "itm_m1911a1", "itm_ak47", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 165, "strip_horse": True,
    },
    "vaegir_knight": {
        "items": ["itm_bubble_double_suit", "itm_coat_gangster", "itm_mojing1", "itm_pants_black", "itm_gloves_black", "itm_yakuzakatana", "itm_smithandwessonm500", "itm_tompson1928", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 185, "strip_horse": True,
    },

    # =========================================================================
    # KINGDOM 3: Nishinari Kamagasaki Union (西成・釜崎自警团)
    # =========================================================================
    "khergit_tribesman": {
        "items": ["itm_dokajan_jacket", "itm_workmanhelmet", "itm_workboots", "itm_2x4", "itm_pipe"],
        "has_gun": False, "firearm_wp": 45, "strip_horse": True,
    },
    "khergit_skirmisher": {
        "items": ["itm_worker_jacket", "itm_woolyhat1", "itm_jeans_03", "itm_fingerlesswoolygloves", "itm_monkeywrench", "itm_nail_gun", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 95, "strip_horse": True,
    },
    "khergit_horseman": {
        "items": ["itm_blue_jacket", "itm_blackthugcap", "itm_jeans_01", "itm_gloves_hobo", "itm_ironpipe", "itm_nail_gun_with_wooden_stock", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 115, "strip_horse": True,
    },
    "khergit_horse_archer": {
        "items": ["itm_hoodedthug", "itm_woolyhat2", "itm_bandagedworkboots", "itm_fingerlesswoolygloves", "itm_thudpipe", "itm_sawnoffshotgun", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 130, "strip_horse": True,
    },
    "khergit_veteran_horse_archer": {
        "items": ["itm_dokajan_jacket", "itm_jacket_gray", "itm_bkheadband", "itm_jeans_04", "itm_gloves_hobo", "itm_modern_hand_axe", "itm_mossberg930", "itm_browningcynergy", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 155, "strip_horse": True,
    },
    "khergit_lancer": {
        "items": ["itm_dokajan_jacket", "itm_workmanhelmet", "itm_workboots", "itm_gloves_knuckles", "itm_ironpipe", "itm_firemanaxe", "itm_sawnoffshotgun", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 120, "strip_horse": True,
    },

    # =========================================================================
    # KINGDOM 4: Osaka Bay Heisei Bosozoku (大阪湾・平成暴走族联合)
    # =========================================================================
    "nord_recruit": {
        "items": ["itm_maleschooluniform", "itm_blackthugshoes", "itm_baseballbat", "itm_pipe"],
        "has_gun": False, "firearm_wp": 40, "strip_horse": True,
    },
    "nord_footman": {
        "items": ["itm_maleschooluniform_grey", "itm_bkheadband", "itm_crohighbootsblack", "itm_knuckles", "itm_baseballbat_4", "itm_switchblade"],
        "has_gun": False, "firearm_wp": 55, "strip_horse": True,
    },
    "nord_trained_footman": {
        "items": ["itm_blackthug", "itm_anarchy_headband", "itm_crohighbootsblack", "itm_gloves_knuckles", "itm_ironpipe", "itm_machete"],
        "has_gun": False, "firearm_wp": 70, "strip_horse": True,
    },
    "nord_warrior": {
        "items": ["itm_whitecrohighoutfit", "itm_metal_plate_headband", "itm_crohighbootswhite", "itm_gloves_knuckles", "itm_katana_machete", "itm_baseballbat_5"],
        "has_gun": False, "firearm_wp": 85, "strip_horse": True,
    },
    "nord_veteran": {
        "items": ["itm_tokko_fuku", "itm_oda_nobunaga_headband", "itm_crohighbootsblack", "itm_gloves_knuckles", "itm_katana_machete", "itm_emerson_tomahawk_cqc", "itm_sawnoffshotgun", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 110, "strip_horse": True,
    },
    "nord_champion": {
        "items": ["itm_tokko_fuku", "itm_metal_plate_experienced_headband", "itm_mojing2", "itm_crohighbootswhite", "itm_gloves_knuckles", "itm_yakuzakatana", "itm_firemanaxe", "itm_beretta", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 135, "strip_horse": True,
    },
    "nord_huntsman": {
        "items": ["itm_hoodedprotester", "itm_redcamocap", "itm_blackthugshoes", "itm_machete", "itm_xpearsethrowingknife", "itm_spanner"],
        "has_gun": False, "firearm_wp": 75, "strip_horse": True,
    },
    "nord_archer": {
        "items": ["itm_protesterleader", "itm_corraider_headband", "itm_blackthugshoes", "itm_combat_knife", "itm_nail_gun", "itm_beretta", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 115, "strip_horse": True,
    },
    "nord_veteran_archer": {
        "items": ["itm_tokko_fuku", "itm_urban_camo_headband", "itm_crohighbootsblack", "itm_gloves_black", "itm_combat_knife", "itm_mp5_cqc", "itm_scopedshotgun", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 145, "strip_horse": True,
    },

    # =========================================================================
    # KINGDOM 5: Kansai Urban Bank & Recovery (关西都市银行・债权回收团)
    # =========================================================================
    "rhodok_tribesman": {
        "items": ["itm_vest_a", "itm_business_shoes", "itm_shoulder_phone", "itm_jinggun"],
        "has_gun": False, "firearm_wp": 50, "strip_horse": True,
    },
    "rhodok_spearman": {
        "items": ["itm_sack_coat_a", "itm_shoes_a", "itm_gloves_black", "itm_policebaton", "itm_police_riot_shield"],
        "has_gun": False, "firearm_wp": 70, "strip_horse": True,
    },
    "rhodok_trained_spearman": {
        "items": ["itm_armani_fixer_suit", "itm_mojing1", "itm_business_shoes", "itm_gloves_black", "itm_shoulder_phone", "itm_policebaton", "itm_combat_knife"],
        "has_gun": False, "firearm_wp": 90, "strip_horse": True,
    },
    "rhodok_veteran_spearman": {
        "items": ["itm_business_suit_a", "itm_hirano_glasses", "itm_business_shoes", "itm_gloves_black", "itm_police_riot_shield", "itm_jinggun", "itm_sigsauer", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 120, "strip_horse": True,
    },
    "rhodok_sergeant": {
        "items": ["itm_armani_fixer_suit", "itm_coat_gray", "itm_mojing3", "itm_pants_black", "itm_white_takagi_gloves", "itm_switchblade", "itm_usp", "itm_mp5", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 155, "strip_horse": True,
    },
    "rhodok_crossbowman": {
        "items": ["itm_vest_b", "itm_shoes_b", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 120, "strip_horse": True,
    },
    "rhodok_trained_crossbowman": {
        "items": ["itm_business_suit_b", "itm_mr_shido_glasses", "itm_business_shoes", "itm_gloves_black", "itm_combat_knife", "itm_mp5", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 140, "strip_horse": True,
    },
    "rhodok_veteran_crossbowman": {
        "items": ["itm_frock_coat_a", "itm_hat_40s", "itm_business_shoes", "itm_gloves_black", "itm_switchblade", "itm_m16_rifle", "itm_ar10_rifle", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 160, "strip_horse": True,
    },
    "rhodok_sharpshooter": {
        "items": ["itm_armani_fixer_suit", "itm_coat_black", "itm_mojing1", "itm_pants_black", "itm_gloves_black", "itm_usp", "itm_ar10_rifle_sniper_scope", "itm_mk12spr", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 185, "strip_horse": True,
    },

    # =========================================================================
    # KINGDOM 6: Kobe Port Syndicate (神户港走私集团)
    # =========================================================================
    "sarranid_recruit": {
        "items": ["itm_shirt_dirty_01", "itm_jeans_01", "itm_2x4", "itm_pipe"],
        "has_gun": False, "firearm_wp": 45, "strip_horse": True,
    },
    "sarranid_footman": {
        "items": ["itm_yifu1", "itm_shoes_a", "itm_baseballbat_6", "itm_bowie_knife"],
        "has_gun": False, "firearm_wp": 65, "strip_horse": True,
    },
    "sarranid_veteran_footman": {
        "items": ["itm_yifu2", "itm_hat_english_gray", "itm_heixue", "itm_knuckles_italy", "itm_chinese_axe_gang_hatchet", "itm_cutlass_machete"],
        "has_gun": False, "firearm_wp": 85, "strip_horse": True,
    },
    "sarranid_infantry": {
        "items": ["itm_coat_gangster", "itm_hat_40s_cool", "itm_pants_black", "itm_gloves_black", "itm_shikomizue", "itm_m1911a1", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 125, "strip_horse": True,
    },
    "sarranid_guard": {
        "items": ["itm_c1", "itm_riot_police_helmet", "itm_heixue2", "itm_gloves_black", "itm_shikomizue", "itm_mossberg930", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 145, "strip_horse": True,
    },
    "sarranid_skirmisher": {
        "items": ["itm_yifu3", "itm_hat_english_gray_mask_red", "itm_shoes_a", "itm_ghurka_knife", "itm_coltpistol", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 115, "strip_horse": True,
    },
    "sarranid_archer": {
        "items": ["itm_coat_black", "itm_mojing2", "itm_pants_black", "itm_gloves_black", "itm_beretta", "itm_tompson1928s", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 140, "strip_horse": True,
    },
    "sarranid_master_archer": {
        "items": ["itm_jujishou", "itm_hat_40s_mask", "itm_heixue2", "itm_gloves_black", "itm_m16_rifle_basic_scope", "itm_ak47", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 170, "strip_horse": True,
    },
    "sarranid_horseman": {
        "items": ["itm_yifu4", "itm_balaclava", "itm_heixue", "itm_gloves_black", "itm_shikomizue", "itm_tompson1928", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 145, "strip_horse": True,
    },
    "sarranid_mamluke": {
        "items": ["itm_armani_fixer_suit", "itm_coat_gangster", "itm_hat_40s_cool", "itm_pants_black", "itm_gloves_black", "itm_yakuzakatana", "itm_m16_rifle", "itm_smithandwessonm500", "itm_cartridges_10", "itm_cartridges_10"],
        "has_gun": True, "firearm_wp": 180, "strip_horse": True,
    },
    "kingdom_1_lord": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 220,
    },
    "knight_1_1": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_2": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_3": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_4": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_5": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_6": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_7": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_8": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_9": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_10": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_11": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_12": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_13": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_14": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_15": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_16": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_17": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_18": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_19": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_20": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_21": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_22": {
        "items": ["itm_marubo_trench", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_23": {
        "items": ["itm_marubo_trench", "itm_ykz_suit_jacket_new", "itm_blue_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_glock", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
    "knight_1_24": {
        "items": ["itm_coat_gray", "itm_police_investigation_uniform", "itm_white_police_hat", "itm_business_shoes", "itm_gloves_black", "itm_policebaton", "itm_sigsauer", "itm_cartridges_10", "itm_cartridges_10"],
        "strip_horse": True,
        "has_gun": True,
        "firearm_wp": 180,
    },
}


def modmerge(var_set):
    troops = var_set["troops"]
    for idx, tr in enumerate(troops):
        tid = tr[0]
        if tid not in OVERHAUL_TROOPS:
            continue
        spec = OVERHAUL_TROOPS[tid]
        tr_list = list(tr)
        tr_list[7] = list(spec["items"])
        flags = tr_list[3]
        if spec.get("strip_horse"):
            flags = flags & ~(tf_mounted | tf_guarantee_horse)
        if spec.get("has_gun"):
            flags = flags | tf_guarantee_ranged
        else:
            flags = flags & ~tf_guarantee_ranged
        tr_list[3] = flags
        fwp = spec.get("firearm_wp", 0)
        if fwp > 0:
            wp_cur = tr_list[9]
            wp_cur = wp_cur & ~((0x3FF) << firearm_bits)
            tr_list[9] = wp_cur | wp_firearm(fwp)
        troops[idx] = tr_list
