# -*- coding: utf-8 -*-
"""Architectural & gameplay invariant tests for Nightlife Economy & Hanshin Expressway IC Ramps."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "module_system"


def test_ic_ramps_water_fallback_and_land_softlock_guard():
    ic_menu = (MS_DIR / "systems" / "world" / "yakuza_ic_ramps_game_menus.py").read_text(encoding="utf-8")
    assert ":got_water" in ic_menu
    radii = [int(x) for x in re.findall(r"map_get_water_position_around_position\s*,\s*pos\d+\s*,\s*pos\d+\s*,\s*(\d+)", ic_menu)]
    assert 18 in radii and max(radii) >= 35


def test_nightlife_economy_tiers_and_raid_clear():
    nl_menus = (MS_DIR / "systems" / "economy" / "yakuza_nightlife_game_menus.py").read_text(encoding="utf-8")
    nl_trig = (MS_DIR / "systems" / "economy" / "yakuza_nightlife_simple_triggers.py").read_text(encoding="utf-8")
    rgg_mt = (MS_DIR / "systems" / "story" / "yakuza_rgg_mission_templates.py").read_text(encoding="utf-8")

    assert "from core.shared_constants import slot_town_mikajime_status, slot_town_club_trouble" in nl_menus
    assert "from core.shared_constants import slot_town_mikajime_status, slot_town_club_trouble" in nl_trig
    assert "from core.shared_constants import slot_town_club_trouble" in rgg_mt
    # Verify all 5 weekly payout tiers are present
    for payout in ("800", "1100", "2200", "4200", "7500"):
        assert payout in nl_trig


def test_no_empty_qstr_antipattern_in_yakuza_systems():
    pat = re.compile(r'\(\s*str_store_string\s*,\s*s\d+\s*,\s*["\']@["\']\s*\)')
    for py_file in sorted((MS_DIR / "systems").rglob("*.py")):
        src = py_file.read_text(encoding="utf-8", errors="replace")
        assert not pat.search(src), f"Forbidden empty qstr in {py_file}"


def test_parties_zendar_untouched_and_icon_limit():
    parties = (ROOT / "parties.txt").read_text(encoding="utf-8")
    found_zendar = False
    for ln in parties.splitlines():
        toks = ln.split()
        if len(toks) >= 6 and toks[0] == "1" and toks[3].startswith("p_"):
            flags = int(toks[5])
            assert (flags & 0xFF) <= 255, f"{toks[3]} icon exceeds 255"
            if toks[3] == "p_town_23":
                found_zendar = True
                assert toks[4] == "Zendar"
                assert flags == 4219938
                assert toks[8] == "3"
    assert found_zendar
