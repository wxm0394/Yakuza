# -*- coding: utf-8 -*-
"""VC 2.060 100% Motorpool Replication — Stage 1 Core Engine Behaviour Tests.

Covers:
  - skl_fleet_command (VC skl_sea_king) activation at index 29 & 1/2/4/6/7 cap curve
  - skl_driving +5%/lv + VC slowest-vehicle-governs-convoy speed formula
  - 5-field decimal property encoding/decoding & legacy 0/1/2 compatibility
  - Reinforced chassis halving highway/combat wear
  - Town dealership dynamic stock refresh (major vs outer hubs, 0..3 slots)
  - Custom build order lifecycle (start -> check timer -> collect -> fleet cap)
  - Per-town garage storage (store/retrieve) & remote towing/summon (Bring Fleet to Port)
  - Vehicle naming & wrap-around name cycling
"""
import pathlib
import random
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = REPO_ROOT / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import header_skills as hs  # noqa: E402
import module_constants as mc  # noqa: E402
import module_skills as mskills  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_scripts as mp_scripts  # noqa: E402
from systems.world import yakuza_motorpool_strings as mp_strings  # noqa: E402

REGS = {getattr(hc, f"reg{i}") for i in range(20)}
FLAGS = op.neg | op.this_or_next

# Synthetic string IDs for the 24-name vehicle pool in VM testing
STR_NAME_1 = 1000
STR_NAMES_END = 1024


class Stage1World:
    def __init__(self):
        self.g = {"$current_town": "p_town_1", "$g_main_ship_party": 0}
        self.regs = {r: 0 for r in REGS}
        self.sregs = {}
        self.slots = {
            ("p_town_1", mc.slot_town_port): "p_port_1",
            ("p_town_2", mc.slot_town_port): "p_port_2",
            ("p_town_6", mc.slot_town_port): "p_port_6",
            ("p_town_19", mc.slot_town_port): "p_port_19",
        }
        self.gold = 100000
        self.driving_lv = 0
        self.fleet_command_lv = 4
        self.cur_hours = 100
        self.distances = {}
        self.active_parties = {"p_main_party": True}
        self.messages = []
        self.rng = random.Random(42)

    def get_slot(self, party, slot):
        return self.slots.get((party, slot), 0)

    def set_slot(self, party, slot, val):
        self.slots[(party, slot)] = val


def _parse_ops(ops):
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


