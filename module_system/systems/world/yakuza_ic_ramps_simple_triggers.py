# -*- coding: utf-8 -*-
"""1993 Osaka Expressway: Viking-style 3-stage AI Highway Ramp State Machine.

Fixes applied:
1. Includes villagers (spt_village_farmer) alongside caravans (spt_kingdom_caravan)
   and lords (spt_kingdom_hero_party).
2. Saves orig_ramp in slot_party_hw_orig_ramp and re-asserts AI orders every 0.25h
   so Diplomacy/Native AI cannot hijack parties mid-approach in State 1.
3. Uses ai_bhvr_travel_to_point + party_set_ai_target_position targeting a locked
   water point (slot_party_hw_exit_x/y) adjacent to dest_ramp in State 2, because
   Warband ship parties (pf_is_ship=1) cannot pathfind to land parties with
   ai_bhvr_travel_to_party.
4. Supports all 32 IC ramp villages (water search radius 18 with fallback to 35
   for inland ramps up to 30.1 units from expressway water).
5. Intercepts both cross-region trips (dist > 18) and long same-region trips
   (dist > 35 where using two distinct IC ramps is shorter than land travel).
"""
from header_common import *
from header_operations import *
from header_parties import *
from header_terrain_types import *
from module_constants import *
from core.shared_constants import VEH_SPEC_STOCK, VEH_TYPE_COUPE, VEH_TYPE_TRUCK

