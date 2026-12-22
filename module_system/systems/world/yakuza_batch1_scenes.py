# -*- coding: utf-8 -*-
"""Batch 1 Preview Scenes: Landmarks Showcase + 3 Yakuza Interiors for Scene Viewer."""

BATCH1_SCENE_META = [
    ('b1_landmarks_showcase', '[B1] Japanese Landmarks Showcase (36)'),
    ('b1_yakuza_office', '[B1] Tatami Study & Office'),
    ('b1_showa_bar', '[B1] Showa Izakaya & Bar'),
    ('b1_underground_casino', '[B1] Retro Billiards & Lounge'),
]

yakuza_batch1_scenes = [
    ('b1_landmarks_showcase', 256, 'none', 'none', (0.0, 0.0), (200.0, 200.0), -100.0, '0x0000000030000500000d2348000008350000139800006b04', [], [], 'outer_terrain_plain'),
    ('b1_yakuza_office', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('b1_showa_bar', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('b1_underground_casino', 1, 're2meetingroom', 'bo_re2meetingroom', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
]

def modmerge(var_set):
    orig = var_set.get("scenes")
    if orig is None:
        return
    existing = set(x[0] for x in orig)
    for sc in yakuza_batch1_scenes:
        if sc[0] not in existing:
            orig.append(sc)
            existing.add(sc[0])
