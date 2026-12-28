# -*- coding: utf-8 -*-
"""Regression tests for the 6 motorpool runtime bug fixes (4 P0/High + 2 Medium)."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "module_system"
TESTS_DIR = ROOT / "tests"
for p in (str(MS_DIR), str(TESTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_game_menus as mp_menus  # noqa: E402
from systems.world import yakuza_motorpool_scripts as mp_scripts  # noqa: E402
import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import module_constants as mc  # noqa: E402

from test_motorpool_vc_stage1_behaviour import Stage1World, Stage1VM  # noqa: E402
from test_motorpool_vc_stage2_behaviour import Stage2VM  # noqa: E402


def test_bugfix1_speed_multiplier_only_applies_on_expressway_and_allows_slowdown():
    """High-1: Walking on land must NOT get highway speed bonus, and slow/damaged convoys must slow down."""
    src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8")
    idx = src.index('("game_get_party_speed_multiplier",')
    body = src[idx : idx + 1600]
    assert '(party_get_current_terrain, ":cur_terrain", ":party_no")' in body
    assert '(eq, ":cur_terrain", rt_water)' in body
    assert '(eq, "$g_player_icon_state", pis_ship)' in body
    assert '(gt, reg1, 0)' in body
    assert '(val_mul, ":speed_multiplier", reg1)' in body
    assert '(val_div, ":speed_multiplier", 100)' in body


def test_bugfix2_highway_camp_preserves_reg1_vehicle_count():
    """High-2: mnu_osaka_highway_camp must compute speed before summary so reg1 stays vehicle_count."""
    by_id = {m[0]: m for m in mp_menus.game_menus}
    camp_pre = by_id["osaka_highway_camp"][4]
    call_order = [
        t[1] for t in camp_pre if isinstance(t, tuple) and t[0] == op.call_script
    ]
    assert call_order.index("script_osaka_get_convoy_speed_bonus") < call_order.index(
        "script_osaka_garage_format_summary"
    )


def test_bugfix3_fleet_report_isolates_title_regs_from_option_conditions():
    """High-3: mnu_osaka_fleet_report copies reg0..reg7 to reg20..reg27 so hub options cannot clobber title."""
    by_id = {m[0]: m for m in mp_menus.game_menus}
    title = by_id["osaka_fleet_report"][2]
    pre_ops = by_id["osaka_fleet_report"][4]
    for r in range(20, 28):
        assert f"{{reg{r}}}" in title
    assigned_targets = {t[1] for t in pre_ops if isinstance(t, tuple) and t[0] == op.assign}
    for r in (hc.reg20, hc.reg21, hc.reg22, hc.reg23, hc.reg24, hc.reg25, hc.reg26, hc.reg27):
        assert r in assigned_targets


def test_bugfix4_legacy_disembark_and_port_encounter_preserve_single_parked_convoy():
    """High-4: camp_disembark/mnu_disembark delegate to osaka_park_convoy_at_pos; port encounter guards capacity & non-empty parked convoy."""
    menus_src = (MS_DIR / "module_game_menus.py").read_text(encoding="utf-8")
    cd_idx = menus_src.index('("camp_disembark",')
    cd_body = menus_src[cd_idx : cd_idx + 900]
    assert 'script_osaka_park_convoy_at_pos' in cd_body
    assert '(assign, "$g_main_ship_party", -1)' not in cd_body

    md_idx = menus_src.index('("disembark_yes",')
    md_body = menus_src[md_idx : md_idx + 700]
    assert 'script_osaka_park_convoy_at_pos' in md_body
    assert '(assign, "$g_main_ship_party", -1)' not in md_body

    scripts_src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8")
    port_idx = scripts_src.index('(is_between, "$g_encountered_party", "p_port_1", "p_ports_end")')
    port_body = scripts_src[port_idx : port_idx + 2200]
    assert 'script_cf_osaka_crew_fit_in_vehicles' in port_body
    assert 'script_osaka_sync_followers_on_highway_transition", 0' in port_body
    assert 'script_osaka_sync_followers_on_highway_transition", 1' in port_body
    assert 'script_osaka_sync_flagship_cache", "$g_main_ship_party"' in port_body
    assert '(eq, reg1, 0)' in port_body


def test_bugfix5_setup_random_scene_handles_vehicle_types_5_and_6():
    """Med-5: script_setup_random_scene maps vehicle types 5 (Armored Van) & 6 (Bus) and initializes $g_player_attacker."""
    scripts_src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8")
    idx = scripts_src.index('Our convoy: {reg0}, enemy convoy: {reg1}')
    body = scripts_src[idx : idx + 1500]
    assert '(eq, ":ship_type", 5)' in body
    assert '(eq, ":ship_type", 6)' in body
    assert '(eq, ":enemy_ship_type", 5)' in body
    assert '(eq, ":enemy_ship_type", 6)' in body
    assert '(assign, "$g_player_attacker", 1)' in body


def test_bugfix6_dynamic_icon_helper_flag_error_copy_and_debug_cleanup():
    """Med-6: Dynamic flagship map icon, $g_joined_battle_to_help capture check, accurate error messages, no ship debug spam."""
    st_src = (MS_DIR / "module_simple_triggers.py").read_text(encoding="utf-8")
    idx = st_src.index('(eq, "$g_player_icon_state", pis_ship)')
    st_body = st_src[idx : idx + 450]
    assert 'script_osaka_party_get_flagship_type' in st_body
    assert 'script_osaka_get_vehicle_properties' in st_body

    menus_src = (MS_DIR / "systems/world/yakuza_motorpool_game_menus.py").read_text(encoding="utf-8")
    assert '(eq, "$g_joined_battle_to_help", 1)' in menus_src
    assert '@Not enough yen to pay the towing fee.' in menus_src

    scripts_src = (MS_DIR / "systems/world/yakuza_motorpool_scripts.py").read_text(encoding="utf-8")
    assert '@Not enough yen for expressway charter fare.' in scripts_src

    mt_src = (MS_DIR / "module_mission_templates.py").read_text(encoding="utf-8")
    assert '@current mission: ship' not in mt_src


def test_custom_preview_default_spec_is_stock_and_explicit_used_preserved():
    """Bug #0: First-time uninitialized configurator defaults to Sedan+Stock (5000), while explicit Used (0) stays 4000."""
    w = Stage1World()
    vm = Stage2VM(w)
    vm.call("osaka_garage_format_custom_preview")
    assert w.g["$g_osaka_build_model"] == sc.VEH_TYPE_SEDAN
    assert w.g["$g_osaka_build_spec"] == sc.VEH_SPEC_STOCK
    assert w.regs[hc.reg7] == 5000

    # Explicitly choosing Used after model is initialized must remain Used (4000)
    w.g["$g_osaka_build_spec"] = sc.VEH_SPEC_USED
    vm.call("osaka_garage_format_custom_preview")
    assert w.g["$g_osaka_build_spec"] == sc.VEH_SPEC_USED
    assert w.regs[hc.reg7] == 4000
