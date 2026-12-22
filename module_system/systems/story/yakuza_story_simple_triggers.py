# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: 4-step progression simple triggers."""
from header_common import *
from header_operations import *
from header_parties import *
from header_terrain_types import *
from module_constants import *

yakuza_story_simple_triggers = [
    # Step 0 -> Trigger 1993 Osaka Bubble Crash Opening Event on first map tick
    (0.5, [
        (eq, "$g_osaka_story_stage", 0),
        (jump_to_menu, "mnu_osaka_1993_opening"),
    ]),

    # Step 1 -> Step 2 progression & Stage 2 hit squad persistence (capped at 3 respawns) every 1 hour
    (1.0, [
        (try_begin),
            # Stage 1: Recruit at least 8 street hands (party_get_num_companions includes player, so >= 9)
            # Only spawn land hit squad when player is NOT driving on the expressway (rt_water)
            (eq, "$g_osaka_story_stage", 1),
            (party_get_num_companions, ":num_men", "p_main_party"),
            (ge, ":num_men", 9),
            (party_get_current_terrain, ":cur_terrain", "p_main_party"),
            (neq, ":cur_terrain", rt_water),
            (set_spawn_radius, 8),
            (spawn_around_party, "p_main_party", "pt_kurogane_hit_squad"),
            (assign, ":hit_squad", reg0),
            (gt, ":hit_squad", 0),
            (party_is_active, ":hit_squad"),
            (assign, "$g_osaka_story_stage", 2),
            (assign, "$g_osaka_hit_squad_party", ":hit_squad"),
            (assign, "$g_osaka_hit_squad_respawns", 0),
            (complete_quest, "qst_osaka_recruit_crew"),
            (add_xp_to_troop, 800, "trp_player"),
            (troop_add_gold, "trp_player", 1000),
            (party_set_ai_behavior, "$g_osaka_hit_squad_party", ai_bhvr_attack_party),
            (party_set_ai_object, "$g_osaka_hit_squad_party", "p_main_party"),
            (setup_quest_text, "qst_osaka_hit_squad"),
            (start_quest, "qst_osaka_hit_squad"),
            (display_message, "@OSAKA 1993: Crew assembled! (+800 XP, +1,000 yen). ALERT: Kurogane Finance Hit Squad has spotted you on the road!", 0xFFFF5555),
        (else_try),
            # Stage 2: Keep hit squad hunting player.
            # Victory & ledger drop are handled strictly in total_victory (yakuza_story_game_menus.py).
            # If the hit squad disappears via a third party, respawn up to 3 times on land; after 3 respawns, advance with ledger so it never loops infinitely.
            (eq, "$g_osaka_story_stage", 2),
            (try_begin),
                (gt, "$g_osaka_hit_squad_party", 0),
                (party_is_active, "$g_osaka_hit_squad_party"),
                (party_get_template_id, ":hit_tpl", "$g_osaka_hit_squad_party"),
                (eq, ":hit_tpl", "pt_kurogane_hit_squad"),
                (party_set_ai_behavior, "$g_osaka_hit_squad_party", ai_bhvr_attack_party),
                (party_set_ai_object, "$g_osaka_hit_squad_party", "p_main_party"),
            (else_try),
                (lt, "$g_osaka_hit_squad_respawns", 3),
                (party_get_current_terrain, ":cur_terrain", "p_main_party"),
                (neq, ":cur_terrain", rt_water),
                (set_spawn_radius, 10),
                (spawn_around_party, "p_main_party", "pt_kurogane_hit_squad"),
                (assign, ":hit_squad", reg0),
                (gt, ":hit_squad", 0),
                (party_is_active, ":hit_squad"),
                (assign, "$g_osaka_hit_squad_party", ":hit_squad"),
                (val_add, "$g_osaka_hit_squad_respawns", 1),
                (assign, reg1, "$g_osaka_hit_squad_respawns"),
                (party_set_ai_behavior, "$g_osaka_hit_squad_party", ai_bhvr_attack_party),
                (party_set_ai_object, "$g_osaka_hit_squad_party", "p_main_party"),
                (display_message, "@OSAKA 1993: Kurogane Finance dispatched replacement Hit Squad #{reg1}/3 carrying the Toichi Ledger!", 0xFFFF6666),
            (else_try),
                (ge, "$g_osaka_hit_squad_respawns", 3),
                (assign, "$g_osaka_story_stage", 3),
                (assign, "$g_osaka_hit_squad_party", 0),
                (try_begin),
                    (neg|player_has_item, "itm_kurogane_ledger"),
                    (troop_add_item, "trp_player", "itm_kurogane_ledger", 0),
                (try_end),
                (complete_quest, "qst_osaka_hit_squad"),
                (setup_quest_text, "qst_osaka_report_aniki"),
                (start_quest, "qst_osaka_report_aniki"),
                (display_message, "@OSAKA 1993: Kurogane's hit squads were repeatedly wiped out on the streets -- Aniki Kenji's informant slipped you the Toichi Ledger! Enter any town to meet him.", 0xFF66FF66),
            (try_end),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_story_simple_triggers)
