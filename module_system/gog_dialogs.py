# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: Yami-kin debt collector encounter dialogs."""
from header_common import *
from header_dialogs import *
from header_operations import *
from module_constants import *

yamikin_dialogs = [
    [anyone, "start", [
        (eq, "$g_encountered_party_template", "pt_yamikin_collectors"),
        (assign, reg1, "$g_yamikin_debt"),
    ], "Oi, {playername}! Think you can dodge {reg1} yen of Toichi debt in Osaka? Pay up right now, or we're taking it out of your hide!", "yamikin_collector_meet", []],

    [anyone|plyr, "yamikin_collector_meet", [
        (gt, "$g_yamikin_debt", 0),
        (store_troop_gold, ":gold", "trp_player"),
        (ge, ":gold", "$g_yamikin_debt"),
        (assign, reg1, "$g_yamikin_debt"),
    ], "Here's your {reg1} yen in full. Tear up the note and get out of my sight.", "yamikin_collector_paid", [
        (troop_remove_gold, "trp_player", "$g_yamikin_debt"),
        (assign, "$g_yamikin_debt", 0),
        (assign, "$g_yamikin_days_elapsed", 0),
        (assign, "$g_yamikin_overdue", 0),
        (assign, "$g_yamikin_collector_party", 0),
        (remove_party, "$g_encountered_party"),
        (assign, "$g_leave_encounter", 1),
    ]],

    [anyone, "yamikin_collector_paid", [], "Smart move. Clean slate -- come back to the office next time you're short on cash.", "close_window", []],

    [anyone|plyr, "yamikin_collector_meet", [
        (gt, "$g_yamikin_debt", 500),
        (store_troop_gold, ":gold", "trp_player"),
        (ge, ":gold", 500),
    ], "Take 500 yen to cover interest and give me ten more days!", "yamikin_collector_stall", [
        (troop_remove_gold, "trp_player", 500),
        (val_sub, "$g_yamikin_debt", 500),
        (assign, "$g_yamikin_days_elapsed", 0),
        (assign, "$g_yamikin_overdue", 0),
        (assign, "$g_yamikin_collector_party", 0),
        (remove_party, "$g_encountered_party"),
        (assign, "$g_leave_encounter", 1),
    ]],

    [anyone, "yamikin_collector_stall", [], "Ten days, not a minute more. Don't make us trace your pager again.", "close_window", []],

    [anyone|plyr, "yamikin_collector_meet", [], "Try and collect it yourselves, you loan-shark dogs!", "bandit_attack", [
        (store_relation, ":rel", "fac_player_faction", "$g_encountered_party_faction"),
        (val_sub, ":rel", 3),
        (val_max, ":rel", -100),
        (set_relation, "fac_player_faction", "$g_encountered_party_faction", ":rel"),
        (party_ignore_player, "$g_encountered_party", 0),
        (party_set_slot, "$g_encountered_party", slot_party_ignore_player_until, 0),
    ]],
]

def modmerge(var_set):
    dialogs = var_set["dialogs"]
    # Insert before generic bandit start dialogs so pt_yamikin_collectors matches first
    insert_idx = 0
    for idx, d in enumerate(dialogs):
        if len(d) >= 5 and d[1] == "start" and d[4] == "bandit_meet":
            insert_idx = idx
            break
    dialogs[insert_idx:insert_idx] = yamikin_dialogs
