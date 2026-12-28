# -*- coding: utf-8 -*-
"""1993 Osaka Highway Tactical Chase & Collision Physics Proving Ground Mission Template.

Preserves existing sandbox combat (`mt_ship_battle` / `simple_encounter`) untouched while
providing a full proving ground for:
  - Driving all 12 modern vehicles (7 new Yakuza_Assets + 5 legacy OpenBRF)
  - High-speed vehicle-vs-vehicle, vehicle-vs-barrier, and bumper-vs-infantry collision physics
  - Armed drive-by gunfight seats (F to board gunner seat, G to dismount to ground combat)
  - Turbo sprint boost (Left Shift), AI pursuit wave spawner (K), and live HUD (`prsnt_osaka_highway_hud`)
"""
from header_common import *
from header_operations import *
from header_mission_templates import *
from header_triggers import *
from header_items import *
from core.shared_constants import (
    HW_CAM_MODE_CHASE,
    HW_CAM_MODE_COCKPIT,
    HW_CAM_MODE_NATIVE,
    slot_agent_hw_boost_until,
    slot_agent_hw_pax_of,
    slot_hw_veh_horse,
)

_HW_TURBO_BOOST_TRIGGER = (
    0, 0, 0,
    [(key_clicked, key_left_shift)],
    [
        (get_player_agent_no, ":player"),
        (ge, ":player", 0),
        (agent_is_active, ":player"),
        (agent_is_alive, ":player"),
        (gt, "$g_osaka_hw_player_horse", -1),
        (agent_is_active, "$g_osaka_hw_player_horse"),
        (agent_is_alive, "$g_osaka_hw_player_horse"),
        (agent_get_horse, ":p_horse", ":player"),
        (eq, ":p_horse", "$g_osaka_hw_player_horse"),
        (store_mission_timer_a, ":now_s"),
        (agent_get_slot, ":boost_until", "$g_osaka_hw_player_horse", slot_agent_hw_boost_until),
        (try_begin),
            # 4s boost + 8s cooldown = 12s cycle; boost_until == 0 allows immediate first boost
            (gt, ":boost_until", 0),
            (store_add, ":ready_at", ":boost_until", 8),
            (lt, ":now_s", ":ready_at"),
            (store_sub, reg1, ":ready_at", ":now_s"),
            (display_message, "@Turbo recharging... ({reg1}s)", 0xFFFF9966),
        (else_try),
            (store_add, ":until", ":now_s", 4),
            (agent_set_slot, "$g_osaka_hw_player_horse", slot_agent_hw_boost_until, ":until"),
            (agent_set_horse_speed_factor, "$g_osaka_hw_player_horse", 135),
            (display_message, "@Turbo boost engaged! (135% speed for 4s)", 0xFFFFDD44),
        (try_end),
    ],
)

_HW_CREW_BOARD_TRIGGER = (
    0, 0, 0,
    [(key_clicked, key_h)],
    [
        (get_player_agent_no, ":player"),
        (ge, ":player", 0),
        (agent_is_active, ":player"),
        (agent_is_alive, ":player"),
        (gt, "$g_osaka_hw_player_veh_inst", 0),
        (prop_instance_is_valid, "$g_osaka_hw_player_veh_inst"),
        (agent_get_horse, ":p_horse", ":player"),
        (ge, ":p_horse", 0),
        (eq, ":p_horse", "$g_osaka_hw_player_horse"),
        (prop_instance_get_position, pos41, "$g_osaka_hw_player_veh_inst"),
        (assign, ":boarded", 0),
        (try_for_agents, ":a"),
            (agent_is_active, ":a"),
            (agent_is_alive, ":a"),
            (agent_is_human, ":a"),
            (agent_is_non_player, ":a"),
            (agent_get_team, ":tm", ":a"),
            (eq, ":tm", 0),
            (neg|agent_slot_ge, ":a", slot_agent_hw_pax_of, 1),
            (agent_get_position, pos42, ":a"),
            (get_distance_between_positions, ":d", pos41, pos42),
            (lt, ":d", 1500),
            (call_script, "script_hw_board_passenger", ":a", "$g_osaka_hw_player_veh_inst"),
            (gt, reg0, 0),
            (val_add, ":boarded", 1),
        (try_end),
        (assign, reg1, ":boarded"),
        (display_message, "@Crew boarded vehicle gunner seats: {reg1}", 0xFF66FF66),
    ],
)


