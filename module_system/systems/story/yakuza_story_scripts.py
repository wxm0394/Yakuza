# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: shared finale completion script."""
from header_common import *
from header_operations import *
from module_constants import *

yakuza_story_scripts = [
    # script_osaka_finish_story
    # Input: arg1 = faction_no, arg2 = weapon_item, arg3 = ammo_item (0 if none), arg4 = armor_item
    ("osaka_finish_story", [
        (store_script_param, ":faction_no", 1),
        (store_script_param, ":weapon_item", 2),
        (store_script_param, ":ammo_item", 3),
        (store_script_param, ":armor_item", 4),

        (assign, "$g_osaka_story_stage", 4),
        (assign, "$g_yamikin_debt", 0),
        (assign, "$g_yamikin_days_elapsed", 0),
        (assign, "$g_yamikin_overdue", 0),

        # Burn the seized Toichi debt ledger
        (try_begin),
            (player_has_item, "itm_kurogane_ledger"),
            (troop_remove_item, "trp_player", "itm_kurogane_ledger"),
        (try_end),

        (troop_add_gold, "trp_player", 5000),
        (troop_add_item, "trp_player", ":weapon_item", 0),
        (try_begin),
            (gt, ":ammo_item", 0),
            (troop_add_item, "trp_player", ":ammo_item", 0),
        (try_end),
        (troop_add_item, "trp_player", ":armor_item", 0),

        (call_script, "script_change_player_relation_with_faction", ":faction_no", 10),
        (call_script, "script_change_troop_renown", "trp_player", 15),
        (complete_quest, "qst_osaka_report_aniki"),
        (complete_quest, "qst_osaka_bubble_trouble"),

        (str_store_faction_name, s1, ":faction_no"),
        (str_store_item_name, s2, ":weapon_item"),
        (str_store_item_name, s3, ":armor_item"),
        (display_message, "@STORYLINE COMPLETE: Yami-kin debt cleared! +5,000 yen, +15 Renown, {s2}, {s3}, +10 {s1} relation.", 0xFF66FF66),
    ]),
]


def modmerge(var_set):
    scripts = var_set["scripts"]
    existing = set(s[0] for s in scripts)
    for sc in yakuza_story_scripts:
        if sc[0] not in existing:
            scripts.append(sc)
