# -*- coding: utf-8 -*-
"""1993 Osaka Expressway IC Ramps: Village ramp entry/exit menu options."""
from header_common import *
from header_game_menus import *
from header_operations import *
from header_parties import *
from module_constants import *

village_ic_enter_option = (
    "village_ic_enter_expressway",
    [
        (party_slot_eq, "$current_town", slot_party_is_ic_ramp, 1),
        (neq, "$g_player_icon_state", pis_ship),
        (party_get_slot, ":ship_type", "p_main_party", slot_party_ship_type),
        (gt, ":ship_type", 0),
    ],
    "Enter Hanshin Expressway via this IC Ramp (Drive Vehicle).",
    [
        (party_get_position, pos1, "$current_town"),
        (assign, ":got_water", 0),
        (try_begin),
            (map_get_water_position_around_position, pos2, pos1, 18),
            (assign, ":got_water", 1),
        (else_try),
            (map_get_water_position_around_position, pos2, pos1, 35),
            (assign, ":got_water", 1),
        (try_end),
        (try_begin),
            (eq, ":got_water", 1),
            (assign, "$g_player_icon_state", pis_ship),
            (party_set_flags, "p_main_party", pf_is_ship, 1),
            (party_set_position, "p_main_party", pos2),
            (try_begin),
                (gt, "$g_main_ship_party", 0),
                (party_is_active, "$g_main_ship_party"),
                (remove_party, "$g_main_ship_party"),
                (assign, "$g_main_ship_party", 0),
            (try_end),
            (display_message, "@Entered Hanshin Expressway via IC Ramp!", 0xFF88DDFF),
            (change_screen_map),
        (else_try),
            (display_message, "@Expressway ramp access blocked: no navigable highway lane found nearby.", 0xFFFF6644),
        (try_end),
    ],
)

village_ic_exit_option = (
    "village_ic_exit_expressway",
    [
        (party_slot_eq, "$current_town", slot_party_is_ic_ramp, 1),
        (eq, "$g_player_icon_state", pis_ship),
    ],
    "Exit Hanshin Expressway & park at this IC Ramp.",
    [
        (party_get_position, pos1, "p_main_party"),
        (party_get_position, pos0, "$current_town"),
        (assign, "$g_player_icon_state", pis_normal),
        (party_set_flags, "p_main_party", pf_is_ship, 0),
        (party_set_position, "p_main_party", pos0),
        (party_get_slot, ":ship_type", "p_main_party", slot_party_ship_type),
        (try_begin),
            (gt, "$g_main_ship_party", 0),
            (party_is_active, "$g_main_ship_party"),
            (party_set_position, "$g_main_ship_party", pos1),
        (else_try),
            (set_spawn_radius, 0),
            (spawn_around_party, "p_main_party", "pt_none"),
            (assign, "$g_main_ship_party", reg0),
            (party_set_flags, "$g_main_ship_party", pf_is_static|pf_always_visible|pf_hide_defenders|pf_is_ship, 1),
            (party_set_position, "$g_main_ship_party", pos1),
            (str_store_troop_name, s1, "trp_player"),
            (party_set_slot, "$g_main_ship_party", slot_party_ship_type, ":ship_type"),
            (party_set_name, "$g_main_ship_party", "@{s1}'s Vehicle"),
            (party_set_icon, "$g_main_ship_party", "icon_ship"),
            (party_set_slot, "$g_main_ship_party", slot_party_type, spt_ship),
        (try_end),
        (display_message, "@Exited Hanshin Expressway at IC Ramp. Vehicle parked at ramp shoulder.", 0xFF66FF66),
        (change_screen_map),
    ],
)

def modmerge(var_set):
    game_menus = var_set["game_menus"]
    for idx, m in enumerate(game_menus):
        if m[0] == "village":
            opts = list(m[5])
            if not any(o[0] == "village_ic_enter_expressway" for o in opts):
                # Insert right before village_leave so no passage indices are ever disturbed
                ins_pos = len(opts)
                for oi, o in enumerate(opts):
                    if o[0] == "village_leave":
                        ins_pos = oi
                        break
                opts.insert(ins_pos, village_ic_exit_option)
                opts.insert(ins_pos, village_ic_enter_option)
                game_menus[idx] = (m[0], m[1], m[2], m[3], m[4], opts)
            break