class Stage1VM:
    def __init__(self, world: Stage1World):
        self.w = world
        self.scripts = {"script_" + name: _parse_ops(ops) for name, ops in mp_scripts.scripts}

    def call(self, script_name: str, *params):
        key = script_name if script_name.startswith("script_") else "script_" + script_name
        return self._exec_block(self.scripts[key], {}, params)

    def _val(self, x, loc):
        if isinstance(x, str):
            if x == "str_osaka_veh_name_1":
                return STR_NAME_1
            if x == "str_osaka_veh_names_end":
                return STR_NAMES_END
            if x.startswith("$"):
                return self.w.g.get(x, 0)
            if x.startswith(":"):
                return loc.get(x, 0)
            return x
        try:
            iv = int(x)
            if iv in REGS:
                return self.w.regs.get(iv, 0)
        except (TypeError, ValueError):
            pass
        return x

    def _set(self, target, value, loc):
        if isinstance(target, str) and target.startswith("$"):
            self.w.g[target] = value
        elif isinstance(target, str) and target.startswith(":"):
            loc[target] = value
        else:
            iv = int(target)
            assert iv in REGS, f"Unsupported target: {target!r}"
            self.w.regs[iv] = value

    def _exec_block(self, nodes, loc, params):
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
                for idx in range(self._val(lo_expr, loc), self._val(hi_expr, loc)):
                    loc[var_name] = idx
                    self._exec_block(node[2], loc, params)
                continue
            if kind == "for_parties":
                var_name = node[1]
                for pid in getattr(self.w, "all_parties", ()):
                    loc[var_name] = pid
                    self._exec_block(node[2], loc, params)
                continue
            t = node[1]
            code, args = t[0], t[1:]
            res = self._exec_op(code & ~FLAGS, args, loc, params)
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

    def _exec_op(self, code, args, loc, params):
        v = lambda x: self._val(x, loc)
        if code == op.store_script_param:
            self._set(args[0], params[v(args[1]) - 1], loc)
            return None
        if code == op.assign:
            self._set(args[0], v(args[1]), loc)
            return None
        if code == op.val_add:
            self._set(args[0], v(args[0]) + v(args[1]), loc)
            return None
        if code == op.val_sub:
            self._set(args[0], v(args[0]) - v(args[1]), loc)
            return None
        if code == op.val_mul:
            self._set(args[0], v(args[0]) * v(args[1]), loc)
            return None
        if code == op.val_div:
            self._set(args[0], v(args[0]) // v(args[1]), loc)
            return None
        if code == op.val_max:
            self._set(args[0], max(v(args[0]), v(args[1])), loc)
            return None
        if code == op.store_add:
            self._set(args[0], v(args[1]) + v(args[2]), loc)
            return None
        if code == op.store_sub:
            self._set(args[0], v(args[1]) - v(args[2]), loc)
            return None
        if code == op.store_mul:
            self._set(args[0], v(args[1]) * v(args[2]), loc)
            return None
        if code == op.store_div:
            self._set(args[0], v(args[1]) // v(args[2]), loc)
            return None
        if code == op.store_random_in_range:
            self._set(args[0], self.w.rng.randrange(v(args[1]), v(args[2])), loc)
            return None
        if code == op.store_current_hours:
            self._set(args[0], self.w.cur_hours, loc)
            return None
        if code == op.store_distance_to_party_from_party:
            p1, p2 = v(args[1]), v(args[2])
            d = self.w.distances.get((p1, p2), self.w.distances.get((p2, p1), 20))
            self._set(args[0], d, loc)
            return None
        if code == op.party_get_slot:
            self._set(args[0], self.w.get_slot(v(args[1]), v(args[2])), loc)
            return None
        if code == op.party_set_slot:
            self.w.set_slot(v(args[0]), v(args[1]), v(args[2]))
            return None
        if code == op.party_get_skill_level:
            self._set(args[0], self.w.driving_lv if v(args[2]) == hs.skl_driving else 0, loc)
            return None
        if code == op.store_skill_level:
            self._set(args[0], self.w.fleet_command_lv if v(args[1]) == hs.skl_fleet_command else 0, loc)
            return None
        if code == op.store_troop_gold:
            self._set(args[0], self.w.gold, loc)
            return None
        if code == op.troop_remove_gold:
            self.w.gold -= v(args[1])
            return None
        if code == op.troop_add_gold:
            self.w.gold += v(args[1])
            return None
        if code == op.str_store_string:
            self.w.sregs[args[0]] = v(args[1])
            return None
        if code == op.display_message:
            self.w.messages.append(v(args[0]))
            return None
        if code == op.party_is_active:
            return bool(self.w.active_parties.get(v(args[0]), False))
        if code == op.remove_party:
            self.w.active_parties[v(args[0])] = False
            return None
        if code == op.call_script:
            target = args[0]
            ok = self.call(target, *(v(a) for a in args[1:]))
            return ok if target.startswith("script_cf_") else None
        if code == op.eq:
            return v(args[0]) == v(args[1])
        if code == op.neq:
            return v(args[0]) != v(args[1])
        if code in (op.gt, op.ge, op.lt, op.le):
            def _cmp_val(x):
                if isinstance(x, str):
                    return 0 if x in ("", "p_main_party") else 1
                return x

            a, b = v(args[0]), v(args[1])
            if isinstance(a, str) != isinstance(b, str):
                a, b = _cmp_val(a), _cmp_val(b)
            if code == op.gt:
                return a > b
            if code == op.ge:
                return a >= b
            if code == op.lt:
                return a < b
            return a <= b
        raise NotImplementedError(f"Unsupported opcode {code} with args {args!r}")


def test_vc_stage1_skills_and_strings_registered():
    assert len(mskills.skills) == 42
    assert mskills.skills[28][0] == "driving"
    assert mskills.skills[29][0] == "fleet_command"
    assert mskills.skills[29][3] == 4
    assert hs.skl_fleet_command == 29
    names = [s[0] for s in mp_strings.strings]
    assert "osaka_veh_name_1" in names
    assert "osaka_veh_name_24" in names
    assert "osaka_veh_names_end" in names


def test_vc_stage1_encode_decode_props_and_legacy_compat():
    w = Stage1World()
    vm = Stage1VM(w)

    vm.call("osaka_encode_vehicle_props", sc.VEH_SPEC_TUNED, sc.VEH_PKG_REINFORCED, 4, 2, 1)
    encoded = w.regs[hc.reg0]
    assert encoded == 12412

    vm.call("osaka_decode_vehicle_props", encoded)
    assert w.regs[hc.reg1] == sc.VEH_SPEC_TUNED
    assert w.regs[hc.reg2] == sc.VEH_PKG_REINFORCED
    assert w.regs[hc.reg3] == 4
    assert w.regs[hc.reg4] == 2
    assert w.regs[hc.reg5] == 1

    # Legacy plain 0/1/2 values decode cleanly with 0 in upper fields
    for legacy in (0, 1, 2):
        vm.call("osaka_decode_vehicle_props", legacy)
        assert w.regs[hc.reg1] == legacy
        assert w.regs[hc.reg2] == 0
        assert w.regs[hc.reg3] == 0


def test_vc_stage1_fleet_command_limit_curve_enforced():
    expected = {0: 1, 1: 2, 2: 4, 3: 6, 4: 7}
    for lv, cap in expected.items():
        w = Stage1World()
        w.fleet_command_lv = lv
        vm = Stage1VM(w)
        vm.call("osaka_get_player_fleet_limit")
        assert w.regs[hc.reg0] == cap

    # Lv 0 allows buying 1 vehicle, blocks 2nd with -1
    w = Stage1World()
    w.fleet_command_lv = 0
    vm = Stage1VM(w)
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == 1
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == -1


def test_vc_stage1_slowest_vehicle_governs_convoy_speed():
    w = Stage1World()
    w.driving_lv = 4  # +20%
    vm = Stage1VM(w)

    # Slot 1: Tuned Coupe (140) -> 140 * 1.20 = 168
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_TUNED)
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg1] == 168

    # Slot 2: Stock Charter Bus (88) -> slowest vehicle drags whole convoy down to 88 * 1.20 = 105
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_BUS, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg1] == 105
    assert w.regs[hc.reg0] == 5