yakuza_ic_ramps_simple_triggers = [
    # One-time initialization (works on both new games and existing saves)
    (0.1, [
        (eq, "$g_osaka_ic_ramps_initialized", 0),
        (call_script, "script_osaka_init_ic_ramps"),
    ]),

    # 3-stage Expressway State Machine for AI Lords, Caravans & Villagers (every 0.25 hour)
    (0.25, [
        (eq, "$g_osaka_ic_ramps_initialized", 1),
        (set_fixed_point_multiplier, 100),
        (try_for_parties, ":party_no"),
            (gt, ":party_no", 0),
            (neq, ":party_no", "p_main_party"),
            (party_is_active, ":party_no"),
            (neg|party_is_in_any_town, ":party_no"),
            (party_get_battle_opponent, ":opp", ":party_no"),
            (lt, ":opp", 0),
            (party_get_slot, ":ptype", ":party_no", slot_party_type),
            (this_or_next|eq, ":ptype", spt_kingdom_caravan),
            (this_or_next|eq, ":ptype", spt_kingdom_hero_party),
            (eq, ":ptype", spt_village_farmer),

            (party_get_slot, ":hw_state", ":party_no", slot_party_hw_state),
            (try_begin),
                # ============================================================
                # STATE 0: Normal land travel -> intercept trips that benefit from Expressway
                # ============================================================
                (eq, ":hw_state", 0),
                (get_party_ai_behavior, ":ai_bhvr", ":party_no"),
                (eq, ":ai_bhvr", ai_bhvr_travel_to_party),
                (get_party_ai_object, ":dest_party", ":party_no"),
                (is_between, ":dest_party", centers_begin, centers_end),
                (store_distance_to_party_from_party, ":dist_total", ":party_no", ":dest_party"),
                (gt, ":dist_total", 18),
                (party_get_slot, ":dest_reg", ":dest_party", slot_center_osaka_region),
                (gt, ":dest_reg", 0),
                (call_script, "script_osaka_get_party_region", ":party_no"),
                (assign, ":cur_reg", reg0),
                (gt, ":cur_reg", 0),

                # Find nearest IC ramp in cur_reg and nearest IC ramp in dest_reg
                (call_script, "script_osaka_find_nearest_region_ramp", ":party_no", ":cur_reg"),
                (assign, ":orig_ramp", reg0),
                (gt, ":orig_ramp", 0),
                (call_script, "script_osaka_find_nearest_region_ramp", ":dest_party", ":dest_reg"),
                (assign, ":dest_ramp", reg0),
                (gt, ":dest_ramp", 0),
                (neq, ":orig_ramp", ":dest_ramp"),

                # Qualify if cross-region (dist > 18) OR long same-region trip (dist > 35 & ramps save land travel)
                (assign, ":use_hw", 0),
                (try_begin),
                    (neq, ":cur_reg", ":dest_reg"),
                    (assign, ":use_hw", 1),
                (else_try),
                    (gt, ":dist_total", 35),
                    (store_distance_to_party_from_party, ":d_to_orig", ":party_no", ":orig_ramp"),
                    (store_distance_to_party_from_party, ":d_from_dest", ":dest_ramp", ":dest_party"),
                    (store_add, ":d_land_legs", ":d_to_orig", ":d_from_dest"),
                    (store_mul, ":d_thresh", ":dist_total", 85),
                    (val_div, ":d_thresh", 100),
                    (lt, ":d_land_legs", ":d_thresh"),
                    (assign, ":use_hw", 1),
                (try_end),
                (eq, ":use_hw", 1),

                # Enter State 1: drive on land to origin IC ramp village
                (party_set_slot, ":party_no", slot_party_hw_state, 1),
                (party_set_slot, ":party_no", slot_party_hw_orig_ramp, ":orig_ramp"),
                (party_set_slot, ":party_no", slot_party_hw_final_dest, ":dest_party"),
                (party_set_slot, ":party_no", slot_party_hw_dest_ramp, ":dest_ramp"),
                (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                (party_set_ai_object, ":party_no", ":orig_ramp"),

            (else_try),
                # ============================================================
                # STATE 1: Heading to origin IC ramp -> embark onto expressway when within 9 units
                # ============================================================
                (eq, ":hw_state", 1),
                (party_get_slot, ":timer", ":party_no", slot_party_hw_timer),
                (val_add, ":timer", 1),
                (party_set_slot, ":party_no", slot_party_hw_timer, ":timer"),
                (party_get_slot, ":orig_ramp", ":party_no", slot_party_hw_orig_ramp),
                (party_get_slot, ":dest_ramp", ":party_no", slot_party_hw_dest_ramp),
                (party_get_slot, ":final_dest", ":party_no", slot_party_hw_final_dest),
                (try_begin),
                    (this_or_next|ge, ":timer", 144),  # 36 game hours timeout
                    (this_or_next|neg|is_between, ":orig_ramp", villages_begin, villages_end),
                    (neg|is_between, ":dest_ramp", villages_begin, villages_end),
                    # Timeout/invalid safety: abort cleanly back to land
                    (party_set_slot, ":party_no", slot_party_hw_state, 0),
                    (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                    (try_begin),
                        (is_between, ":final_dest", centers_begin, centers_end),
                        (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                        (party_set_ai_object, ":party_no", ":final_dest"),
                    (try_end),
                (else_try),
                    (store_distance_to_party_from_party, ":d_ramp", ":party_no", ":orig_ramp"),
                    (le, ":d_ramp", 9),
                    # Find expressway water entry near orig_ramp (radius 18 -> fallback 35)
                    (party_get_position, pos1, ":orig_ramp"),
                    (assign, ":got_entry", 0),
                    (try_begin),
                        (map_get_water_position_around_position, pos2, pos1, 18),
                        (assign, ":got_entry", 1),
                    (else_try),
                        (map_get_water_position_around_position, pos2, pos1, 40),
                        (assign, ":got_entry", 1),
                    (try_end),
                    # Find expressway water exit near dest_ramp (radius 18 -> fallback 35)
                    (party_get_position, pos3, ":dest_ramp"),
                    (assign, ":got_exit", 0),
                    (try_begin),
                        (map_get_water_position_around_position, pos4, pos3, 18),
                        (assign, ":got_exit", 1),
                    (else_try),
                        (map_get_water_position_around_position, pos4, pos3, 40),
                        (assign, ":got_exit", 1),
                    (try_end),
                    (try_begin),
                        (eq, ":got_entry", 1),
                        (eq, ":got_exit", 1),
                        # Lock exit water coordinates in slots 518/519 (fixed_point_multiplier=100)
                        (position_get_x, ":ex", pos4),
                        (position_get_y, ":ey", pos4),
                        (party_set_slot, ":party_no", slot_party_hw_exit_x, ":ex"),
                        (party_set_slot, ":party_no", slot_party_hw_exit_y, ":ey"),
                        # Board expressway (pf_is_ship = 1, modern vehicle icon)
                        (party_set_flags, ":party_no", pf_is_ship, 1),
                        (party_set_position, ":party_no", pos2),
                        (try_begin),
                            (eq, ":ptype", spt_kingdom_caravan),
                            (party_set_icon, ":party_no", "icon_carrack"),
                            (call_script, "script_osaka_party_set_single_vehicle", ":party_no", VEH_TYPE_TRUCK, 100, VEH_SPEC_STOCK),
                        (else_try),
                            (party_set_icon, ":party_no", "icon_galley"),
                            (call_script, "script_osaka_party_set_single_vehicle", ":party_no", VEH_TYPE_COUPE, 100, VEH_SPEC_STOCK),
                        (try_end),
                        (party_set_slot, ":party_no", slot_party_hw_state, 2),
                        (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                        (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_point),
                        (party_set_ai_target_position, ":party_no", pos4),
                    (else_try),
                        # Water lookup failed: fall back cleanly to land travel
                        (party_set_slot, ":party_no", slot_party_hw_state, 0),
                        (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                        (try_begin),
                            (is_between, ":final_dest", centers_begin, centers_end),
                            (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                            (party_set_ai_object, ":party_no", ":final_dest"),
                        (try_end),
                    (try_end),
                (else_try),
                    # Re-assert origin IC ramp every 0.25h so Diplomacy/Native AI cannot hijack
                    (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_party),
                    (party_set_ai_object, ":party_no", ":orig_ramp"),
                (try_end),

            (else_try),
                # ============================================================
                # STATE 2: Driving along expressway -> disembark at dest IC ramp water exit
                # ============================================================
                (eq, ":hw_state", 2),
                (party_get_slot, ":timer", ":party_no", slot_party_hw_timer),
                (val_add, ":timer", 1),
                (party_set_slot, ":party_no", slot_party_hw_timer, ":timer"),
                (party_get_slot, ":dest_ramp", ":party_no", slot_party_hw_dest_ramp),
                (party_get_slot, ":final_dest", ":party_no", slot_party_hw_final_dest),
                (party_get_slot, ":ex", ":party_no", slot_party_hw_exit_x),
                (party_get_slot, ":ey", ":party_no", slot_party_hw_exit_y),
                (init_position, pos4),
                (position_set_x, pos4, ":ex"),
                (position_set_y, pos4, ":ey"),
                (party_get_position, pos5, ":party_no"),
                (get_distance_between_positions_in_meters, ":d_exit", pos5, pos4),

                (assign, ":do_exit", 0),
                (try_begin),
                    (ge, ":timer", 192),  # 48 game hours timeout
                    (assign, ":do_exit", 1),
                (else_try),
                    (le, ":d_exit", 10),
                    (assign, ":do_exit", 1),
                (else_try),
                    (is_between, ":dest_ramp", villages_begin, villages_end),
                    (store_distance_to_party_from_party, ":d_dest", ":party_no", ":dest_ramp"),
                    (le, ":d_dest", 14),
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
                    (try_begin),
                        (map_get_land_position_around_position, pos2, pos1, 12),
                    (else_try),
                        (copy_position, pos2, pos1),
                    (try_end),
                    (call_script, "script_osaka_party_clear_vehicles", ":party_no"),
                    (party_set_flags, ":party_no", pf_is_ship, 0),
                    (party_set_position, ":party_no", pos2),
                    (try_begin),
                        (eq, ":ptype", spt_kingdom_caravan),
                        (party_set_icon, ":party_no", "icon_mule"),
                    (else_try),
                        (eq, ":ptype", spt_village_farmer),
                        (party_set_icon, ":party_no", "icon_peasant"),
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
                    # Keep expressway ship locked onto water exit point every 0.25h
                    (party_set_flags, ":party_no", pf_is_ship, 1),
                    (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_point),
                    (party_set_ai_target_position, ":party_no", pos4),
                (try_end),
            (try_end),
        (try_end),
    ]),
    # 0.25h Fast IC-Port Turnaround & Anti-Stuck Watchdog for Expressway Convoys & Patrols
    (0.25, [
        (eq, "$g_osaka_ic_ramps_initialized", 1),
        (try_for_parties, ":party_no"),
            (gt, ":party_no", 0),
            (neq, ":party_no", "p_main_party"),
            (party_is_active, ":party_no"),
            (party_get_battle_opponent, ":opp", ":party_no"),
            (lt, ":opp", 0),
            (party_get_template_id, ":pt", ":party_no"),
            (this_or_next|eq, ":pt", "pt_merchant_ship"),
            (this_or_next|eq, ":pt", "pt_sea_raiders_ship"),
            (this_or_next|eq, ":pt", "pt_corsair_ship"),
            (eq, ":pt", "pt_pirate_ship"),

            (party_get_slot, ":cur_dest", ":party_no", slot_party_hw_dest_ramp),
            (party_get_slot, ":timer", ":party_no", slot_party_hw_timer),
            (val_add, ":timer", 1),
            (party_set_slot, ":party_no", slot_party_hw_timer, ":timer"),

            (assign, ":retarget", 0),
            (try_begin),
                (neg|is_between, ":cur_dest", "p_port_1", "p_ports_end"),
                (assign, ":retarget", 1),
            (else_try),
                (ge, ":timer", 48),  # 12 game hours without reaching port -> reroute cleanly
                (assign, ":retarget", 1),
            (else_try),
                (store_distance_to_party_from_party, ":d_port", ":party_no", ":cur_dest"),
                (lt, ":d_port", 12),
                (assign, ":retarget", 1),
            (try_end),

            (try_begin),
                (eq, ":retarget", 1),
                (store_random_in_range, ":next_port", "p_port_1", "p_ports_end"),
                (try_begin),
                    (eq, ":next_port", ":cur_dest"),
                    (val_add, ":next_port", 1),
                    (try_begin),
                        (ge, ":next_port", "p_ports_end"),
                        (assign, ":next_port", "p_port_1"),
                    (try_end),
                (try_end),
                (party_set_slot, ":party_no", slot_party_hw_dest_ramp, ":next_port"),
                (party_set_slot, ":party_no", slot_party_hw_timer, 0),
                (assign, ":cur_dest", ":next_port"),
            (try_end),

            (party_get_position, pos0, ":cur_dest"),
            (try_begin),
                (map_get_water_position_around_position, pos1, pos0, 14),
            (else_try),
                (copy_position, pos1, pos0),
            (try_end),
            (party_set_flags, ":party_no", pf_default_behavior, 0),
            (party_set_flags, ":party_no", pf_is_ship, 1),
            (party_set_ai_behavior, ":party_no", ai_bhvr_travel_to_point),
            (party_set_ai_target_position, ":party_no", pos1),
        (try_end),
    ]),
]

def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_ic_ramps_simple_triggers)
