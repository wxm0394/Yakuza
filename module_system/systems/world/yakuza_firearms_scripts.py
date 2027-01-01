# -*- coding: utf-8 -*-
"""Yakuza Unified Firearms — Full-Auto / Burst Fire, ACAN+BarbedWire Recoil Camera & Impact FX Scripts.

Features:
  1. `yakuza_firearms_init_slots`:
     - Populates O(1) lookup item slots (`slot_item_firearm_*`) for every firearm in `FIREARM_PROFILES`
       on `ti_before_mission_start`, and resets recoil camera globals cleanly.
  2. `yakuza_firearm_on_shot_fired`:
     - Invoked by every firearm's `ti_on_weapon_attack`. Accumulates upward camera pitch kick
       (`$g_ykz_recoil_pitch`, ACAN-style Recoil Pitch) and triaxial camera shake (`$g_ykz_cam_shake`,
       Barbed Wire style), plus schedules Full-Auto / 3-Round Burst continuation timestamps.
  3. `yakuza_firearms_autofire_tick` (0s per-frame):
     - Pure Warband native (zero-WSE2) Full-Auto & 3-Round Burst engine using `add_missile` +
       `agent_set_ammo` + `game_key_is_down(gk_attack)` while applying cumulative pitch climb &
       realistic cone dispersion, muzzle FX, heavy smoke trail, 3D tumbling shell ejection, and gunshot SFX.
  4. `yakuza_firearms_recoil_cam_tick` (0s per-frame):
     - Combines Barbed Wire's 1st/3rd-person relative camera offset shake with ACAN's upward
       Recoil Pitch climb (`position_rotate_x_floating`). Smoothly hands camera back to native
       engine (`mission_cam_set_mode, 0, 140, 0`) once settled, and yields immediately during
       custom Highway vehicle chase/cockpit cameras or conversations so controls never lock.
  5. `yakuza_firearm_on_missile_hit`:
     - Bursts `psys_bullet_impact_sparks` + `psys_bullet_impact_dust` on hard-surface impacts
       (automatically skipped when hitting human flesh so gore blood mist stays clean).
"""
from header_common import *
from header_items import *
from header_operations import *
from header_triggers import *
from core.shared_constants import (
    FIREARM_CLASS_BLACKPOWDER,
    FIREARM_CLASS_NAILGUN,
    FIREARM_CLASS_PISTOL,
    FIREARM_CLASS_REVOLVER,
    FIREARM_CLASS_RIFLE,
    FIREARM_CLASS_SHOTGUN_DB,
    FIREARM_CLASS_SHOTGUN_PUMP,
    FIREARM_CLASS_SMG,
    FIREARM_CLASS_SNIPER,
    FIREARM_CLASS_SUPPRESSED_PISTOL,
    FIREARM_CLASS_SUPPRESSED_SMG,
    FIREARM_MODE_BURST_3,
    FIREARM_MODE_FULL_AUTO,
    slot_agent_firearm_burst_left,
    slot_agent_firearm_next_shot_ms,
    slot_agent_hw_veh_inst,
    slot_item_firearm_class,
    slot_item_firearm_mode,
    slot_item_firearm_recoil_pitch,
    slot_item_firearm_rpm_ms,
    slot_item_firearm_shake,
    slot_item_firearm_sound,
    slot_item_firearm_spread,
)
from systems.world.yakuza_firearms_items import FIREARM_PROFILES


def _build_init_slots_ops():
    ops = [
        (assign, "$g_ykz_recoil_pitch", 0),
        (assign, "$g_ykz_cam_shake", 0),
        (assign, "$g_ykz_recoil_active", 0),
        (assign, "$g_ykz_cam_offset_ready", 0),
        (assign, "$g_ykz_recoil_last_decay_ms", 0),
    ]
    for item_id, prof in FIREARM_PROFILES.items():
        cls, sound_id, _mx, _my, _mz, _ex, _ey, _ez, mode, rpm, pitch, shake, spread = prof
        itm_ref = "itm_" + item_id
        ops.append((item_set_slot, itm_ref, slot_item_firearm_class, cls))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_sound, sound_id))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_mode, mode))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_rpm_ms, rpm))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_recoil_pitch, pitch))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_shake, shake))
        ops.append((item_set_slot, itm_ref, slot_item_firearm_spread, spread))
    return ops


