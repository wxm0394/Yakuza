# -*- coding: utf-8 -*-
"""1993 Osaka Motorpool & Highway Battle Graphical UI Presentations.

Brings VC-grade graphical UI panels (`prsnt_*`) to Yakuza's expressway motorpool:
  1. `prsnt_osaka_garage_ui`       — Graphical Underground Garage & 7-Slot Convoy Control Panel
     (Flagship, Repair, Tune, Park to Town, Sell, Stock Quick-Buy, Launch Expressway, Launch Proving Ground)
  2. `prsnt_osaka_custom_build_ui` — Graphical Custom Build Workshop Configurator
     (Model, Spec, Chassis Package, Paint Finish live preview + Order/Collect)
  3. `prsnt_osaka_highway_hud`     — Read-Only Tactical Chase & Collision Physics Telemetry HUD
     (Live km/h speedometer, vehicle hull HP, collision count, last impact damage, controls bar)
"""
from header_common import *
from header_operations import *
from header_presentations import *
from header_triggers import *
from module_constants import *
from core.shared_constants import (
    VEH_PKG_REINFORCED,
    VEH_PKG_STANDARD,
    VEH_TYPE_SEDAN,
    slot_party_veh_1_cond,
    slot_party_veh_1_spec,
    slot_party_veh_1_type,
    slot_town_garage_stock_1_type,
)

# Presentation slot indices on trp_temp_array_a (stores overlay handles cleanly inside UI)
_UI_BASE = 200
_UI_BTN_CLOSE        = _UI_BASE + 0
_UI_BTN_DEPART       = _UI_BASE + 1
_UI_BTN_CUSTOM       = _UI_BASE + 2
_UI_BTN_PROVING      = _UI_BASE + 3
_UI_BTN_STORAGE_MENU = _UI_BASE + 4
_UI_BTN_CHARTER_MENU = _UI_BASE + 5
# Per-slot buttons for slots 1..7: flagship (10..16), repair (20..26), park (30..36), sell (40..46)
_UI_BTN_FLAG_BASE    = _UI_BASE + 10
_UI_BTN_REP_BASE     = _UI_BASE + 20
_UI_BTN_PARK_BASE    = _UI_BASE + 30
_UI_BTN_SELL_BASE    = _UI_BASE + 40
# Dealership stock buy buttons (1..3): 50..52
_UI_BTN_STOCK_BASE   = _UI_BASE + 50
# Custom build UI buttons: 60..67
_UI_BTN_CB_MODEL     = _UI_BASE + 60
_UI_BTN_CB_SPEC      = _UI_BASE + 61
_UI_BTN_CB_PKG       = _UI_BASE + 62
_UI_BTN_CB_PAINT     = _UI_BASE + 63
_UI_BTN_CB_ORDER     = _UI_BASE + 64
_UI_BTN_CB_COL_CONV  = _UI_BASE + 65
_UI_BTN_CB_COL_STOR  = _UI_BASE + 66
_UI_BTN_CB_BACK      = _UI_BASE + 67
# HUD text overlay handles: 70..73
_UI_HUD_SPEED        = _UI_BASE + 70
_UI_HUD_HULL         = _UI_BASE + 71
_UI_HUD_TELEM        = _UI_BASE + 72
_UI_HUD_LAST_MS      = _UI_BASE + 73


