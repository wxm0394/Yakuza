# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: Kurogane Hit Squad encounter dialogs."""
from header_common import *
from header_dialogs import *
from header_operations import *
from module_constants import *

yakuza_story_dialogs = [
    [anyone, "start", [
        (eq, "$g_talk_troop_faction", "fac_outlaws"),
        (gt, "$g_encountered_party", 0),
        (eq, "$g_encountered_party_template", "pt_kurogane_hit_squad"),
    ], "Found you, {playername}! Kurogane Finance sends its regards. Your old man's workshop went bust, and now we're collecting your hide in Osaka!", "osaka_hit_squad_meet", []],

    [anyone|plyr, "osaka_hit_squad_meet", [], "Tell Kurogane they can choke on their Toichi ledger -- I'm taking it off your bodies!", "bandit_attack", [
        (assign, "$g_osaka_hit_squad_engaged", 1),
        (store_relation, ":rel", "fac_player_faction", "$g_encountered_party_faction"),
        (val_sub, ":rel", 5),
        (val_max, ":rel", -100),
        (set_relation, "fac_player_faction", "$g_encountered_party_faction", ":rel"),
        (party_ignore_player, "$g_encountered_party", 0),
        (party_set_slot, "$g_encountered_party", slot_party_ignore_player_until, 0),
    ]],

    [anyone|plyr, "osaka_hit_squad_meet", [], "Not today -- draw your irons, boys!", "bandit_attack", [
        (assign, "$g_osaka_hit_squad_engaged", 1),
        (store_relation, ":rel", "fac_player_faction", "$g_encountered_party_faction"),
        (val_sub, ":rel", 5),
        (val_max, ":rel", -100),
        (set_relation, "fac_player_faction", "$g_encountered_party_faction", ":rel"),
        (party_ignore_player, "$g_encountered_party", 0),
        (party_set_slot, "$g_encountered_party", slot_party_ignore_player_until, 0),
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
        raise RuntimeError("yakuza_story_dialogs: anchor dialog 'start' -> 'bandit_meet' not found!")
    dialogs[insert_idx:insert_idx] = yakuza_story_dialogs
