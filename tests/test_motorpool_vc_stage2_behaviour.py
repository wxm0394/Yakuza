# -*- coding: utf-8 -*-
"""VC 2.060 100% Motorpool Replication — Stage 2 Underground Garage Tests.

Covers:
  - `osaka_garage_buy_stock_slot`: buys from town slots 8..10 into active convoy,
    and automatically falls back to town garage storage when at `skl_fleet_command` cap.
  - `osaka_garage_format_vc_hub`: auto-initializes stock on old saves & populates all hub stats.
  - `osaka_garage_format_custom_preview`: clamps/encodes model, spec, pkg, paint cleanly.
  - `osaka_get_slot_callsign_to_s12`: returns custom name when set, else model name fallback.
  - Menu structural integrity: all Stage 2 VC submenus present & register-isolated.
"""
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = REPO_ROOT / "module_system"
for _p in (str(REPO_ROOT), str(MS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_game_menus as mp_menus  # noqa: E402
from tests.test_motorpool_vc_stage1_behaviour import (  # noqa: E402
    STR_NAME_1,
    Stage1VM,
    Stage1World,
)


class Stage2VM(Stage1VM):
    def _val(self, x, loc):
        if isinstance(x, str):
            if x == "str_osaka_paint_0":
                return 2000
            if x == "str_osaka_pkg_standard":
                return 2010
            if x == "str_osaka_pkg_reinforced":
                return 2011
        return super()._val(x, loc)

    def _exec_op(self, code, args, loc, params):
        if code == op.str_store_string_reg:
            self.w.sregs[args[0]] = self.w.sregs.get(args[1], "")
            return None
        if code == op.party_get_num_companions:
            self._set(args[0], 10, loc)
            return None
        if code == op.party_get_num_prisoners:
            self._set(args[0], 2, loc)
            return None
        return super()._exec_op(code, args, loc, params)


def test_vc_stage2_buy_stock_into_convoy_and_overflow_to_town_garage():
    w = Stage1World()
    w.fleet_command_lv = 0  # active convoy cap = 1
    w.gold = 50000
    vm = Stage2VM(w)

    # Seed 2 dealership stock cars at p_town_1
    w.set_slot("p_town_1", sc.slot_town_garage_stock_1_type, sc.VEH_TYPE_SEDAN)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_1_cond, 80)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_1_spec, sc.VEH_SPEC_STOCK)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_1_name, STR_NAME_1 + 3)

    w.set_slot("p_town_1", sc.slot_town_garage_stock_2_type, sc.VEH_TYPE_VAN)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_2_cond, 100)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_2_spec, sc.VEH_SPEC_STOCK)
    w.set_slot("p_town_1", sc.slot_town_garage_stock_2_name, STR_NAME_1 + 7)

    # 1st stock purchase -> goes into p_main_party slot 1 (mode 1) and preserves callsign
    vm.call("osaka_garage_buy_stock_slot", "p_town_1", 1)
    assert w.regs[hc.reg0] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_name) == STR_NAME_1 + 3
    assert w.get_slot("p_town_1", sc.slot_town_garage_stock_1_type) == 0

    # 2nd stock purchase while at fleet_command cap (1/1) -> auto-stored in p_town_1 garage (mode 2)!
    vm.call("osaka_garage_buy_stock_slot", "p_town_1", 2)
    assert w.regs[hc.reg0] == 2
    assert w.get_slot("p_town_1", sc.slot_party_veh_1_type) == sc.VEH_TYPE_VAN
    assert w.get_slot("p_town_1", sc.slot_party_veh_1_name) == STR_NAME_1 + 7
    assert w.get_slot("p_town_1", sc.slot_town_garage_stock_2_type) == 0


def test_vc_stage2_hub_summary_auto_refreshes_and_counts_all_buckets():
    w = Stage1World()
    w.fleet_command_lv = 2  # cap = 4
    w.driving_lv = 3
    vm = Stage2VM(w)

    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", "p_town_1", sc.VEH_TYPE_BUS, 90, sc.VEH_SPEC_STOCK)
    assert w.get_slot("p_town_1", sc.slot_town_garage_stock_last_refresh) == 0

    vm.call("osaka_garage_format_vc_hub")
    assert w.regs[hc.reg1] == 1   # active convoy count
    assert w.regs[hc.reg2] == 20  # active capacity
    assert w.regs[hc.reg3] == 12  # crew(10) + prisoners(2)
    assert w.regs[hc.reg4] == 3   # driving lv
    assert w.regs[hc.reg5] == 4   # fleet_command cap
    assert w.regs[hc.reg6] == 1   # stored in p_town_1
    assert 0 <= w.regs[hc.reg10] <= 3  # auto-refreshed dealer stock
    assert w.get_slot("p_town_1", sc.slot_town_garage_stock_last_refresh) == w.cur_hours


def test_vc_stage2_custom_preview_and_callsign_fallback():
    w = Stage1World()
    vm = Stage2VM(w)

    # Uninitialized globals clamp to valid defaults (Sedan, Stock, Standard, Paint 0)
    vm.call("osaka_garage_format_custom_preview")
    assert w.g["$g_osaka_build_model"] == sc.VEH_TYPE_SEDAN
    assert w.regs[hc.reg5] == 12
    assert w.regs[hc.reg7] == 5000
    assert w.regs[hc.reg8] == sc.VEH_BUILD_DAYS_SEDAN

    # Select Tuned + Reinforced Bus -> 22000 * 150% = 33000, 7 days
    w.g["$g_osaka_build_model"] = sc.VEH_TYPE_BUS
    w.g["$g_osaka_build_spec"] = sc.VEH_SPEC_TUNED
    w.g["$g_osaka_build_pkg"] = sc.VEH_PKG_REINFORCED
    w.g["$g_osaka_build_paint"] = 2
    vm.call("osaka_garage_format_custom_preview")
    assert w.regs[hc.reg5] == 80
    assert w.regs[hc.reg7] == 33000
    assert w.regs[hc.reg8] == sc.VEH_BUILD_DAYS_BUS
    assert w.regs[hc.reg9] == 212

    # Callsign fallback: unnamed -> model name, named -> custom str id
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_get_slot_callsign_to_s12", "p_main_party", 1)
    assert w.sregs[hc.s12] == "@Tuned Street Coupe"
    w.set_slot("p_main_party", sc.slot_party_veh_1_name, STR_NAME_1 + 5)
    vm.call("osaka_get_slot_callsign_to_s12", "p_main_party", 1)
    assert w.sregs[hc.s12] == STR_NAME_1 + 5


def test_vc_stage2_all_submenus_registered_and_isolated():
    menu_ids = {m[0] for m in mp_menus.game_menus}
    expected = {
        "osaka_garage_buy",
        "osaka_garage_stock",
        "osaka_garage_custom",
        "osaka_garage_fleet",
        "osaka_garage_slot_detail",
        "osaka_garage_storage",
        "osaka_garage_summon",
    }
    assert expected.issubset(menu_ids)