def _build_garage_ui_load_ops():
    ops = [
        (presentation_set_duration, 999999),
        (set_fixed_point_multiplier, 1000),
        # Reset button handles
        (try_for_range, ":k", _UI_BASE, _UI_BASE + 60),
            (troop_set_slot, "trp_temp_array_a", ":k", -1),
        (try_end),
        # Dark translucent backdrop panel
        (create_mesh_overlay, reg1, "mesh_white_plane"),
        (overlay_set_color, reg1, 0x10141C),
        (overlay_set_alpha, reg1, 0xDD),
        (position_set_x, pos1, 40),
        (position_set_y, pos1, 40),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 46000),
        (position_set_y, pos1, 33500),
        (overlay_set_size, reg1, pos1),

        # Fetch live hub metrics
        (call_script, "script_osaka_get_convoy_speed_bonus", "p_main_party"),
        (assign, reg14, reg1),
        (call_script, "script_osaka_garage_format_vc_hub"),
        (store_troop_gold, reg15, "trp_player"),
        (str_store_party_name, s20, "$current_town"),

        # Header banner
        (create_text_overlay, reg1, "@OSAKA 1993 UNDERGROUND MOTORPOOL — {s20}", tf_center_justify),
        (overlay_set_color, reg1, 0xFFDD55),
        (position_set_x, pos1, 500),
        (position_set_y, pos1, 685),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 1300),
        (position_set_y, pos1, 1300),
        (overlay_set_size, reg1, pos1),

        (create_text_overlay, reg1, "@Convoy: {reg1}/{reg5}  |  Seats: {reg2} (Crew+Pris: {reg3})  |  Highway Speed: {reg14}%  |  Driving: Lv.{reg4}  |  Cash: {reg15} yen", tf_center_justify),
        (overlay_set_color, reg1, 0xAADDEE),
        (position_set_x, pos1, 500),
        (position_set_y, pos1, 650),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 820),
        (position_set_y, pos1, 820),
        (overlay_set_size, reg1, pos1),

        # Left column title: Active Convoy Slots (1..7)
        (create_text_overlay, reg1, "@ACTIVE CONVOY SLOTS (1-7)", 0),
        (overlay_set_color, reg1, 0xFFCC66),
        (position_set_x, pos1, 65),
        (position_set_y, pos1, 610),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 950),
        (position_set_y, pos1, 950),
        (overlay_set_size, reg1, pos1),
    ]

    # 7 Active convoy rows (y = 565 down to 205, step 60)
    for slot_idx in range(1, 8):
        off = slot_idx - 1
        y_row = 565 - off * 60
        ops += [
            (party_get_slot, ":vt", "p_main_party", slot_party_veh_1_type + off),
            (try_begin),
                (gt, ":vt", 0),
                (party_get_slot, ":vc", "p_main_party", slot_party_veh_1_cond + off),
                (party_get_slot, ":vsp", "p_main_party", slot_party_veh_1_spec + off),
                (call_script, "script_osaka_get_slot_callsign_to_s12", "p_main_party", slot_idx),
                (call_script, "script_osaka_get_spec_name_to_sreg", ":vsp"),
                (assign, reg21, slot_idx),
                (assign, reg22, ":vc"),
                (create_text_overlay, reg1, "@#{reg21} {s12} [{s11}] Cond:{reg22}%", 0),
                (overlay_set_color, reg1, 0xFFFFFF),
                (position_set_x, pos1, 65),
                (position_set_y, pos1, y_row + 22),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 780),
                (position_set_y, pos1, 780),
                (overlay_set_size, reg1, pos1),
                # Action buttons: Flagship (slots 2..7), Repair, Park, Sell
                (try_begin),
                    (gt, slot_idx, 1),
                    (create_game_button_overlay, reg1, "@Lead"),
                    (position_set_x, pos1, 115),
                    (position_set_y, pos1, y_row - 6),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 75),
                    (position_set_y, pos1, 24),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_FLAG_BASE + off, reg1),
                (try_end),
                (create_game_button_overlay, reg1, "@Repair"),
                (position_set_x, pos1, 200),
                (position_set_y, pos1, y_row - 6),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 82),
                (position_set_y, pos1, 24),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_BTN_REP_BASE + off, reg1),

                (create_game_button_overlay, reg1, "@Store"),
                (position_set_x, pos1, 290),
                (position_set_y, pos1, y_row - 6),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 78),
                (position_set_y, pos1, 24),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_BTN_PARK_BASE + off, reg1),

                (create_game_button_overlay, reg1, "@Sell"),
                (position_set_x, pos1, 375),
                (position_set_y, pos1, y_row - 6),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 72),
                (position_set_y, pos1, 24),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_BTN_SELL_BASE + off, reg1),
            (else_try),
                (assign, reg21, slot_idx),
                (create_text_overlay, reg1, "@#{reg21} [Empty Bay]", 0),
                (overlay_set_color, reg1, 0x778899),
                (position_set_x, pos1, 65),
                (position_set_y, pos1, y_row + 15),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 760),
                (position_set_y, pos1, 760),
                (overlay_set_size, reg1, pos1),
            (try_end),
        ]

    # Right column: Weekly Dealership Stock (3 slots) + Quick Operations
    ops += [
        (create_text_overlay, reg1, "@DEALERSHIP WEEKLY STOCK (1-3)", 0),
        (overlay_set_color, reg1, 0xFFCC66),
        (position_set_x, pos1, 520),
        (position_set_y, pos1, 610),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 950),
        (position_set_y, pos1, 950),
        (overlay_set_size, reg1, pos1),
    ]
    for s_idx in range(1, 4):
        s_off = s_idx - 1
        y_st = 555 - s_off * 75
        ops += [
            (call_script, "script_osaka_garage_inspect_stock_slot", "$current_town", s_idx),
            (try_begin),
                (gt, reg0, 0),
                (assign, reg23, reg1),  # price
                (assign, reg24, reg2),  # cond
                (assign, reg25, reg3),  # seats
                (create_text_overlay, reg1, "@{s10} ({s11}) {reg25} seats | Cond {reg24}%", 0),
                (overlay_set_color, reg1, 0xDDEEFF),
                (position_set_x, pos1, 520),
                (position_set_y, pos1, y_st + 24),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 760),
                (position_set_y, pos1, 760),
                (overlay_set_size, reg1, pos1),

                (create_game_button_overlay, reg1, "@Buy ({reg23} yen)"),
                (position_set_x, pos1, 645),
                (position_set_y, pos1, y_st - 8),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 210),
                (position_set_y, pos1, 26),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_BTN_STOCK_BASE + s_off, reg1),
            (else_try),
                (create_text_overlay, reg1, "@[Lot Slot Empty]", 0),
                (overlay_set_color, reg1, 0x778899),
                (position_set_x, pos1, 520),
                (position_set_y, pos1, y_st + 12),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 760),
                (position_set_y, pos1, 760),
                (overlay_set_size, reg1, pos1),
            (try_end),
        ]

    # Right column lower command deck
    ops += [
        (create_game_button_overlay, reg1, "@Custom Build Workshop UI"),
        (position_set_x, pos1, 680),
        (position_set_y, pos1, 305),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 280),
        (position_set_y, pos1, 30),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_CUSTOM, reg1),

        (create_game_button_overlay, reg1, "@Town Storage & Towing Menu"),
        (position_set_x, pos1, 680),
        (position_set_y, pos1, 260),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 280),
        (position_set_y, pos1, 30),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_STORAGE_MENU, reg1),

        (create_game_button_overlay, reg1, "@Expressway Charter Bus Menu"),
        (position_set_x, pos1, 680),
        (position_set_y, pos1, 215),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 280),
        (position_set_y, pos1, 30),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_CHARTER_MENU, reg1),

        (create_game_button_overlay, reg1, "@Highway Chase & Physics Test"),
        (position_set_x, pos1, 680),
        (position_set_y, pos1, 165),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 280),
        (position_set_y, pos1, 32),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_PROVING, reg1),

        (create_game_button_overlay, reg1, "@Depart onto Expressway"),
        (position_set_x, pos1, 680),
        (position_set_y, pos1, 115),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 280),
        (position_set_y, pos1, 34),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_DEPART, reg1),

        (create_game_button_overlay, reg1, "@Close"),
        (position_set_x, pos1, 160),
        (position_set_y, pos1, 80),
        (overlay_set_position, reg1, pos1),
        (position_set_x, pos1, 160),
        (position_set_y, pos1, 32),
        (overlay_set_size, reg1, pos1),
        (troop_set_slot, "trp_temp_array_a", _UI_BTN_CLOSE, reg1),
    ]
    return ops