YAKUZA_FIREARM_SCRIPTS = [
    # script_yakuza_firearms_init_slots
    ("yakuza_firearms_init_slots", _build_init_slots_ops()),

    # script_yakuza_firearm_on_shot_fired
    # Input: param1=attacker_agent, param2=weapon_item_id
    ("yakuza_firearm_on_shot_fired", [
        (store_script_param_1, ":attacker"),
        (store_script_param_2, ":weapon_id"),

        (try_begin),
            (get_player_agent_no, ":player"),
            (ge, ":player", 0),
            (eq, ":attacker", ":player"),
            (agent_is_alive, ":player"),

            # Read profile slots (with safe defaults for uncatalogued guns)
            (item_get_slot, ":pitch_kick", ":weapon_id", slot_item_firearm_recoil_pitch),
            (item_get_slot, ":shake_kick", ":weapon_id", slot_item_firearm_shake),
            (item_get_slot, ":mode", ":weapon_id", slot_item_firearm_mode),
            (item_get_slot, ":rpm_ms", ":weapon_id", slot_item_firearm_rpm_ms),

            (try_begin),
                (le, ":pitch_kick", 0),
                (assign, ":pitch_kick", 100),
            (try_end),
            (try_begin),
                (le, ":shake_kick", 0),
                (assign, ":shake_kick", 36),
            (try_end),

            # Accumulate Recoil Pitch (deg * 100, capped at 12.0 deg) & camera shake
            (val_add, "$g_ykz_recoil_pitch", ":pitch_kick"),
            (val_clamp, "$g_ykz_recoil_pitch", 0, 1201),
            (val_add, "$g_ykz_cam_shake", ":shake_kick"),
            (val_clamp, "$g_ykz_cam_shake", 0, 181),
            (assign, "$g_ykz_recoil_active", 1),

            (store_mission_timer_a_msec, ":now_ms"),
            (assign, "$g_ykz_recoil_last_decay_ms", ":now_ms"),

            # Schedule Full-Auto or 3-Round Burst continuation if supported
            (try_begin),
                (gt, ":rpm_ms", 0),
                (store_add, ":next_ms", ":now_ms", ":rpm_ms"),
                (agent_set_slot, ":player", slot_agent_firearm_next_shot_ms, ":next_ms"),
                (try_begin),
                    (eq, ":mode", FIREARM_MODE_BURST_3),
                    (agent_set_slot, ":player", slot_agent_firearm_burst_left, 2),
                (try_end),
            (try_end),
        (try_end),
    ]),

    # script_yakuza_firearm_autofire_fx
    # Spawns muzzle flash, smoke trail, 3D tumbling shell & gunshot sound for an automatic follow-up shot
    # Input: param1=weapon_id; expects pos50 = world-space muzzle position & look orientation
    ("yakuza_firearm_autofire_fx", [
        (store_script_param_1, ":weapon_id"),
        (item_get_slot, ":cls", ":weapon_id", slot_item_firearm_class),
        (item_get_slot, ":snd", ":weapon_id", slot_item_firearm_sound),

        (try_begin),
            (gt, ":snd", 0),
            (play_sound_at_position, ":snd", pos50),
        (try_end),

        (copy_position, pos52, pos50),
        # Move shell ejection origin back along barrel (-Y) and slightly right (+X)
        (position_move_y, pos52, -42),
        (position_move_x, pos52, 10),

        (try_begin),
            (eq, ":cls", FIREARM_CLASS_SUPPRESSED_SMG),
            (particle_system_burst, "psys_muzzle_flash_pistol", pos50, 4),
            (particle_system_burst, "psys_gun_smoke_light", pos50, 8),
            (particle_system_burst, "psys_shell_eject_pistol", pos52, 100),
        (else_try),
            (eq, ":cls", FIREARM_CLASS_SMG),
            (particle_system_burst, "psys_muzzle_flash_rifle", pos50, 12),
            (particle_system_burst, "psys_muzzle_sparks_cone", pos50, 10),
            (particle_system_burst, "psys_gun_smoke_light", pos50, 12),
            (particle_system_burst, "psys_shell_eject_pistol", pos52, 100),
        (else_try),
            (eq, ":cls", FIREARM_CLASS_NAILGUN),
            (particle_system_burst, "psys_muzzle_sparks_cone", pos50, 4),
            (particle_system_burst, "psys_gun_smoke_light", pos50, 5),
        (else_try),
            # Assault / battle rifle full-auto or 3-round burst
            (particle_system_burst, "psys_muzzle_flash_rifle", pos50, 18),
            (particle_system_burst, "psys_muzzle_sparks_cone", pos50, 14),
            (particle_system_burst, "psys_gun_smoke_heavy_trail", pos50, 14),
            (particle_system_burst, "psys_shell_eject_rifle", pos52, 100),
        (try_end),
    ]),

    # script_yakuza_firearms_autofire_tick
    # Per-frame (0s) Full-Auto / 3-Round Burst loop for the player
    ("yakuza_firearms_autofire_tick", [
        (try_begin),
            (neg | conversation_screen_is_active),
            (neg | main_hero_fallen),
            (get_player_agent_no, ":player"),
            (ge, ":player", 0),
            (agent_is_alive, ":player"),

            (agent_get_wielded_item, ":wielded", ":player", 0),
            (gt, ":wielded", 0),
            (item_get_slot, ":mode", ":wielded", slot_item_firearm_mode),
            (gt, ":mode", 0),

            (agent_get_slot, ":next_ms", ":player", slot_agent_firearm_next_shot_ms),
            (agent_get_slot, ":burst_left", ":player", slot_agent_firearm_burst_left),

            (assign, ":should_fire", 0),
            (try_begin),
                (eq, ":mode", FIREARM_MODE_FULL_AUTO),
                (try_begin),
                    (game_key_is_down, gk_attack),
                    (gt, ":next_ms", 0),
                    (assign, ":should_fire", 1),
                (else_try),
                    (agent_set_slot, ":player", slot_agent_firearm_next_shot_ms, 0),
                (try_end),
            (else_try),
                (eq, ":mode", FIREARM_MODE_BURST_3),
                (gt, ":burst_left", 0),
                (gt, ":next_ms", 0),
                (assign, ":should_fire", 1),
            (try_end),

            (eq, ":should_fire", 1),
            (store_mission_timer_a_msec, ":now_ms"),
            (ge, ":now_ms", ":next_ms"),

            # Verify magazine has remaining ammo
            (agent_get_ammo, ":ammo", ":player", 1),
            (try_begin),
                (gt, ":ammo", 0),
                # Locate carried bullet item (fallback itm_cartridges)
                (assign, ":bullet_item", "itm_cartridges"),
                (try_for_range, ":ek", ek_item_0, ek_head),
                    (agent_get_item_slot, ":cand", ":player", ":ek"),
                    (gt, ":cand", 0),
                    (item_get_type, ":ctype", ":cand"),
                    (eq, ":ctype", itp_type_bullets),
                    (assign, ":bullet_item", ":cand"),
                (try_end),

                # Consume 1 round
                (val_sub, ":ammo", 1),
                (agent_set_ammo, ":player", ":wielded", ":ammo"),

                # Compute muzzle position & apply cumulative Recoil Pitch + dispersion cone
                (set_fixed_point_multiplier, 100),
                (agent_get_look_position, pos50, ":player"),
                (position_move_y, pos50, 75),
                (position_move_x, pos50, 12),
                (position_move_z, pos50, -8),

                (item_get_slot, ":spread", ":wielded", slot_item_firearm_spread),
                (val_max, ":spread", 60),
                (store_sub, ":neg_spread", 0, ":spread"),
                (store_random_in_range, ":dx_rot", ":neg_spread", ":spread"),
                (store_random_in_range, ":dz_rot", ":neg_spread", ":spread"),
                # Bullet climbs with active camera Recoil Pitch
                (store_div, ":pitch_climb", "$g_ykz_recoil_pitch", 2),
                (val_add, ":dx_rot", ":pitch_climb"),
                (position_rotate_x_floating, pos50, ":dx_rot"),
                (position_rotate_z_floating, pos50, ":dz_rot"),

                # Fire live ballistic missile (triggers damage, headshots, gore & bullet impact sparks)
                (add_missile, ":player", pos50, 22000, ":wielded", 0, ":bullet_item", 0),

                # Trigger muzzle flash, smoke, 3D shell ejection & gunshot sound
                (call_script, "script_yakuza_firearm_autofire_fx", ":wielded"),

                # Accumulate recoil pitch & camera shake for this automatic round
                (item_get_slot, ":pitch_kick", ":wielded", slot_item_firearm_recoil_pitch),
                (item_get_slot, ":shake_kick", ":wielded", slot_item_firearm_shake),
                (val_add, "$g_ykz_recoil_pitch", ":pitch_kick"),
                (val_clamp, "$g_ykz_recoil_pitch", 0, 1201),
                (val_add, "$g_ykz_cam_shake", ":shake_kick"),
                (val_clamp, "$g_ykz_cam_shake", 0, 181),
                (assign, "$g_ykz_recoil_active", 1),
                (assign, "$g_ykz_recoil_last_decay_ms", ":now_ms"),

                # Schedule next round
                (item_get_slot, ":rpm_ms", ":wielded", slot_item_firearm_rpm_ms),
                (val_max, ":rpm_ms", 90),
                (store_add, ":next_t", ":now_ms", ":rpm_ms"),
                (agent_set_slot, ":player", slot_agent_firearm_next_shot_ms, ":next_t"),
                (try_begin),
                    (eq, ":mode", FIREARM_MODE_BURST_3),
                    (val_sub, ":burst_left", 1),
                    (agent_set_slot, ":player", slot_agent_firearm_burst_left, ":burst_left"),
                (try_end),
            (else_try),
                # Magazine empty: stop burst cleanly so native reload triggers
                (agent_set_slot, ":player", slot_agent_firearm_next_shot_ms, 0),
                (agent_set_slot, ":player", slot_agent_firearm_burst_left, 0),
            (try_end),
        (try_end),
    ]),

    # script_yakuza_firearms_recoil_cam_tick
    # Per-frame (0s) ACAN Recoil Pitch + Barbed Wire camera_shake with smooth native camera restore
    ("yakuza_firearms_recoil_cam_tick", [
        (try_begin),
            (eq, "$g_ykz_recoil_active", 1),
            (get_player_agent_no, ":player"),

            # Safety bail-out: dead, dialogue open, or mounted in custom Highway vehicle camera
            (assign, ":abort_cam", 0),
            (try_begin),
                (this_or_next | conversation_screen_is_active),
                (this_or_next | main_hero_fallen),
                (lt, ":player", 0),
                (assign, ":abort_cam", 1),
            (else_try),
                (neg | agent_is_alive, ":player"),
                (assign, ":abort_cam", 1),
            (else_try),
                (agent_get_slot, ":veh_inst", ":player", slot_agent_hw_veh_inst),
                (ge, ":veh_inst", 0),
                (assign, ":abort_cam", 1),
            (try_end),

            (try_begin),
                (eq, ":abort_cam", 1),
                (assign, "$g_ykz_recoil_pitch", 0),
                (assign, "$g_ykz_cam_shake", 0),
                (assign, "$g_ykz_recoil_active", 0),
                (assign, "$g_ykz_cam_offset_ready", 0),
                # Only force native camera back if NOT inside a custom Highway vehicle camera
                (try_begin),
                    (ge, ":player", 0),
                    (agent_get_slot, ":veh_check", ":player", slot_agent_hw_veh_inst),
                    (lt, ":veh_check", 0),
                    (mission_cam_set_mode, 0, 120, 0),
                (try_end),
            (else_try),
                (set_fixed_point_multiplier, 100),
                (mission_cam_get_position, pos45),
                (agent_get_position, pos46, ":player"),
                (agent_get_look_position, pos50, ":player"),

                # Capture relative camera offset once on entry (Barbed Wire technique)
                (try_begin),
                    (eq, "$g_ykz_cam_offset_ready", 0),
                    (try_begin),
                        (is_camera_in_first_person),
                        (position_transform_position_to_local, pos51, pos46, pos45),
                    (else_try),
                        (position_transform_position_to_local, pos51, pos50, pos45),
                    (try_end),
                    (assign, "$g_ykz_cam_offset_ready", 1),
                (try_end),

                # Rebuild current live camera pose from player look & captured local offset
                (position_get_x, ":ox", pos51),
                (position_get_y, ":oy", pos51),
                (position_get_z, ":oz", pos51),
                (assign, ":look_pitch", 0),
                (try_begin),
                    (neg | is_camera_in_first_person),
                    (position_copy_rotation, pos46, pos50),
                    (copy_position, pos47, pos50),
                (else_try),
                    (position_get_rotation_around_x, ":look_pitch", pos50),
                    (copy_position, pos47, pos46),
                (try_end),
                (position_move_x, pos47, ":ox"),
                (position_move_y, pos47, ":oy"),
                (position_move_z, pos47, ":oz"),
                (position_rotate_x, pos47, ":look_pitch"),

                # Apply ACAN-style upward Recoil Pitch kick (positive X rotation tilts view up)
                (position_rotate_x_floating, pos47, "$g_ykz_recoil_pitch"),

                # Apply Barbed Wire-style triaxial camera shake
                (store_sub, ":neg_shk", 0, "$g_ykz_cam_shake"),
                (store_add, ":pos_shk", "$g_ykz_cam_shake", 1),
                (store_random_in_range, ":sx", ":neg_shk", ":pos_shk"),
                (store_random_in_range, ":sy", ":neg_shk", ":pos_shk"),
                (store_random_in_range, ":sz", ":neg_shk", ":pos_shk"),
                (val_clamp, ":sy", -140, 141),
                (try_begin),
                    (is_camera_in_first_person),
                    (val_clamp, ":sx", -160, 161),
                    (val_clamp, ":sz", -140, 141),
                    (position_rotate_x_floating, pos47, ":sx"),
                    (position_rotate_y_floating, pos47, ":sy"),
                    (position_rotate_z_floating, pos47, ":sz"),
                (else_try),
                    # Third-person subtle translational jolt + roll + pitch climb
                    (val_div, ":sx", 6),
                    (val_div, ":sz", 6),
                    (position_move_x, pos47, ":sx"),
                    (position_rotate_y_floating, pos47, ":sy"),
                    (position_move_z, pos47, ":sz", 1),
                (try_end),

                # Prevent camera from clipping under terrain
                (position_get_distance_to_ground_level, ":gdist", pos47),
                (try_begin),
                    (lt, ":gdist", 50),
                    (position_set_z_to_ground_level, pos47),
                    (position_move_z, pos47, 50),
                (try_end),

                (mission_cam_set_mode, 1, 0, 0),
                (mission_cam_set_position, pos47),

                # Frame-rate-independent smooth decay every ~20ms
                (store_mission_timer_a_msec, ":now_ms"),
                (store_sub, ":dt_ms", ":now_ms", "$g_ykz_recoil_last_decay_ms"),
                (try_begin),
                    (ge, ":dt_ms", 18),
                    (assign, "$g_ykz_recoil_last_decay_ms", ":now_ms"),
                    (val_mul, "$g_ykz_cam_shake", 70),
                    (val_div, "$g_ykz_cam_shake", 100),
                    (val_mul, "$g_ykz_recoil_pitch", 82),
                    (val_div, "$g_ykz_recoil_pitch", 100),
                (try_end),

                # Once recoil settles, smoothly release camera back to native Warband control
                (try_begin),
                    (le, "$g_ykz_recoil_pitch", 8),
                    (le, "$g_ykz_cam_shake", 4),
                    (assign, "$g_ykz_recoil_pitch", 0),
                    (assign, "$g_ykz_cam_shake", 0),
                    (assign, "$g_ykz_recoil_active", 0),
                    (assign, "$g_ykz_cam_offset_ready", 0),
                    (mission_cam_set_mode, 0, 140, 0),
                (try_end),
            (try_end),
        (try_end),
    ]),

    # script_yakuza_firearm_on_missile_hit
    # Invoked by ti_on_missile_hit on all bullet items (pos1 = world hit position)
    ("yakuza_firearm_on_missile_hit", [
        (store_script_param_1, ":shooter"),

        # Check if impact is on human flesh (skip hard-surface sparks if hitting an agent body)
        (assign, ":hit_flesh", 0),
        (try_for_agents, ":cand"),
            (eq, ":hit_flesh", 0),
            (neq, ":cand", ":shooter"),
            (agent_is_alive, ":cand"),
            (agent_is_human, ":cand"),
            (agent_get_position, pos3, ":cand"),
            (position_move_z, pos3, 100),
            (get_distance_between_positions, ":d", pos1, pos3),
            (lt, ":d", 95),
            (assign, ":hit_flesh", 1),
        (try_end),

        (try_begin),
            (eq, ":hit_flesh", 0),
            (particle_system_burst, "psys_bullet_impact_sparks", pos1, 14),
            (particle_system_burst, "psys_bullet_impact_dust", pos1, 12),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set.get("scripts")
    if orig is None:
        return
    existing = {s[0] for s in orig}
    for s in YAKUZA_FIREARM_SCRIPTS:
        if s[0] not in existing:
            orig.append(s)
            existing.add(s[0])
