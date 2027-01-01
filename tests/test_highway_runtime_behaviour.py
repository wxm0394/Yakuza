# -*- coding: utf-8 -*-
"""Batch 1 runtime behavior tests for highway collision, speed timers, RHD seats & camera.

Executes the real Warband op lists in `systems.world.yakuza_highway_battle_scripts`
via `tests/highway_vm.py` so regressions in slot isolation, destroyed-wreck filtering,
barrier cooldowns, RHD seat/camera alignment, and camera mode gating are caught directly.
"""
import pathlib
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
MS_DIR = ROOT / "module_system"
for _p in (str(TESTS_DIR), str(MS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from core import shared_constants as sc  # noqa: E402
from highway_vm import HighwayVM, HighwayWorld  # noqa: E402


def _spawn_vehicle(
    world: HighwayWorld,
    kind_name: str,
    *,
    x: float,
    y: float,
    seat_profile: int = sc.HW_SEAT_PROFILE_SEDAN,
    speed=(0.0, 0.0, 0.0),
    destroyed: int = 0,
    is_player_driver: bool = False,
    team: int = 0,
):
    horse = world.add_agent(is_human=False, team=team, x=x, y=y, speed=speed)
    driver = world.add_agent(is_human=True, is_player=is_player_driver, team=team, x=x, y=y)
    driver.horse = horse.agent_id
    horse.rider = driver.agent_id
    prop = world.add_prop(
        kind_name,
        x=x,
        y=y,
        hp=1050,
        slots={
            sc.slot_hw_veh_horse: horse.agent_id,
            sc.slot_hw_veh_crash_timer: 0,
            sc.slot_hw_veh_scrape_timer: 0,
            sc.slot_hw_veh_barrier_timer: 0,
            sc.slot_hw_veh_destroyed: destroyed,
            sc.slot_hw_veh_collision_count: 0,
            sc.slot_hw_veh_last_impact_dmg: 0,
            sc.slot_hw_veh_seat_profile: seat_profile,
            sc.slot_hw_veh_max_pax: 3,
            sc.slot_hw_veh_pax_1: -1,
            sc.slot_hw_veh_pax_2: -1,
            sc.slot_hw_veh_pax_3: -1,
            sc.slot_hw_veh_driver_anim: "anim_car_driver_left",
            sc.slot_hw_veh_drive_sound: "snd_veh_car_loop",
            sc.slot_hw_veh_moving_state: sc.HW_VEH_STATE_STOPPED,
            sc.slot_hw_veh_init_state: 2,
        },
    )
    horse.slots[sc.slot_agent_hw_veh_inst] = prop.inst_id
    return prop, horse, driver


def test_guardrail_scrape_does_not_suppress_vehicle_vs_vehicle_collision():
    """P0: Guardrail scraping uses slot_hw_veh_scrape_timer and must not block car crashes."""
    w = HighwayWorld()
    w.set_time(10, 10000)
    w.g["$g_osaka_hw_is_kanjo_loop"] = 1

    # Car A breaches South Straight outer guardrail (Y=85m < 99.5m away from Y=210m -> Y=89.5m)
    prop_a, horse_a, _ = _spawn_vehicle(
        w, "spr_hw_veh_cressida_x80", x=420.0, y=85.0, speed=(0.0, 5.0, 0.0), is_player_driver=True
    )
    # Car B sits right beside the clamped outer lane (Y=89.5m), within 3.2m sedan collision radius
    prop_b, _, _ = _spawn_vehicle(
        w, "spr_hw_veh_silvia_s13", x=421.5, y=89.5, speed=(0.0, 0.0, 0.0)
    )
    w.g["$g_osaka_hw_player_veh_inst"] = prop_a.inst_id

    vm = HighwayVM(w)
    vm.call("hw_enforce_kanjo_guardrails", prop_a.inst_id, horse_a.agent_id, 10)

    # Clamped cleanly to outer lane Y = 420 - 210 - 120.5 = 89.5m
    assert abs(horse_a.pos.y - 89.5) < 0.02
    assert prop_a.slots[sc.slot_hw_veh_scrape_timer] == 10
    assert prop_a.slots[sc.slot_hw_veh_crash_timer] == 0, "Guardrail scrape polluted crash_timer!"

    # Sync prop_a pose to clamped horse and immediately run collision tick at the same second
    prop_a.pos = horse_a.pos.clone()
    vm.call("hw_tick_collision_physics")

    assert prop_a.slots[sc.slot_hw_veh_crash_timer] == 10
    assert prop_a.slots[sc.slot_hw_veh_collision_count] == 1
    assert len(prop_a.damage_log) == 1 and prop_a.damage_log[0][1] > 0
    assert len(prop_b.damage_log) == 1 and prop_b.damage_log[0][1] > 0


def test_scrape_slow_and_turbo_boost_are_decoupled_and_restore_to_100():
    """Guardrail 70% slow and Shift 135% boost use independent timers and always restore to 100%."""
    w = HighwayWorld()
    w.set_time(10, 10000)
    prop_a, horse_a, _ = _spawn_vehicle(
        w, "spr_hw_veh_skyline_r32", x=420.0, y=85.0, speed=(0.0, 5.0, 0.0), is_player_driver=True
    )
    vm = HighwayVM(w)

    # 1. Scrape without boost -> 70%, then expire after 500ms -> back to 100%
    vm.call("hw_enforce_kanjo_guardrails", prop_a.inst_id, horse_a.agent_id, 10)
    assert horse_a.speed_factor == 70
    assert horse_a.slots[sc.slot_agent_hw_scrape_slow_until] == 10500

    w.set_time(10, 10500)
    vm.call("hw_refresh_vehicle_speed", horse_a.agent_id)
    assert horse_a.speed_factor == 100
    assert horse_a.slots[sc.slot_agent_hw_scrape_slow_until] == 0

    # 2. Activate Shift boost at t=20s (expires at t=24s, cooldown ends at t=32s)
    w.set_time(20, 20000)
    horse_a.slots[sc.slot_agent_hw_boost_until] = 24
    vm.call("hw_refresh_vehicle_speed", horse_a.agent_id)
    assert horse_a.speed_factor == 135

    # Scrape during boost -> multiplicative 94% (135 * 70 // 100) without clobbering boost_until
    w.set_time(21, 21000)
    horse_a.pos.y = 85.0
    vm.call("hw_enforce_kanjo_guardrails", prop_a.inst_id, horse_a.agent_id, 21)
    assert horse_a.speed_factor == 94
    assert horse_a.slots[sc.slot_agent_hw_boost_until] == 24

    # Scrape expires at 21.5s while boost is still active -> cleanly returns to 135%
    w.set_time(21, 21500)
    vm.call("hw_refresh_vehicle_speed", horse_a.agent_id)
    assert horse_a.speed_factor == 135
    assert horse_a.slots[sc.slot_agent_hw_scrape_slow_until] == 0

    # Boost expires at 24s -> returns to 100%, keeping boost_until=24 for 8s cooldown
    w.set_time(24, 24000)
    vm.call("hw_refresh_vehicle_speed", horse_a.agent_id)
    assert horse_a.speed_factor == 100
    assert horse_a.slots[sc.slot_agent_hw_boost_until] == 24

    # Cooldown completes at 32s -> clears boost_until to 0
    w.set_time(32, 32000)
    vm.call("hw_refresh_vehicle_speed", horse_a.agent_id)
    assert horse_a.speed_factor == 100
    assert horse_a.slots[sc.slot_agent_hw_boost_until] == 0


def test_vehicle_collision_inner_loop_skips_destroyed_wrecks():
    """P0: Destroyed vehicle hulks (slot_hw_veh_destroyed == 1) must be ignored in collision scans."""
    w = HighwayWorld()
    w.set_time(15, 15000)
    prop_live, _, _ = _spawn_vehicle(
        w, "spr_hw_veh_cressida_x80", x=420.0, y=100.0, speed=(0.0, 6.0, 0.0), is_player_driver=True
    )
    prop_wreck, _, _ = _spawn_vehicle(
        w, "spr_hw_veh_silvia_s13", x=420.5, y=100.0, speed=(0.0, 0.0, 0.0), destroyed=1
    )

    vm = HighwayVM(w)
    vm.call("hw_tick_collision_physics")

    assert prop_live.damage_log == []
    assert prop_wreck.damage_log == []
    assert prop_live.slots[sc.slot_hw_veh_collision_count] == 0
    assert not any(snd == "snd_veh_crash" for snd, _ in w.sounds)


def test_barrier_collision_enforces_500ms_cooldown():
    """P1: Staying within 260 cm of a barrier must not deal damage every 0.10 s tick."""
    w = HighwayWorld()
    prop_car, _, _ = _spawn_vehicle(
        w, "spr_hw_veh_hiace_1996", x=420.0, y=100.0, speed=(0.0, 4.0, 0.0), is_player_driver=True
    )
    barrier = w.add_prop("spr_ykz_hw_steel_barrier", x=420.0, y=101.5, hp=400)
    vm = HighwayVM(w)

    # Tick every 100ms from 1000ms to 1500ms: only 1000ms and 1500ms may register impacts
    for t_ms in (1000, 1100, 1200, 1300, 1400, 1500):
        w.set_time(t_ms // 1000, t_ms)
        vm.call("hw_tick_collision_physics")

    assert len(barrier.damage_log) == 2
    assert len(prop_car.damage_log) == 2
    assert prop_car.slots[sc.slot_hw_veh_barrier_timer] == 2000


def test_rhd_seat1_alignment_and_truck_bed_gunner_cockpit_camera():
    """P1: Sedan/Van/Bus seat 1 aligns with left (-X) RHD co-driver; Truck seat 1 uses bed gunner view."""
    vm_base = HighwayVM(HighwayWorld())

    # 1. Sedan / Van / Bus: seat 1 physical offset AND cockpit camera are both left (-X)
    for prof in (sc.HW_SEAT_PROFILE_SEDAN, sc.HW_SEAT_PROFILE_VAN, sc.HW_SEAT_PROFILE_BUS):
        w = HighwayWorld()
        prop, horse, _ = _spawn_vehicle(w, "spr_hw_veh_cressida_x80", x=0.0, y=0.0, seat_profile=prof)
        pax = w.add_agent(is_human=True, is_player=True, x=0.0, y=0.0)
        pax.slots[sc.slot_agent_hw_pax_of] = prop.inst_id
        pax.slots[sc.slot_agent_hw_seat_no] = 1
        w.g["$g_osaka_hw_player_horse"] = horse.agent_id
        w.g["$g_osaka_hw_player_veh_inst"] = prop.inst_id
        w.g["$g_osaka_hw_cam_mode"] = sc.HW_CAM_MODE_COCKPIT
        w.g["$g_osaka_hw_cam_active"] = 0

        vm = HighwayVM(w)
        vm.call("hw_get_seat_offset", prof, 1)
        seat_x = w.regs[1]
        assert seat_x < 0, f"Profile {prof} seat 1 must be on left (-X), got {seat_x}"

        vm.call("hw_update_vehicle_camera")
        cam = w.cam_positions[-1]
        assert cam.x < 0.0, f"Profile {prof} seat 1 cockpit cam must be left (-X), got {cam.x}"

    # 2. Truck: seat 1 stays right-front truck-bed gunner (+85, -70, +125) and cockpit uses seat_offset + 95cm
    w_trk = HighwayWorld(ground_z=0.0)
    prop_t, horse_t, _ = _spawn_vehicle(
        w_trk, "spr_hw_veh_cargo_truck", x=0.0, y=0.0, seat_profile=sc.HW_SEAT_PROFILE_TRUCK
    )
    pax_t = w_trk.add_agent(is_human=True, is_player=True, x=0.0, y=0.0)
    pax_t.slots[sc.slot_agent_hw_pax_of] = prop_t.inst_id
    pax_t.slots[sc.slot_agent_hw_seat_no] = 1
    w_trk.g["$g_osaka_hw_player_horse"] = horse_t.agent_id
    w_trk.g["$g_osaka_hw_player_veh_inst"] = prop_t.inst_id
    w_trk.g["$g_osaka_hw_cam_mode"] = sc.HW_CAM_MODE_COCKPIT
    w_trk.g["$g_osaka_hw_cam_active"] = 0

    vm_trk = HighwayVM(w_trk)
    vm_trk.call("hw_get_seat_offset", sc.HW_SEAT_PROFILE_TRUCK, 1)
    assert (w_trk.regs[1], w_trk.regs[2], w_trk.regs[3]) == (85, -70, 125)
    vm_trk.call("hw_update_vehicle_camera")
    cam_t = w_trk.cam_positions[-1]
    assert abs(cam_t.x - 0.85) < 1e-4
    assert abs(cam_t.y - (-0.70)) < 1e-4
    assert abs(cam_t.z - 2.20) < 1e-4

    # 3. Invalid seat_no (0 or 99) does not silently fall through to seat 3
    for bad_seat in (0, 99):
        vm_base.call("hw_get_seat_offset", sc.HW_SEAT_PROFILE_SEDAN, bad_seat)
        assert (vm_base.w.regs[1], vm_base.w.regs[2], vm_base.w.regs[3]) == (0, -20, 55)


def test_camera_mode_gated_once_and_passenger_dismount_restores_immediately():
    """P1: mission_cam_set_mode(1) fires once on activation; passenger exit restores same frame & keeps mode."""
    w = HighwayWorld()
    prop, horse, _ = _spawn_vehicle(w, "spr_hw_veh_cressida_x80", x=420.0, y=100.0)
    pax = w.add_agent(is_human=True, is_player=True, x=420.0, y=100.0)
    pax.slots[sc.slot_agent_hw_pax_of] = prop.inst_id
    pax.slots[sc.slot_agent_hw_seat_no] = 1
    prop.slots[sc.slot_hw_veh_pax_1] = pax.agent_id
    w.g["$g_osaka_hw_player_horse"] = horse.agent_id
    w.g["$g_osaka_hw_player_veh_inst"] = prop.inst_id
    w.g["$g_osaka_hw_cam_mode"] = sc.HW_CAM_MODE_CHASE
    w.g["$g_osaka_hw_cam_active"] = 0

    vm = HighwayVM(w)
    for _ in range(5):
        vm.call("hw_update_vehicle_camera")

    assert w.cam_mode_calls == [1], f"Expected single mode-1 activation, got {w.cam_mode_calls}"
    assert len(w.cam_positions) == 5
    assert w.g["$g_osaka_hw_cam_active"] == 1

    # Disembark passenger -> camera restores immediately in the same call while preserving preferred cam_mode
    vm.call("hw_disembark_passenger", pax.agent_id)
    assert w.cam_mode_calls == [1, 0]
    assert w.g["$g_osaka_hw_cam_active"] == 0
    assert w.g["$g_osaka_hw_player_horse"] == -1
    assert w.g["$g_osaka_hw_player_veh_inst"] == -1
    assert w.g["$g_osaka_hw_cam_mode"] == sc.HW_CAM_MODE_CHASE


def test_kanjo_guardrail_sdf_clamps_outer_inner_and_central_exclusion():
    """Verify O(1) SDF clamps straightaway, corner arc, and dist==0 central exclusion cleanly."""
    w = HighwayWorld()
    w.set_time(20, 20000)
    prop, horse, _ = _spawn_vehicle(w, "spr_hw_veh_skyline_r32", x=420.0, y=420.0)
    vm = HighwayVM(w)

    # 1. Central exclusion zone (420, 420) -> pushed to inner East lane X = 729.5m
    vm.call("hw_enforce_kanjo_guardrails", prop.inst_id, horse.agent_id, 20)
    assert abs(horse.pos.x - 729.5) < 0.02

    # 2. Inner straightaway breach (X=420, Y=115m -> dist=95m < 99.5m) -> pushed to Y=110.5m
    horse.pos.x, horse.pos.y = 420.0, 115.0
    vm.call("hw_enforce_kanjo_guardrails", prop.inst_id, horse.agent_id, 21)
    assert abs(horse.pos.y - 110.5) < 0.02

    # 3. SW corner arc outer breach (center (210, 210), point (110, 110) -> dist=141.42m > 120.5m)
    horse.pos.x, horse.pos.y = 110.0, 110.0
    vm.call("hw_enforce_kanjo_guardrails", prop.inst_id, horse.agent_id, 22)
    dx = horse.pos.x - 210.0
    dy = horse.pos.y - 210.0
    assert abs((dx * dx + dy * dy) ** 0.5 - 120.5) < 0.1
    assert prop.slots[sc.slot_hw_veh_crash_timer] == 0


def test_chase_camera_clamps_inside_kanjo_corridor_and_above_ground():
    """P2: CHASE camera is radially clamped to [100.0m, 120.0m] on Kanjo Loop and >= ground_z + 1.2m."""
    w = HighwayWorld(ground_z=1.8)
    w.g["$g_osaka_hw_is_kanjo_loop"] = 1
    w.g["$g_osaka_hw_cam_mode"] = sc.HW_CAM_MODE_CHASE
    w.g["$g_osaka_hw_cam_active"] = 0

    # Bus near outer South Straight lane (Y=91m): raw -11.2m chase cam would poke out to Y=79.8m
    prop, horse, _ = _spawn_vehicle(
        w,
        "spr_hw_veh_osaka_bus",
        x=420.0,
        y=91.0,
        seat_profile=sc.HW_SEAT_PROFILE_BUS,
        is_player_driver=True,
    )
    w.g["$g_osaka_hw_player_horse"] = horse.agent_id
    w.g["$g_osaka_hw_player_veh_inst"] = prop.inst_id

    vm = HighwayVM(w)
    vm.call("hw_update_vehicle_camera")
    cam = w.cam_positions[-1]
    # Radially clamped to outer corridor edge Y = 420 - 210 - 120 = 90.0m (inside 87.85m outer guardrail)
    assert abs(cam.y - 90.0) < 0.02, f"CHASE camera poked outside Kanjo corridor: y={cam.y}"
    assert cam.z >= w.ground_z + 1.2 - 1e-4
    assert cam.rx == -13

    # Low-Z floor protection: even if vehicle Z dips far below terrain, camera stays >= ground_z + 1.2m
    horse.pos.z = -5.0
    vm.call("hw_update_vehicle_camera")
    cam_low = w.cam_positions[-1]
    assert abs(cam_low.z - (w.ground_z + 1.2)) < 0.02

    # Proving Ground ($g_osaka_hw_is_kanjo_loop == 0): Kanjo SDF clamp does NOT alter XY
    w.g["$g_osaka_hw_is_kanjo_loop"] = 0
    horse.pos.z = 1.8
    vm.call("hw_update_vehicle_camera")
    cam_pg = w.cam_positions[-1]
    assert abs(cam_pg.y - (91.0 - 11.2)) < 0.02


def test_vehicle_push_apart_stays_inside_kanjo_guardrails():
    """P2: Vehicle-vs-vehicle push_apart against a wall re-clamps inside [99.5m, 120.5m] same tick."""
    w = HighwayWorld(ground_z=1.8)
    w.set_time(15, 15000)
    w.g["$g_osaka_hw_is_kanjo_loop"] = 1

    # Car A sits right beside outer South guardrail (Y=89.6m); Car B sits 1.4m north (Y=91.0m)
    # push_apart pushes Car A southward by -0.95m (to 88.65m), which must immediately clamp to 89.5m
    prop_a, horse_a, _ = _spawn_vehicle(
        w, "spr_hw_veh_cressida_x80", x=420.0, y=89.6, speed=(0.0, 5.0, 0.0), is_player_driver=True
    )
    prop_b, _, _ = _spawn_vehicle(
        w, "spr_hw_veh_silvia_s13", x=420.0, y=91.0, speed=(0.0, 0.0, 0.0)
    )
    vm = HighwayVM(w)
    vm.call("hw_tick_collision_physics")

    assert len(prop_a.damage_log) == 1 and len(prop_b.damage_log) == 1
    assert abs(horse_a.pos.y - 89.5) < 0.02, f"push_apart poked Car A through guardrail: y={horse_a.pos.y}"
