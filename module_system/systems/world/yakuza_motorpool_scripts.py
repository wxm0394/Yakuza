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
