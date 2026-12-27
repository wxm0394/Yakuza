# -*- coding: utf-8 -*-
"""VC 2.060 100% Motorpool Replication — Stage 3 Highway Gameplay Tests.

Covers:
  - Highway camp fleet splitting (`osaka_split_vehicle_to_parked`): capacity gate,
    single roadside parked convoy reuse/spawn, and callsign preservation.
  - Paid express charter transit (`osaka_charter_calc_fare`, `osaka_charter_travel_to_town`):
    usable with 0 vehicles, fare deduction, clean destination relocation.
  - Marshal vassal sync (dist <= 5 joins, > 5 straggler) & Escort caravan sync (dist <= 7).
  - Post-battle enemy vehicle capture (`osaka_try_roll_vehicle_capture`, `osaka_accept_captured_vehicle`):
    non-helper check, pis_ship check, fleet_command limit, 5..15% battle-damaged cond.
  - Global fleet report (`osaka_build_fleet_report_to_s1`) across convoy, roadside, 7 towns & orders.
  - ModMerger menu hooks into `camp`, `reports`, and `total_victory`.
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
import header_skills as hs  # noqa: E402
import module_constants as mc  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_game_menus as mp_menus  # noqa: E402
from tests.test_motorpool_vc_stage1_behaviour import (  # noqa: E402
    STR_NAME_1,
    STR_NAMES_END,
    Stage1VM,
    Stage1World,
)


class Stage3World(Stage1World):
    def __init__(self):
        super().__init__()
        self.companions = {"p_main_party": 10}
        self.prisoners = {"p_main_party": 0}
        self.looting_lv = 0
        self.party_positions = {"p_main_party": (10, 10), "p_town_6": (50, 50)}
        self.positions = {}
        self.party_flags = {}
        self.party_icons = {}
        self.party_factions = {}
        self.party_ai_objects = {}
        self.faction_slots = {}
        self.quest_active = set()
        self.quest_slots = {}
        self.all_parties = ["p_main_party"]
        self.next_spawn_id = 900


class Stage3VM(Stage1VM):
    def _val(self, x, loc):
        if x == mc.towns_begin:
            return 1
        if x == mc.towns_end:
            return 8
        return super()._val(x, loc)

    def _exec_block(self, nodes, loc, params):
        # Support try_for_parties cleanly in addition to try_for_range
        pending_or = None
        for node in nodes:
            kind = node[0]
            if kind == "try":
                for branch in node[1]:
                    if self._exec_block(branch, loc, params):
                        break
                continue
            if kind == "for":
                var_name, lo_expr, hi_expr = node[1]
                if lo_expr == mc.towns_begin and hi_expr == mc.towns_end:
                    for tid in ("p_town_1", "p_town_2", "p_town_6", "p_town_12", "p_town_13", "p_town_15", "p_town_19"):
                        loc[var_name] = tid
                        self._exec_block(node[2], loc, params)
                    continue
                for idx in range(self._val(lo_expr, loc), self._val(hi_expr, loc)):
                    loc[var_name] = idx
                    self._exec_block(node[2], loc, params)
                continue
            if kind == "for_parties":
                var_name = node[1]
                for pid in list(self.w.all_parties):
                    loc[var_name] = pid
                    self._exec_block(node[2], loc, params)
                continue
            t = node[1]
            code, args = t[0], t[1:]
            res = self._exec_op(code & ~(op.neg | op.this_or_next), args, loc, params)
            if res is None:
                continue
            if code & op.neg:
                res = not res
            if pending_or is not None:
                res = res or pending_or
                pending_or = None
            if code & op.this_or_next:
                pending_or = res
            elif not res:
                return False
        return True

    def __init__(self, world: Stage3World):
        self.w = world
        self.scripts = {"script_" + name: self._parse_s3(ops) for name, ops in __import__("systems.world.yakuza_motorpool_scripts", fromlist=["scripts"]).scripts}

    @staticmethod
    def _parse_s3(ops):
        root, stack = [], []
        cur = root
        for raw in ops:
            t = tuple(raw) if isinstance(raw, (tuple, list)) else (raw,)
            code = t[0]
            if code == op.try_begin:
                node = ("try", [[]])
                cur.append(node)
                stack.append((cur, node))
                cur = node[1][0]
            elif code in (op.try_for_range, op.try_for_range_backwards):
                node = ("for", t[1:], [])
                cur.append(node)
                stack.append((cur, node))
                cur = node[2]
            elif code == op.try_for_parties:
                node = ("for_parties", t[1], [])
                cur.append(node)
                stack.append((cur, node))
                cur = node[2]
            elif code == op.else_try:
                _, node = stack[-1]
                node[1].append([])
                cur = node[1][-1]
            elif code == op.try_end:
                cur, _ = stack.pop()
            else:
                cur.append(("op", t))
        assert not stack
        return root

    def _exec_op(self, code, args, loc, params):
        v = lambda x: self._val(x, loc)
        if code == op.party_get_num_companions:
            self._set(args[0], self.w.companions.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_num_prisoners:
            self._set(args[0], self.w.prisoners.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_skill_level:
            sk = v(args[2])
            if sk == hs.skl_driving:
                self._set(args[0], self.w.driving_lv, loc)
            elif sk == hs.skl_looting:
                self._set(args[0], self.w.looting_lv, loc)
            else:
                self._set(args[0], 0, loc)
            return None
        if code == op.party_get_position:
            self._set(args[0], self.w.party_positions.get(v(args[1]), (0, 0)), loc) if False else None
            self.w.positions[args[0]] = self.w.party_positions.get(v(args[1]), (0, 0))
            return None
        if code == op.party_set_position:
            self.w.party_positions[v(args[0])] = self.w.positions.get(args[1], (0, 0))
            return None
        if code == op.party_set_flags:
            self.w.party_flags[(v(args[0]), v(args[1]))] = v(args[2])
            return None
        if code == op.party_set_icon:
            self.w.party_icons[v(args[0])] = v(args[1])
            return None
        if code == op.party_set_name:
            return None
        if code == op.str_store_troop_name or code == op.str_store_party_name:
            self.w.sregs[args[0]] = str(v(args[1]))
            return None
        if code == op.set_spawn_radius:
            return None
        if code == op.spawn_around_party:
            pid = self.w.next_spawn_id
            self.w.next_spawn_id += 1
            self.w.active_parties[pid] = True
            self.w.all_parties.append(pid)
            self.w.regs[hc.reg0] = pid
            return None
        if code == op.faction_slot_eq:
            return self.w.faction_slots.get((v(args[0]), v(args[1])), -1) == v(args[2])
        if code == op.party_slot_eq:
            return self.w.get_slot(v(args[0]), v(args[1])) == v(args[2])
        if code == op.store_faction_of_party:
            self._set(args[0], self.w.party_factions.get(v(args[1]), 0), loc)
            return None
        if code == op.get_party_ai_object:
            self._set(args[0], self.w.party_ai_objects.get(v(args[1]), -1), loc)
            return None
        if code == op.check_quest_active:
            return v(args[0]) in self.w.quest_active
        if code == op.quest_get_slot:
            self._set(args[0], self.w.quest_slots.get((v(args[1]), v(args[2])), 0), loc)
            return None
        return super()._exec_op(code, args, loc, params)


def test_vc_stage3_highway_split_checks_capacity_and_parks_single_convoy():
    w = Stage3World()
    w.companions["p_main_party"] = 25
    vm = Stage3VM(w)

    # Sedan (12) + Van (35) = 47 seats
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 90, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_VAN, 85, sc.VEH_SPEC_STOCK)
    w.set_slot("p_main_party", sc.slot_party_veh_1_name, STR_NAME_1 + 2)

    # Splitting out the Van (35) leaves only 12 seats for 25 crew -> blocked (-1)!
    vm.call("osaka_split_vehicle_to_parked", 2, "p_village_1")
    assert w.regs[hc.reg0] == -1
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == sc.VEH_TYPE_VAN

    # Splitting out the Sedan (12) leaves 35 >= 25 -> succeeds (1), spawns parked convoy & preserves callsign!
    vm.call("osaka_split_vehicle_to_parked", 1, "p_village_1")
    assert w.regs[hc.reg0] == 1
    parked = w.g["$g_main_ship_party"]
    assert parked > 0
    assert w.get_slot(parked, sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot(parked, sc.slot_party_veh_1_name) == STR_NAME_1 + 2
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == sc.VEH_TYPE_VAN


def test_vc_stage3_paid_charter_transit_with_zero_vehicles():
    w = Stage3World()
    w.gold = 5000
    w.companions["p_main_party"] = 20
    w.prisoners["p_main_party"] = 4
    w.distances[("p_town_1", "p_town_6")] = 30  # fare = 24*15 + 30*8 = 600
    vm = Stage3VM(w)

    vm.call("osaka_charter_travel_to_town", "p_town_6")
    assert w.regs[hc.reg0] == 1
    assert w.regs[hc.reg1] == 600
    assert w.gold == 4400
    assert w.g["$current_town"] == "p_town_6"
    assert w.party_positions["p_main_party"] == (50, 50)


def test_vc_stage3_marshal_vassal_and_escort_caravan_sync():
    w = Stage3World()
    w.g["$players_kingdom"] = "fac_kingdom_1"
    w.faction_slots[("fac_kingdom_1", mc.slot_faction_marshall)] = "trp_player"
    w.party_positions["p_main_party"] = (22, 33)

    # Lord 1 close (dist=3 <= 5) -> joins; Lord 2 far (dist=9 > 5) -> straggler
    for pid, dist in (("p_lord_1", 3), ("p_lord_2", 9)):
        w.all_parties.append(pid)
        w.active_parties[pid] = True
        w.set_slot(pid, mc.slot_party_type, mc.spt_kingdom_hero_party)
        w.party_factions[pid] = "fac_kingdom_1"
        w.party_ai_objects[pid] = "p_main_party"
        w.distances[("p_main_party", pid)] = dist

    # Escort caravan close (dist=6 <= 7) -> joins
    w.quest_active.add("qst_escort_merchant_caravan")
    w.g["$escort_merchant_caravan_mode"] = 0
    w.quest_slots[("qst_escort_merchant_caravan", mc.slot_quest_target_party)] = 888
    w.active_parties[888] = True
    w.distances[("p_main_party", 888)] = 6

    vm = Stage3VM(w)
    vm.call("osaka_sync_followers_on_highway_transition", 1)
    assert w.regs[hc.reg0] == 1  # 1 synced lord
    assert w.regs[hc.reg1] == 1  # 1 straggler
    assert w.regs[hc.reg2] == 1  # caravan synced
    assert w.get_slot("p_lord_1", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_lord_2", sc.slot_party_veh_1_type) == 0
    assert w.get_slot(888, sc.slot_party_veh_1_type) == sc.VEH_TYPE_TRUCK
    assert w.party_positions["p_lord_1"] == (22, 33)
    assert w.party_positions[888] == (22, 33)

    # Disembark clears vehicles & pf_is_ship
    vm.call("osaka_sync_followers_on_highway_transition", 0)
    assert w.get_slot("p_lord_1", sc.slot_party_veh_1_type) == 0
    assert w.get_slot(888, sc.slot_party_veh_1_type) == 0


def test_vc_stage3_vehicle_capture_roll_and_accept():
    w = Stage3World()
    w.g["$g_player_icon_state"] = mc.pis_ship
    w.fleet_command_lv = 2  # cap 4
    w.looting_lv = 10       # 20% chance
    vm = Stage3VM(w)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)

    # Helper battle never captures
    vm.call("osaka_try_roll_vehicle_capture", sc.VEH_TYPE_TRUCK, 1)
    assert w.regs[hc.reg0] == 0

    # Roll until capture triggers (deterministic RNG seed -> triggers within 30 rolls)
    captured = False
    for _ in range(50):
        vm.call("osaka_try_roll_vehicle_capture", sc.VEH_TYPE_TRUCK, 0)
        if w.regs[hc.reg0] == 1:
            captured = True
            break
    assert captured
    assert w.g["$g_osaka_cap_vtype"] == sc.VEH_TYPE_TRUCK
    assert 5 <= w.g["$g_osaka_cap_vcond"] <= 15
    assert STR_NAME_1 <= w.g["$g_osaka_cap_vname"] < STR_NAMES_END

    saved_name = w.g["$g_osaka_cap_vname"]
    saved_cond = w.g["$g_osaka_cap_vcond"]
    vm.call("osaka_accept_captured_vehicle")
    assert w.regs[hc.reg0] == 2
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == sc.VEH_TYPE_TRUCK
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_cond) == saved_cond
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_name) == saved_name
    assert w.g["$g_osaka_cap_vtype"] == 0


def test_vc_stage3_fleet_report_and_modmerge_hooks():
    w = Stage3World()
    w.fleet_command_lv = 3  # cap 6
    w.g["$g_main_ship_party"] = 777
    w.active_parties[777] = True
    vm = Stage3VM(w)

    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", 777, sc.VEH_TYPE_VAN, 90, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", "p_town_1", sc.VEH_TYPE_BUS, 100, sc.VEH_SPEC_STOCK)
    w.set_slot("p_town_6", sc.slot_town_garage_order_type, sc.VEH_TYPE_TRUCK)

    vm.call("osaka_build_fleet_report_to_s1")
    assert w.regs[hc.reg0] == 3    # total owned (1 active + 1 roadside + 1 town)
    assert w.regs[hc.reg1] == 1    # active
    assert w.regs[hc.reg2] == 6    # fleet limit
    assert w.regs[hc.reg3] == 20   # active capacity
    assert w.regs[hc.reg4] == 130  # highway speed %
    assert w.regs[hc.reg5] == 1    # roadside
    assert w.regs[hc.reg6] == 1    # town stored
    assert w.regs[hc.reg7] == 1    # active build order

    # Verify modmerge hooks inject into camp, reports, total_victory cleanly
    dummy_menus = [
        ("camp", 0, "camp", "none", [], [("camp_wait", [], "wait", [])]),
        ("reports", 0, "rep", "none", [], [("resume_travelling", [], "back", [])]),
        ("total_victory", 0, "win", "none", [], [("continue", [], "ok", [])]),
    ]
    mp_menus.modmerge({"game_menus": dummy_menus})
    by_id = {m[0]: m for m in dummy_menus}
    assert any(o[0] == "camp_osaka_highway_convoy" for o in by_id["camp"][5])
    assert any(o[0] == "reports_osaka_fleet" for o in by_id["reports"][5])
    assert len(by_id["total_victory"][4]) > 0
    for mid in (
        "osaka_garage_charter",
        "osaka_highway_camp",
        "osaka_highway_flagship",
        "osaka_highway_split",
        "osaka_vehicle_capture",
        "osaka_fleet_report",
    ):
        assert mid in by_id
