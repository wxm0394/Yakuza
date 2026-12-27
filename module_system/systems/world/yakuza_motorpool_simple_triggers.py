# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Motorpool Simple Triggers (Phase 1).

Triggers the one-time legacy save migration (`slot_party_ship_type -> veh_1`)
shortly after loading any existing save or starting a new game.
"""
from header_common import *
from header_operations import *
from header_terrain_types import *
from module_constants import *

simple_triggers = [
    (0.1, [
        (eq, "$g_osaka_motorpool_migrated", 0),
        (call_script, "script_osaka_migrate_legacy_vehicle"),
        (call_script, "script_osaka_refresh_town_dealerships"),
    ]),
    # Weekly dealership dynamic stock refresh (VC script_give_ships_to_towns parity)
    (168.0, [
        (call_script, "script_osaka_refresh_town_dealerships"),
    ]),
    # Periodic expressway driving wear (every 12 game hours on rt_water)
    (12.0, [
        (eq, "$g_player_icon_state", pis_ship),
        (party_get_current_terrain, ":ter", "p_main_party"),
        (eq, ":ter", rt_water),
        (call_script, "script_osaka_apply_convoy_wear", "p_main_party", 2),
        (try_begin),
            (gt, reg0, 0),
            (lt, reg1, 50),
            (display_message, "@Motorpool wear alert: convoy condition {reg1}%. Repair at Underground Garage.", 0xFFFFAA44),
        (try_end),
    ]),
]


def modmerge(var_set):
    try:
        orig_triggers = var_set["simple_triggers"]
        orig_triggers.extend(simple_triggers)
    except KeyError:
        pass