_HW_CAMERA_TOGGLE_TRIGGER = (
    0, 0, 0,
    [(key_clicked, key_v)],
    [
        (get_player_agent_no, ":player"),
        (ge, ":player", 0),
        (agent_is_active, ":player"),
        (agent_is_alive, ":player"),
        (gt, "$g_osaka_hw_player_horse", -1),
        (agent_is_active, "$g_osaka_hw_player_horse"),
        (agent_is_alive, "$g_osaka_hw_player_horse"),
        (val_add, "$g_osaka_hw_cam_mode", 1),
        (try_begin),
            (gt, "$g_osaka_hw_cam_mode", HW_CAM_MODE_COCKPIT),
            (assign, "$g_osaka_hw_cam_mode", HW_CAM_MODE_NATIVE),
        (try_end),
        (try_begin),
            (eq, "$g_osaka_hw_cam_mode", HW_CAM_MODE_NATIVE),
            (mission_cam_set_mode, 0),
            (assign, "$g_osaka_hw_cam_active", 0),
            (display_message, "@Camera: Native Warband View (Press V to switch)", 0xFF88DDFF),
        (else_try),
            (eq, "$g_osaka_hw_cam_mode", HW_CAM_MODE_CHASE),
            (display_message, "@Camera: GTA Chase View (Press V to switch)", 0xFF66FF99),
        (else_try),
            (display_message, "@Camera: Cabin Cockpit / Co-Driver View (Press V to switch)", 0xFFFFDD66),
        (try_end),
    ],
)

_HW_CAMERA_DISMOUNT_TRIGGER = (
    ti_on_agent_dismount, 0, 0, [],
    [
        (store_trigger_param_1, ":rider"),
        (neg|agent_is_non_player, ":rider"),
        (eq, "$g_osaka_hw_cam_active", 1),
        (mission_cam_set_mode, 0),
        (assign, "$g_osaka_hw_cam_active", 0),
    ],
)

_HW_CAMERA_DEATH_TRIGGER = (
    ti_on_agent_killed_or_wounded, 0, 0, [],
    [
        (store_trigger_param_1, ":agent"),
        (this_or_next|neg|agent_is_non_player, ":agent"),
        (eq, ":agent", "$g_osaka_hw_player_horse"),
        (eq, "$g_osaka_hw_cam_active", 1),
        (mission_cam_set_mode, 0),
        (assign, "$g_osaka_hw_cam_active", 0),
    ],
)

