# -*- coding: utf-8 -*-
"""Yakuza Gore & Decapitation — Unified Combat Mission Template Injection.

Injects:
  1. `yakuza_gore_hit_trigger` (`ti_on_agent_hit` -> `script_yakuza_gore_on_agent_hit`)
     into all combat mission templates that do NOT already carry it (zero double-triggering).
  2. `yakuza_gore_bleed_trigger` (0.25s arterial neck blood jet pulse -> `script_yakuza_gore_bleed_pulse`)
     into all 23 target combat templates (the original 7 + 16 previously uncovered modern/urban/highway/arena
     combat templates).
"""
from header_common import *
from header_operations import *
from header_triggers import *

TARGET_COMBAT_TEMPLATES = {
    # Original 7 templates (already have upgraded `common_gore`, need bleed pulse)
    "lead_charge",
    "village_attack_bandits",
    "village_raid",
    "besiege_inner_battle_castle",
    "castle_attack_walls_defenders_sally",
    "castle_attack_walls_belfry",
    "castle_attack_walls_ladder",
    # Previously uncovered combat templates (need both hit trigger & bleed pulse)
    "besiege_inner_battle_town_center",
    "bandits_at_night",
    "back_alley_kill_local_merchant",
    "back_alley_revolt",
    "sneak_caught_fight",
    "bandit_lair",
    "alley_fight",
    "town_fight",
    "ship_battle",
    "ship_battle_reversed",
    "quick_battle_battle",
    "quick_battle_siege",
    "osaka_highway_proving_ground",
    "osaka_kanjo_loop_chase",
    "osaka_underground_arena",
    "osaka_club_defense",
}

yakuza_gore_hit_trigger = (
    ti_on_agent_hit, 0, 0,
    [],
    [
        (store_trigger_param_1, ":inflicted_agent_id"),
        (store_trigger_param_2, ":attacker_agent_id"),
        (store_trigger_param_3, ":damage"),
        (store_trigger_param, ":hit_bone", 4),
        (store_trigger_param, ":missile_item", 5),
        (assign, ":weapon", reg0),

        (call_script, "script_yakuza_gore_on_agent_hit",
            ":inflicted_agent_id",
            ":attacker_agent_id",
            ":damage",
            ":hit_bone",
            ":missile_item",
            ":weapon"),
    ],
)

yakuza_gore_bleed_trigger = (
    0.25, 0, 0,
    [],
    [
        (call_script, "script_yakuza_gore_bleed_pulse"),
    ],
)


def _triggers_call_script(triggers, script_name):
    for trig in triggers:
        if len(trig) < 5:
            continue
        for block in (trig[3], trig[4]):
            for stmt in block:
                if (
                    isinstance(stmt, tuple)
                    and len(stmt) >= 2
                    and stmt[0] == call_script
                    and stmt[1] == script_name
                ):
                    return True
    return False


def modmerge(var_set):
    orig = var_set.get("mission_templates")
    if orig is None:
        return
    for mt in orig:
        if mt[0] not in TARGET_COMBAT_TEMPLATES:
            continue
        trigs = mt[5]
        if not _triggers_call_script(trigs, "script_yakuza_gore_on_agent_hit"):
            trigs.append(yakuza_gore_hit_trigger)
        if not _triggers_call_script(trigs, "script_yakuza_gore_bleed_pulse"):
            trigs.append(yakuza_gore_bleed_trigger)
