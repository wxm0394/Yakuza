# -*- coding: utf-8 -*-
"""1993 Osaka Motorpool string table (VC ship name pool & trim/paint descriptors)."""

strings = [
    ("osaka_veh_name_1",  "Black Crow"),
    ("osaka_veh_name_2",  "Naniwa Midnight"),
    ("osaka_veh_name_3",  "Hanshin Ghost"),
    ("osaka_veh_name_4",  "Dotonbori Viper"),
    ("osaka_veh_name_5",  "Kansai Express"),
    ("osaka_veh_name_6",  "Tennoji Demon"),
    ("osaka_veh_name_7",  "Umeda Shadow"),
    ("osaka_veh_name_8",  "Shinsekai Tiger"),
    ("osaka_veh_name_9",  "Wangan Runner"),
    ("osaka_veh_name_10", "Sakai Iron"),
    ("osaka_veh_name_11", "Kobe Phantom"),
    ("osaka_veh_name_12", "Yodo Dragon"),
    ("osaka_veh_name_13", "Nishinari Wolf"),
    ("osaka_veh_name_14", "Tengachaya Ace"),
    ("osaka_veh_name_15", "Shinsaibashi Star"),
    ("osaka_veh_name_16", "Minami Flash"),
    ("osaka_veh_name_17", "Kitashinchi Velvet"),
    ("osaka_veh_name_18", "Loop Line Fury"),
    ("osaka_veh_name_19", "Heisei Thunder"),
    ("osaka_veh_name_20", "Kamagasaki Bull"),
    ("osaka_veh_name_21", "Bayshore King"),
    ("osaka_veh_name_22", "Abeno Hawk"),
    ("osaka_veh_name_23", "Tsutenkaku Flame"),
    ("osaka_veh_name_24", "Osaka Gold"),
    ("osaka_veh_names_end", "Osaka Cruiser"),

    ("osaka_paint_0", "Jet Black"),
    ("osaka_paint_1", "Pearl White"),
    ("osaka_paint_2", "Crimson Metallic"),
    ("osaka_paint_3", "Midnight Blue"),
    ("osaka_paint_4", "Champagne Gold"),

    ("osaka_pkg_standard",   "Standard Chassis"),
    ("osaka_pkg_reinforced", "Reinforced Chassis"),
]


def modmerge(var_set):
    var_set["strings"].extend(strings)
