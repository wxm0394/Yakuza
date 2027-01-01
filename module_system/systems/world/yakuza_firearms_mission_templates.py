# -*- coding: utf-8 -*-
"""Yakuza Unified Firearms — Combat Mission Template Injection.

Injects firearm slot init, Full-Auto/Burst loop, and ACAN+BarbedWire recoil camera
triggers into all 23 combat mission templates (zero double-triggering).
"""
from header_common import *
from header_operations import *
from header_triggers import *
from systems.world.yakuza_gore_mission_templates import TARGET_COMBAT_TEMPLATES

yakuza_firearms_init_trigger = (
    ti_before_mission_start, 0, 0,
    [],
    [
        (call_script, "script_yakuza_firearms_init_slots"),
    ],
)

yakuza_firearms_autofire_trigger = (
    0, 0, 0,
    [],
    [
        (call_script, "script_yakuza_firearms_autofire_tick"),
    ],
)

yakuza_firearms_recoil_cam_trigger = (
    0, 0, 0,
    [],
    [
        (call_script, "script_yakuza_firearms_recoil_cam_tick"),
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
        if not _triggers_call_script(trigs, "script_yakuza_firearms_init_slots"):
            trigs.append(yakuza_firearms_init_trigger)
        if not _triggers_call_script(trigs, "script_yakuza_firearms_autofire_tick"):
            trigs.append(yakuza_firearms_autofire_trigger)
        if not _triggers_call_script(trigs, "script_yakuza_firearms_recoil_cam_tick"):
            trigs.append(yakuza_firearms_recoil_cam_trigger)