def test_vc_stage1_reinforced_chassis_halves_wear():
    w = Stage1World()
    vm = Stage1VM(w)
    vm.call("osaka_encode_vehicle_props", sc.VEH_SPEC_STOCK, sc.VEH_PKG_REINFORCED, 1, 0, 0)
    reinf = w.regs[hc.reg0]

    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, reinf)
    vm.call("osaka_apply_convoy_wear", "p_main_party", 8)
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_cond) == 92
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_cond) == 96


def test_vc_stage1_dealership_stock_refresh_major_vs_outer_hubs():
    w = Stage1World()
    vm = Stage1VM(w)

    seen_major = set()
    seen_outer = set()
    for _ in range(30):
        vm.call("osaka_refresh_single_town_dealership", "p_town_1")
        cnt = w.regs[hc.reg0]
        assert 0 <= cnt <= 3
        for i in range(cnt):
            vt = w.get_slot("p_town_1", sc.slot_town_garage_stock_1_type + i)
            vc = w.get_slot("p_town_1", sc.slot_town_garage_stock_1_cond + i)
            vn = w.get_slot("p_town_1", sc.slot_town_garage_stock_1_name + i)
            assert 1 <= vt <= 6
            assert 25 <= vc <= 100
            assert STR_NAME_1 <= vn < STR_NAMES_END
            seen_major.add(vt)

        vm.call("osaka_refresh_single_town_dealership", "p_town_2")
        cnt2 = w.regs[hc.reg0]
        for i in range(cnt2):
            vt2 = w.get_slot("p_town_2", sc.slot_town_garage_stock_1_type + i)
            assert 1 <= vt2 <= 4
            seen_outer.add(vt2)

    assert 5 in seen_major or 6 in seen_major
    assert max(seen_outer) <= 4
    assert w.get_slot("p_town_1", sc.slot_town_garage_stock_last_refresh) == 100


