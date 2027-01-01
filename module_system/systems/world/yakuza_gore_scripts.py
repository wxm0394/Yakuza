# -*- coding: utf-8 -*-
"""Yakuza Gore & Decapitation — Unified Hit Handler, C7K-Style Decapitation & Firearm Headshot Mist.

Implements:
  1. `yakuza_gore_on_agent_hit`:
     - Uses native Warband `hb_head` (param 4) & `missile_item` (param 5) for exact bone/weapon detection.
     - Firearm headshot blood mist (always active by default, tiered by non-lethal / lethal / heavy caliber).
     - Heavy-caliber/shotgun lethal headshots (`damage >= 65`) can also trigger brutal head-off gore
       when `$g_decapitation_enabled >= 1`.
     - Melee cutting decapitation (supports both male & female skins, exact `hb_head` or high `hb_thorax`
       neck slash, guarded against duplicate triggers via `slot_agent_gore_decapitated`).
  2. `yakuza_gore_execute_decapitation`:
     - Drops victim helmet onto ground (60s prune), equips gender-matched anatomical neck stump
       (`itm_decap_neck_stump_male` / `itm_decap_neck_stump_female`, covering head+beard+hair).
     - Spawns gender-matched dynamic flying head (`spr_yakuza_head_dynamic_male` / `_female`)
       with anatomical neck cross-section cap, 4-tier LODs, and impulse/spin physics launch.
     - Fires initial arterial blood fountain (`psys_blood_decapitation` + `psys_game_blood*`) and
       arms `slot_agent_gore_bleed_ticks = 6` for 1.5s of sustained neck bleeding.
  3. `yakuza_gore_bleed_pulse`:
     - 0.25s periodic trigger pulsing arterial blood jets from the severed neck bone (`hb_head`).
"""
from header_common import *
from header_items import *
from header_operations import *
from core.shared_constants import (
    slot_agent_gore_bleed_ticks,
    slot_agent_gore_decapitated,
)

