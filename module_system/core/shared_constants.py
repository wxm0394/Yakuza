# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) Unified Slot Partition & Constants Registry
========================================================================
Single source of truth for Party/Center Slots, Troop Slots, Agent Slots,
Faction Slots, and Osaka Domain Constants.

Validated at build time by `core/validation.py` (Layer 3) to prevent
overlapping slot allocations across Native, Diplomacy/d2026, CSTM,
Freelancer, Tournament, Nightlife Economy, Hanshin Expressway IC Ramps,
and Motorpool (VC-derived multi-vehicle fleet).
"""

# Domain packages searched by ModMerger (after top-level module_system/)
YAKUZA_SYSTEM_PACKAGES = (
    "systems.economy",
    "systems.world",
    "systems.story",
    "systems.faction",
    "systems.localization",
)

# Non-overlapping Party / Center slot partitions (inclusive [lo, hi])
PARTY_SLOT_PARTITIONS = {
    "native_and_d2026_core":         (0, 459),
    "yakuza_nightlife_economy":      (465, 469),
    "native_trade_good_productions": (500, 509),
    "yakuza_hanshin_ic_ramps":       (510, 519),
    "yakuza_motorpool_vc":           (520, 569),
}

# Non-overlapping Agent slot partitions (inclusive [lo, hi])
AGENT_SLOT_PARTITIONS = {
    "native_and_d2026_combat":       (0, 110),
    "yakuza_reserved_combat":        (111, 140),
}

# Non-overlapping Troop slot partitions (inclusive [lo, hi])
TROOP_SLOT_PARTITIONS = {
    "native_and_d2026_troops":       (0, 165),
    "yakuza_reserved_troops":        (166, 200),
}

# Non-overlapping Faction slot partitions (inclusive [lo, hi])
FACTION_SLOT_PARTITIONS = {
    "native_and_d2026_factions":     (0, 230),
    "yakuza_reserved_factions":      (231, 260),
}

# Functional prefix -> required Party/Center partition ownership (Layer 3)
PARTY_SLOT_PREFIX_OWNERSHIP = {
    "slot_town_mikajime_":   "yakuza_nightlife_economy",
    "slot_town_club_":       "yakuza_nightlife_economy",
    "slot_center_osaka_":    "yakuza_hanshin_ic_ramps",
    "slot_party_is_ic_ramp": "yakuza_hanshin_ic_ramps",
    "slot_party_hw_":        "yakuza_hanshin_ic_ramps",
    "slot_party_veh_":       "yakuza_motorpool_vc",
    "slot_town_garage_":     "yakuza_motorpool_vc",
}

# ---------------------------------------------------------------------------
# Nightlife & Real Estate Economy Slots (partition: 465..469)
# ---------------------------------------------------------------------------
slot_town_mikajime_status = 465  # 0=none, 1..5=tier (800/1100/2200/4200/7500 yen/wk)
slot_town_club_trouble    = 466  # 0=peaceful, 1=under rival raid (pauses payout)

# ---------------------------------------------------------------------------
# Hanshin Expressway IC Ramp Topology Slots (partition: 510..519)
# (Mirrored in module_constants.py for legacy/d2026 visibility)
# ---------------------------------------------------------------------------
slot_center_osaka_region  = 510  # 1..6 Osaka metro regions
slot_party_is_ic_ramp     = 511  # 1 if village is an expressway IC ramp
slot_party_hw_state       = 512  # 0=normal, 1=approaching, 2=on_highway
slot_party_hw_final_dest  = 513
slot_party_hw_dest_ramp   = 514
slot_party_hw_orig_icon   = 515
slot_party_hw_timer       = 516
slot_party_hw_orig_ramp   = 517
slot_party_hw_exit_x      = 518
slot_party_hw_exit_y      = 519

# ---------------------------------------------------------------------------
# Hanshin Expressway Multi-Vehicle Motorpool Slots (partition: 520..569)
# ---------------------------------------------------------------------------
slot_party_veh_on_highway   = 520  # 1 when driving on Hanshin Expressway
slot_party_veh_port_link    = 521  # linked IC ramp/port party
slot_town_garage_order_type = 522  # custom vehicle build order type (0=none)
slot_town_garage_order_spec = 523  # custom build trim/spec (0=used, 1=stock, 2=tuned)
slot_town_garage_order_days = 524  # remaining build days

slot_party_veh_1_type       = 525
slot_party_veh_2_type       = 526
slot_party_veh_3_type       = 527
slot_party_veh_4_type       = 528
slot_party_veh_5_type       = 529
slot_party_veh_6_type       = 530
slot_party_veh_7_type       = 531

slot_party_veh_1_cond       = 532  # condition 0..100
slot_party_veh_2_cond       = 533
slot_party_veh_3_cond       = 534
slot_party_veh_4_cond       = 535
slot_party_veh_5_cond       = 536
slot_party_veh_6_cond       = 537
slot_party_veh_7_cond       = 538

slot_party_veh_1_spec       = 539  # 0=used, 1=stock, 2=tuned
slot_party_veh_2_spec       = 540
slot_party_veh_3_spec       = 541
slot_party_veh_4_spec       = 542
slot_party_veh_5_spec       = 543
slot_party_veh_6_spec       = 544
slot_party_veh_7_spec       = 545

slot_party_veh_1_name       = 546  # optional string index
slot_party_veh_2_name       = 547
slot_party_veh_3_name       = 548
slot_party_veh_4_name       = 549
slot_party_veh_5_name       = 550
slot_party_veh_6_name       = 551
slot_party_veh_7_name       = 552

slot_party_veh_ai_state_bak = 553
slot_party_veh_ai_obj_bak   = 554
slot_party_veh_ai_bhvr_bak  = 555
slot_party_veh_ai_ramp_bak  = 556

# Town Dealership Dynamic Stock Slots (VC slots 8..10 equivalent, partition 520..569)
slot_town_garage_stock_1_type       = 557
slot_town_garage_stock_2_type       = 558
slot_town_garage_stock_3_type       = 559
slot_town_garage_stock_1_cond       = 560
slot_town_garage_stock_2_cond       = 561
slot_town_garage_stock_3_cond       = 562
slot_town_garage_stock_1_spec       = 563
slot_town_garage_stock_2_spec       = 564
slot_town_garage_stock_3_spec       = 565
slot_town_garage_stock_1_name       = 566
slot_town_garage_stock_2_name       = 567
slot_town_garage_stock_3_name       = 568
slot_town_garage_stock_last_refresh = 569

GARAGE_STOCK_SLOTS       = 3
GARAGE_STOCK_OFFSET_COND = 3
GARAGE_STOCK_OFFSET_SPEC = 6
GARAGE_STOCK_OFFSET_NAME = 9

MOTORPOOL_MAX_VEHICLES = 7
VEH_TYPE_OFFSET_COND   = 7   # slot_party_veh_1_cond - slot_party_veh_1_type
VEH_TYPE_OFFSET_SPEC   = 14  # slot_party_veh_1_spec - slot_party_veh_1_type
VEH_TYPE_OFFSET_NAME   = 21  # slot_party_veh_1_name - slot_party_veh_1_type

# 1993 Osaka Vehicle Classes (1..4 preserve legacy buy_ship & sea scene IDs)
VEH_TYPE_SEDAN       = 1  # Kei / Compact Sedan (cap 12, speed 115%, 5,000 yen, icon_longboat)
VEH_TYPE_COUPE       = 2  # Tuned Street Coupe / Century (cap 20, speed 135%, 7,000 yen, icon_galley)
VEH_TYPE_TRUCK       = 3  # Armored Heavy Truck (cap 55, speed 90%, 10,000 yen, icon_carrack)
VEH_TYPE_VAN         = 4  # Gang HiAce Van (cap 35, speed 110%, 8,000 yen, icon_dhow)
VEH_TYPE_ARMORED_VAN = 5  # Reinforced Armored Van (cap 45, speed 95%, 14,000 yen, icon_dhow)
VEH_TYPE_BUS         = 6  # Clan Charter Bus (cap 80, speed 85%, 22,000 yen, icon_carrack)

# Vehicle Trim / Spec Grades (VC Ash / Pine / Oak equivalent)
VEH_SPEC_USED  = 0
VEH_SPEC_STOCK = 1
VEH_SPEC_TUNED = 2

# Vehicle Chassis / Package Flags (encoded in tens digit of spec/props, VC tarred hull equiv)
VEH_PKG_STANDARD   = 0
VEH_PKG_REINFORCED = 1

# Custom Build Order Durations in Game Days (VC shipyard build time equiv)
VEH_BUILD_DAYS_SEDAN       = 2
VEH_BUILD_DAYS_COUPE       = 3
VEH_BUILD_DAYS_TRUCK       = 5
VEH_BUILD_DAYS_VAN         = 3
VEH_BUILD_DAYS_ARMORED_VAN = 5
VEH_BUILD_DAYS_BUS         = 7

# Architectural invariants enforced by core/validation.py Layer 4
MAX_MAP_ICON_ID = 255
PROTECTED_ZENDAR_PARTY_ID = "p_town_23"
REQUIRED_TOWN_PASSAGES = tuple(range(9))  # mnu_town passage indices 0..8
REQUIRED_TOWN_PASSAGE_IDS = (
    "mno_castle_castle",
    "mno_join_tournament",
    "mno_town_castle",
    "mno_town_center",
    "mno_town_tavern",
    "mno_town_merchant",
    "mno_town_arena",
    "mno_town_dungeon",
    "mno_castle_inspect",
)
IC_RAMP_MIN_FALLBACK_WATER_RADIUS = 35

# Phase 2: Right-click IC Ramp exit & single roadside parked convoy constants
cmenu_osaka_exit_expressway = 20
IC_RAMP_RIGHT_CLICK_EXIT_RADIUS = 10
MOTORPOOL_MAX_PARKED_CONVOYS = 1

# ---------------------------------------------------------------------------
# Highway Tactical Chase & Collision Physics Slots
# ---------------------------------------------------------------------------
# Agent slots (inside yakuza_reserved_combat partition: 111..140)
slot_agent_hw_veh_inst     = 111  # bound vehicle scene prop instance (-1 if none)
slot_agent_hw_pax_of       = 112  # passenger's parent vehicle prop instance (-1 if on foot)
slot_agent_hw_seat_no      = 113  # passenger seat index (1..3)
slot_agent_hw_boost_until  = 114  # turbo/sprint deadline (mission seconds)
slot_agent_hw_hit_cd       = 115  # bumper impact cooldown (mission ms)
slot_agent_hw_waypoint     = 116  # current Kanjo Loop waypoint index (0..31 -> EP 10..41)
slot_agent_hw_laps         = 117  # completed laps counter on Kanjo Loop
slot_agent_hw_stop_flee         = 118  # frames remaining before stopping forced-dismount horse flee
slot_agent_hw_scrape_slow_until = 119  # guardrail scrape speed penalty deadline (mission ms)

# Gore & Decapitation Combat Slots (inside yakuza_reserved_combat partition: 111..140)
slot_agent_gore_decapitated     = 120  # 1 once decapitated (prevents duplicate flying heads)
slot_agent_gore_bleed_ticks     = 121  # remaining 0.25s arterial neck blood jet pulses

# Firearms Full-Auto / Burst & Recoil Camera Slots (inside yakuza_reserved_combat: 111..140)
slot_agent_firearm_next_shot_ms = 122  # next eligible autofire timestamp (mission ms)
slot_agent_firearm_burst_left   = 123  # remaining extra rounds in a 3-round burst

# Item slots for unified firearm profiles (range 90..96, collision-free above native 0..84)
slot_item_firearm_mode          = 90   # 0=single, 1=full_auto, 2=burst_3
slot_item_firearm_rpm_ms        = 91   # ms between consecutive automatic/burst rounds
slot_item_firearm_recoil_pitch  = 92   # per-shot camera pitch kick (deg * 100)
slot_item_firearm_shake         = 93   # per-shot camera shake amplitude
slot_item_firearm_class         = 94   # firearm visual/ballistic profile class id (1..11)
slot_item_firearm_sound         = 95   # gunshot sound_id used during autofire rounds
slot_item_firearm_spread        = 96   # autofire dispersion (deg * 100)

FIREARM_MODE_SINGLE    = 0
FIREARM_MODE_FULL_AUTO = 1
FIREARM_MODE_BURST_3   = 2

FIREARM_CLASS_PISTOL            = 1
FIREARM_CLASS_REVOLVER          = 2
FIREARM_CLASS_SMG               = 3
FIREARM_CLASS_RIFLE             = 4
FIREARM_CLASS_SHOTGUN_PUMP      = 5
FIREARM_CLASS_SHOTGUN_DB        = 6
FIREARM_CLASS_SNIPER            = 7
FIREARM_CLASS_SUPPRESSED_PISTOL = 8
FIREARM_CLASS_SUPPRESSED_SMG    = 9
FIREARM_CLASS_NAILGUN           = 10
FIREARM_CLASS_BLACKPOWDER       = 11
slot_agent_gore_decapitated    = 120  # 1 if agent has already been decapitated (prevents re-trigger)
slot_agent_gore_bleed_ticks    = 121  # remaining arterial spray pulses after decapitation

KANJO_WP_EP_BEGIN = 10
KANJO_WP_COUNT    = 32

# Scene prop slots (collision-free range 70..87 for highway vehicle props)
slot_hw_veh_horse            = 70  # bound engine horse agent
slot_hw_veh_crash_timer      = 71  # last vehicle-to-vehicle crash second
slot_hw_veh_type             = 72  # tactical vehicle catalog id (1..12)
slot_hw_veh_max_pax          = 73  # max gunner seats (1..3)
slot_hw_veh_pax_1            = 74
slot_hw_veh_pax_2            = 75
slot_hw_veh_pax_3            = 76
slot_hw_veh_seat_profile     = 77  # 0=sedan/coupe, 1=van, 2=truck/pickup, 3=bus
slot_hw_veh_hp_max           = 78
slot_hw_veh_destroyed        = 79  # 0=operational, 1=wrecked
slot_hw_veh_collision_count  = 80  # physics test telemetry: collision counter
slot_hw_veh_last_impact_dmg  = 81  # physics test telemetry: last impact hull dmg
slot_hw_veh_driver_anim      = 82  # seated driver animation (anim_car_driver_left / anim_truck_apc_driver)
slot_hw_veh_drive_sound      = 83  # looping engine sound (snd_veh_car_loop / snd_veh_apc_loop)
slot_hw_veh_moving_state     = 84  # 0=stopped, 1=forward, 2=backward, 3=disabled
slot_hw_veh_init_state       = 85  # 0=uninit, 1=waiting_driver, 2=driver_seated
slot_hw_veh_scrape_timer     = 86  # last Kanjo guardrail scrape second (isolated from crash timer)
slot_hw_veh_barrier_timer    = 87  # next allowed barrier collision timestamp (mission ms)

HW_VEH_STATE_STOPPED  = 0
HW_VEH_STATE_FORWARD  = 1
HW_VEH_STATE_BACKWARD = 2
HW_VEH_STATE_DISABLED = 3

HW_SEAT_PROFILE_SEDAN = 0
HW_SEAT_PROFILE_VAN   = 1
HW_SEAT_PROFILE_TRUCK = 2
HW_SEAT_PROFILE_BUS   = 3

HW_CAM_MODE_NATIVE  = 0  # Native Warband mounted camera
HW_CAM_MODE_CHASE   = 1  # GTA / Racing angled rear chase camera
HW_CAM_MODE_COCKPIT = 2  # Cabin driver (RHD) / co-driver passenger cockpit camera
