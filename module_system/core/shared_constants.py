# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) Unified Slot Partition & Constants Registry
========================================================================
Single source of truth for Party/Center Slots, Troop Slots, Agent Slots,
Faction Slots, and Osaka Domain Constants.

Validated at build time by `core/validation.py` (Layer 3) to prevent
overlapping slot allocations across Native, Diplomacy/d2026, CSTM,
Freelancer, Tournament, Nightlife Economy, and Hanshin Expressway IC Ramps.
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
