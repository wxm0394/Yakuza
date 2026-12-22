# -*- coding: utf-8 -*-
"""Regression tests for Yakuza 5-layer build validation and modular architecture."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

from core.shared_constants import (
    AGENT_SLOT_PARTITIONS,
    FACTION_SLOT_PARTITIONS,
    PARTY_SLOT_PARTITIONS,
    TROOP_SLOT_PARTITIONS,
    YAKUZA_SYSTEM_PACKAGES,
    slot_party_hw_exit_y,
    slot_party_is_ic_ramp,
    slot_town_club_trouble,
    slot_town_mikajime_status,
)
from core.validation import run_build_validations


def test_five_layer_validation_passes_source_only():
    report = run_build_validations(MS_DIR, build_mode="source-only")
    for layer_name, result in report["layers"].items():
        assert result["status"] == "PASS", f"{layer_name} failed: {result.get('errors')}"


def test_slot_partitions_are_strictly_disjoint():
    for table in (PARTY_SLOT_PARTITIONS, AGENT_SLOT_PARTITIONS, TROOP_SLOT_PARTITIONS, FACTION_SLOT_PARTITIONS):
        ranges = sorted(table.values())
        for (lo1, hi1), (lo2, hi2) in zip(ranges, ranges[1:]):
            assert lo1 <= hi1 < lo2 <= hi2


def test_yakuza_domain_slots_in_owned_partitions():
    nl_lo, nl_hi = PARTY_SLOT_PARTITIONS["yakuza_nightlife_economy"]
    assert nl_lo <= slot_town_mikajime_status <= nl_hi
    assert nl_lo <= slot_town_club_trouble <= nl_hi

    ic_lo, ic_hi = PARTY_SLOT_PARTITIONS["yakuza_hanshin_ic_ramps"]
    assert ic_lo <= slot_party_is_ic_ramp <= ic_hi
    assert ic_lo <= slot_party_hw_exit_y <= ic_hi


def test_modmerger_resolves_domain_packages_and_legacy_fallback():
    import modmerger

    # Domain-packaged module resolves cleanly
    m = modmerger._import_mod_module("yakuza_nightlife_game_menus", {}, {}, ["modmerge"])
    assert m.__name__ == "systems.economy.yakuza_nightlife_game_menus"
    assert hasattr(m, "modmerge")

    # Top-level legacy module resolves cleanly
    g = modmerger._import_mod_module("gog_game_menus", {}, {}, ["modmerge"])
    assert g.__name__ == "gog_game_menus"

    # All 5 domain packages exist
    for pkg in YAKUZA_SYSTEM_PACKAGES:
        pkg_dir = MS_DIR / pkg.replace(".", "/")
        assert pkg_dir.is_dir() and (pkg_dir / "__init__.py").is_file()
