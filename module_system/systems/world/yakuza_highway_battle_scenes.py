# -*- coding: utf-8 -*-
"""1993 Osaka Highway Tactical Chase & Collision Physics Proving Ground Scene."""

yakuza_highway_battle_scenes = [
    (
        "osaka_highway_proving_ground",
        256,  # sf_generate
        "none",
        "none",
        (0.0, 0.0),
        (500.0, 500.0),
        -100.0,
        "0x0000000030000500000d2348000008350000139800006b04",
        [],
        [],
        "outer_terrain_plain",
    ),
    (
        "osaka_kanjo_loop",
        256,  # sf_generate — true 840x840m zero-hill zero-tree flat Osaka Hanshin Route 1 Loop (2.37 km)
        "none",
        "none",
        (0.0, 0.0),
        (840.0, 840.0),
        -100.0,
        "0x0000000030000500000d2348000000000000000000000000",
        [],
        [],
        "outer_terrain_plain",
    ),
]


def modmerge(var_set):
    orig = var_set.get("scenes")
    if orig is None:
        return
    existing = {sc[0] for sc in orig}
    for sc in yakuza_highway_battle_scenes:
        if sc[0] not in existing:
            orig.append(sc)
            existing.add(sc[0])
