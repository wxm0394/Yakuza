# -*- coding: utf-8 -*-
"""RGG-inspired wandering boss troops: Mr. Shakedown (カツアゲ君) & Amon Clan (亜門一族)."""
from header_common import *
from header_items import *
from header_troops import *
from header_skills import *
from ID_factions import *
from ID_items import *

# Minimal valid East Asian face codes copied from module_troops.py
_face_shakedown_1 = 0x0000000c0000300536db6db6db6db6db00000000001db6db0000000000000000
_face_shakedown_2 = 0x0000000f0000410736db6db6db6db6db00000000001db6db0000000000000000
_face_amon_1      = 0x000000040000200336db6db6db6db6db00000000001db6db0000000000000000
_face_amon_2      = 0x000000080000310436db6db6db6db6db00000000001db6db0000000000000000

yakuza_rgg_troops = [
  # Mr. Shakedown (街头勒索哥 / カツアゲ君): pure melee tank powerhouse
  ["mr_shakedown", "Mr. Shakedown", "Mr. Shakedowns",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_outlaws,
   [itm_coat_gangster, itm_bubble_double_suit, itm_mojing1, itm_pants_black, itm_gloves_knuckles, itm_ironpipe, itm_yakuzakatana],
   str_24|agi_16|int_8|cha_10|level(32),
   wp_one_handed(240)|wp_two_handed(240)|wp_polearm(200)|wp_firearm(80),
   knows_ironflesh_8|knows_power_strike_8|knows_athletics_6|knows_shield_4,
   _face_shakedown_1, _face_shakedown_2],

  ["shakedown_enforcer", "Shakedown Enforcer", "Shakedown Enforcers",
   tf_guarantee_boots|tf_guarantee_armor, 0, 0, fac_outlaws,
   [itm_suitb, itm_business_shoes, itm_gloves_knuckles, itm_baseballbat_3, itm_switchblade],
   str_14|agi_12|int_6|cha_6|level(20),
   wp_one_handed(150)|wp_two_handed(150)|wp_firearm(70),
   knows_ironflesh_4|knows_power_strike_4|knows_athletics_4,
   _face_shakedown_1, _face_shakedown_2],

  # Jo Amon (亚门丈) & Amon Clan Assassins (亚门一族): endgame superboss squad
  ["amon_jo", "Jo Amon", "Jo Amon",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves|tf_guarantee_ranged, 0, 0, fac_outlaws,
   [itm_coat_black, itm_armani_fixer_suit, itm_mojing3, itm_pants_black, itm_gloves_black, itm_yakuzakatana, itm_smithandwessonm500, itm_tompson1928, itm_cartridges_10, itm_cartridges_10],
   str_28|agi_24|int_14|cha_12|level(42),
   wp_one_handed(280)|wp_two_handed(280)|wp_firearm(240),
   knows_ironflesh_9|knows_power_strike_9|knows_athletics_7|knows_shield_6,
   _face_amon_1, _face_amon_2],

  ["amon_assassin", "Amon Clan Assassin", "Amon Clan Assassins",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves|tf_guarantee_ranged, 0, 0, fac_outlaws,
   [itm_armani_fixer_suit, itm_coat_black, itm_mojing2, itm_pants_black, itm_gloves_black, itm_shikomizue, itm_mp5, itm_usp, itm_cartridges_10, itm_cartridges_10],
   str_20|agi_20|int_10|cha_8|level(34),
   wp_one_handed(220)|wp_two_handed(220)|wp_firearm(210),
   knows_ironflesh_6|knows_power_strike_6|knows_athletics_6|knows_shield_4,
   _face_amon_1, _face_amon_2],

  # Underground Arena (赛之河原 / 苍天堀地下斗技场) - strictly melee/cold-weapon fighters
  ["arena_brawler", "Underground Brawler", "Underground Brawlers",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_outlaws,
   [itm_wenshen1, itm_blackthugshoes, itm_gloves_knuckles, itm_baseballbat_3, itm_ironpipe],
   str_14|agi_12|int_6|cha_6|level(18),
   wp_one_handed(150)|wp_two_handed(150)|wp_polearm(130),
   knows_ironflesh_4|knows_power_strike_4|knows_athletics_4,
   _face_shakedown_1, _face_shakedown_2],

  ["arena_enforcer", "Underground Blade Enforcer", "Underground Blade Enforcers",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_outlaws,
   [itm_wenshen2, itm_tokko_fuku, itm_crohighbootsblack, itm_gloves_knuckles, itm_katana_machete, itm_emerson_tomahawk_cqc, itm_yakuzakatana],
   str_18|agi_16|int_8|cha_6|level(26),
   wp_one_handed(200)|wp_two_handed(200)|wp_polearm(160),
   knows_ironflesh_6|knows_power_strike_6|knows_athletics_5,
   _face_shakedown_1, _face_shakedown_2],

  ["arena_champion", "Kijima the Pit Tiger", "Kijima the Pit Tiger",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves, 0, 0, fac_outlaws,
   [itm_wenshen2, itm_mojing1, itm_crohighbootswhite, itm_gloves_knuckles, itm_yakuzakatana, itm_firemanaxe],
   str_24|agi_20|int_10|cha_10|level(36),
   wp_one_handed(260)|wp_two_handed(260)|wp_polearm(220),
   knows_ironflesh_8|knows_power_strike_8|knows_athletics_7|knows_shield_4,
   _face_shakedown_1, _face_shakedown_2],

  ["arena_bodyguard", "Pit Champion Bodyguard", "Pit Champion Bodyguards",
   tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_gloves|tf_guarantee_ranged, 0, 0, fac_commoners,
   [itm_armani_fixer_suit, itm_coat_black, itm_mojing2, itm_pants_black, itm_gloves_knuckles, itm_yakuzakatana, itm_shikomizue, itm_usp, itm_cartridges_10],
   str_22|agi_18|int_10|cha_8|level(32),
   wp_one_handed(230)|wp_two_handed(230)|wp_firearm(170),
   knows_ironflesh_7|knows_power_strike_7|knows_athletics_6|knows_shield_4,
   _face_amon_1, _face_amon_2],
]


def modmerge(var_set):
    orig = var_set["troops"]
    existing = set(t[0] for t in orig)
    for t in yakuza_rgg_troops:
        if t[0] not in existing:
            orig.append(t)
