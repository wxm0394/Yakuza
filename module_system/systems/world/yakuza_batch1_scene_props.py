# -*- coding: utf-8 -*-
"""Batch 1 Japanese Landmarks: 32 prefixed scene props from Life50-Furinkazan (zero triggers)."""

yakuza_batch1_scene_props = [
    ('b1l_j_castle_keep', 0, 'b1l_j_castle_keep', 'b1l_bo_j_castle_keep', []),
    ('b1l_zj_matsumoto', 0, 'b1l_matsumoto', 'b1l_bo_matsumoto', []),
    ('b1l_zj_tianshoukong', 0, 'b1l_tianshoukong', 'b1l_bo_tianshoukong', []),
    ('b1l_zj_tianshouneijing', 0, 'b1l_tianshouneijing', 'b1l_bo_tianshouneijing', []),
    ('b1l_z_yagura_twostories', 0, 'b1l_yagura_twostories', 'b1l_bo_yagura_twostories', []),
    ('b1l_z_50_yagura_double', 0, 'b1l_yagura_double', 'b1l_bo_yagura_double', []),
    ('b1l_z_50_yagura_double_2', 0, 'b1l_yagura_double_2', 'b1l_bo_yagura_double_2', []),
    ('b1l_z_yagura_n_qianniao', 0, 'b1l_yagura_n_qianniao', 'b1l_bo_yagura_n_qianniao', []),
    ('b1l_z_dou_ishigaki_k_large', 0, 'b1l_dou_ishigaki_k_large', 'b1l_bo_dou_ishigaki_k_large', []),
    ('b1l_z_dou_ishigaki_s_large', 0, 'b1l_dou_ishigaki_s_large', 'b1l_bo_dou_ishigaki_s_large', []),
    ('b1l_z_dou_ishigaki_t_large', 0, 'b1l_dou_ishigaki_t_large', 'b1l_bo_dou_ishigaki_t_large', []),
    ('b1l_zj_shiyuan_indiv1', 0, 'b1l_shiyuan_indiv1', 'b1l_bo_shiyuan_indiv1', []),
    ('b1l_zj_shiyuan_corner1', 0, 'b1l_shiyuan_corner1', 'b1l_bo_shiyuan_corner1', []),
    ('b1l_zj_shiyuan_gate', 0, 'b1l_shiyuan_gate', 'b1l_bo_shiyuan_gate', []),
    ('b1l_zj_matsumoto_wall', 0, 'b1l_matsumoto_wall', 'b1l_bo_matsumoto_wall', []),
    ('b1l_zj_matsumoto_wall_corner', 0, 'b1l_matsumoto_wall_corner', 'b1l_bo_matsumoto_wall_corner', []),
    ('b1l_z_50_hei_1', 0, 'b1l_hei_1', 'b1l_bo_hei_1', []),
    ('b1l_z_50_monn_01', 0, 'b1l_monn_01', 'b1l_bo_monn_01', []),
    ('b1l_j_city_templeopen', 0, 'b1l_j_city_templeopen', 'b1l_bo_j_city_templeopen', []),
    ('b1l_j_city_templeopen_kiot', 0, 'b1l_j_city_templeopen_kiot', 'b1l_bo_j_city_templeopen_kiot', []),
    ('b1l_j_torii_red', 0, 'b1l_j_torii_red', 'b1l_bo_j_torii_red', []),
    ('b1l_j_torii_stone', 0, 'b1l_j_torii_stone', 'b1l_bo_j_torii_stone', []),
    ('b1l_zj_shrine_1', 0, 'b1l_shrine_1', 'b1l_bo_shrine_1', []),
    ('b1l_zj_shrine_2', 0, 'b1l_shrine_2', 'b1l_bo_shrine_2', []),
    ('b1l_zj_shrine_water', 0, 'b1l_shrine_water', 'b1l_bo_shrine_water', []),
    ('b1l_j_stone_lantern_1', 0, 'b1l_j_stone_lantern_1', 'b1l_bo_j_stone_lantern_1', []),
    ('b1l_j_stone_lantern_2', 0, '0', '0', []),
    ('b1l_j_fonar', 0, 'b1l_j_fonar', '0', []),
    ('b1l_j_fonar3', 0, 'b1l_j_fonar3', 'b1l_bo_j_fonar3', []),
    ('b1l_z_dou_bridge1', 0, 'b1l_dou_bridge1', 'b1l_bo_dou_bridge1', []),
    ('b1l_jwood_bridge', 0, 'b1l_jwood_bridge', 'b1l_bo_jwood_bridge', []),
    ('b1l_zj_mai_bridge', 0, 'b1l_mai_bridge', 'b1l_bo_mai_bridge', []),
]

def modmerge(var_set):
    orig = var_set.get("scene_props")
    if orig is None:
        return
    existing = set(x[0] for x in orig)
    for sp in yakuza_batch1_scene_props:
        if sp[0] not in existing:
            orig.append(sp)
            existing.add(sp[0])