highway_battle_mission_templates = [
    (
        "osaka_highway_proving_ground",
        mtf_battle_mode | mtf_synch_inventory,
        -1,
        "Hanshin Expressway Tactical Chase & Collision Physics Proving Ground",
        [
            (0, mtef_visitor_source | mtef_team_0, af_override_horse, 0, 1, []),
        ],
        [
            # 1. Mission init: spawn expressway corridor, all 12 vehicles, barriers, gunners, start HUD
            (ti_after_mission_start, 0, 0, [], [
                (assign, "$g_osaka_hw_is_kanjo_loop", 0),
                (assign, "$g_osaka_hw_player_lap", 0),
                (assign, "$g_osaka_hw_player_sector", 1),
                (assign, "$g_osaka_hw_lap_half_done", 0),
                (assign, "$g_osaka_hw_player_horse", -1),
                (assign, "$g_osaka_hw_player_veh_inst", -1),
                (assign, "$g_osaka_hw_total_collisions", 0),
                (assign, "$g_osaka_hw_last_impact_dmg", 0),
                (assign, "$g_osaka_hw_enemy_wave_cnt", 0),
                (assign, "$g_osaka_hw_cam_mode", HW_CAM_MODE_NATIVE),
                (assign, "$g_osaka_hw_cam_active", 0),
                (get_player_agent_no, ":player"),
                (try_begin),
                    (gt, ":player", -1),
                    (agent_is_active, ":player"),
                    (agent_equip_item, ":player", "itm_glock"),
                    (agent_equip_item, ":player", "itm_bullets"),
                (try_end),
                (call_script, "script_hw_spawn_proving_ground_fleet"),
                (start_presentation, "prsnt_osaka_highway_hud"),
                (display_message, "@Hanshin Expressway Proving Ground: 12 vehicles ready (7 new 90s JDM/Bus/Truck + 5 legacy).", 0xFF66FF66),
                (display_message, "@Controls: Mount driver seat OR press F for gunner seat | G=Dismount | V=Camera | Shift=Turbo | K=Spawn Rival Pursuit | Tab=Exit", 0xFF88DDFF),
            ]),

            # 2. Every-frame vehicle & drive-by passenger synchronization
            (0, 0, 0, [], [
                (call_script, "script_hw_sync_vehicles_and_passengers"),
            ]),

            # 3. 0.10s Collision physics tick (vehicle-vs-vehicle, barrier crash, bumper ramming)
            (0.1, 0, 0, [], [
                (call_script, "script_hw_tick_collision_physics"),
            ]),

            # 4. 1.50s AI pursuit steering loop
            (1.5, 0, 0, [], [
                (call_script, "script_hw_ai_chase_tactics"),
            ]),

            # 5. Left Shift: 4-second Turbo Sprint boost (135% speed) when driving a vehicle
            _HW_TURBO_BOOST_TRIGGER,

            # 6. Key G: Dismount from drive-by gunner seat into ground combat
            (0, 0, 0, [(key_clicked, key_g)], [
                (get_player_agent_no, ":player"),
                (gt, ":player", -1),
                (agent_is_active, ":player"),
                (agent_slot_ge, ":player", slot_agent_hw_pax_of, 1),
                (call_script, "script_hw_disembark_passenger", ":player"),
                (display_message, "@Dismounted vehicle into ground combat.", 0xFF88DDFF),
            ]),

            # 7. Key K: Spawn rival pursuit wave (2 armed chase cars + 4 roadblock thugs)
            (0, 0, 0, [(key_clicked, key_k)], [
                (call_script, "script_hw_spawn_enemy_pursuit_wave"),
            ]),

            # 8. Key H: Auto-board nearest friendly gunners into player's current vehicle
            _HW_CREW_BOARD_TRIGGER,
            _HW_CAMERA_TOGGLE_TRIGGER,
            _HW_CAMERA_DISMOUNT_TRIGGER,
            _HW_CAMERA_DEATH_TRIGGER,

            # 9. Clean exit via Tab
            (ti_tab_pressed, 0, 0, [], [
                (finish_mission, 0),
            ]),
        ],
    ),
    # ------------------------------------------------------------------
    # Scheme 1: Hanshin Expressway Route 1 (Kanjo Loop — 2.37 km Circuit Chase)
    # ------------------------------------------------------------------
    (
        "osaka_kanjo_loop_chase",
        mtf_battle_mode | mtf_synch_inventory,
        -1,
        "Hanshin Expressway Route 1 (Kanjo Loop) — 2.37 km Closed-Circuit Chase & Physics Test",
        [
            (0, mtef_visitor_source | mtef_team_0, af_override_horse, 0, 1, []),
        ],
        [
            (ti_after_mission_start, 0, 0, [], [
                (assign, "$g_osaka_hw_is_kanjo_loop", 1),
                (assign, "$g_osaka_hw_player_lap", 0),
                (assign, "$g_osaka_hw_player_sector", 1),
                (assign, "$g_osaka_hw_lap_half_done", 0),
                (assign, "$g_osaka_hw_player_horse", -1),
                (assign, "$g_osaka_hw_player_veh_inst", -1),
                (assign, "$g_osaka_hw_total_collisions", 0),
                (assign, "$g_osaka_hw_last_impact_dmg", 0),
                (assign, "$g_osaka_hw_enemy_wave_cnt", 0),
                (assign, "$g_osaka_hw_cam_mode", HW_CAM_MODE_NATIVE),
                (assign, "$g_osaka_hw_cam_active", 0),
                (get_player_agent_no, ":player"),
                (try_begin),
                    (gt, ":player", -1),
                    (agent_is_active, ":player"),
                    (agent_equip_item, ":player", "itm_glock"),
                    (agent_equip_item, ":player", "itm_bullets"),
                (try_end),
                (call_script, "script_hw_spawn_kanjo_loop_grid"),
                (start_presentation, "prsnt_osaka_highway_hud"),
                (display_message, "@Hanshin Route 1 Kanjo Loop (2.37 km closed expressway): 12 vehicles on starting grid + rival pursuit active!", 0xFF66FF66),
                (display_message, "@Controls: Mount driver seat OR press F for gunner seat | G=Dismount | V=Camera | Shift=Turbo | K=Spawn Rival Pursuit | Tab=Exit", 0xFF88DDFF),
            ]),

            (0, 0, 0, [], [
                (call_script, "script_hw_sync_vehicles_and_passengers"),
            ]),

            (0.1, 0, 0, [], [
                (call_script, "script_hw_tick_collision_physics"),
            ]),

            (0.8, 0, 0, [], [
                (call_script, "script_hw_ai_kanjo_loop_tactics"),
            ]),

            _HW_TURBO_BOOST_TRIGGER,

            (0, 0, 0, [(key_clicked, key_g)], [
                (get_player_agent_no, ":player"),
                (gt, ":player", -1),
                (agent_is_active, ":player"),
                (agent_slot_ge, ":player", slot_agent_hw_pax_of, 1),
                (call_script, "script_hw_disembark_passenger", ":player"),
                (display_message, "@Dismounted vehicle into ground combat.", 0xFF88DDFF),
            ]),

            # Spawn next Kanjozoku pursuit wave 2 waypoints ahead of player's current sector
            (0, 0, 0, [(key_clicked, key_k)], [
                (store_sub, ":sec0", "$g_osaka_hw_player_sector", 1),
                (val_max, ":sec0", 0),
                (store_mul, ":wp_ahead", ":sec0", 8),
                (val_add, ":wp_ahead", 3),
                (call_script, "script_hw_spawn_kanjo_pursuit_wave", ":wp_ahead"),
            ]),

            _HW_CREW_BOARD_TRIGGER,
            _HW_CAMERA_TOGGLE_TRIGGER,
            _HW_CAMERA_DISMOUNT_TRIGGER,
            _HW_CAMERA_DEATH_TRIGGER,

            (ti_tab_pressed, 0, 0, [], [
                (finish_mission, 0),
            ]),
        ],
    ),
]


def modmerge(var_set, component_name="mission_templates"):
    orig = var_set.get("mission_templates")
    if orig is None:
        return
    existing = {mt[0] for mt in orig}
    for mt in highway_battle_mission_templates:
        if mt[0] not in existing:
            orig.append(mt)
            existing.add(mt[0])
