# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Underground Garage & Motorpool Menus (Phase 3).

Appends the Underground Garage sub-menus (`osaka_garage_buy`, `osaka_garage_fleet`,
`osaka_garage_slot_detail`) via modmerger without altering any existing menu indices.
"""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *
from core.shared_constants import (
    VEH_SPEC_STOCK,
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


def _fleet_slot_option(slot_idx: int):
    """Build a menu option for motorpool slot 1..7."""
    offset = slot_idx - 1
    type_slot = slot_party_veh_1_type + offset
    cond_slot = slot_party_veh_1_cond + offset
    spec_slot = slot_party_veh_1_spec + offset
    s_name = s10 + offset  # s10..s16
    s_spec = s21 + offset  # s21..s27
    r_cond = reg10 + offset  # reg10..reg16
    return (
        f"fleet_slot_{slot_idx}",
        [
            (party_get_slot, ":vtype", "p_main_party", type_slot),
            (gt, ":vtype", 0),
            (party_get_slot, r_cond, "p_main_party", cond_slot),
            (party_get_slot, ":vspec", "p_main_party", spec_slot),
            (call_script, "script_osaka_get_vehicle_name_to_sreg", ":vtype"),
            (str_store_string_reg, s_name, s10),
            (call_script, "script_osaka_get_spec_name_to_sreg", ":vspec"),
            (str_store_string_reg, s_spec, s11),
        ],
        f"Slot {slot_idx}: {{{s_name}}} [{{{s_spec}}}] - Cond {{{r_cond}}}%%"
        if False
        else f"Slot {slot_idx}: {{s{10 + offset}}} [{{s{21 + offset}}}] (Cond {{reg{10 + offset}}}%)",
        [
            (assign, "$g_osaka_selected_veh_slot", slot_idx),
            (jump_to_menu, "mnu_osaka_garage_slot_detail"),
        ],
    )


game_menus = [
    (
        "osaka_garage_buy",
        0,
        "Underground Garage Showroom — Purchased vehicles are added directly to your motorpool (max 7).^^Owned: {reg1}/7 | Total Capacity: {reg2} | Cash: {reg5} yen",
        "none",
        [
            (call_script, "script_osaka_sync_flagship_cache", "p_main_party"),
            (store_troop_gold, reg5, "trp_player"),
        ],
        [
            (
                "buy_veh_sedan",
                [],
                "Buy Black Sedan (12 seats, +15% speed) — 5,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_SEDAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_coupe",
                [],
                "Buy Tuned Street Coupe (20 seats, +25% speed) — 7,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_COUPE, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_van",
                [],
                "Buy Gang HiAce Van (35 seats, +12% speed) — 8,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_VAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_truck",
                [],
                "Buy Armored Heavy Truck (55 seats, +5% speed) — 10,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_TRUCK, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_armored_van",
                [],
                "Buy Armored Riot Van (45 seats, +8% speed) — 14,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_ARMORED_VAN, VEH_SPEC_STOCK),
                    (jump_to_menu, "mnu_osaka_garage_buy"),
                ],
            ),
            (
                "buy_veh_bus",
                [],
                "Buy Charter Tour Bus (80 seats, +3% speed) — 22,000 yen",
                [
                    (call_script, "script_osaka_garage_buy_vehicle", VEH_TYPE_BUS, VEH_SPEC_STOCK),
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
        "osaka_garage_fleet",
        0,
        "Your Motorpool — Select a vehicle to set as Flagship (Slot 1), repair, tune, or sell.^^Vehicles: {reg1}/7 | Total Capacity: {reg2} | Crew+Prisoners: {reg3}",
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
        "Vehicle Slot {reg4}: {s10} [{s11}]^^Condition: {reg5}% | Seats: {reg6} | Repair Cost: {reg7} yen | Tune Cost: {reg8} yen | Sell Value: {reg9} yen",
        "none",
        [
            (call_script, "script_osaka_garage_inspect_slot", "$g_osaka_selected_veh_slot"),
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
]


def modmerge(var_set):
    try:
        orig_menus = var_set["game_menus"]
        existing = {m[0] for m in orig_menus}
        for m in game_menus:
            if m[0] not in existing:
                orig_menus.append(m)
    except KeyError:
        pass
