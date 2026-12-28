# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Underground Garage & Motorpool Menus (VC Stage 2).

Appends all VC-parity Underground Garage sub-menus via modmerger:
  - `osaka_garage_buy`        : Standard & Used direct showroom
  - `osaka_garage_stock`      : Dynamic town dealership lot (0..3 refreshed weekly, VC slots 8..10)
  - `osaka_garage_custom`     : Custom Build Workshop configurator & pickup (VC shipyard order)
  - `osaka_garage_fleet`      : Active convoy slot list (1..7)
  - `osaka_garage_slot_detail`: Flagship / Rename / Repair / Tune / Park in Town / Sell
  - `osaka_garage_storage`    : Per-town garage storage (1..7) & retrieve to convoy
  - `osaka_garage_summon`     : Remote towing dispatch ('Bring Fleet to Port')
"""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *
from core.shared_constants import (
    IC_RAMP_RIGHT_CLICK_EXIT_RADIUS,
    VEH_PKG_REINFORCED,
    VEH_PKG_STANDARD,
    VEH_SPEC_STOCK,
    VEH_SPEC_TUNED,
    VEH_SPEC_USED,
    VEH_TYPE_ARMORED_VAN,
    VEH_TYPE_BUS,
    VEH_TYPE_COUPE,
    VEH_TYPE_SEDAN,
    VEH_TYPE_TRUCK,
    VEH_TYPE_VAN,
    slot_party_veh_1_cond,
    slot_party_veh_1_spec,
    slot_party_veh_1_type,
)

PORT_HUB_TOWNS = (
    "p_town_1",
    "p_town_2",
    "p_town_6",
    "p_town_12",
    "p_town_13",
    "p_town_15",
    "p_town_19",
)


def _fleet_slot_option(slot_idx: int):
    """Build a menu option for active motorpool slot 1..7."""
    offset = slot_idx - 1
    type_slot = slot_party_veh_1_type + offset
    cond_slot = slot_party_veh_1_cond + offset
    spec_slot = slot_party_veh_1_spec + offset
    s_name = s30 + offset    # s30..s36 (isolated from s10..s13 helper regs)
    s_spec = s40 + offset    # s40..s46
    r_cond = reg30 + offset  # reg30..reg36
    return (
        f"fleet_slot_{slot_idx}",
        [
            (party_get_slot, ":vtype", "p_main_party", type_slot),
            (gt, ":vtype", 0),
            (party_get_slot, r_cond, "p_main_party", cond_slot),
            (party_get_slot, ":vspec", "p_main_party", spec_slot),
            (call_script, "script_osaka_get_slot_callsign_to_s12", "p_main_party", slot_idx),
            (str_store_string_reg, s_name, s12),
            (call_script, "script_osaka_get_spec_name_to_sreg", ":vspec"),
            (str_store_string_reg, s_spec, s11),
        ],
        f"Slot {slot_idx}: {{s{30 + offset}}} [{{s{40 + offset}}}] (Cond {{reg{30 + offset}}}%)",
        [
            (assign, "$g_osaka_selected_veh_slot", slot_idx),
            (jump_to_menu, "mnu_osaka_garage_slot_detail"),
        ],
    )


def _stock_slot_option(stock_idx: int):
    """Build a menu option for dealership stock slot 1..3 (VC slots 8..10)."""
    offset = stock_idx - 1
    s_call = s30 + offset   # s30..s32 (isolated from s10..s13 helper regs)
    s_mod = s34 + offset    # s34..s36
    s_sp = s38 + offset     # s38..s40
    r_pr = reg30 + offset   # reg30..reg32
    r_cd = reg34 + offset   # reg34..reg36
    return (
        f"stock_buy_{stock_idx}",
        [
            (call_script, "script_osaka_garage_inspect_stock_slot", "$current_town", stock_idx),
            (gt, reg0, 0),
            (assign, r_pr, reg1),
            (assign, r_cd, reg2),
            (str_store_string_reg, s_call, s12),
            (str_store_string_reg, s_mod, s10),
            (str_store_string_reg, s_sp, s11),
        ],
        f"Buy '{{s{30 + offset}}}' ({{s{34 + offset}}}, {{s{38 + offset}}}, {{reg{34 + offset}}}% cond) — {{reg{30 + offset}}} yen",
        [
            (call_script, "script_osaka_garage_buy_stock_slot", "$current_town", stock_idx),
            (jump_to_menu, "mnu_osaka_garage_stock"),
        ],
    )


def _storage_slot_option(slot_idx: int):
    """Build a menu option for town garage storage slot 1..7 (retrieve into active convoy)."""
    offset = slot_idx - 1
    type_slot = slot_party_veh_1_type + offset
    cond_slot = slot_party_veh_1_cond + offset
    spec_slot = slot_party_veh_1_spec + offset
    s_name = s30 + offset    # s30..s36 (isolated from s10..s13 helper regs)
    s_spec = s40 + offset    # s40..s46
    r_cond = reg30 + offset  # reg30..reg36
    return (
        f"storage_retrieve_{slot_idx}",
        [
            (party_get_slot, ":vtype", "$current_town", type_slot),
            (gt, ":vtype", 0),
            (party_get_slot, r_cond, "$current_town", cond_slot),
            (party_get_slot, ":vspec", "$current_town", spec_slot),
            (call_script, "script_osaka_get_slot_callsign_to_s12", "$current_town", slot_idx),
            (str_store_string_reg, s_name, s12),
            (call_script, "script_osaka_get_spec_name_to_sreg", ":vspec"),
            (str_store_string_reg, s_spec, s11),
        ],
        f"Retrieve Slot {slot_idx}: {{s{30 + offset}}} [{{s{40 + offset}}}] (Cond {{reg{30 + offset}}}%)",
        [
            (call_script, "script_osaka_retrieve_vehicle_from_town", "$current_town", slot_idx),
            (try_begin),
                (gt, reg0, 0),
                (assign, reg1, reg0),
                (display_message, "@Motorpool vehicle retrieved to convoy slot {reg1}.", 0xFF66FF66),
            (else_try),
                (eq, reg0, -1),
                (display_message, "@Motorpool fleet limit reached. Raise Fleet Command skill or park vehicles in town.", 0xFFFF6644),
            (try_end),
            (jump_to_menu, "mnu_osaka_garage_storage"),
        ],
    )


def _summon_town_option(idx: int, town_id: str):
    """Build a remote towing dispatch option from another hub town into $current_town."""
    s_town = s30 + idx      # s30..s36
    r_cnt = reg30 + idx     # reg30..reg36
    r_fee = reg40 + idx     # reg40..reg46
    return (
        f"summon_from_{town_id}",
        [
            (neq, "$current_town", town_id),
            (call_script, "script_osaka_sync_flagship_cache", town_id),
            (gt, reg1, 0),
            (assign, r_cnt, reg1),
            (store_distance_to_party_from_party, ":d", town_id, "$current_town"),
            (store_mul, ":f", reg1, 300),
            (store_mul, ":df", ":d", 15),
            (val_add, ":f", ":df"),
            (val_max, ":f", 500),
            (assign, r_fee, ":f"),
            (str_store_party_name, s_town, town_id),
        ],
        f"Tow {{reg{30 + idx}}} vehicle(s) from {{s{30 + idx}}} ({{reg{40 + idx}}} yen)",
        [
            (call_script, "script_osaka_summon_fleet_to_town", town_id, "$current_town"),
            (assign, ":res", reg0),
            (assign, ":fee", reg1),
            (try_begin),
                (gt, ":res", 0),
                (assign, reg1, ":res"),
                (assign, reg2, ":fee"),
                (display_message, "@Motorpool towing dispatched: {reg1} vehicle(s) moved for {reg2} yen.", 0xFF66FF66),
            (else_try),
                (eq, ":res", -1),
                (display_message, "@Not enough yen to pay the towing fee.", 0xFFFF6644),
            (else_try),
                (eq, ":res", -2),
                (display_message, "@Your motorpool is full (7/7 vehicles). Sell a vehicle first.", 0xFFFF6644),
            (try_end),
            (jump_to_menu, "mnu_osaka_garage_storage"),
        ],
    )


game_menus = [
    (
        "osaka_garage_buy",
        0,
        "Underground Garage Showroom — Purchased vehicles are added directly to your motorpool (active cap: {reg5}).^^Owned: {reg1}/{reg5} | Total Capacity: {reg2} | Cash: {reg6} yen",
        "none",
        [
            (call_script, "script_osaka_garage_format_summary"),
            (store_troop_gold, reg6, "trp_player"),
        ],
        [
            (
                "buy_veh_sedan",
                [],
                "Buy Black Sedan (12 seats, speed 115) — 5,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_SEDAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_coupe",
                [],
                "Buy Tuned Street Coupe (20 seats, speed 130) — 7,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_COUPE, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_van",
                [],
                "Buy Gang HiAce Van (35 seats, speed 110) — 8,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_VAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_truck",
                [],
                "Buy Armored Heavy Truck (55 seats, speed 92) — 10,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_TRUCK, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_armored_van",
                [],
                "Buy Armored Riot Van (45 seats, speed 98) — 14,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_ARMORED_VAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_bus",
                [],
                "Buy Charter Tour Bus (80 seats, speed 88) — 22,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_BUS, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_used_sedan",
                [],
                "Buy Used Black Sedan (12 seats, 75% cond) — 3,480 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_SEDAN, VEH_SPEC_USED),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_used_coupe",
                [],
                "Buy Used Street Coupe (20 seats, 75% cond) — 4,872 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_COUPE, VEH_SPEC_USED),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_used_van",
                [],
                "Buy Used Gang HiAce Van (35 seats, 75% cond) — 5,568 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_VAN, VEH_SPEC_USED),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_garage_stock",
        0,
        "Dealership Lot — Ready-to-buy vehicles rotate weekly across Osaka's 7 expressway hubs. If your active convoy is at Fleet Command limit, purchases are stored in this town's garage.^^Active Convoy: {reg1}/{reg5} | Stored Here: {reg6}/7 | Stock: {reg10}/3 | Cash: {reg4} yen",
        "none",
        [
            (call_script, "script_osaka_garage_format_vc_hub"),
            (store_troop_gold, reg4, "trp_player"),
        ],
        [
            _stock_slot_option(1),
            _stock_slot_option(2),
            _stock_slot_option(3),
            (
                "stock_goto_custom",
                [(eq, reg10, 0)],
                "Lot is empty this week — Go to Custom Build Workshop.",
                [(jump_to_menu, "mnu_osaka_garage_custom")],
            ),
            (
                "stock_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_garage_custom",
        0,
        "Custom Build Workshop — Commission a factory-fresh 100% condition vehicle tailored to your syndicate's specs.^^Selected: {s10} | Spec: {s11} | Chassis: {s12} | Paint: {s13}^Stats: {reg5} seats, base speed {reg6} | Build Time: {reg8} days | Price: {reg7} yen | Cash: {reg4} yen",
        "none",
        [
            (call_script, "script_osaka_garage_format_custom_preview"),
            (store_troop_gold, reg4, "trp_player"),
            (call_script, "script_osaka_garage_check_build_order", "$current_town"),
            (assign, reg10, reg0),
            (assign, reg11, reg1),
            (assign, reg12, reg2),
        ],
        [
            (
                "custom_collect_convoy",
                [(gt, reg10, 0), (eq, reg11, 0)],
                "Order Ready! Collect Finished Vehicle into Active Convoy.",
                [
                    (call_script, "script_osaka_garage_collect_build_order", "$current_town", "p_main_party"),
                    (try_begin),
                        (gt, reg0, 0),
                        (assign, reg1, reg0),
                        (display_message, "@Motorpool custom vehicle delivered to slot {reg1}.", 0xFF66FF66),
                    (else_try),
                        (eq, reg0, -1),
                        (display_message, "@Motorpool fleet limit reached. Raise Fleet Command skill or park vehicles in town.", 0xFFFF6644),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_collect_storage",
                [(gt, reg10, 0), (eq, reg11, 0)],
                "Order Ready! Store Finished Vehicle in This Town's Garage.",
                [
                    (call_script, "script_osaka_garage_collect_build_order", "$current_town", "$current_town"),
                    (try_begin),
                        (gt, reg0, 0),
                        (assign, reg1, reg0),
                        (display_message, "@Motorpool custom vehicle delivered to slot {reg1}.", 0xFF88DDFF),
                    (else_try),
                        (display_message, "@Your motorpool is full (7/7 vehicles). Sell a vehicle first.", 0xFFFF6644),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_order_in_progress",
                [(gt, reg10, 0), (gt, reg11, 0)],
                "Build in progress: {reg12} day(s) / {reg11} hour(s) remaining (Return later).",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
            (
                "custom_cycle_model",
                [(eq, reg10, 0)],
                "Change Model (Current: {s10})",
                [
                    (val_add, "$g_osaka_build_model", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_model", 6),
                        (assign, "$g_osaka_build_model", 1),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_cycle_spec",
                [(eq, reg10, 0)],
                "Change Spec Grade (Current: {s11})",
                [
                    (val_add, "$g_osaka_build_spec", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_spec", 2),
                        (assign, "$g_osaka_build_spec", 0),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_toggle_pkg",
                [(eq, reg10, 0)],
                "Toggle Chassis Package (Current: {s12})",
                [
                    (try_begin),
                        (eq, "$g_osaka_build_pkg", VEH_PKG_STANDARD),
                        (assign, "$g_osaka_build_pkg", VEH_PKG_REINFORCED),
                    (else_try),
                        (assign, "$g_osaka_build_pkg", VEH_PKG_STANDARD),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_cycle_paint",
                [(eq, reg10, 0)],
                "Change Paint Finish (Current: {s13})",
                [
                    (val_add, "$g_osaka_build_paint", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_paint", 4),
                        (assign, "$g_osaka_build_paint", 0),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_place_order",
                [(eq, reg10, 0)],
                "Commission Custom Build ({reg7} yen, {reg8} days)",
                [
                    (call_script, "script_osaka_garage_format_custom_preview"),
                    (assign, ":enc", reg9),
                    (call_script, "script_osaka_garage_start_build_order", "$current_town", "$g_osaka_build_model", ":enc"),
                    (try_begin),
                        (eq, reg0, 1),
                        (display_message, "@Motorpool custom build started: ready in {reg2} days.", 0xFF66FF66),
                    (else_try),
                        (eq, reg0, 0),
                        (display_message, "@Not enough yen to buy this vehicle.", 0xFFFF6644),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_custom"),
                ],
            ),
            (
                "custom_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_garage_fleet",
        0,
        "Your Active Convoy — Select a vehicle to set as Flagship (Slot 1), rename, repair, tune, park in town garage, or sell.^^Vehicles: {reg1}/{reg5} | Total Capacity: {reg2} | Crew+Prisoners: {reg3}",
        "none",
        [
            (call_script, "script_osaka_garage_format_summary"),
        ],
        [
            _fleet_slot_option(1),
            _fleet_slot_option(2),
            _fleet_slot_option(3),
            _fleet_slot_option(4),
            _fleet_slot_option(5),
            _fleet_slot_option(6),
            _fleet_slot_option(7),
            (
                "fleet_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_garage_slot_detail",
        0,
        "Vehicle Slot {reg4}: '{s12}' ({s10} [{s11}])^^Condition: {reg5}% | Seats: {reg6} | Repair Cost: {reg7} yen | Tune Cost: {reg8} yen | Sell Value: {reg9} yen",
        "none",
        [
            (call_script, "script_osaka_garage_inspect_slot", "$g_osaka_selected_veh_slot"),
            (call_script, "script_osaka_get_slot_callsign_to_s12", "p_main_party", "$g_osaka_selected_veh_slot"),
        ],
        [
            (
                "slot_set_flagship",
                [(gt, "$g_osaka_selected_veh_slot", 1)],
                "Promote to Flagship (Slot 1).",
                [
                    (call_script, "script_osaka_garage_set_flagship", "$g_osaka_selected_veh_slot"),
                    (assign, "$g_osaka_selected_veh_slot", 1),
                    (jump_to_menu, "mnu_osaka_garage_slot_detail"),
                ],
            ),
            (
                "slot_rename",
                [],
                "Rename Vehicle (Cycle Osaka Callsign).",
                [
                    (call_script, "script_osaka_rename_vehicle_slot", "p_main_party", "$g_osaka_selected_veh_slot", 0),
                    (jump_to_menu, "mnu_osaka_garage_slot_detail"),
                ],
            ),
            (
                "slot_repair",
                [(lt, reg5, 100)],
                "Repair Vehicle to 100% ({reg7} yen).",
                [
                    (call_script, "script_osaka_garage_repair_vehicle", "$g_osaka_selected_veh_slot"),
                    (jump_to_menu, "mnu_osaka_garage_slot_detail"),
                ],
            ),
            (
                "slot_tune",
                [(gt, reg8, 0)],
                "Upgrade Spec ({reg8} yen).",
                [
                    (call_script, "script_osaka_garage_tune_vehicle", "$g_osaka_selected_veh_slot"),
                    (jump_to_menu, "mnu_osaka_garage_slot_detail"),
                ],
            ),
            (
                "slot_store_town",
                [],
                "Park Vehicle in This Town's Garage Storage.",
                [
                    (call_script, "script_osaka_store_vehicle_in_town", "$current_town", "$g_osaka_selected_veh_slot"),
                    (try_begin),
                        (gt, reg0, 0),
                        (assign, reg1, reg0),
                        (display_message, "@Motorpool vehicle stored in town garage slot {reg1}.", 0xFF88DDFF),
                    (else_try),
                        (display_message, "@Your motorpool is full (7/7 vehicles). Sell a vehicle first.", 0xFFFF6644),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_fleet"),
                ],
            ),
            (
                "slot_sell",
                [],
                "Sell Vehicle (+{reg9} yen).",
                [
                    (call_script, "script_osaka_garage_sell_vehicle", "$g_osaka_selected_veh_slot"),
                    (jump_to_menu, "mnu_osaka_garage_fleet"),
                ],
            ),
            (
                "slot_back",
                [],
                "Back to Motorpool.",
                [(jump_to_menu, "mnu_osaka_garage_fleet")],
            ),
        ],
    ),
    (
        "osaka_garage_storage",
        0,
        "Town Garage Storage — Vehicles parked here remain safe while you travel light. Click any vehicle to retrieve it into your active convoy (limit: {reg5}).^^Active Convoy: {reg1}/{reg5} | Stored Here: {reg6}/7",
        "none",
        [
            (call_script, "script_osaka_garage_format_vc_hub"),
        ],
        [
            _storage_slot_option(1),
            _storage_slot_option(2),
            _storage_slot_option(3),
            _storage_slot_option(4),
            _storage_slot_option(5),
            _storage_slot_option(6),
            _storage_slot_option(7),
            (
                "storage_summon_menu",
                [],
                "Tow / Summon Fleet to This Garage (From Other Hubs or Roadside).",
                [(jump_to_menu, "mnu_osaka_garage_summon")],
            ),
            (
                "storage_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_garage_summon",
        0,
        "Remote Towing Dispatch (Bring Fleet to Port) — Pay towing fees to transfer parked vehicles from another hub garage or roadside IC shoulder into this garage.^^Stored Here: {reg6}/7 | Cash: {reg4} yen",
        "none",
        [
            (call_script, "script_osaka_garage_format_vc_hub"),
            (store_troop_gold, reg4, "trp_player"),
        ],
        [
            (
                "summon_from_roadside",
                [
                    (gt, "$g_main_ship_party", 0),
                    (party_is_active, "$g_main_ship_party"),
                    (call_script, "script_osaka_sync_flagship_cache", "$g_main_ship_party"),
                    (gt, reg1, 0),
                    (assign, reg18, reg1),
                    (store_distance_to_party_from_party, ":d", "$g_main_ship_party", "$current_town"),
                    (store_mul, ":f", reg1, 300),
                    (store_mul, ":df", ":d", 15),
                    (val_add, ":f", ":df"),
                    (val_max, ":f", 500),
                    (assign, reg19, ":f"),
                ],
                "Tow {reg18} vehicle(s) from Roadside Parked Convoy ({reg19} yen)",
                [
                    (call_script, "script_osaka_summon_fleet_to_town", "$g_main_ship_party", "$current_town"),
                    (assign, ":res", reg0),
                    (assign, ":fee", reg1),
                    (try_begin),
                        (gt, ":res", 0),
                        (assign, reg1, ":res"),
                        (assign, reg2, ":fee"),
                        (display_message, "@Motorpool towing dispatched: {reg1} vehicle(s) moved for {reg2} yen.", 0xFF66FF66),
                    (else_try),
                        (eq, ":res", -1),
                        (display_message, "@Not enough yen to pay the towing fee.", 0xFFFF6644),
                    (else_try),
                        (eq, ":res", -2),
                        (display_message, "@Your motorpool is full (7/7 vehicles). Sell a vehicle first.", 0xFFFF6644),
                    (try_end),
                    (jump_to_menu, "mnu_osaka_garage_storage"),
                ],
            ),
            *[_summon_town_option(i, tid) for i, tid in enumerate(PORT_HUB_TOWNS)],
            (
                "summon_back",
                [],
                "Back to Town Garage Storage.",
                [(jump_to_menu, "mnu_osaka_garage_storage")],
            ),
        ],
    ),
    (
        "osaka_garage_charter",
        0,
        "Expressway Charter Bus / Ferry Transit — Hire a private syndicate charter between Osaka's 7 expressway hubs (no personal vehicle required).^^Cash: {reg4} yen | Party + Prisoners: {reg3}",
        "none",
        [
            (call_script, "script_osaka_garage_format_summary"),
            (store_troop_gold, reg4, "trp_player"),
        ],
        [
            *[
                (
                    f"charter_to_{tid}",
                    [
                        (neq, "$current_town", tid),
                        (call_script, "script_osaka_charter_calc_fare", "$current_town", tid),
                        (assign, reg30 + i, reg0),
                        (str_store_party_name, s30 + i, tid),
                    ],
                    f"Charter Express Bus to {{s{30 + i}}} ({{reg{30 + i}}} yen)",
                    [
                        (call_script, "script_osaka_charter_travel_to_town", tid),
                        (try_begin),
                            (eq, reg0, 1),
                            (jump_to_menu, "mnu_town"),
                        (else_try),
                            (jump_to_menu, "mnu_osaka_garage_charter"),
                        (try_end),
                    ],
                )
                for i, tid in enumerate(PORT_HUB_TOWNS)
            ],
            (
                "charter_back",
                [],
                "Back to Underground Garage.",
                [(jump_to_menu, "mnu_buy_ship")],
            ),
        ],
    ),
    (
        "osaka_highway_camp",
        0,
        "Hanshin Expressway Convoy Camp — Manage your active vehicles while on the expressway.^^Active Convoy: {reg1}/{reg5} | Capacity: {reg2} | Crew+Prisoners: {reg3} | Highway Speed: {reg14}%",
        "none",
        [
            (call_script, "script_osaka_get_convoy_speed_bonus", "p_main_party"),
            (assign, reg14, reg1),
            (call_script, "script_osaka_garage_format_summary"),
            (call_script, "script_osaka_check_near_ic_ramp", "p_main_party", IC_RAMP_RIGHT_CLICK_EXIT_RADIUS),
            (assign, reg15, reg0),
        ],
        [
            (
                "hw_camp_flagship",
                [(gt, reg1, 1)],
                "Switch Convoy Flagship (Promote another vehicle to Slot 1).",
                [(jump_to_menu, "mnu_osaka_highway_flagship")],
            ),
            (
                "hw_camp_split",
                [(gt, reg1, 1), (ge, reg15, 0)],
                "Split Convoy at Nearby IC Ramp (Leave a vehicle parked on shoulder).",
                [
                    (assign, "$g_osaka_split_ramp", reg15),
                    (jump_to_menu, "mnu_osaka_highway_split"),
                ],
            ),
            (
                "hw_camp_rest",
                [],
                "Pull over and rest crew on shoulder (6 hours).",
                [
                    (rest_for_hours_interactive, 6, 5, 1),
                    (change_screen_return),
                ],
            ),
            (
                "hw_camp_kanjo_loop",
                [],
                "Enter Hanshin Route 1 Kanjo Loop (2.37 km Circuit Chase Test).",
                [
                    (modify_visitors_at_site, "scn_osaka_kanjo_loop"),
                    (reset_visitors),
                    (set_visitor, 0, "trp_player"),
                    (set_jump_mission, "mt_osaka_kanjo_loop_chase"),
                    (jump_to_scene, "scn_osaka_kanjo_loop"),
                    (change_screen_mission),
                ],
            ),
            (
                "hw_camp_proving",
                [],
                "Enter Expressway Chase & Collision Physics Proving Ground (12 Vehicles).",
                [
                    (modify_visitors_at_site, "scn_osaka_highway_proving_ground"),
                    (reset_visitors),
                    (set_visitor, 0, "trp_player"),
                    (set_jump_mission, "mt_osaka_highway_proving_ground"),
                    (jump_to_scene, "scn_osaka_highway_proving_ground"),
                    (change_screen_mission),
                ],
            ),
            (
                "hw_camp_back",
                [],
                "Back to Camp Menu.",
                [(jump_to_menu, "mnu_camp")],
            ),
        ],
    ),
    (
        "osaka_highway_flagship",
        0,
        "Switch Convoy Flagship — Choose which vehicle leads your convoy on the Hanshin Expressway.",
        "none",
        [],
        [
            *[
                (
                    f"hw_flagship_{slot_idx}",
                    [
                        (party_get_slot, ":vt", "p_main_party", slot_party_veh_1_type + slot_idx - 1),
                        (gt, ":vt", 0),
                        (party_get_slot, reg30 + slot_idx - 1, "p_main_party", slot_party_veh_1_cond + slot_idx - 1),
                        (call_script, "script_osaka_get_slot_callsign_to_s12", "p_main_party", slot_idx),
                        (str_store_string_reg, s30 + slot_idx - 1, s12),
                    ],
                    f"Promote Slot {slot_idx}: {{s{30 + slot_idx - 1}}} (Cond {{reg{30 + slot_idx - 1}}}%) to Flagship",
                    [
                        (call_script, "script_osaka_garage_set_flagship", slot_idx),
                        (jump_to_menu, "mnu_osaka_highway_camp"),
                    ],
                )
                for slot_idx in range(2, 8)
            ],
            (
                "hw_flagship_back",
                [],
                "Back to Highway Convoy Camp.",
                [(jump_to_menu, "mnu_osaka_highway_camp")],
            ),
        ],
    ),
    (
        "osaka_highway_split",
        0,
        "Split Convoy at IC Ramp — Select 1 vehicle to leave parked at the ramp shoulder (remaining convoy must still hold all crew & prisoners).",
        "none",
        [],
        [
            *[
                (
                    f"hw_split_{slot_idx}",
                    [
                        (party_get_slot, ":vt", "p_main_party", slot_party_veh_1_type + slot_idx - 1),
                        (gt, ":vt", 0),
                        (party_get_slot, reg30 + slot_idx - 1, "p_main_party", slot_party_veh_1_cond + slot_idx - 1),
                        (call_script, "script_osaka_get_slot_callsign_to_s12", "p_main_party", slot_idx),
                        (str_store_string_reg, s30 + slot_idx - 1, s12),
                    ],
                    f"Leave Slot {slot_idx}: {{s{30 + slot_idx - 1}}} (Cond {{reg{30 + slot_idx - 1}}}%) at IC Ramp",
                    [
                        (call_script, "script_osaka_split_vehicle_to_parked", slot_idx, "$g_osaka_split_ramp"),
                        (jump_to_menu, "mnu_osaka_highway_camp"),
                    ],
                )
                for slot_idx in range(1, 8)
            ],
            (
                "hw_split_back",
                [],
                "Back to Highway Convoy Camp.",
                [(jump_to_menu, "mnu_osaka_highway_camp")],
            ),
        ],
    ),
    (
        "osaka_vehicle_capture",
        0,
        "After the highway shootout, you can seize one of the enemy's vehicles! It is a {s10} ('{s12}', {s11}), heavily damaged from the fight (Condition: {reg5}%). Add this wreck to your convoy?",
        "none",
        [
            (call_script, "script_osaka_get_vehicle_name_to_sreg", "$g_osaka_cap_vtype"),
            (call_script, "script_osaka_get_spec_name_to_sreg", "$g_osaka_cap_vspec"),
            (str_store_string, s12, "$g_osaka_cap_vname"),
            (assign, reg5, "$g_osaka_cap_vcond"),
        ],
        [
            (
                "osaka_cap_accept",
                [],
                "Add the damaged vehicle to your convoy.",
                [
                    (call_script, "script_osaka_accept_captured_vehicle"),
                    (jump_to_menu, "mnu_total_victory"),
                ],
            ),
            (
                "osaka_cap_leave",
                [],
                "Leave the wreck behind.",
                [
                    (assign, "$g_osaka_cap_vtype", 0),
                    (jump_to_menu, "mnu_total_victory"),
                ],
            ),
        ],
    ),
    (
        "osaka_fleet_report",
        0,
        "1993 Osaka Motorpool & Fleet Report^^Total Vehicles Owned: {reg20}^Active Convoy: {reg21}/{reg22} (Seats: {reg23}, Highway Speed: {reg24}%)^Roadside Parked Convoy: {reg25} vehicle(s)^Stored Across Hub Garages: {reg26} vehicle(s) | Active Custom Orders: {reg27}",
        "none",
        [
            (call_script, "script_osaka_build_fleet_report_to_s1"),
            (assign, reg20, reg0),
            (assign, reg21, reg1),
            (assign, reg22, reg2),
            (assign, reg23, reg3),
            (assign, reg24, reg4),
            (assign, reg25, reg5),
            (assign, reg26, reg6),
            (assign, reg27, reg7),
        ],
        [
            *[
                (
                    f"fleet_rep_{tid}",
                    [
                        (call_script, "script_osaka_sync_flagship_cache", tid),
                        (assign, reg30 + i, reg1),
                        (call_script, "script_osaka_garage_check_build_order", tid),
                        (assign, reg40 + i, reg2),
                        (this_or_next|gt, reg30 + i, 0),
                        (gt, reg0, 0),
                        (str_store_party_name, s30 + i, tid),
                    ],
                    f"Hub {{s{30 + i}}}: {{reg{30 + i}}} vehicle(s) stored | Build order: {{reg{40 + i}}} day(s) left",
                    [(jump_to_menu, "mnu_osaka_fleet_report")],
                )
                for i, tid in enumerate(PORT_HUB_TOWNS)
            ],
            (
                "fleet_rep_back",
                [],
                "Back to Reports.",
                [(jump_to_menu, "mnu_reports")],
            ),
        ],
    ),
]


_CAMP_HW_OPTION = (
    "camp_osaka_highway_convoy",
    [(eq, "$g_player_icon_state", pis_ship)],
    "Highway Convoy Management (Flagship / Split Convoy / Rest).",
    [(jump_to_menu, "mnu_osaka_highway_camp")],
)

_CAMP_HW_KANJO_OPTION = (
    "camp_osaka_kanjo_loop",
    [],
    "Hanshin Route 1 Kanjo Loop (2.37 km Closed-Circuit Chase & Physics Test).",
    [
        (modify_visitors_at_site, "scn_osaka_kanjo_loop"),
        (reset_visitors),
        (set_visitor, 0, "trp_player"),
        (set_jump_mission, "mt_osaka_kanjo_loop_chase"),
        (jump_to_scene, "scn_osaka_kanjo_loop"),
        (change_screen_mission),
    ],
)

_CAMP_HW_TEST_OPTION = (
    "camp_osaka_highway_proving_ground",
    [],
    "Hanshin Expressway Vehicle Chase & Collision Physics Test (12 Models).",
    [
        (modify_visitors_at_site, "scn_osaka_highway_proving_ground"),
        (reset_visitors),
        (set_visitor, 0, "trp_player"),
        (set_jump_mission, "mt_osaka_highway_proving_ground"),
        (jump_to_scene, "scn_osaka_highway_proving_ground"),
        (change_screen_mission),
    ],
)

_REPORTS_FLEET_OPTION = (
    "reports_osaka_fleet",
    [],
    "View Motorpool & Fleet Report.",
    [(jump_to_menu, "mnu_osaka_fleet_report")],
)

_TOTAL_VICTORY_CAPTURE_HOOK = [
    (try_begin),
        (eq, "$g_osaka_cap_checked", 0),
        (assign, "$g_osaka_cap_checked", 1),
        (eq, "$g_player_icon_state", pis_ship),
        (gt, "$g_osaka_cap_enemy_vtype", 0),
        (assign, ":joined_help", 0),
        (try_begin),
            (eq, "$g_joined_battle_to_help", 1),
            (assign, ":joined_help", 1),
        (try_end),
        (call_script, "script_osaka_try_roll_vehicle_capture", "$g_osaka_cap_enemy_vtype", ":joined_help"),
        (assign, "$g_osaka_cap_enemy_vtype", 0),
        (eq, reg0, 1),
        (jump_to_menu, "mnu_osaka_vehicle_capture"),
    (try_end),
]


def modmerge(var_set):
    try:
        orig_menus = var_set["game_menus"]
        existing = {m[0] for m in orig_menus}
        for m in game_menus:
            if m[0] not in existing:
                orig_menus.append(m)
        for idx, m in enumerate(orig_menus):
            mid = m[0]
            if mid == "camp":
                opts = list(m[5])
                changed = False
                if not any(o[0] == "camp_osaka_highway_proving_ground" for o in opts):
                    opts.insert(0, _CAMP_HW_TEST_OPTION)
                    changed = True
                if not any(o[0] == "camp_osaka_kanjo_loop" for o in opts):
                    opts.insert(0, _CAMP_HW_KANJO_OPTION)
                    changed = True
                if not any(o[0] == "camp_osaka_highway_convoy" for o in opts):
                    opts.insert(0, _CAMP_HW_OPTION)
                    changed = True
                if changed:
                    orig_menus[idx] = (m[0], m[1], m[2], m[3], m[4], opts)
            elif mid == "reports":
                opts = list(m[5])
                if not any(o[0] == "reports_osaka_fleet" for o in opts):
                    ins = len(opts)
                    for oi, o in enumerate(opts):
                        if o[0] == "resume_travelling":
                            ins = oi
                            break
                    opts.insert(ins, _REPORTS_FLEET_OPTION)
                    orig_menus[idx] = (m[0], m[1], m[2], m[3], m[4], opts)
            elif mid == "total_victory":
                pre_ops = list(m[4])
                if not any(
                    isinstance(op_item, tuple) and len(op_item) > 1 and op_item[1] == "$g_osaka_cap_checked"
                    for op_item in pre_ops
                ):
                    orig_menus[idx] = (m[0], m[1], m[2], m[3], _TOTAL_VICTORY_CAPTURE_HOOK + pre_ops, m[5])
    except KeyError:
        pass
