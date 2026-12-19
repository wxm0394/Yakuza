# -*- coding: utf-8 -*-
"""Batch 2 Preview Scenes: Osaka 90s Asset Showcase + Shinsekai Demo Street."""

BATCH2_SCENE_META = [
    ('b2_osaka90s_showcase', '[B2] Osaka 90s Asset Showcase (36)'),
    ('b2_osaka90s_street_demo', '[B2] Osaka 90s Shinsekai Demo Street'),
]

yakuza_batch2_scenes = [
    ('b2_osaka90s_showcase', 256, 'none', 'none', (0.0, 0.0), (200.0, 200.0), -100.0, '0x0000000030000500000d2348000008350000139800006b04', [], [], 'outer_terrain_plain'),
    ('b2_osaka90s_street_demo', 256, 'none', 'none', (0.0, 0.0), (200.0, 200.0), -100.0, '0x0000000030000500000d2348000008350000139800006b04', [], [], 'outer_terrain_plain'),
]

def modmerge(var_set):
    orig = var_set.get("scenes")
    if orig is None:
        return
    existing = set(x[0] for x in orig)
    for sc in yakuza_batch2_scenes:
        if sc[0] not in existing:
            orig.append(sc)
            existing.add(sc[0])
