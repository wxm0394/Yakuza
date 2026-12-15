# -*- coding: utf-8 -*-
"""HOTD ModMerger: all original modern city, vehicle & police map icons."""
from header_map_icons import *

new_map_icons = [
    ('thugicon', 0, 'thugsmapicon', 0.15, 0, 0.15, 0.173, 0),
    ('crohighicon', 0, 'crohighmapicon', 0.15, 0, 0.15, 0.173, 0),
    ('protestericon', 0, 'protestersmapicon', 0.15, 0, 0.15, 0.173, 0),
    ('schoolzoms1', 0, 'schoolzombies', 0.15, 0, 0.15, 0.173, 0),
    ('policedepartment', 1, 'policedepartment', 0.35, 0, 0, 0, 0),
    ('policekoban', 1, 'koban', 0.45, 0, 0, 0, 0),
    ('citybridgemapicon', 1, 'citybridgemapicon', 0.45, 0, 0, 0, 0),
    ('largeflatscenemapicon', 1, 'large_flat_scene_map_icon', 0.25, 0, 0, 0, 0),
    ('gas_station_map_icon', 1, 'gas_station_scene_map_icon', 0.35, 0, 0, 0, 0),
    ('blockaded_street_map_icon', 1, 'blockaded_street_map_icon', 0.35, 0, 0, 0, 0),
    ('city_subway_map_icon', 1, 'city_subway_map_icon', 0.35, 0, 0, 0, 0),
    ('survivour_camp_map_icon', 1, 'survivour_camp_map_icon', 0.45, 0, 0, 0, 0),
    ('glass_high_rise_map_icon', 1, 'glass_high_rise_map_icon', 0.45, 0, 0, 0, 0),
    ('green_high_rise_map_icon', 1, 'green_high_rise_map_icon', 0.45, 0, 0, 0, 0),
    ('grey_high_rise_map_icon', 1, 'grey_high_rise_map_icon', 0.45, 0, 0, 0, 0),
    ('windowed_high_rise_map_icon', 1, 'windowed_high_rise_map_icon', 0.45, 0, 0, 0, 0),
    ('takagi_mansion_map_icon', 1, 'takagi_mansion_map_icon', 0.35, 0, 0, 0, 0),
    ('bus_map_icon', 1, 'prop_bus_map_icon', 0.35, 0, 0, 0, 0),
    ('car_map_icon', 0, 'prop_car_map_icon', 0.15, 0, 0.15, 0.173, 0),
    ('high_school_map_icon', 1, 'high_school_map_icon', 0.35, 0, 0, 0, 0),
    ('osaka_hwy_lanes', 1, 'osaka_hwy_lanes', 1.0, 0, 0, 0, 0),
    ('osaka_hwy_jcts', 1, 'osaka_hwy_jcts', 1.0, 0, 0, 0, 0),
    ('osaka_bridge_ew', 1, 'osaka_bridge_ew', 1.0, 0, 0, 0, 0),
    ('osaka_bridge_ns', 1, 'osaka_bridge_ns', 1.0, 0, 0, 0, 0),
    ('three_zombies', 0, 'three_zombies', 0.15, 0, 0.15, 0.173, 0),
    ('protesters', 0, 'protesters', 0.15, 0, 0.15, 0.173, 0),
    ('survivalists', 0, 'survivalists', 0.15, 0, 0.15, 0.173, 0),
    ('takagi_men', 0, 'takagi_men', 0.15, 0, 0.15, 0.173, 0),
    ('school_boys', 0, 'school_boys', 0.15, 0, 0.15, 0.173, 0),
    ('police_men', 0, 'police_men', 0.15, 0, 0.15, 0.173, 0),
    ('army_force', 0, 'army_force', 0.15, 0, 0.15, 0.173, 0),
    ('storehouse_map_icon', 1, 'storehouse_map_icon', 0.45, 0, 0, 0, 0),
    ('new_player_model', 0, 'new_player_model', 0.15, 0, 0.15, 0.173, 0),
    ('stronghold_map_icon', 1, 'stronghold_map_icon', 0.35, 0, 0, 0, 0),
]

def modmerge(var_set):
    icons = var_set["map_icons"]
    existing = set(ic[0] for ic in icons)
    for ni in new_map_icons:
        if ni[0] not in existing:
            icons.append(ni)
            existing.add(ni[0])
