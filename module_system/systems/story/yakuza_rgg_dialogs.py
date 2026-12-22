# -*- coding: utf-8 -*-
"""RGG-inspired encounter dialogs for Mr. Shakedown & Amon Clan."""
from header_common import *
from header_dialogs import *
from header_operations import *
from module_constants import *

yakuza_rgg_dialogs = [
    # --- Mr. Shakedown ---
    [anyone, "start", [
        (eq, "$g_talk_troop_faction", "fac_outlaws"),
        (gt, "$g_encountered_party", 0),
        (eq, "$g_encountered_party_template", "pt_mr_shakedown"),
        (try_begin),
            (le, "$g_shakedown_bank", 0),
            (assign, "$g_shakedown_bank", 15000),
        (try_end),
        (assign, reg1, "$g_shakedown_bank"),
        (store_troop_gold, ":pgold", "trp_player"),
        (store_mul, ":cut", ":pgold", 40),
        (val_div, ":cut", 100),
        (assign, reg2, ":cut"),
    ], "Hey pal, stop right there! I'm carrying {reg1} yen in cash right now. Hand over 40 percent of your wallet ({reg2} yen) and walk away -- or fight me and try to take every yen I've got!", "rgg_shakedown_meet", []],

    [anyone|plyr, "rgg_shakedown_meet", [], "Bring it on! I'm taking every yen in your pockets!", "bandit_attack", [
        (assign, "$g_rgg_active_boss_type", 1),
        (party_ignore_player, "$g_encountered_party", 0),
        (party_set_slot, "$g_encountered_party", slot_party_ignore_player_until, 0),
    ]],

    [anyone|plyr, "rgg_shakedown_meet", [
        (store_troop_gold, ":pgold", "trp_player"),
        (ge, ":pgold", 100),
    ], "Fine, take the 40 percent ({reg2} yen) and get lost.", "close_window", [
        (store_troop_gold, ":pgold", "trp_player"),
        (store_mul, ":cut", ":pgold", 40),
        (val_div, ":cut", 100),
        (troop_remove_gold, "trp_player", ":cut"),
        (val_add, "$g_shakedown_bank", ":cut"),
        (val_add, "$g_shakedown_stolen_from_player", ":cut"),
        (assign, reg1, ":cut"),
        (assign, reg2, "$g_shakedown_bank"),
        (display_message, "@MR. SHAKEDOWN: You paid {reg1} yen to walk away. He now carries {reg2} yen -- beat him later to win back 1.5x!", 0xFFFFAA44),
        (party_ignore_player, "$g_encountered_party", 48),
        (assign, "$g_leave_encounter", 1),
    ]],

    # --- Amon Clan ---
    [anyone, "start", [
        (eq, "$g_talk_troop_faction", "fac_outlaws"),
        (gt, "$g_encountered_party", 0),
        (eq, "$g_encountered_party_template", "pt_amon_clan"),
    ], "I am Jo Amon of the Amon Clan. Word across Osaka says you're the strongest fighter on the streets. Survive our ambush and 50,000 yen plus the Amon trophy is yours.", "rgg_amon_meet", []],

    [anyone|plyr, "rgg_amon_meet", [], "I accept the Amon Clan's challenge! Draw your weapons!", "bandit_attack", [
        (assign, "$g_rgg_active_boss_type", 2),
        (party_ignore_player, "$g_encountered_party", 0),
        (party_set_slot, "$g_encountered_party", slot_party_ignore_player_until, 0),
    ]],

    [anyone|plyr, "rgg_amon_meet", [], "Not now. We'll settle this another day.", "close_window", [
        (display_message, "@AMON CLAN: Jo Amon scoffs and vanishes into the alley. Come back when you're ready.", 0xFFCCCCFF),
        (party_ignore_player, "$g_encountered_party", 24),
        (assign, "$g_leave_encounter", 1),
    ]],
]


def modmerge(var_set):
    dialogs = var_set["dialogs"]
    insert_idx = None
    for idx, d in enumerate(dialogs):
        if len(d) >= 5 and d[1] == "start" and d[4] == "bandit_meet":
            insert_idx = idx
            break
    if insert_idx is None:
        raise RuntimeError("yakuza_rgg_dialogs: anchor dialog 'start' -> 'bandit_meet' not found!")
    dialogs[insert_idx:insert_idx] = yakuza_rgg_dialogs
