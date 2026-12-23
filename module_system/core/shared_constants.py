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
IC_RAMP_RIGHT_CLICK_EXIT_RADIUS = 18
MOTORPOOL_MAX_PARKED_CONVOYS = 1
