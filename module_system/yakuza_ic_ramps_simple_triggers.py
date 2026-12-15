# -*- coding: utf-8 -*-
"""1993 Osaka Expressway: Viking-style 3-stage AI Highway Ramp State Machine."""
from header_common import *
from header_operations import *
from header_parties import *
from header_terrain_types import *
from module_constants import *

yakuza_ic_ramps_simple_triggers = [
    # One-time initialization (works on both new games and existing saves)
    (0.1, [
        (eq, "$g_osaka_ic_ramps_initialized", 0),
        (call_script, "script_osaka_init_ic_ramps"),
    ]),

    # Viking-style 3-stage Expressway State Machine for AI Caravans & Lords (every 1.0 hour)
    (1.0, [
        (eq, "$g_osaka_ic_ramps_initialized", 1),
        (try_for_parties, ":party_no"),
            (gt, ":party_no", 0),
            (neq, ":party_no", "p_main_party"),
            (party_is_active, ":party_no"),
            (neg|party_is_in_any_town, ":party_no"),
            (party_get_battle_opponent, ":opp", ":party_no"),
            (lt, ":opp", 0),
            (party_get_slot, ":ptype", ":party_no", slot_party_type),
            (this_or_next|eq, ":ptype", spt_kingdom_caravan),
            (eq, ":ptype", spt_kingdom_hero_party),

            (party_get_slot, ":hw_state", ":party_no", slot_party_hw_state),
            (try_begin),
                # STATE 0: Normal land travel -> intercept cross-region travel to towns/castles/villages
                (eq, ":hw_state", 0),
                (get_party_ai_behavior, ":ai_bhvr", ":party_no"),
                (eq, ":ai_bhvr", ai_bhvr_travel_to_party),
                (get_party_ai_object, ":dest_party", ":party_no"),
                (is_between, ":dest_party", centers_begin, centers_end),
                (store_distance_to_party_from_party, ":dist_total", ":party_no", ":dest_party"),
                (gt, ":dist_total", 35),
                (party_get_slot, ":dest_reg", ":dest_party", slot_center_osaka_region),
                (gt, ":dest_reg", 0),
                (call_script, "script_osaka_get_party_region", ":party_no"),
                (assign, ":cur_reg", reg0),
                (gt, ":cur_reg", 0),
                (neq, ":cur_reg", ":dest_reg"),

                # Find origin IC ramp in cur_reg and destination IC ramp in dest_reg
                (call_script, "script_osaka_find_nearest_region_ramp", ":party_no", ":cur_reg"),
                (assign, ":orig_ramp", reg0),
                (gt, ":orig_ramp", 0),
                (call_script, "script_osaka_find_nearest_region_ramp", ":dest_party", ":dest_reg"),
                (assign, ":dest_ramp", reg0),
                (gt, ":dest_ramp", 0),

                # Enter State 1: drive on land to origin IC ramp
                (party_set_slot, ":party_no", slot_party_hw_state, 1),
                (party_set_slot, ":party_no", slot_party_hw_final_dest, ":dest_party"),
                (party_set_slot, ":party_no", slot_party_hw_dest_ramp, ":dest_ramp"),
                (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                (party_set_ai_object, ":party_no", ":orig_ramp"),

            (else_try),
                # STATE 1: Heading to origin IC ramp -> embark onto expressway when within 8 units
                (eq, ":hw_state", 1),
                (party_get_slot, ":timer", ":party_no", slot_party_hw_timer),
                (val_add, ":timer", 1),
                (party_set_slot, ":party_no", slot_party_hw_timer, ":timer"),
                (get_party_ai_object, ":orig_ramp", ":party_no"),
                (party_get_slot, ":dest_ramp", ":party_no", slot_party_hw_dest_ramp),
                (party_get_slot, ":final_dest", ":party_no", slot_party_hw_final_dest),
                (try_begin),
                    (this_or_next|ge, ":timer", 36),
                    (neg|is_between, ":orig_ramp", villages_begin, villages_end),
                    # Timeout safety: abort cleanly back to land
                    (party_set_slot, ":party_no", slot_party_hw_state, 0),
                    (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                    (try_begin),
                        (is_between, ":final_dest", centers_begin, centers_end),
                        (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                        (party_set_ai_object, ":party_no", ":final_dest"),
                    (try_end),
                (else_try),
                    (store_distance_to_party_from_party, ":d_ramp", ":party_no", ":orig_ramp"),
                    (le, ":d_ramp", 8),
                    # Board expressway (pf_is_ship = 1, modern vehicle icon)
                    (party_get_position, pos1, ":orig_ramp"),
                    (map_get_water_position_around_position, pos2, pos1, 14),
                    (party_set_flags, ":party_no", pf_is_ship, 1),
                    (party_set_position, ":party_no", pos2),
                    (try_begin),
                        (eq, ":ptype", spt_kingdom_caravan),
                        (party_set_icon, ":party_no", "icon_carrack"),
                    (else_try),
                        (party_set_icon, ":party_no", "icon_galley"),
                    (try_end),
                    (party_set_slot, ":party_no", slot_party_hw_state, 2),
                    (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                    (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                    (party_set_ai_object, ":party_no", ":dest_ramp"),
                (try_end),

            (else_try),
                # STATE 2: Driving along expressway -> disembark at dest IC ramp when within 10 units
                (eq, ":hw_state", 2),
                (party_get_slot, ":timer", ":party_no", slot_party_hw_timer),
                (val_add, ":timer", 1),
                (party_set_slot, ":party_no", slot_party_hw_timer, ":timer"),
                (party_get_slot, ":dest_ramp", ":party_no", slot_party_hw_dest_ramp),
                (party_get_slot, ":final_dest", ":party_no", slot_party_hw_final_dest),
                (assign, ":do_exit", 0),
                (try_begin),
                    (ge, ":timer", 48),
                    (assign, ":do_exit", 1),
                (else_try),
                    (is_between, ":dest_ramp", villages_begin, villages_end),
                    (store_distance_to_party_from_party, ":d_dest", ":party_no", ":dest_ramp"),
                    (le, ":d_dest", 10),
                    (assign, ":do_exit", 1),
                (try_end),
                (try_begin),
                    (eq, ":do_exit", 1),
                    (try_begin),
                        (is_between, ":dest_ramp", villages_begin, villages_end),
                        (party_get_position, pos1, ":dest_ramp"),
                    (else_try),
                        (party_get_position, pos1, ":party_no"),
                    (try_end),
                    (map_get_land_position_around_position, pos2, pos1, 10),
                    (party_set_flags, ":party_no", pf_is_ship, 0),
                    (party_set_position, ":party_no", pos2),
                    (try_begin),
                        (eq, ":ptype", spt_kingdom_caravan),
                        (party_set_icon, ":party_no", "icon_mule"),
                    (else_try),
                        (party_set_icon, ":party_no", "icon_flagbearer_a"),
                    (try_end),
                    (party_set_slot, ":party_no", slot_party_hw_state, 0),
                    (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                    (try_begin),
                        (is_between, ":final_dest", centers_begin, centers_end),
                        (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                        (party_set_ai_object, ":party_no", ":final_dest"),
                    (try_end),
                (else_try),
                    # Keep expressway destination locked
                    (is_between, ":dest_ramp", villages_begin, villages_end),
                    (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                    (party_set_ai_object, ":party_no", ":dest_ramp"),
                (try_end),
            (try_end),
        (try_end),
    ]),
]

def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_ic_ramps_simple_triggers)
