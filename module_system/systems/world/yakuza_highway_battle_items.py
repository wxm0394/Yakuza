# -*- coding: utf-8 -*-
"""1993 Osaka Highway Tactical Chase & Collision Test — Driveable Vehicle Engine Mounts.

12 modern vehicle engine items (7 new Yakuza_Assets 90s Japanese cars/trucks/buses
+ 5 legacy OpenBRF vehicles from Chile_Zombie_MD/Yakusa) riding on the invisible
1mm rigged `ykz_horse_modern_engine` mesh (zero WSE2 dependency, Linux OpenGL-safe).
"""
from header_items import *
from module_items import *

# (item_id, display_name, price, hp, armor, speed, maneuver, charge)
HIGHWAY_VEHICLE_ITEMS = [
    # --- 7 New Yakuza_Assets 1990s Osaka Vehicles ---
    ("hw_car_cressida_x80",  "1990 Toyota Cressida X80",         5000,  520, 32, 62, 48, 120),
    ("hw_car_silvia_s13",    "Nissan Silvia S13 Coupe",          7000,  480, 28, 72, 54, 110),
    ("hw_car_skyline_r32",   "Nissan Skyline GT-R R32",          9500,  560, 34, 80, 56, 130),
    ("hw_car_cargo_truck",   "Osaka Syndicate 4t Box Truck",    10000, 1100, 50, 46, 32, 220),
    ("hw_car_hiace_1996",    "1996 Toyota HiAce Gang Van",       8000,  760, 40, 58, 42, 165),
    ("hw_car_osaka_bus",     "Osaka Clan Charter Bus (A)",      22000, 1600, 58, 44, 26, 280),
    ("hw_car_city_bus",      "Osaka Express Bus (B)",           22000, 1600, 58, 44, 26, 280),
    # --- 5 Legacy OpenBRF Vehicles (Chile_Zombie_MD / Yakusa) ---
    ("hw_car_legacy_01",     "Compact Street Hatchback",         4500,  460, 26, 58, 50, 105),
    ("hw_car_legacy_sedan2", "1990s Patrol Sedan",               6000,  580, 36, 66, 50, 135),
    ("hw_car_legacy_van3",   "Reinforced Armored Box Van",      14000, 1250, 56, 50, 34, 210),
    ("hw_car_legacy_pickup", "Light Utility Pickup Truck",       7500,  680, 38, 60, 44, 155),
    ("hw_car_legacy_ford",   "Heavy Ford Utility Pickup",        9000,  860, 44, 56, 40, 185),
]

items = [
    [
        item_id,
        name,
        [("ykz_horse_modern_engine", 0)],
        itp_type_horse,
        0,
        price,
        hit_points(hp)
        | body_armor(armor)
        | difficulty(0)
        | horse_speed(spd)
        | horse_maneuver(man)
        | horse_charge(chg)
        | horse_scale(100),
        imodbits_none,
    ]
    for (item_id, name, price, hp, armor, spd, man, chg) in HIGHWAY_VEHICLE_ITEMS
]


def modmerge(var_set):
    orig = var_set.get("items")
    if orig is None:
        return
    existing = {it[0] for it in orig}
    marker_idx = None
    for idx, it in enumerate(orig):
        if it[0] == "items_end":
            marker_idx = idx
            break
    to_add = [it for it in items if it[0] not in existing]
    if not to_add:
        return
    if marker_idx is not None:
        orig[marker_idx:marker_idx] = to_add
    else:
        orig.extend(to_add)
