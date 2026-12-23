# -*- coding: utf-8 -*-
"""1993 Osaka Hanshin Expressway Motorpool Party Templates (Phase 2).

Defines `pt_parked_convoy` for the global single roadside parking point,
reusing existing `icon_longboat` (<= 255; zero new map icons added).
"""
from header_common import *
from header_parties import *
from ID_factions import *
from ID_map_icons import *

party_templates = [
    (
        "parked_convoy",
        "Parked Convoy",
        icon_longboat | pf_is_static | pf_always_visible | pf_hide_defenders | pf_is_ship,
        0,
        fac_neutral,
        0,
        [],
    ),
]


def modmerge(var_set):
    try:
        orig_pts = var_set["party_templates"]
        existing = {pt[0] for pt in orig_pts}
        for pt in party_templates:
            if pt[0] not in existing:
                orig_pts.append(pt)
    except KeyError:
        pass
