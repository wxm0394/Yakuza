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
            (assign, reg1, 135),
            (assign, reg2, 7000),
            (assign, reg3, "icon_galley"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_TRUCK),
            (assign, reg0, 55),
            (assign, reg1, 90),
            (assign, reg2, 10000),
            (assign, reg3, "icon_carrack"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_VAN),
            (assign, reg0, 35),
            (assign, reg1, 110),
            (assign, reg2, 8000),
            (assign, reg3, "icon_dhow"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_ARMORED_VAN),
            (assign, reg0, 45),
            (assign, reg1, 95),
            (assign, reg2, 14000),
            (assign, reg3, "icon_dhow"),
        (else_try),
            (eq, ":vtype", VEH_TYPE_BUS),
            (assign, reg0, 80),
            (assign, reg1, 85),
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