YAKUZA_GORE_SCRIPTS = [
    # script_yakuza_gore_on_agent_hit
    # Input: param1=inflicted_agent_id, param2=attacker_agent_id, param3=damage,
    #        param4=hit_bone, param5=missile_item, param6=weapon_id
    # Context: pos0 = world hit position (supplied by ti_on_agent_hit)
    ("yakuza_gore_on_agent_hit", [
        (store_script_param_1, ":inflicted_agent_id"),
        (store_script_param_2, ":attacker_agent_id"),
        (store_script_param, ":damage", 3),
        (store_script_param, ":hit_bone", 4),
        (store_script_param, ":missile_item", 5),
        (store_script_param, ":weapon_id", 6),

        (try_begin),
            (agent_is_human, ":inflicted_agent_id"),
            (ge, ":damage", 5),

            # Classify whether the hit came from a firearm (pistol / musket / bullets)
            (assign, ":is_firearm", 0),
            (try_begin),
                (ge, ":weapon_id", 0),
                (item_get_type, ":wtype", ":weapon_id"),
                (this_or_next | eq, ":wtype", itp_type_pistol),
                (eq, ":wtype", itp_type_musket),
                (assign, ":is_firearm", 1),
            (else_try),
                (ge, ":missile_item", 0),
                (item_get_type, ":mtype", ":missile_item"),
                (eq, ":mtype", itp_type_bullets),
                (assign, ":is_firearm", 1),
            (try_end),

            (store_agent_hit_points, ":cur_hp", ":inflicted_agent_id", 1),
            (store_sub, ":new_hp", ":cur_hp", ":damage"),

            # -----------------------------------------------------------------
            # BRANCH A: Firearm Headshot Blood Mist (exact hb_head bone hit)
            # -----------------------------------------------------------------
            (try_begin),
                (eq, ":is_firearm", 1),
                (eq, ":hit_bone", hb_head),

                (copy_position, pos2, pos0),
                (try_begin),
                    # Lethal or high-damage headshot -> massive crimson mist + ballistic spray
                    (this_or_next | le, ":new_hp", 0),
                    (ge, ":damage", 45),
                    (particle_system_burst, "psys_blood_headshot_mist", pos2, 36),
                    (particle_system_burst, "psys_blood_headshot_spray", pos2, 42),
                    (particle_system_burst, "psys_game_blood", pos2, 14),
                    (particle_system_burst, "psys_game_blood_2", pos2, 18),

                    # Heavy-caliber / shotgun lethal headshot -> optional brutal decapitation/neck blow-off
                    (try_begin),
                        (ge, "$g_decapitation_enabled", 1),
                        (ge, ":damage", 65),
                        (le, ":new_hp", 0),
                        (agent_is_non_player, ":inflicted_agent_id"),
                        (agent_slot_eq, ":inflicted_agent_id", slot_agent_gore_decapitated, 0),
                        (agent_get_troop_id, ":troop_inflicted", ":inflicted_agent_id"),
                        (neg | troop_is_hero, ":troop_inflicted"),
                        (store_random_in_range, ":roll", 0, 100),
                        (lt, ":roll", 35),
                        (call_script, "script_yakuza_gore_execute_decapitation", ":inflicted_agent_id"),
                    (try_end),
                (else_try),
                    # Non-lethal grazing firearm headshot -> sharp crimson mist + spray
                    (particle_system_burst, "psys_blood_headshot_mist", pos2, 16),
                    (particle_system_burst, "psys_blood_headshot_spray", pos2, 20),
                    (particle_system_burst, "psys_game_blood_2", pos2, 10),
                (try_end),

            # -----------------------------------------------------------------
            # BRANCH B: Melee Cutting Decapitation (C7K-Style Flying Head + Neck Stump)
            # -----------------------------------------------------------------
            (else_try),
                (eq, ":is_firearm", 0),
                (lt, ":missile_item", 0),
                (ge, "$g_decapitation_enabled", 1),
                (agent_is_non_player, ":inflicted_agent_id"),
                (agent_slot_eq, ":inflicted_agent_id", slot_agent_gore_decapitated, 0),
                (agent_get_troop_id, ":troop_inflicted", ":inflicted_agent_id"),
                (neg | troop_is_hero, ":troop_inflicted"),

                # Cutting melee weapon & lethal high-damage hit
                (gt, ":weapon_id", 0),
                (item_get_swing_damage_type, ":dmg_type", ":weapon_id"),
                (eq, ":dmg_type", cut),
                (ge, ":damage", 30),
                (le, ":new_hp", 0),

                # Within melee reach (< 250 cm)
                (agent_get_position, pos1, ":inflicted_agent_id"),
                (agent_get_position, pos2, ":attacker_agent_id"),
                (get_distance_between_positions, ":melee_dist", pos2, pos1),
                (is_between, ":melee_dist", 0, 250),

                # Exact head bone hit, or upper-neck thorax slash (height >= 135 cm)
                (assign, ":is_neck_or_head", 0),
                (try_begin),
                    (eq, ":hit_bone", hb_head),
                    (assign, ":is_neck_or_head", 1),
                (else_try),
                    (eq, ":hit_bone", hb_thorax),
                    (get_distance_between_positions, ":hit_h", pos1, pos0),
                    (is_between, ":hit_h", 135, 195),
                    (assign, ":is_neck_or_head", 1),
                (try_end),
                (eq, ":is_neck_or_head", 1),

                # Probability gate (reuses fixed script_cf_vc_decap_probability)
                (call_script, "script_cf_vc_decap_probability",
                    ":inflicted_agent_id",
                    ":attacker_agent_id",
                    ":weapon_id"),
                (call_script, "script_yakuza_gore_execute_decapitation", ":inflicted_agent_id"),
            (try_end),
        (try_end),
    ]),

    # script_yakuza_gore_execute_decapitation
    # Input: param1=inflicted_agent_id
    # Context: pos0 = fallback hit position
    ("yakuza_gore_execute_decapitation", [
        (store_script_param_1, ":inflicted_agent_id"),

        (try_begin),
            (agent_is_human, ":inflicted_agent_id"),
            (agent_is_non_player, ":inflicted_agent_id"),
            (agent_slot_eq, ":inflicted_agent_id", slot_agent_gore_decapitated, 0),

            # Mark decapitated immediately to prevent duplicate head spawns
            (agent_set_slot, ":inflicted_agent_id", slot_agent_gore_decapitated, 1),
            (agent_set_slot, ":inflicted_agent_id", slot_agent_gore_bleed_ticks, 6),

            # Determine male (even skin) vs female (odd skin)
            (agent_get_troop_id, ":troop_id", ":inflicted_agent_id"),
            (troop_get_type, ":skin_type", ":troop_id"),
            (val_mod, ":skin_type", 2),

            (try_begin),
                (eq, ":skin_type", 1),
                (assign, ":stump_item", "itm_decap_neck_stump_female"),
                (assign, ":head_prop", "spr_yakuza_head_dynamic_female"),
            (else_try),
                (assign, ":stump_item", "itm_decap_neck_stump_male"),
                (assign, ":head_prop", "spr_yakuza_head_dynamic_male"),
            (try_end),

            # Drop existing helmet onto ground for 60s before equipping neck stump
            (agent_get_position, pos1, ":inflicted_agent_id"),
            (try_begin),
                (agent_get_item_slot, ":head_gear", ":inflicted_agent_id", ek_head),
                (ge, ":head_gear", 1),
                (neq, ":head_gear", "itm_decap_neck_stump_male"),
                (neq, ":head_gear", "itm_decap_neck_stump_female"),
                (copy_position, pos3, pos1),
                (position_move_x, pos3, 20, 0),
                (position_move_z, pos3, -30, 0),
                (store_random_in_range, ":rot_x", 10, 40),
                (store_random_in_range, ":rot_z", 15, 75),
                (position_rotate_x, pos3, ":rot_x", 1),
                (position_rotate_z, pos3, ":rot_z", 1),
                (position_set_z_to_ground_level, pos3),
                (position_move_y, pos3, -5, 1),
                (set_spawn_position, pos3),
                (spawn_item, ":head_gear", 0, 60),
                (agent_unequip_item, ":inflicted_agent_id", ":head_gear"),
            (try_end),

            # Equip anatomical neck stump (covers head, beard & hair)
            (agent_equip_item, ":inflicted_agent_id", ":stump_item"),

            # Locate exact world-space head/neck bone position for blood fountain & flying head
            (agent_get_bone_position, pos2, ":inflicted_agent_id", hb_head, 1),

            # Burst arterial fountain + blood mist
            (particle_system_burst, "psys_blood_decapitation", pos2, 36),
            (particle_system_burst, "psys_game_blood", pos2, 14),
            (particle_system_burst, "psys_game_blood_2", pos2, 14),

            # Spawn dynamic flying head slightly elevated (+12 cm) so it clears collar collision
            (copy_position, pos4, pos2),
            (position_move_z, pos4, 12, 1),
            (set_spawn_position, pos4),
            (spawn_scene_prop, ":head_prop"),

            # Ensure instant death
            (agent_set_hit_points, ":inflicted_agent_id", 0, 1),
        (try_end),
    ]),

    # script_yakuza_gore_bleed_pulse
    # Called every 0.25s in combat missions to sustain arterial blood jet from severed necks
    ("yakuza_gore_bleed_pulse", [
        (try_for_agents, ":agent_no"),
            (agent_is_human, ":agent_no"),
            (agent_get_slot, ":ticks", ":agent_no", slot_agent_gore_bleed_ticks),
            (gt, ":ticks", 0),
            (val_sub, ":ticks", 1),
            (agent_set_slot, ":agent_no", slot_agent_gore_bleed_ticks, ":ticks"),
            (agent_get_bone_position, pos2, ":agent_no", hb_head, 1),
            (particle_system_burst, "psys_blood_decapitation", pos2, 12),
            (particle_system_burst, "psys_game_blood", pos2, 6),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set.get("scripts")
    if orig is None:
        return
    existing = {s[0] for s in orig}
    for s in YAKUZA_GORE_SCRIPTS:
        if s[0] not in existing:
            orig.append(s)
            existing.add(s[0])
