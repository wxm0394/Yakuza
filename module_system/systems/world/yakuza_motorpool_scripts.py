# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Multi-Vehicle Motorpool (Phase 1 Core Scripts).

Single source of truth for reading, writing, migrating, transferring, and
validating party vehicle slots (`slot_party_veh_1..7_*`, partition 520..569)
while keeping legacy `slot_party_ship_type` synchronized as a flagship cache.
"""
from header_common import *
from header_operations import *
from module_constants import *
from core.shared_constants import (
    IC_RAMP_RIGHT_CLICK_EXIT_RADIUS,
    MOTORPOOL_MAX_VEHICLES,
    VEH_SPEC_STOCK,
    VEH_SPEC_TUNED,
    VEH_SPEC_USED,
    VEH_TYPE_ARMORED_VAN,
    VEH_TYPE_BUS,
    VEH_TYPE_COUPE,
    VEH_TYPE_OFFSET_COND,
    VEH_TYPE_OFFSET_NAME,
    VEH_TYPE_OFFSET_SPEC,
    VEH_TYPE_SEDAN,
    VEH_TYPE_TRUCK,
    VEH_TYPE_VAN,
    slot_party_veh_1_cond,
    slot_party_veh_1_name,
    slot_party_veh_1_spec,
    slot_party_veh_1_type,
    slot_party_veh_7_type,
)

VEH_TYPE_END = slot_party_veh_7_type + 1

scripts = [
    # script_osaka_migrate_legacy_vehicle
    # One-time migration for existing saves: if veh_1..7 are all empty and
    # legacy slot_party_ship_type > 0 on p_main_party, promote it to veh_1
    # (cond=100, spec=stock). Runs at most once per save ($g_osaka_motorpool_migrated).
    ("osaka_migrate_legacy_vehicle", [
        (try_begin),
            (eq, "$g_osaka_motorpool_migrated", 0),
            (assign, ":has_any", 0),
            (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
                (party_get_slot, ":vtype", "p_main_party", ":slot"),
                (gt, ":vtype", 0),
                (assign, ":has_any", 1),
            (try_end),
            (try_begin),
                (eq, ":has_any", 0),
                (party_get_slot, ":legacy_type", "p_main_party", slot_party_ship_type),
                (gt, ":legacy_type", 0),
                (party_set_slot, "p_main_party", slot_party_veh_1_type, ":legacy_type"),
                (party_set_slot, "p_main_party", slot_party_veh_1_cond, 100),
                (party_set_slot, "p_main_party", slot_party_veh_1_spec, VEH_SPEC_STOCK),
            (try_end),
            (assign, "$g_osaka_motorpool_migrated", 1),
        (try_end),
    ]),

    # script_osaka_get_vehicle_properties
    # INPUT: arg1 = vehicle_type (1..6)
    # OUTPUT: reg0 = crew_capacity, reg1 = base_speed_pct, reg2 = base_price, reg3 = map_icon_id
    # Reuses ONLY the 4 existing vehicle icons (<= 255); never adds new map icons.
    ("osaka_get_vehicle_properties", [
        (store_script_param, ":vtype", 1),
        (assign, reg0, 0),
        (assign, reg1, 100),
        (assign, reg2, 0),
        (assign, reg3, "icon_longboat"),
        (try_begin),
            (eq, ":vtype", VEH_TYPE_SEDAN),
            (assign, reg0, 12),
            (assign, reg1, 115),
            (assign, reg2, 5000),
            (assign, reg3, "icon_longboat"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_COUPE),
            (assign, reg0, 20),
            (assign, reg1, 125),
            (assign, reg2, 7000),
            (assign, reg3, "icon_galley"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_TRUCK),
            (assign, reg0, 55),
            (assign, reg1, 105),
            (assign, reg2, 10000),
            (assign, reg3, "icon_carrack"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_VAN),
            (assign, reg0, 35),
            (assign, reg1, 112),
            (assign, reg2, 8000),
            (assign, reg3, "icon_dhow"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_ARMORED_VAN),
            (assign, reg0, 45),
            (assign, reg1, 108),
            (assign, reg2, 14000),
            (assign, reg3, "icon_dhow"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_BUS),
            (assign, reg0, 80),
            (assign, reg1, 103),
            (assign, reg2, 22000),
            (assign, reg3, "icon_carrack"),
        (try_end),
    ]),

    # script_osaka_sync_flagship_cache
    # INPUT: arg1 = party_no
    # OUTPUT: reg0 = flagship_type (0 if empty), reg1 = vehicle_count, reg2 = total_capacity
    # Synchronizes legacy slot_party_ship_type to the first non-empty veh_1..7 slot.
    ("osaka_sync_flagship_cache", [
        (store_script_param, ":party_no", 1),
        (assign, ":flagship", 0),
        (assign, ":count", 0),
        (assign, ":total_cap", 0),
        (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
            (party_get_slot, ":vtype", ":party_no", ":slot"),
            (gt, ":vtype", 0),
            (try_begin),
                (eq, ":flagship", 0),
                (assign, ":flagship", ":vtype"),
            (try_end),
            (val_add, ":count", 1),
            (call_script, "script_osaka_get_vehicle_properties", ":vtype"),
            (val_add, ":total_cap", reg0),
        (try_end),
        (party_set_slot, ":party_no", slot_party_ship_type, ":flagship"),
        (assign, reg0, ":flagship"),
        (assign, reg1, ":count"),
        (assign, reg2, ":total_cap"),
    ]),

    # script_osaka_party_get_flagship_type
    # INPUT: arg1 = party_no
    # OUTPUT: reg0 = flagship vehicle type (0 if none)
    ("osaka_party_get_flagship_type", [
        (store_script_param, ":party_no", 1),
        (try_begin),
            (eq, ":party_no", "p_main_party"),
            (call_script, "script_osaka_migrate_legacy_vehicle"),
        (try_end),
        (assign, ":flagship", 0),
        (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
            (eq, ":flagship", 0),
            (party_get_slot, ":vtype", ":party_no", ":slot"),
            (gt, ":vtype", 0),
            (assign, ":flagship", ":vtype"),
        (try_end),
        (try_begin),
            (eq, ":flagship", 0),
            (neq, ":party_no", "p_main_party"),
            (party_get_slot, ":flagship", ":party_no", slot_party_ship_type),
        (try_end),
        (assign, reg0, ":flagship"),
    ]),

    # script_osaka_party_add_vehicle
    # INPUT: arg1 = party_no, arg2 = veh_type, arg3 = veh_cond (0..100), arg4 = veh_spec (0..2)
    # OUTPUT: reg0 = 1-based slot index (1..7) or -1 if motorpool is full / invalid type
    ("osaka_party_add_vehicle", [
        (store_script_param, ":party_no", 1),
        (store_script_param, ":vtype", 2),
        (store_script_param, ":vcond", 3),
        (store_script_param, ":vspec", 4),
        (try_begin),
            (eq, ":party_no", "p_main_party"),
            (call_script, "script_osaka_migrate_legacy_vehicle"),
        (try_end),
        (assign, ":placed", -1),
        (try_begin),
            (gt, ":vtype", 0),
            (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
                (eq, ":placed", -1),
                (party_get_slot, ":cur", ":party_no", ":slot"),
                (eq, ":cur", 0),
                (store_sub, ":offset", ":slot", slot_party_veh_1_type),
                (store_add, ":cond_slot", slot_party_veh_1_cond, ":offset"),
                (store_add, ":spec_slot", slot_party_veh_1_spec, ":offset"),
                (store_add, ":name_slot", slot_party_veh_1_name, ":offset"),
                (party_set_slot, ":party_no", ":slot", ":vtype"),
                (party_set_slot, ":party_no", ":cond_slot", ":vcond"),
                (party_set_slot, ":party_no", ":spec_slot", ":vspec"),
                (party_set_slot, ":party_no", ":name_slot", 0),
                (store_add, ":placed", ":offset", 1),
            (try_end),
            (call_script, "script_osaka_sync_flagship_cache", ":party_no"),
        (try_end),
        (assign, reg0, ":placed"),
    ]),

    # script_osaka_party_clear_vehicles
    # INPUT: arg1 = party_no
    # Clears all 7 motorpool slots and resets legacy slot_party_ship_type to 0.
    ("osaka_party_clear_vehicles", [
        (store_script_param, ":party_no", 1),
        (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
            (store_sub, ":offset", ":slot", slot_party_veh_1_type),
            (store_add, ":cond_slot", slot_party_veh_1_cond, ":offset"),
            (store_add, ":spec_slot", slot_party_veh_1_spec, ":offset"),
            (store_add, ":name_slot", slot_party_veh_1_name, ":offset"),
            (party_set_slot, ":party_no", ":slot", 0),
            (party_set_slot, ":party_no", ":cond_slot", 0),
            (party_set_slot, ":party_no", ":spec_slot", 0),
            (party_set_slot, ":party_no", ":name_slot", 0),
        (try_end),
        (party_set_slot, ":party_no", slot_party_ship_type, 0),
    ]),

    # script_osaka_party_set_single_vehicle
    # INPUT: arg1 = party_no, arg2 = veh_type, arg3 = veh_cond, arg4 = veh_spec
    # Clears party motorpool and assigns a single vehicle in veh_1 (for NPC spawns / resets).
    ("osaka_party_set_single_vehicle", [
        (store_script_param, ":party_no", 1),
        (store_script_param, ":vtype", 2),
        (store_script_param, ":vcond", 3),
        (store_script_param, ":vspec", 4),
        (call_script, "script_osaka_party_clear_vehicles", ":party_no"),
        (try_begin),
            (gt, ":vtype", 0),
            (party_set_slot, ":party_no", slot_party_veh_1_type, ":vtype"),
            (party_set_slot, ":party_no", slot_party_veh_1_cond, ":vcond"),
            (party_set_slot, ":party_no", slot_party_veh_1_spec, ":vspec"),
            (call_script, "script_osaka_sync_flagship_cache", ":party_no"),
        (try_end),
    ]),

    # script_osaka_party_copy_vehicles
    # INPUT: arg1 = src_party, arg2 = dst_party
    # Copies all 7 vehicle slots from src_party into dst_party (preserving src_party).
    ("osaka_party_copy_vehicles", [
        (store_script_param, ":src_party", 1),
        (store_script_param, ":dst_party", 2),
        (try_begin),
            (eq, ":src_party", "p_main_party"),
            (call_script, "script_osaka_migrate_legacy_vehicle"),
        (try_end),
        (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
            (store_sub, ":offset", ":slot", slot_party_veh_1_type),
            (store_add, ":cond_slot", slot_party_veh_1_cond, ":offset"),
            (store_add, ":spec_slot", slot_party_veh_1_spec, ":offset"),
            (store_add, ":name_slot", slot_party_veh_1_name, ":offset"),
            (party_get_slot, ":vtype", ":src_party", ":slot"),
            (party_get_slot, ":vcond", ":src_party", ":cond_slot"),
            (party_get_slot, ":vspec", ":src_party", ":spec_slot"),
            (party_get_slot, ":vname", ":src_party", ":name_slot"),
            (party_set_slot, ":dst_party", ":slot", ":vtype"),
            (party_set_slot, ":dst_party", ":cond_slot", ":vcond"),
            (party_set_slot, ":dst_party", ":spec_slot", ":vspec"),
            (party_set_slot, ":dst_party", ":name_slot", ":vname"),
        (try_end),
        (call_script, "script_osaka_sync_flagship_cache", ":dst_party"),
    ]),

    # script_osaka_party_transfer_vehicles
    # INPUT: arg1 = src_party, arg2 = dst_party
    # Moves all non-empty vehicles from src_party into empty slots of dst_party, then clears src_party.
    ("osaka_party_transfer_vehicles", [
        (store_script_param, ":src_party", 1),
        (store_script_param, ":dst_party", 2),
        (try_begin),
            (this_or_next|eq, ":src_party", "p_main_party"),
            (eq, ":dst_party", "p_main_party"),
            (call_script, "script_osaka_migrate_legacy_vehicle"),
        (try_end),
        (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
            (party_get_slot, ":vtype", ":src_party", ":slot"),
            (gt, ":vtype", 0),
            (store_sub, ":offset", ":slot", slot_party_veh_1_type),
            (store_add, ":cond_slot", slot_party_veh_1_cond, ":offset"),
            (store_add, ":spec_slot", slot_party_veh_1_spec, ":offset"),
            (store_add, ":name_slot", slot_party_veh_1_name, ":offset"),
            (party_get_slot, ":vcond", ":src_party", ":cond_slot"),
            (party_get_slot, ":vspec", ":src_party", ":spec_slot"),
            (party_get_slot, ":vname", ":src_party", ":name_slot"),
            (call_script, "script_osaka_party_add_vehicle", ":dst_party", ":vtype", ":vcond", ":vspec"),
            (assign, ":dst_idx", reg0),
            (try_begin),
                (gt, ":dst_idx", 0),
                (store_sub, ":dst_off", ":dst_idx", 1),
                (store_add, ":dst_name_slot", slot_party_veh_1_name, ":dst_off"),
                (party_set_slot, ":dst_party", ":dst_name_slot", ":vname"),
            (try_end),
        (try_end),
        (call_script, "script_osaka_party_clear_vehicles", ":src_party"),
        (call_script, "script_osaka_sync_flagship_cache", ":dst_party"),
    ]),

    # script_cf_osaka_crew_fit_in_vehicles
    # INPUT: arg1 = party_no
    # Fails if party has no vehicles or (companions + prisoners) exceeds total motorpool capacity.
    ("cf_osaka_crew_fit_in_vehicles", [
        (store_script_param, ":party_no", 1),
        (try_begin),
            (eq, ":party_no", "p_main_party"),
            (call_script, "script_osaka_migrate_legacy_vehicle"),
        (try_end),
        (call_script, "script_osaka_sync_flagship_cache", ":party_no"),
        (assign, ":total_cap", reg2),
        (gt, ":total_cap", 0),
        (party_get_num_companions, ":crew_size", ":party_no"),
        (party_get_num_prisoners, ":num_prisoners", ":party_no"),
        (val_add, ":crew_size", ":num_prisoners"),
        (le, ":crew_size", ":total_cap"),
    ]),

    # ------------------------------------------------------------------
    # Phase 2: Right-click IC Ramp exit & single roadside parked convoy
    # ------------------------------------------------------------------

    # script_osaka_park_convoy_at_pos
    # INPUT: arg1 = player_party ("p_main_party"), arg2 = ramp_party
    # Enforces global max 1 active parked convoy ($g_main_ship_party): reuses an
    # existing active parked convoy if present, otherwise spawns pt_parked_convoy.
    ("osaka_park_convoy_at_pos", [
        (store_script_param, ":player_party", 1),
        (store_script_param, ":ramp_party", 2),
        (party_get_position, pos1, ":player_party"),
        (party_get_position, pos0, ":ramp_party"),
        (call_script, "script_osaka_party_get_flagship_type", ":player_party"),
        (assign, ":flagship", reg0),
        (try_begin),
            (gt, "$g_main_ship_party", 0),
            (party_is_active, "$g_main_ship_party"),
            (enable_party, "$g_main_ship_party"),
        (else_try),
            (set_spawn_radius, 0),
            (spawn_around_party, ":player_party", "pt_parked_convoy"),
            (assign, "$g_main_ship_party", reg0),
            (party_set_flags, "$g_main_ship_party", pf_is_static|pf_always_visible|pf_hide_defenders|pf_is_ship, 1),
            (party_set_slot, "$g_main_ship_party", slot_party_type, spt_ship),
        (try_end),
        (party_set_position, "$g_main_ship_party", pos1),
        (call_script, "script_osaka_party_transfer_vehicles", ":player_party", "$g_main_ship_party"),
        (call_script, "script_osaka_party_get_flagship_type", "$g_main_ship_party"),
        (assign, ":parked_flagship", reg0),
        (try_begin),
            (gt, ":parked_flagship", 0),
            (call_script, "script_osaka_get_vehicle_properties", ":parked_flagship"),
            (party_set_icon, "$g_main_ship_party", reg3),
        (else_try),
            (gt, ":flagship", 0),
            (call_script, "script_osaka_get_vehicle_properties", ":flagship"),
            (party_set_icon, "$g_main_ship_party", reg3),
        (try_end),
        (str_store_troop_name, s1, "trp_player"),
        (party_set_name, "$g_main_ship_party", "@{s1}'s Parked Convoy"),
        (assign, "$g_player_icon_state", pis_normal),
        (party_set_flags, ":player_party", pf_is_ship, 0),
        (party_set_position, ":player_party", pos0),
    ]),

    # script_osaka_right_click_exit_expressway
    # Called when the player clicks "Exit Expressway at IC Ramp" in the map context menu.
    # Only exits if player is on expressway (pis_ship) and within IC_RAMP_RIGHT_CLICK_EXIT_RADIUS.
    ("osaka_right_click_exit_expressway", [
        (try_begin),
            (eq, "$g_player_icon_state", pis_ship),
            (call_script, "script_osaka_check_near_ic_ramp", "p_main_party", IC_RAMP_RIGHT_CLICK_EXIT_RADIUS),
            (assign, ":ramp_party", reg0),
            (try_begin),
                (ge, ":ramp_party", 0),
                (call_script, "script_osaka_park_convoy_at_pos", "p_main_party", ":ramp_party"),
                (display_message, "@Parked convoy at IC Ramp and exited Hanshin Expressway.", 0xFF66FF66),
            (else_try),
                (display_message, "@No IC Ramp nearby. Approach an IC Ramp to exit the expressway.", 0xFFFF6644),
            (try_end),
        (try_end),
    ]),

    # script_osaka_reembark_parked_convoy
    # INPUT: arg1 = parked_party
    # Boards the parked convoy if combined capacity fits companions + prisoners.
    # Removes the parked party cleanly and resets $g_main_ship_party = 0.
    ("osaka_reembark_parked_convoy", [
        (store_script_param, ":parked_party", 1),
        (call_script, "script_osaka_sync_flagship_cache", ":parked_party"),
        (assign, ":parked_cap", reg2),
        (call_script, "script_osaka_sync_flagship_cache", "p_main_party"),
        (assign, ":player_cap", reg2),
        (store_add, ":total_cap", ":parked_cap", ":player_cap"),
        (party_get_num_companions, ":crew_size", "p_main_party"),
        (party_get_num_prisoners, ":num_prisoners", "p_main_party"),
        (val_add, ":crew_size", ":num_prisoners"),
        (try_begin),
            (gt, ":total_cap", 0),
            (le, ":crew_size", ":total_cap"),
            (party_get_position, pos1, ":parked_party"),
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
                (call_script, "script_osaka_party_transfer_vehicles", ":parked_party", "p_main_party"),
                (assign, "$g_player_icon_state", pis_ship),
                (party_set_flags, "p_main_party", pf_is_ship, 1),
                (party_set_position, "p_main_party", pos2),
                (try_begin),
                    (eq, "$g_main_ship_party", ":parked_party"),
                    (assign, "$g_main_ship_party", 0),
                (try_end),
                (remove_party, ":parked_party"),
                (display_message, "@Boarded parked convoy and entered Hanshin Expressway!", 0xFF88DDFF),
            (else_try),
                (display_message, "@Expressway lane blocked nearby.", 0xFFFF6644),
            (try_end),
        (else_try),
            (display_message, "@Too many crew and prisoners for your convoy capacity!", 0xFFFF6644),
        (try_end),
    ]),

    # script_osaka_scrap_parked_convoy
    # INPUT: arg1 = parked_party
    # Clears and removes a parked convoy party cleanly.
    ("osaka_scrap_parked_convoy", [
        (store_script_param, ":parked_party", 1),
        (call_script, "script_osaka_party_clear_vehicles", ":parked_party"),
        (try_begin),
            (eq, "$g_main_ship_party", ":parked_party"),
            (assign, "$g_main_ship_party", 0),
        (try_end),
        (remove_party, ":parked_party"),
        (display_message, "@Abandoned parked convoy.", 0xFFFFCC44),
    ]),

    # ------------------------------------------------------------------
    # Phase 3: Underground Garage, Maintenance, Tuning & skl_driving Speed
    # ------------------------------------------------------------------

    # script_osaka_get_vehicle_name_to_sreg
    # INPUT: arg1 = vtype (1..6); OUTPUT: s10 = vehicle display name
    ("osaka_get_vehicle_name_to_sreg", [
        (store_script_param, ":vtype", 1),
        (str_store_string, s10, "@Unknown Vehicle"),
        (try_begin),
            (eq, ":vtype", VEH_TYPE_SEDAN),
            (str_store_string, s10, "@Black Sedan"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_COUPE),
            (str_store_string, s10, "@Tuned Street Coupe"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_TRUCK),
            (str_store_string, s10, "@Armored Heavy Truck"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_VAN),
            (str_store_string, s10, "@Gang HiAce Van"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_ARMORED_VAN),
            (str_store_string, s10, "@Armored Riot Van"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_BUS),
            (str_store_string, s10, "@Charter Tour Bus"),
        (try_end),
    ]),

    # script_osaka_get_spec_name_to_sreg
    # INPUT: arg1 = vspec (0..2); OUTPUT: s11 = spec label
    ("osaka_get_spec_name_to_sreg", [
        (store_script_param, ":vspec", 1),
        (str_store_string, s11, "@Stock"),
        (try_begin),
            (eq, ":vspec", VEH_SPEC_USED),
            (str_store_string, s11, "@Used"),
        (else_try),
            (eq, ":vspec", VEH_SPEC_TUNED),
            (str_store_string, s11, "@Tuned"),
        (try_end),
    ]),

    # script_osaka_get_convoy_speed_bonus
    # INPUT: arg1 = party_no
    # OUTPUT: reg0 = total speed multiplier bonus (0 if no vehicle)
    # Formula: (base_speed_pct - 100) + skl_driving * 3 + spec_mod (+8 Tuned / -5 Used) - 10 if cond < 50
    ("osaka_get_convoy_speed_bonus", [
        (store_script_param, ":party_no", 1),
        (assign, ":bonus", 0),
        (call_script, "script_osaka_party_get_flagship_type", ":party_no"),
        (assign, ":flagship", reg0),
        (try_begin),
            (gt, ":flagship", 0),
            (call_script, "script_osaka_get_vehicle_properties", ":flagship"),
            (store_sub, ":bonus", reg1, 100),
            (party_get_skill_level, ":driving_lv", ":party_no", skl_driving),
            (val_mul, ":driving_lv", 3),
            (val_add, ":bonus", ":driving_lv"),
            # Inspect first occupied slot for spec & condition modifiers
            (assign, ":found_slot", -1),
            (try_for_range, ":slot", slot_party_veh_1_type, VEH_TYPE_END),
                (eq, ":found_slot", -1),
                (party_get_slot, ":vt", ":party_no", ":slot"),
                (gt, ":vt", 0),
                (store_sub, ":found_slot", ":slot", slot_party_veh_1_type),
            (try_end),
            (try_begin),
                (ge, ":found_slot", 0),
                (store_add, ":cond_slot", slot_party_veh_1_cond, ":found_slot"),
                (store_add, ":spec_slot", slot_party_veh_1_spec, ":found_slot"),
                (party_get_slot, ":vcond", ":party_no", ":cond_slot"),
                (party_get_slot, ":vspec", ":party_no", ":spec_slot"),
                (try_begin),
                    (eq, ":vspec", VEH_SPEC_TUNED),
                    (val_add, ":bonus", 8),
                (else_try),
                    (eq, ":vspec", VEH_SPEC_USED),
                    (val_sub, ":bonus", 5),
                (try_end),
                (try_begin),
                    (gt, ":vcond", 0),
                    (lt, ":vcond", 50),
                    (val_sub, ":bonus", 10),
                (try_end),
            (try_end),
            (val_max, ":bonus", 0),
        (try_end),
        (assign, reg0, ":bonus"),
    ]),

    # script_osaka_garage_format_summary
    # OUTPUT: reg1 = vehicle_count, reg2 = total_capacity, reg3 = crew+prisoners, reg4 = driving_lv
    ("osaka_garage_format_summary", [
        (call_script, "script_osaka_sync_flagship_cache", "p_main_party"),
        (party_get_num_companions, ":crew", "p_main_party"),
        (party_get_num_prisoners, ":pris", "p_main_party"),
        (store_add, reg3, ":crew", ":pris"),
        (party_get_skill_level, reg4, "p_main_party", skl_driving),
    ]),

    # script_osaka_garage_buy_vehicle
    # INPUT: arg1 = vtype (1..6), arg2 = vspec (0..2)
    # OUTPUT: reg0 = 1 (bought), 0 (not enough yen), -1 (motorpool full 7/7)
    # Default on-foot storage: adds directly into p_main_party veh_1..7 without forcing expressway teleport.
    ("osaka_garage_buy_vehicle", [
        (store_script_param, ":vtype", 1),
        (store_script_param, ":vspec", 2),
        (call_script, "script_osaka_get_vehicle_properties", ":vtype"),
        (assign, ":price", reg2),
        (assign, ":init_cond", 100),
        (try_begin),
            (eq, ":vspec", VEH_SPEC_USED),
            (val_mul, ":price", 70),
            (val_div, ":price", 100),
            (assign, ":init_cond", 75),
        (else_try),
            (eq, ":vspec", VEH_SPEC_TUNED),
            (val_mul, ":price", 135),
            (val_div, ":price", 100),
        (try_end),
        (store_troop_gold, ":gold", "trp_player"),
        (assign, ":res", 0),
        (try_begin),
            (lt, ":gold", ":price"),
            (display_message, "@Not enough yen to buy this vehicle.", 0xFFFF6644),
            (assign, ":res", 0),
        (else_try),
            (call_script, "script_osaka_party_add_vehicle", "p_main_party", ":vtype", ":init_cond", ":vspec"),
            (assign, ":placed", reg0),
            (try_begin),
                (gt, ":placed", 0),
                (troop_remove_gold, "trp_player", ":price"),
                (call_script, "script_osaka_get_vehicle_name_to_sreg", ":vtype"),
                (assign, reg1, ":placed"),
                (display_message, "@Purchased {s10} and stored in motorpool slot {reg1}.", 0xFF66FF66),
                (assign, ":res", 1),
            (else_try),
                (display_message, "@Your motorpool is full (7/7 vehicles). Sell a vehicle first.", 0xFFFF6644),
                (assign, ":res", -1),
            (try_end),
        (try_end),
        (assign, reg0, ":res"),
    ]),

    # script_osaka_garage_inspect_slot
    # INPUT: arg1 = slot_1_to_7
    # OUTPUT: s10=name, s11=spec, reg4=slot, reg5=cond, reg6=seats, reg7=repair_cost, reg8=tune_cost, reg9=sell_val
    ("osaka_garage_inspect_slot", [
        (store_script_param, ":slot_idx", 1),
        (store_sub, ":off", ":slot_idx", 1),
        (store_add, ":type_s", slot_party_veh_1_type, ":off"),
        (store_add, ":cond_s", slot_party_veh_1_cond, ":off"),
        (store_add, ":spec_s", slot_party_veh_1_spec, ":off"),
        (party_get_slot, ":vtype", "p_main_party", ":type_s"),
        (party_get_slot, ":vcond", "p_main_party", ":cond_s"),
        (party_get_slot, ":vspec", "p_main_party", ":spec_s"),
        (call_script, "script_osaka_get_vehicle_name_to_sreg", ":vtype"),
        (call_script, "script_osaka_get_spec_name_to_sreg", ":vspec"),
        (call_script, "script_osaka_get_vehicle_properties", ":vtype"),
        (assign, ":seats", reg0),
        (assign, ":base_price", reg2),
        (store_sub, ":missing", 100, ":vcond"),
        (val_max, ":missing", 0),
        (store_mul, ":repair_cost", ":missing", 25),
        (assign, ":tune_cost", 0),
        (try_begin),
            (eq, ":vspec", VEH_SPEC_USED),
            (store_mul, ":tune_cost", ":base_price", 25),
            (val_div, ":tune_cost", 100),
        (else_try),
            (eq, ":vspec", VEH_SPEC_STOCK),
            (store_mul, ":tune_cost", ":base_price", 40),
            (val_div, ":tune_cost", 100),
        (try_end),
        (store_div, ":half_cond", ":vcond", 2),
        (store_add, ":sell_pct", 40, ":half_cond"),
        (try_begin),
            (eq, ":vspec", VEH_SPEC_TUNED),
            (val_add, ":sell_pct", 15),
        (try_end),
        (store_mul, ":sell_val", ":base_price", ":sell_pct"),
        (val_div, ":sell_val", 100),
        (assign, reg4, ":slot_idx"),
        (assign, reg5, ":vcond"),
        (assign, reg6, ":seats"),
        (assign, reg7, ":repair_cost"),
        (assign, reg8, ":tune_cost"),
        (assign, reg9, ":sell_val"),
    ]),

    # script_osaka_garage_set_flagship
    # INPUT: arg1 = slot_1_to_7 (swaps with slot 1 and resyncs flagship cache)
    ("osaka_garage_set_flagship", [
        (store_script_param, ":slot_idx", 1),
        (try_begin),
            (gt, ":slot_idx", 1),
            (le, ":slot_idx", MOTORPOOL_MAX_VEHICLES),
            (store_sub, ":off", ":slot_idx", 1),
            (store_add, ":type_s", slot_party_veh_1_type, ":off"),
            (store_add, ":cond_s", slot_party_veh_1_cond, ":off"),
            (store_add, ":spec_s", slot_party_veh_1_spec, ":off"),
            (store_add, ":name_s", slot_party_veh_1_name, ":off"),
            (party_get_slot, ":t2", "p_main_party", ":type_s"),
            (gt, ":t2", 0),
            (party_get_slot, ":c2", "p_main_party", ":cond_s"),
            (party_get_slot, ":sp2", "p_main_party", ":spec_s"),
            (party_get_slot, ":n2", "p_main_party", ":name_s"),
            (party_get_slot, ":t1", "p_main_party", slot_party_veh_1_type),
            (party_get_slot, ":c1", "p_main_party", slot_party_veh_1_cond),
            (party_get_slot, ":sp1", "p_main_party", slot_party_veh_1_spec),
            (party_get_slot, ":n1", "p_main_party", slot_party_veh_1_name),
            (party_set_slot, "p_main_party", slot_party_veh_1_type, ":t2"),
            (party_set_slot, "p_main_party", slot_party_veh_1_cond, ":c2"),
            (party_set_slot, "p_main_party", slot_party_veh_1_spec, ":sp2"),
            (party_set_slot, "p_main_party", slot_party_veh_1_name, ":n2"),
            (party_set_slot, "p_main_party", ":type_s", ":t1"),
            (party_set_slot, "p_main_party", ":cond_s", ":c1"),
            (party_set_slot, "p_main_party", ":spec_s", ":sp1"),
            (party_set_slot, "p_main_party", ":name_s", ":n1"),
            (call_script, "script_osaka_sync_flagship_cache", "p_main_party"),
            (call_script, "script_osaka_get_vehicle_name_to_sreg", ":t2"),
            (display_message, "@Promoted {s10} to convoy flagship.", 0xFF88DDFF),
        (try_end),
    ]),

    # script_osaka_garage_repair_vehicle
    # INPUT: arg1 = slot_1_to_7; OUTPUT: reg0 = 1 repaired, 0 skipped/no yen
    ("osaka_garage_repair_vehicle", [
        (store_script_param, ":slot_idx", 1),
        (call_script, "script_osaka_garage_inspect_slot", ":slot_idx"),
        (assign, ":cost", reg7),
        (assign, ":res", 0),
        (try_begin),
            (le, ":cost", 0),
            (display_message, "@Vehicle is already at 100% condition.", 0xFFCCEEFF),
        (else_try),
            (store_troop_gold, ":gold", "trp_player"),
            (lt, ":gold", ":cost"),
            (display_message, "@Not enough yen to repair this vehicle.", 0xFFFF6644),
        (else_try),
            (store_sub, ":off", ":slot_idx", 1),
            (store_add, ":cond_s", slot_party_veh_1_cond, ":off"),
            (troop_remove_gold, "trp_player", ":cost"),
            (party_set_slot, "p_main_party", ":cond_s", 100),
            (display_message, "@Repaired {s10} to 100% condition.", 0xFF66FF66),
            (assign, ":res", 1),
        (try_end),
        (assign, reg0, ":res"),
    ]),

    # script_osaka_garage_tune_vehicle
    # INPUT: arg1 = slot_1_to_7; OUTPUT: reg0 = 1 tuned, 0 skipped/no yen
    ("osaka_garage_tune_vehicle", [
        (store_script_param, ":slot_idx", 1),
        (call_script, "script_osaka_garage_inspect_slot", ":slot_idx"),
        (assign, ":cost", reg8),
        (assign, ":res", 0),
        (try_begin),
            (le, ":cost", 0),
            (display_message, "@Vehicle is already at Tuned spec.", 0xFFCCEEFF),
        (else_try),
            (store_troop_gold, ":gold", "trp_player"),
            (lt, ":gold", ":cost"),
            (display_message, "@Not enough yen to tune this vehicle.", 0xFFFF6644),
        (else_try),
            (store_sub, ":off", ":slot_idx", 1),
            (store_add, ":spec_s", slot_party_veh_1_spec, ":off"),
            (store_add, ":cond_s", slot_party_veh_1_cond, ":off"),
            (party_get_slot, ":cur_spec", "p_main_party", ":spec_s"),
            (val_add, ":cur_spec", 1),
            (troop_remove_gold, "trp_player", ":cost"),
            (party_set_slot, "p_main_party", ":spec_s", ":cur_spec"),
            (party_set_slot, "p_main_party", ":cond_s", 100),
            (display_message, "@Upgraded {s10} spec and restored condition to 100%.", 0xFF66FF66),
            (assign, ":res", 1),
        (try_end),
        (assign, reg0, ":res"),
    ]),

    # script_osaka_garage_sell_vehicle
    # INPUT: arg1 = slot_1_to_7; OUTPUT: reg0 = refund yen
    ("osaka_garage_sell_vehicle", [
        (store_script_param, ":slot_idx", 1),
        (call_script, "script_osaka_garage_inspect_slot", ":slot_idx"),
        (assign, ":refund", reg9),
        (store_sub, ":off", ":slot_idx", 1),
        (store_add, ":type_s", slot_party_veh_1_type, ":off"),
        (store_add, ":cond_s", slot_party_veh_1_cond, ":off"),
        (store_add, ":spec_s", slot_party_veh_1_spec, ":off"),
        (store_add, ":name_s", slot_party_veh_1_name, ":off"),
        (party_get_slot, ":vtype", "p_main_party", ":type_s"),
        (assign, ":paid", 0),
        (try_begin),
            (gt, ":vtype", 0),
            (party_set_slot, "p_main_party", ":type_s", 0),
            (party_set_slot, "p_main_party", ":cond_s", 0),
            (party_set_slot, "p_main_party", ":spec_s", 0),
            (party_set_slot, "p_main_party", ":name_s", 0),
            (troop_add_gold, "trp_player", ":refund"),
            (call_script, "script_osaka_sync_flagship_cache", "p_main_party"),
            (assign, reg1, ":refund"),
            (display_message, "@Sold {s10} for {reg1} yen.", 0xFFFFCC44),
            (assign, ":paid", ":refund"),
        (try_end),
        (assign, reg0, ":paid"),
    ]),

    # script_osaka_garage_depart_expressway
    # Launches player convoy onto the Hanshin Expressway from $current_town's port
    # if cf_osaka_crew_fit_in_vehicles succeeds.
    ("osaka_garage_depart_expressway", [
        (try_begin),
            (call_script, "script_cf_osaka_crew_fit_in_vehicles", "p_main_party"),
            (party_get_slot, ":port", "$current_town", slot_town_port),
            (party_get_position, pos1, ":port"),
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
                (try_begin),
                    (gt, "$g_main_ship_party", 0),
                    (party_is_active, "$g_main_ship_party"),
                    (remove_party, "$g_main_ship_party"),
                    (assign, "$g_main_ship_party", 0),
                (try_end),
                (display_message, "@Departed onto Hanshin Expressway with your convoy!", 0xFF88DDFF),
                (change_screen_return),
            (else_try),
                (display_message, "@Expressway lane blocked nearby.", 0xFFFF6644),
            (try_end),
        (else_try),
            (display_message, "@Too many crew and prisoners for your convoy capacity!", 0xFFFF6644),
        (try_end),
    ]),
]


def modmerge(var_set):
    try:
        var_name_1 = "scripts"
        orig_scripts = var_set[var_name_1]
        existing = {s[0] for s in orig_scripts}
        for sc in scripts:
            if sc[0] not in existing:
                orig_scripts.append(sc)
    except KeyError:
        pass
