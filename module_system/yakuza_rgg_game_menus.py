# -*- coding: utf-8 -*-
"""RGG-inspired victory/defeat settlement hooks for Mr. Shakedown & Amon Clan."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *

VICTORY_HOOK = [
    (try_begin),
        (eq, "$g_rgg_active_boss_type", 1),
        (assign, "$g_rgg_active_boss_type", 0),
        (try_begin),
            (le, "$g_shakedown_bank", 0),
            (assign, "$g_shakedown_bank", 15000),
        (try_end),
        (assign, ":payout", "$g_shakedown_bank"),
        (try_begin),
            (gt, "$g_shakedown_stolen_from_player", 0),
            (val_mul, ":payout", 3),
            (val_div, ":payout", 2),
        (try_end),
        (val_max, ":payout", 15000),
        (troop_add_gold, "trp_player", ":payout"),
        (call_script, "script_change_troop_renown", "trp_player", 20),
        (add_xp_to_troop, 1500, "trp_player"),
        (assign, reg1, ":payout"),
        (assign, "$g_shakedown_bank", 15000),
        (assign, "$g_shakedown_stolen_from_player", 0),
        (display_message, "@MR. SHAKEDOWN DEFEATED! You seized {reg1} yen in cash, +20 Renown, +1,500 XP!", 0xFFFFDD44),
    (else_try),
        (eq, "$g_rgg_active_boss_type", 2),
        (assign, "$g_rgg_active_boss_type", 0),
        (troop_add_gold, "trp_player", 50000),
        (call_script, "script_change_troop_renown", "trp_player", 50),
        (add_xp_to_troop, 5000, "trp_player"),
        (troop_add_item, "trp_player", "itm_mojing3", 0),
        (troop_add_item, "trp_player", "itm_yakuzakatana", 0),
        (assign, "$g_amon_cooldown_hours", 168),
        (display_message, "@AMON CLAN DEFEATED! You claimed 50,000 yen, +50 Renown, +5,000 XP, and Jo Amon's Shades & Katana!", 0xFFFFDD44),
    (try_end),
]

DEFEAT_HOOK = [
    (try_begin),
        (eq, "$g_rgg_active_boss_type", 1),
        (assign, "$g_rgg_active_boss_type", 0),
        (store_troop_gold, ":pgold", "trp_player"),
        (store_mul, ":cut", ":pgold", 40),
        (val_div, ":cut", 100),
        (try_begin),
            (gt, ":cut", 0),
            (troop_remove_gold, "trp_player", ":cut"),
            (val_add, "$g_shakedown_bank", ":cut"),
            (val_add, "$g_shakedown_stolen_from_player", ":cut"),
        (try_end),
        (assign, reg1, ":cut"),
        (assign, reg2, "$g_shakedown_bank"),
        (display_message, "@MR. SHAKEDOWN ROBBED YOU! Lost {reg1} yen (40 percent). He now carries {reg2} yen -- defeat him later for 1.5x payback!", 0xFFFF4444),
    (else_try),
        (eq, "$g_rgg_active_boss_type", 2),
        (assign, "$g_rgg_active_boss_type", 0),
        (display_message, "@AMON CLAN: Jo Amon walks away untouched. Train harder before facing the Amon Clan again.", 0xFFFF6666),
    (try_end),
]


def modmerge(var_set):
    menus = var_set["game_menus"]
    for idx, m in enumerate(menus):
        if m[0] == "total_victory":
            ops = list(m[4]) + VICTORY_HOOK
            menus[idx] = (m[0], m[1], m[2], m[3], ops, m[5])
        elif m[0] == "total_defeat":
            ops = list(m[4]) + DEFEAT_HOOK
            menus[idx] = (m[0], m[1], m[2], m[3], ops, m[5])