def _build_garage_ui_event_ops():
    ops = [
        (store_trigger_param_1, ":obj"),
        (try_begin),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CLOSE, ":obj"),
            (presentation_set_duration, 0),
        (else_try),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_DEPART, ":obj"),
            (presentation_set_duration, 0),
            (call_script, "script_osaka_garage_depart_expressway"),
        (else_try),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CUSTOM, ":obj"),
            (start_presentation, "prsnt_osaka_custom_build_ui"),
        (else_try),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_STORAGE_MENU, ":obj"),
            (presentation_set_duration, 0),
            (jump_to_menu, "mnu_osaka_garage_storage"),
        (else_try),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CHARTER_MENU, ":obj"),
            (presentation_set_duration, 0),
            (jump_to_menu, "mnu_osaka_garage_charter"),
        (else_try),
            (troop_slot_eq, "trp_temp_array_a", _UI_BTN_PROVING, ":obj"),
            (presentation_set_duration, 0),
            (modify_visitors_at_site, "scn_osaka_kanjo_loop"),
            (reset_visitors),
            (set_visitor, 0, "trp_player"),
            (set_jump_mission, "mt_osaka_kanjo_loop_chase"),
            (jump_to_scene, "scn_osaka_kanjo_loop"),
            (change_screen_mission),
        (else_try),
            # Per-slot actions (slots 1..7)
            (assign, ":handled", 0),
            (try_for_range, ":off", 0, 7),
                (eq, ":handled", 0),
                (store_add, ":slot_idx", ":off", 1),
                (store_add, ":k_flag", _UI_BTN_FLAG_BASE, ":off"),
                (store_add, ":k_rep", _UI_BTN_REP_BASE, ":off"),
                (store_add, ":k_park", _UI_BTN_PARK_BASE, ":off"),
                (store_add, ":k_sell", _UI_BTN_SELL_BASE, ":off"),
                (try_begin),
                    (troop_slot_eq, "trp_temp_array_a", ":k_flag", ":obj"),
                    (call_script, "script_osaka_garage_set_flagship", ":slot_idx"),
                    (assign, ":handled", 1),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", ":k_rep", ":obj"),
                    (call_script, "script_osaka_garage_repair_vehicle", ":slot_idx"),
                    (assign, ":handled", 1),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", ":k_park", ":obj"),
                    (call_script, "script_osaka_store_vehicle_in_town", ":slot_idx", "$current_town"),
                    (assign, ":handled", 1),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", ":k_sell", ":obj"),
                    (call_script, "script_osaka_garage_sell_vehicle", ":slot_idx"),
                    (assign, ":handled", 1),
                (try_end),
            (try_end),
            # Dealership stock quick-buy (slots 1..3)
            (try_for_range, ":soff", 0, 3),
                (eq, ":handled", 0),
                (store_add, ":s_idx", ":soff", 1),
                (store_add, ":k_st", _UI_BTN_STOCK_BASE, ":soff"),
                (troop_slot_eq, "trp_temp_array_a", ":k_st", ":obj"),
                (call_script, "script_osaka_garage_buy_stock_slot", "$current_town", ":s_idx"),
                (assign, ":handled", 1),
            (try_end),
            (try_begin),
                (eq, ":handled", 1),
                (start_presentation, "prsnt_osaka_garage_ui"),
            (try_end),
        (try_end),
    ]
    return ops


