# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Motorpool Simple Triggers (Phase 1).

Triggers the one-time legacy save migration (`slot_party_ship_type -> veh_1`)
shortly after loading any existing save or starting a new game.
"""
from header_operations import *

simple_triggers = [
    (0.1, [
        (eq, "$g_osaka_motorpool_migrated", 0),
        (call_script, "script_osaka_migrate_legacy_vehicle"),
    ]),
]


def modmerge(var_set):
    try:
        orig_triggers = var_set["simple_triggers"]
        orig_triggers.extend(simple_triggers)
    except KeyError:
        pass
