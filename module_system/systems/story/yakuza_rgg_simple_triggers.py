# -*- coding: utf-8 -*-
"""RGG-inspired wandering boss spawner & daily cash-bank growth triggers."""
from header_common import *
from header_operations import *
from header_parties import *
from header_terrain_types import *
from module_constants import *

yakuza_rgg_simple_triggers = [
    # Every 6 hours: maintain 2 land-only Mr. Shakedown squads & 1 endgame Amon Clan squad (Renown >= 300 or Level >= 15)
    (6.0, [
        (try_begin),
            (le, "$g_shakedown_bank", 0),
            (assign, "$g_shakedown_bank", 15000),
        (try_end),

        # Count active Mr. Shakedown & Amon Clan parties
        (assign, ":num_shakedown", 0),
        (assign, ":num_amon", 0),
        (try_for_parties, ":p_no"),
            (party_is_active, ":p_no"),
            (party_get_template_id, ":pt_id", ":p_no"),
            (try_begin),
                (eq, ":pt_id", "pt_mr_shakedown"),
                (val_add, ":num_shakedown", 1),
            (else_try),
                (eq, ":pt_id", "pt_amon_clan"),
                (val_add, ":num_amon", 1),
            (try_end),
        (try_end),

        # Spawn Mr. Shakedown up to 2 active on land
        (try_begin),
            (lt, ":num_shakedown", 2),
            (store_random_in_range, ":town_no", "p_town_1", "p_town_22"),
            (set_spawn_radius, 5),
            (spawn_around_party, ":town_no", "pt_mr_shakedown"),
            (assign, ":new_p", reg0),
            (gt, ":new_p", 0),
            (party_is_active, ":new_p"),
            (party_get_current_terrain, ":ter", ":new_p"),
            (try_begin),
                (eq, ":ter", rt_water),
                (party_get_position, pos1, ":town_no"),
                (party_set_position, ":new_p", pos1),
            (try_end),
            (party_set_ai_behavior, ":new_p", ai_bhvr_patrol_party),
            (party_set_ai_object, ":new_p", ":town_no"),
            (party_set_ai_patrol_radius, ":new_p", 25),
        (try_end),

        # Amon Clan cooldown & spawn check
        (try_begin),
            (gt, "$g_amon_cooldown_hours", 0),
            (val_sub, "$g_amon_cooldown_hours", 6),
            (val_max, "$g_amon_cooldown_hours", 0),
        (else_try),
            (eq, ":num_amon", 0),
            (troop_get_slot, ":renown", "trp_player", slot_troop_renown),
            (store_character_level, ":plvl", "trp_player"),
            (this_or_next|ge, ":renown", 300),
            (ge, ":plvl", 15),
            (store_random_in_range, ":town_no", "p_town_1", "p_town_22"),
            (set_spawn_radius, 6),
            (spawn_around_party, ":town_no", "pt_amon_clan"),
            (assign, ":amon_p", reg0),
            (gt, ":amon_p", 0),
            (party_is_active, ":amon_p"),
            (party_get_current_terrain, ":ter", ":amon_p"),
            (try_begin),
                (eq, ":ter", rt_water),
                (party_get_position, pos1, ":town_no"),
                (party_set_position, ":amon_p", pos1),
            (try_end),
            (party_set_ai_behavior, ":amon_p", ai_bhvr_patrol_party),
            (party_set_ai_object, ":amon_p", ":town_no"),
            (party_set_ai_patrol_radius, ":amon_p", 40),
            (str_store_party_name, s1, ":town_no"),
            (display_message, "@AMON CLAN CHALLENGE: Jo Amon and his assassins have been sighted near {s1}, looking for you!", 0xFFFF6666),
        (try_end),
    ]),

    # Every 24 hours: Mr. Shakedown shakes down pedestrians (+1,500 yen/day, cap 80,000)
    (24.0, [
        (try_begin),
            (le, "$g_shakedown_bank", 0),
            (assign, "$g_shakedown_bank", 15000),
        (else_try),
            (lt, "$g_shakedown_bank", 80000),
            (val_add, "$g_shakedown_bank", 1500),
            (val_min, "$g_shakedown_bank", 80000),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_rgg_simple_triggers)
