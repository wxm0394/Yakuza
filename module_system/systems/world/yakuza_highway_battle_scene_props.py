# -*- coding: utf-8 -*-
"""1993 Osaka Highway Tactical Chase & Collision Test — Vehicle & Expressway Scene Props.

Registers:
  - 12 driveable, destructible, dynamically-colliding vehicle scene props
    (7 new Yakuza_Assets 90s models + 5 legacy OpenBRF models)
  - 6 Yakuza_Assets highway deck, overpass, guardrail, toll barrier & overhead sign props
"""
from header_common import *
from header_operations import *
from header_scene_props import *
from header_triggers import *
from core.shared_constants import (
    HW_SEAT_PROFILE_BUS,
    HW_SEAT_PROFILE_SEDAN,
    HW_SEAT_PROFILE_TRUCK,
    HW_SEAT_PROFILE_VAN,
    HW_VEH_STATE_STOPPED,
    slot_hw_veh_barrier_timer,
    slot_hw_veh_collision_count,
    slot_hw_veh_crash_timer,
    slot_hw_veh_destroyed,
    slot_hw_veh_drive_sound,
    slot_hw_veh_driver_anim,
    slot_hw_veh_horse,
    slot_hw_veh_hp_max,
    slot_hw_veh_init_state,
    slot_hw_veh_last_impact_dmg,
    slot_hw_veh_max_pax,
    slot_hw_veh_moving_state,
    slot_hw_veh_pax_1,
    slot_hw_veh_pax_2,
    slot_hw_veh_pax_3,
    slot_hw_veh_scrape_timer,
    slot_hw_veh_seat_profile,
    slot_hw_veh_type,
)

# (prop_id, mesh_name, body_name, hp, max_pax, seat_profile, catalog_id)
HIGHWAY_VEHICLE_PROPS = [
    # --- 7 New Yakuza_Assets 1990s Vehicles ---
    ("hw_veh_cressida_x80",         "ykz_veh_cressida_x80",              "bo_ykz_veh_cressida_x80",              1050, 3, HW_SEAT_PROFILE_SEDAN,  1),
    ("hw_veh_silvia_s13",           "ykz_veh_silvia_s13",                "bo_ykz_veh_silvia_s13",                 950, 2, HW_SEAT_PROFILE_SEDAN,  2),
    ("hw_veh_skyline_r32",          "ykz_veh_skyline_r32",               "bo_ykz_veh_skyline_r32",               1150, 2, HW_SEAT_PROFILE_SEDAN,  3),
    ("hw_veh_cargo_truck",          "ykz_veh_cargo_truck",               "bo_ykz_veh_cargo_truck",               2000, 3, HW_SEAT_PROFILE_TRUCK,  4),
    ("hw_veh_hiace_1996",           "ykz_veh_hiace_1996",                "bo_ykz_veh_hiace_1996",                1400, 3, HW_SEAT_PROFILE_VAN,    5),
    ("hw_veh_osaka_bus",            "ykz_veh_osaka_bus",                 "bo_ykz_veh_osaka_bus",                 2800, 3, HW_SEAT_PROFILE_BUS,    6),
    ("hw_veh_city_bus",             "ykz_veh_city_bus",                  "bo_ykz_veh_city_bus",                  2800, 3, HW_SEAT_PROFILE_BUS,    7),
    # --- 5 Legacy OpenBRF Vehicles (normalized +Y-forward in yakuza_hw_vehicles.brf, camera-safe bo_*) ---
    ("hw_veh_legacy_car_01",        "ykz_legacy_car_01",                 "bo_ykz_legacy_car_01",                  900, 3, HW_SEAT_PROFILE_SEDAN,  8),
    ("hw_veh_legacy_car_2",         "ykz_legacy_car_2",                  "bo_ykz_legacy_car_2",                  1150, 3, HW_SEAT_PROFILE_SEDAN,  9),
    ("hw_veh_legacy_car_3",         "ykz_legacy_car_3",                  "bo_ykz_legacy_car_3",                  2200, 3, HW_SEAT_PROFILE_VAN,   10),
    ("hw_veh_legacy_utility_truck", "ykz_legacy_utility_truck",          "bo_ykz_legacy_utility_truck",          1350, 3, HW_SEAT_PROFILE_TRUCK, 11),
    ("hw_veh_legacy_fordminera",    "pcz_fordminera",                    "bo_ykz_legacy_fordminera",             1550, 3, HW_SEAT_PROFILE_TRUCK, 12),
]