def test_vc_stage1_custom_build_order_lifecycle():
    w = Stage1World()
    w.cur_hours = 200
    vm = Stage1VM(w)

    vm.call("osaka_encode_vehicle_props", sc.VEH_SPEC_TUNED, sc.VEH_PKG_REINFORCED, 3, 1, 0)
    props = w.regs[hc.reg0]

    # Order Reinforced Tuned Coupe (build_days=3 -> 72h, price=7000*150% = 10500)
    vm.call("osaka_garage_start_build_order", "p_town_1", sc.VEH_TYPE_COUPE, props)
    assert w.regs[hc.reg0] == 1
    assert w.regs[hc.reg1] == 10500
    assert w.regs[hc.reg2] == 3
    assert w.gold == 100000 - 10500

    # Duplicate order rejected (-1)
    vm.call("osaka_garage_start_build_order", "p_town_1", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == -1

    # After 24h: 48h (2 days) remaining, cannot collect yet (0)
    w.cur_hours = 224
    vm.call("osaka_garage_check_build_order", "p_town_1")
    assert w.regs[hc.reg0] == sc.VEH_TYPE_COUPE
    assert w.regs[hc.reg1] == 48
    assert w.regs[hc.reg2] == 2
    vm.call("osaka_garage_collect_build_order", "p_town_1", "p_main_party")
    assert w.regs[hc.reg0] == 0

    # After 72h: ready! Collect into p_main_party
    w.cur_hours = 272
    vm.call("osaka_garage_collect_build_order", "p_town_1", "p_main_party")
    assert w.regs[hc.reg0] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_cond) == 100
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_spec) == props
    assert STR_NAME_1 <= w.get_slot("p_main_party", sc.slot_party_veh_1_name) < STR_NAMES_END
    assert w.get_slot("p_town_1", sc.slot_town_garage_order_type) == 0


def test_vc_stage1_port_storage_summon_and_rename():
    w = Stage1World()
    w.fleet_command_lv = 0  # Active limit = 1
    vm = Stage1VM(w)

    # Add 1 Sedan to p_main_party, rename it, store into p_town_1
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 85, sc.VEH_SPEC_STOCK)
    vm.call("osaka_rename_vehicle_slot", "p_main_party", 1, 0)
    assert w.regs[hc.reg0] == STR_NAME_1
    vm.call("osaka_rename_vehicle_slot", "p_main_party", 1, 0)
    assert w.regs[hc.reg0] == STR_NAME_1 + 1

    vm.call("osaka_store_vehicle_in_town", "p_town_1", 1)
    assert w.regs[hc.reg0] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.get_slot("p_town_1", sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot("p_town_1", sc.slot_party_veh_1_name) == STR_NAME_1 + 1

    # Now buy another Sedan on p_main_party (allowed since p_main_party has 0 < limit 1)
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == 1

    # Trying to retrieve from p_town_1 while at fleet limit 1 -> blocked (-1)
    vm.call("osaka_retrieve_vehicle_from_town", "p_town_1", 1)
    assert w.regs[hc.reg0] == -1

    # Raise fleet_command to 1 (cap 2) -> retrieve succeeds and preserves name!
    w.fleet_command_lv = 1
    vm.call("osaka_retrieve_vehicle_from_town", "p_town_1", 1)
    assert w.regs[hc.reg0] == 2
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_name) == STR_NAME_1 + 1
    assert w.get_slot("p_town_1", sc.slot_party_veh_1_type) == 0

    # Remote summon from active roadside parked convoy (party 700) to p_town_6
    w.g["$g_main_ship_party"] = 700
    w.active_parties[700] = True
    w.distances[(700, "p_town_6")] = 40  # fee = max(500, 2*300 + 40*15) = 1200
    vm.call("osaka_party_add_vehicle", 700, sc.VEH_TYPE_VAN, 90, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", 700, sc.VEH_TYPE_TRUCK, 70, sc.VEH_SPEC_USED)
    gold_before = w.gold
    vm.call("osaka_summon_fleet_to_town", 700, "p_town_6")
    assert w.regs[hc.reg0] == 2
    assert w.regs[hc.reg1] == 1200
    assert w.gold == gold_before - 1200
    assert w.active_parties[700] is False
    assert w.g["$g_main_ship_party"] == 0
    assert w.get_slot("p_town_6", sc.slot_party_veh_1_type) == sc.VEH_TYPE_VAN
    assert w.get_slot("p_town_6", sc.slot_party_veh_2_type) == sc.VEH_TYPE_TRUCK
