# -*- coding: utf-8 -*-
"""Phase 4 Scene Preview Pack: standalone scn_prv_* scenes for Scene Viewer only."""

PREVIEW_SCENE_META = [
    ('prv_l50_kyoto', '[L50] Kyoto Street (zendar)'),
    ('prv_l50_gifu', '[L50] Gifu Machiya Street'),
    ('prv_l50_kiyosu', '[L50] Kiyosu Machiya Street'),
    ('prv_l50_odawara', '[L50] Odawara Machiya Street'),
    ('prv_l50_castle_1', '[L50] Japanese Interior Hall 1'),
    ('prv_l50_castle_3', '[L50] Japanese Interior Hall 3'),
    ('prv_l50_castle_5', '[L50] Japanese Interior Hall 5'),
    ('prv_l50_castle_8', '[L50] Japanese Interior Hall 8'),
    ('prv_l50_tavern_1', '[L50] Japanese Tavern Ryotei 1'),
    ('prv_tp_onsen', '[TP] Public Bath Onsen'),
    ('prv_cz_subway_md', '[CZ] Subway Station MD'),
    ('prv_cz_subway', '[CZ] Subway Station'),
    ('prv_cz_sewers', '[CZ] Sewers'),
    ('prv_cz_hospital', '[CZ] Psychiatric Hospital'),
    ('prv_cz_hangar', '[CZ] Hangar Interior'),
    ('prv_cz_building', '[CZ] Modern Building'),
    ('prv_cz_moneda', '[CZ] Palacio de la Moneda'),
    ('prv_bw_ind_street', '[BW] Industrial Street (town_3)'),
    ('prv_bw_container_port', '[BW] Container Port (town_10)'),
]

yakuza_preview_scenes = [
    ('prv_l50_kyoto', 256, 'none', 'none', (0.0, 0.0), (200.0, 200.0), -100.0, '0x00000007200005004009c5a200000f5200005bd50000739d', [], [], 'pl50_outer_terrain_plain'),
    ('prv_l50_gifu', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000000300214100003ecfb00002b930000051900002c29', [], [], 'pl50_outer_terrain_plain'),
    ('prv_l50_kiyosu', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000001300785320004c93200002bc700005e48000008d2', [], [], 'pl50_outer_terrain_plain'),
    ('prv_l50_odawara', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x400790b20002c8b0000050d500006f8c00006dbd', [], [], 'pl50_outer_terrain_plain'),
    ('prv_l50_castle_1', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('prv_l50_castle_3', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('prv_l50_castle_5', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('prv_l50_castle_8', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('prv_l50_tavern_1', 1, 'none', 'none', (-100.0, -100.0), (100.0, 100.0), -100.0, '0', [], []),
    ('prv_tp_onsen', 256, 'none', 'none', (0.0, 0.0), (200.0, 200.0), -0.5, '0x000000003a07b232000258960000013c00001fe100006dff', [], [], 'ptp_outer_terrain_steppe'),
    ('prv_cz_subway_md', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x30054da28004050000005a76800022aa00002e3b', [], [], 'pcz_headhunters_plain'),
    ('prv_cz_subway', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x30054da28004050000005a76800022aa00002e3b', [], [], 'pcz_headhunters_plain'),
    ('prv_cz_sewers', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000000300005000005ad7400005ab600002ab200004262', [], [], 'pcz_outer_terrain_plain'),
    ('prv_cz_hospital', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000000b00005008006dd240000621e00005913000041aa', [], [], 'pcz_headhunters_plain'),
    ('prv_cz_hangar', 4097, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0', [], [], 'pcz_outer_terrain_plain'),
    ('prv_cz_building', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000000500005000003c0ea00005b650000278500005f72', [], [], 'pcz_headhunters_plain'),
    ('prv_cz_moneda', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x0000000030000500000378cf00002b18000067240000052f', [], [], 'pcz_outer_terrain_plain'),
    ('prv_bw_ind_street', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000007500000000004b12c00007a0700007b7e00007a55', [], [], 'pbw_outer_terrain_city'),
    ('prv_bw_container_port', 256, 'none', 'none', (0.0, 0.0), (100.0, 100.0), -100.0, '0x00000000200016da000364d9000060f500007591000064e7', [], [], 'pbw_outer_terrain_city'),
]

def modmerge(var_set):
    orig = var_set.get("scenes")
    if orig is None:
        return
    existing = set(x[0] for x in orig)
    for sc in yakuza_preview_scenes:
        if sc[0] not in existing:
            orig.append(sc)
            existing.add(sc[0])