HIGHWAY_INFRA_PROPS = [
    ("ykz_hw_road_segment",    sokf_moveable, "ykz_hw_road_segment",    "bo_ykz_hw_road_segment",    []),
    ("ykz_hw_bridge_overpass", sokf_moveable, "ykz_hw_bridge_overpass", "bo_ykz_hw_bridge_overpass", []),
    (
        "ykz_hw_steel_barrier",
        sokf_destructible | sokf_show_hit_point_bar | sokf_moveable,
        "ykz_hw_steel_barrier",
        "bo_ykz_hw_steel_barrier",
        [
            (ti_on_init_scene_prop, [
                (store_trigger_param_1, ":inst"),
                (scene_prop_set_hit_points, ":inst", 400),
            ]),
            (ti_on_scene_prop_destroy, [
                (store_trigger_param_1, ":inst"),
                (prop_instance_get_position, pos50, ":inst"),
                (particle_system_burst, "psys_dummy_smoke", pos50, 8),
                (play_sound_at_position, "snd_shield_hit_metal_metal", pos50),
                (position_move_z, pos50, -500),
                (prop_instance_set_position, ":inst", pos50),
            ]),
        ],
    ),
    (
        "ykz_hw_toll_barrier",
        sokf_destructible | sokf_show_hit_point_bar | sokf_moveable,
        "ykz_hw_toll_barrier",
        "bo_ykz_hw_toll_barrier",
        [
            (ti_on_init_scene_prop, [
                (store_trigger_param_1, ":inst"),
                (scene_prop_set_hit_points, ":inst", 220),
            ]),
            (ti_on_scene_prop_destroy, [
                (store_trigger_param_1, ":inst"),
                (prop_instance_get_position, pos50, ":inst"),
                (particle_system_burst, "psys_dummy_smoke", pos50, 6),
                (play_sound_at_position, "snd_wooden_hit_low_armor_high_damage", pos50),
                (position_move_z, pos50, -500),
                (prop_instance_set_position, ":inst", pos50),
            ]),
        ],
    ),
    ("ykz_hw_parking_bar",      sokf_moveable, "ykz_hw_parking_bar",      "bo_ykz_hw_parking_bar",      []),
    ("ykz_hw_overhead_sign",    sokf_moveable, "ykz_hw_overhead_sign",    "bo_ykz_hw_overhead_sign",    []),
    ("ykz_kanjo_track_surface", sokf_moveable, "ykz_kanjo_track_surface", "0",                          []),
    ("ykz_kanjo_guardrails",    sokf_moveable, "ykz_kanjo_guardrails",    "0",                          []),
]


def _make_vehicle_prop(prop_id, mesh_name, body_name, hp, max_pax, seat_profile, catalog_id):
    # Omit sokf_dynamic_physics: attached via native agent_set_attached_scene_prop so vehicles
    # never explode skyward or fight the mount capsule, keeping 60fps & easy door mounting.
    flags = (
        sokf_destructible
        | sokf_show_hit_point_bar
        | sokf_moveable
        | sokf_missiles_not_attached
        | spr_use_time(1)
    )
    # Ported from Alexander_test modern vehicle driving system:
    # Sedan/Coupe -> seated car steering pose + car engine loop;
    # Van -> upright truck/van steering pose + car engine loop;
    # Truck/Pickup/Bus -> upright truck steering pose + heavy diesel APC engine loop.
    driver_anim = "anim_car_driver_left" if seat_profile == HW_SEAT_PROFILE_SEDAN else "anim_truck_apc_driver"
    drive_sound = (
        "snd_veh_apc_loop"
        if seat_profile in (HW_SEAT_PROFILE_TRUCK, HW_SEAT_PROFILE_BUS)
        else "snd_veh_car_loop"
    )
    triggers = [
        (ti_on_init_scene_prop, [
            (store_trigger_param_1, ":inst"),
            (scene_prop_set_hit_points, ":inst", hp),
            (scene_prop_set_slot, ":inst", slot_hw_veh_horse, -1),
            (scene_prop_set_slot, ":inst", slot_hw_veh_crash_timer, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_scrape_timer, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_barrier_timer, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_type, catalog_id),
            (scene_prop_set_slot, ":inst", slot_hw_veh_max_pax, max_pax),
            (scene_prop_set_slot, ":inst", slot_hw_veh_pax_1, -1),
            (scene_prop_set_slot, ":inst", slot_hw_veh_pax_2, -1),
            (scene_prop_set_slot, ":inst", slot_hw_veh_pax_3, -1),
            (scene_prop_set_slot, ":inst", slot_hw_veh_seat_profile, seat_profile),
            (scene_prop_set_slot, ":inst", slot_hw_veh_hp_max, hp),
            (scene_prop_set_slot, ":inst", slot_hw_veh_destroyed, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_collision_count, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_last_impact_dmg, 0),
            (scene_prop_set_slot, ":inst", slot_hw_veh_driver_anim, driver_anim),
            (scene_prop_set_slot, ":inst", slot_hw_veh_drive_sound, drive_sound),
            (scene_prop_set_slot, ":inst", slot_hw_veh_moving_state, HW_VEH_STATE_STOPPED),
            (scene_prop_set_slot, ":inst", slot_hw_veh_init_state, 1),
        ]),
        (ti_on_scene_prop_use, [
            (store_trigger_param_1, ":user_agent"),
            (store_trigger_param_2, ":inst"),
            (call_script, "script_hw_toggle_passenger_on_vehicle", ":user_agent", ":inst"),
        ]),
        (ti_on_scene_prop_hit, [
            (store_trigger_param_1, ":inst"),
            (prop_instance_get_position, pos49, ":inst"),
            (play_sound_at_position, "snd_metal_hit_high_armor_low_damage", pos49),
        ]),
        (ti_on_scene_prop_destroy, [
            (store_trigger_param_1, ":inst"),
            (call_script, "script_hw_on_vehicle_destroyed", ":inst"),
        ]),
    ]
    return (prop_id, flags, mesh_name, body_name, triggers)


scene_props = [
    _make_vehicle_prop(*row) for row in HIGHWAY_VEHICLE_PROPS
] + [
    ("hw_veh_props_end_marker", 0, "0", "0", []),
] + HIGHWAY_INFRA_PROPS


def modmerge(var_set):
    orig = var_set.get("scene_props")
    if orig is None:
        return
    existing = {sp[0] for sp in orig}
    for sp in scene_props:
        if sp[0] not in existing:
            orig.append(sp)
            existing.add(sp[0])