presentations = [
    # ------------------------------------------------------------------
    # 1. prsnt_osaka_garage_ui — VC-style Graphical Garage & Fleet Panel
    # ------------------------------------------------------------------
    (
        "osaka_garage_ui",
        0,
        "mesh_load_window",
        [
            (ti_on_presentation_load, _build_garage_ui_load_ops()),
            (ti_on_presentation_event_state_change, _build_garage_ui_event_ops()),
            (ti_on_presentation_run, [
                (try_begin),
                    (key_clicked, key_escape),
                    (presentation_set_duration, 0),
                (try_end),
            ]),
        ],
    ),

    # ------------------------------------------------------------------
    # 2. prsnt_osaka_custom_build_ui — Graphical Custom Vehicle Configurator
    # ------------------------------------------------------------------
    (
        "osaka_custom_build_ui",
        0,
        "mesh_load_window",
        [
            (ti_on_presentation_load, [
                (presentation_set_duration, 999999),
                (set_fixed_point_multiplier, 1000),
                (try_for_range, ":k", _UI_BTN_CB_MODEL, _UI_BTN_CB_BACK + 1),
                    (troop_set_slot, "trp_temp_array_a", ":k", -1),
                (try_end),
                (create_mesh_overlay, reg1, "mesh_white_plane"),
                (overlay_set_color, reg1, 0x121620),
                (overlay_set_alpha, reg1, 0xE0),
                (position_set_x, pos1, 140),
                (position_set_y, pos1, 90),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 36000),
                (position_set_y, pos1, 29000),
                (overlay_set_size, reg1, pos1),

                (call_script, "script_osaka_garage_format_custom_preview"),
                (store_troop_gold, reg4, "trp_player"),
                (call_script, "script_osaka_garage_check_build_order", "$current_town"),
                (assign, reg10, reg0),
                (assign, reg11, reg1),
                (assign, reg12, reg2),

                (create_text_overlay, reg1, "@CUSTOM VEHICLE BUILD WORKSHOP", tf_center_justify),
                (overlay_set_color, reg1, 0xFFDD55),
                (position_set_x, pos1, 500),
                (position_set_y, pos1, 615),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 1250),
                (position_set_y, pos1, 1250),
                (overlay_set_size, reg1, pos1),

                (create_text_overlay, reg1, "@Model: {s10}  |  Spec: {s11}  |  Chassis: {s12}  |  Paint: {s13}", tf_center_justify),
                (overlay_set_color, reg1, 0xFFFFFF),
                (position_set_x, pos1, 500),
                (position_set_y, pos1, 565),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 880),
                (position_set_y, pos1, 880),
                (overlay_set_size, reg1, pos1),

                (create_text_overlay, reg1, "@Seats: {reg5}  |  Base Speed: {reg6}%  |  Build Time: {reg8} days  |  Price: {reg7} yen  |  Cash: {reg4} yen", tf_center_justify),
                (overlay_set_color, reg1, 0x99DDFF),
                (position_set_x, pos1, 500),
                (position_set_y, pos1, 530),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 840),
                (position_set_y, pos1, 840),
                (overlay_set_size, reg1, pos1),

                (try_begin),
                    (eq, reg10, 0),
                    (create_game_button_overlay, reg1, "@Cycle Model: {s10}"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 455),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 360),
                    (position_set_y, pos1, 32),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_MODEL, reg1),

                    (create_game_button_overlay, reg1, "@Cycle Spec: {s11}"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 405),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 360),
                    (position_set_y, pos1, 32),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_SPEC, reg1),

                    (create_game_button_overlay, reg1, "@Toggle Chassis: {s12}"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 355),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 360),
                    (position_set_y, pos1, 32),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_PKG, reg1),

                    (create_game_button_overlay, reg1, "@Cycle Paint: {s13}"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 305),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 360),
                    (position_set_y, pos1, 32),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_PAINT, reg1),

                    (create_game_button_overlay, reg1, "@Commission Order ({reg7} yen, {reg8}d)"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 240),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 360),
                    (position_set_y, pos1, 36),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_ORDER, reg1),
                (else_try),
                    (eq, reg11, 0),
                    (create_game_button_overlay, reg1, "@Order Ready: Collect into Active Convoy"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 380),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 400),
                    (position_set_y, pos1, 36),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_COL_CONV, reg1),

                    (create_game_button_overlay, reg1, "@Order Ready: Store in Town Garage"),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 320),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 400),
                    (position_set_y, pos1, 36),
                    (overlay_set_size, reg1, pos1),
                    (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_COL_STOR, reg1),
                (else_try),
                    (create_text_overlay, reg1, "@Build in progress: {reg12} day(s) / {reg11} hour(s) remaining", tf_center_justify),
                    (overlay_set_color, reg1, 0xFFCC44),
                    (position_set_x, pos1, 500),
                    (position_set_y, pos1, 360),
                    (overlay_set_position, reg1, pos1),
                    (position_set_x, pos1, 1000),
                    (position_set_y, pos1, 1000),
                    (overlay_set_size, reg1, pos1),
                (try_end),

                (create_game_button_overlay, reg1, "@Back to Garage Panel"),
                (position_set_x, pos1, 500),
                (position_set_y, pos1, 150),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 240),
                (position_set_y, pos1, 32),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_BTN_CB_BACK, reg1),
            ]),
            (ti_on_presentation_event_state_change, [
                (store_trigger_param_1, ":obj"),
                (try_begin),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_BACK, ":obj"),
                    (start_presentation, "prsnt_osaka_garage_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_MODEL, ":obj"),
                    (val_add, "$g_osaka_build_model", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_model", 6),
                        (assign, "$g_osaka_build_model", VEH_TYPE_SEDAN),
                    (try_end),
                    (start_presentation, "prsnt_osaka_custom_build_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_SPEC, ":obj"),
                    (val_add, "$g_osaka_build_spec", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_spec", 2),
                        (assign, "$g_osaka_build_spec", 0),
                    (try_end),
                    (start_presentation, "prsnt_osaka_custom_build_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_PKG, ":obj"),
                    (try_begin),
                        (eq, "$g_osaka_build_pkg", VEH_PKG_STANDARD),
                        (assign, "$g_osaka_build_pkg", VEH_PKG_REINFORCED),
                    (else_try),
                        (assign, "$g_osaka_build_pkg", VEH_PKG_STANDARD),
                    (try_end),
                    (start_presentation, "prsnt_osaka_custom_build_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_PAINT, ":obj"),
                    (val_add, "$g_osaka_build_paint", 1),
                    (try_begin),
                        (gt, "$g_osaka_build_paint", 4),
                        (assign, "$g_osaka_build_paint", 0),
                    (try_end),
                    (start_presentation, "prsnt_osaka_custom_build_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_ORDER, ":obj"),
                    (call_script, "script_osaka_garage_format_custom_preview"),
                    (call_script, "script_osaka_garage_start_build_order", "$current_town", "$g_osaka_build_model", reg9),
                    (start_presentation, "prsnt_osaka_custom_build_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_COL_CONV, ":obj"),
                    (call_script, "script_osaka_garage_collect_build_order", "$current_town", "p_main_party"),
                    (start_presentation, "prsnt_osaka_garage_ui"),
                (else_try),
                    (troop_slot_eq, "trp_temp_array_a", _UI_BTN_CB_COL_STOR, ":obj"),
                    (call_script, "script_osaka_garage_collect_build_order", "$current_town", "$current_town"),
                    (start_presentation, "prsnt_osaka_garage_ui"),
                (try_end),
            ]),
            (ti_on_presentation_run, [
                (try_begin),
                    (key_clicked, key_escape),
                    (start_presentation, "prsnt_osaka_garage_ui"),
                (try_end),
            ]),
        ],
    ),

    # ------------------------------------------------------------------
    # 3. prsnt_osaka_highway_hud — Read-Only Live Tactical Vehicle HUD
    # ------------------------------------------------------------------
    (
        "osaka_highway_hud",
        prsntf_read_only,
        0,
        [
            (ti_on_presentation_load, [
                (presentation_set_duration, 999999),
                (set_fixed_point_multiplier, 1000),
                # Top-right compact telemetry card
                (create_mesh_overlay, reg1, "mesh_white_plane"),
                (overlay_set_color, reg1, 0x0A0E14),
                (overlay_set_alpha, reg1, 0x99),
                (position_set_x, pos1, 690),
                (position_set_y, pos1, 595),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 14500),
                (position_set_y, pos1, 6800),
                (overlay_set_size, reg1, pos1),

                (create_text_overlay, reg1, "@HIGHWAY SPEED: 0 km/h", 0),
                (overlay_set_color, reg1, 0x66FF99),
                (position_set_x, pos1, 705),
                (position_set_y, pos1, 695),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 820),
                (position_set_y, pos1, 820),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_HUD_SPEED, reg1),

                (create_text_overlay, reg1, "@VEHICLE HULL: On Foot", 0),
                (overlay_set_color, reg1, 0xFFDD66),
                (position_set_x, pos1, 705),
                (position_set_y, pos1, 665),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 800),
                (position_set_y, pos1, 800),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_HUD_HULL, reg1),

                (create_text_overlay, reg1, "@COLLISIONS: 0 | LAST DMG: 0", 0),
                (overlay_set_color, reg1, 0xFF9966),
                (position_set_x, pos1, 705),
                (position_set_y, pos1, 635),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 780),
                (position_set_y, pos1, 780),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_HUD_TELEM, reg1),

                (create_text_overlay, reg1, "@[F]Gunner [G]Exit [V]Cam [H]Crew [Shift]Turbo [K]Chase", 0),
                (overlay_set_color, reg1, 0xAADDEE),
                (position_set_x, pos1, 705),
                (position_set_y, pos1, 608),
                (overlay_set_position, reg1, pos1),
                (position_set_x, pos1, 620),
                (position_set_y, pos1, 620),
                (overlay_set_size, reg1, pos1),
                (troop_set_slot, "trp_temp_array_a", _UI_HUD_LAST_MS, 0),
            ]),
            (ti_on_presentation_run, [
                (store_trigger_param_1, ":cur_ms"),
                (troop_get_slot, ":last_ms", "trp_temp_array_a", _UI_HUD_LAST_MS),
                (store_sub, ":dt", ":cur_ms", ":last_ms"),
                (try_begin),
                    (ge, ":dt", 100),
                    (troop_set_slot, "trp_temp_array_a", _UI_HUD_LAST_MS, ":cur_ms"),
                    (set_fixed_point_multiplier, 1000),
                    (troop_get_slot, ":ov_spd", "trp_temp_array_a", _UI_HUD_SPEED),
                    (troop_get_slot, ":ov_hull", "trp_temp_array_a", _UI_HUD_HULL),
                    (troop_get_slot, ":ov_tel", "trp_temp_array_a", _UI_HUD_TELEM),
                    (try_begin),
                        (gt, "$g_osaka_hw_player_horse", -1),
                        (agent_is_active, "$g_osaka_hw_player_horse"),
                        (agent_is_alive, "$g_osaka_hw_player_horse"),
                        (agent_get_speed, pos1, "$g_osaka_hw_player_horse"),
                        (position_get_y, ":vy", pos1),
                        (val_abs, ":vy"),
                        # Warband m/s*1000 -> real km/h display (vy * 36 / 10000)
                        (store_mul, ":kmh", ":vy", 36),
                        (val_div, ":kmh", 10000),
                        (assign, reg1, ":kmh"),
                        (try_begin),
                            (ge, ":ov_spd", 0),
                            (overlay_set_text, ":ov_spd", "@HIGHWAY SPEED: {reg1} km/h"),
                        (try_end),
                        (try_begin),
                            (ge, ":ov_hull", 0),
                            (gt, "$g_osaka_hw_player_veh_inst", 0),
                            (prop_instance_is_valid, "$g_osaka_hw_player_veh_inst"),
                            (scene_prop_get_hit_points, ":hp", "$g_osaka_hw_player_veh_inst"),
                            (assign, reg2, ":hp"),
                            (overlay_set_text, ":ov_hull", "@VEHICLE HULL HP: {reg2}"),
                        (try_end),
                    (else_try),
                        (try_begin),
                            (ge, ":ov_spd", 0),
                            (overlay_set_text, ":ov_spd", "@HIGHWAY SPEED: 0 km/h"),
                        (try_end),
                        (try_begin),
                            (ge, ":ov_hull", 0),
                            (overlay_set_text, ":ov_hull", "@VEHICLE HULL: On Foot"),
                        (try_end),
                    (try_end),
                    (try_begin),
                        (ge, ":ov_tel", 0),
                        (assign, reg3, "$g_osaka_hw_total_collisions"),
                        (assign, reg4, "$g_osaka_hw_last_impact_dmg"),
                        (try_begin),
                            (eq, "$g_osaka_hw_is_kanjo_loop", 1),
                            (assign, reg5, "$g_osaka_hw_player_lap"),
                            (assign, reg6, "$g_osaka_hw_player_sector"),
                            (overlay_set_text, ":ov_tel", "@LAP {reg5} | SEC {reg6}/4 | HIT {reg3} | DMG {reg4}"),
                        (else_try),
                            (overlay_set_text, ":ov_tel", "@COLLISIONS: {reg3} | LAST DMG: {reg4}"),
                        (try_end),
                    (try_end),
                (try_end),
            ]),
        ],
    ),
]


def modmerge(var_set):
    orig = var_set.get("presentations")
    if orig is None:
        return
    existing = {p[0] for p in orig}
    for p in presentations:
        if p[0] not in existing:
            orig.append(p)
            existing.add(p[0])
