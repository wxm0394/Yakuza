# -*- coding: utf-8 -*-
"""The Godfather ModMerger: all original scene props."""
from header_scene_props import *

new_scene_props = [
    ('fangzi1', 0, 'fangzi1', 'bo_fangzi1', []),
    ('fangzi2', 0, 'fangzi2', 'bo_fangzi2', []),
    ('fangzi3', 0, 'fangzi3', 'bo_fangzi2', []),
    ('fangzi4', 0, 'fangzi4', 'bo_fangzi2', []),
    ('leitai', 0, 'leitai', 'bo_leitai', []),
    ('guanggao', 0, 'guanggao', 'bo_guanggaopai1', []),
    ('guanggao2', 0, 'guanggao2', 'bo_guanggaopai1', []),
    ('guanggao3', 0, 'guanggao3', 'bo_guanggaopai1', []),
    ('guanggao4', 0, 'guanggao4', 'bo_guanggaopai1', []),
    ('fangshui', 0, 'fangshui', 'bo_fangshui', []),
    ('ludeng', 0, 'ludeng', 'bo_ludeng', []),
    ('wall1', 0, 'wall1', 'bo_wall', []),
    ('wall2', 0, 'wall2', 'bo_wall', []),
    ('wall3', 0, 'wall3', 'bo_wall', []),
    ('wall4', 0, 'wall4', 'bo_wall', []),
    ('wall5', 0, 'wall5', 'bo_wall', []),
    ('wall6', 0, 'wall6', 'bo_wall', []),
    ('wall7', 0, 'wall7', 'bo_wall', []),
    ('wall8', 0, 'wall8', 'bo_wall', []),
    ('wall9', 0, 'wall9', 'bo_wall', []),
    ('wall10', 0, 'wall10', 'bo_wall', []),
    ('wall11', 0, 'wall11', 'bo_wall', []),
    ('wall12', 0, 'wall12', 'bo_wall', []),
    ('wall13', 0, 'wall13', 'bo_wall', []),
    ('wall14', 0, 'wall14', 'bo_wall', []),
    ('wall15', 0, 'wall15', 'bo_wall', []),
    ('wallQ', 0, 'wallQ', 'bo_wallQ', []),
    ('men', 0, 'men', 'bo_men', []),
    ('men2', 0, 'men2', 'bo_men', []),
    ('zhuozi', 0, 'zhuozi', 'bo_zhuozi', []),
    ('yizi', 0, 'yizi', 'bo_yizi', []),
    ('yizi2', 0, 'yizi2', 'bo_yizi2', []),
    ('yizi3', 0, 'yizi3', 'bo_yizi3', []),
    ('shuiguod', 0, 'shuiguod', 'bo_shuiguod', []),
    ('qiumen', 0, 'qiumen', 'bo_qiumen', []),
    ('zuqiu1', 327680, 'zuqiu1', 'bo_zuqiu', []),
    ('zuqiu2', 327680, 'zuqiu2', 'bo_zuqiu', []),
    ('zuqiu3', 327680, 'zuqiu3', 'bo_zuqiu', []),
    ('changj', 0, 'changj', 'bo_changj', []),
    ('sgh', 0, 'sgh', 'bo_sgh', []),
    ('apple_basketa', 327680, 'apple_basket', 'bo_apple_basket', []),
    ('orange', 0, 'orange', '0', []),
    ('wbox', 327680, 'wbox', 'bo_wbox', []),
    ('fridge', 0, 'fridge', 'bo_fridge', []),
]

def modmerge(var_set):
    props = var_set["scene_props"]
    existing = set(p[0] for p in props)
    for np in new_scene_props:
        if np[0] not in existing:
            props.append(np); existing.add(np[0])
