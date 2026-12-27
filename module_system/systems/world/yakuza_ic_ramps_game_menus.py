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
        (call_script, "script_osaka_party_get_flagship_type", "p_main_party"),
        (assign, ":ship_type", reg0),
        (gt, ":ship_type", 0),
    ],
    "Enter Hanshin Expressway via this IC Ramp (Drive Vehicle).",
    [
        (try_begin),
            (call_script, "script_cf_osaka_crew_fit_in_vehicles", "p_main_party"),
            (party_get_position, pos1, "$current_town"),
            (assign, ":got_water", 0),
            (try_begin),
                (map_get_water_position_around_position, pos2, pos1, 18),
                (assign, ":got_water", 1),
            (else_try),
                (map_get_water_position_around_position, pos2, pos1, 40),
                (assign, ":got_water", 1),
            (try_end),
            (try_begin),
                (eq, ":got_water", 1),
                (assign, "$g_player_icon_state", pis_ship),
                (party_set_flags, "p_main_party", pf_is_ship, 1),
                (party_set_position, "p_main_party", pos2),
                (call_script, "script_osaka_sync_followers_on_highway_transition", 1),
                (try_begin),
                    (gt, "$g_main_ship_party", 0),
                    (party_is_active, "$g_main_ship_party"),
                    (call_script, "script_osaka_sync_flagship_cache", "$g_main_ship_party"),
                    (eq, reg1, 0),
                    (remove_party, "$g_main_ship_party"),
                    (assign, "$g_main_ship_party", 0),
                (try_end),
                (display_message, "@Entered Hanshin Expressway via IC Ramp!", 0xFF88DDFF),
                (change_screen_map),
            (else_try),
                (display_message, "@Expressway ramp access blocked: no navigable highway lane found nearby.", 0xFFFF6644),
            (try_end),
        (else_try),
            (display_message, "@Too many crew and prisoners for your convoy capacity!", 0xFFFF6644),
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
        (call_script, "script_osaka_park_convoy_at_pos", "p_main_party", "$current_town"),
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
