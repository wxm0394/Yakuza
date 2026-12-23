# -*- coding: utf-8 -*-
"""Phase 3 Underground Garage, Maintenance, Tuning & skl_driving Behaviour Tests.

Executes real Warband op-lists from `systems/world/yakuza_motorpool_scripts.py`:
  - `osaka_garage_buy_vehicle`: stock/used/tuned pricing, gold deduction, 7-slot cap,
    and staying on foot (default storage into `p_main_party` `veh_1..7`).
  - `osaka_garage_set_flagship`: swaps slot N <-> slot 1 and resyncs flagship cache.
  - `osaka_garage_repair_vehicle`: missing * 25 yen, restores cond=100, skips at 100%.
  - `osaka_garage_tune_vehicle`: Used->Stock (25%) & Stock->Tuned (40%), skips at Tuned.
  - `osaka_garage_sell_vehicle`: refunds condition-scaled yen, clears slot, promotes next flagship.
  - `osaka_get_convoy_speed_bonus`: base speed + skl_driving*3 + Tuned(+8)/Used(-5) - damaged(<50: -10).
  - `osaka_garage_depart_expressway`: enforces crew+prisoner capacity gate before entering expressway.
"""
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = REPO_ROOT / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import header_skills as hs  # noqa: E402
import module_constants as mc  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_scripts as mp_scripts  # noqa: E402

REGS = {getattr(hc, f"reg{i}") for i in range(20)}
FLAGS = op.neg | op.this_or_next


class Phase3World:
    def __init__(self):
        self.g = {"$current_town": "p_town_1"}
        self.regs = {r: 0 for r in REGS}
        self.sregs = {}
        self.slots = {("p_town_1", mc.slot_town_port): "p_port_1"}
        self.gold = 50000
        self.driving_lv = 0
        self.companions = {"p_main_party": 10}
        self.prisoners = {"p_main_party": 0}
        self.active_parties = {"p_main_party": True, "p_port_1": True}
        self.party_positions = {"p_main_party": (0, 0), "p_port_1": (5, 5)}
        self.positions = {}
        self.party_flags = {}
        self.messages = []
        self.returns = 0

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


class Phase3VM:
    def __init__(self, world: Phase3World):
        self.w = world
        self.scripts = {"script_" + name: _parse_ops(ops) for name, ops in mp_scripts.scripts}

    def call(self, script_name: str, *params):
        key = script_name if script_name.startswith("script_") else "script_" + script_name
        return self._exec_block(self.scripts[key], {}, params)

    def _val(self, x, loc):
        if isinstance(x, str):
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
        if code == op.party_get_slot:
            self._set(args[0], self.w.get_slot(v(args[1]), v(args[2])), loc)
            return None
        if code == op.party_set_slot:
            self.w.set_slot(v(args[0]), v(args[1]), v(args[2]))
            return None
        if code == op.party_get_num_companions:
            self._set(args[0], self.w.companions.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_num_prisoners:
            self._set(args[0], self.w.prisoners.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_skill_level:
            self._set(args[0], self.w.driving_lv if v(args[2]) == hs.skl_driving else 0, loc)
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
        if code == op.party_get_position:
            self.w.positions[args[0]] = self.w.party_positions.get(v(args[1]), (0, 0))
            return None
        if code == op.party_set_position:
            self.w.party_positions[v(args[0])] = self.w.positions.get(args[1], (0, 0))
            return None
        if code == op.party_set_flags:
            self.w.party_flags[(v(args[0]), v(args[1]))] = v(args[2])
            return None
        if code == op.party_is_active:
            return bool(self.w.active_parties.get(v(args[0]), False))
        if code == op.remove_party:
            self.w.active_parties[v(args[0])] = False
            return None
        if code == op.map_get_water_position_around_position:
            self.w.positions[args[0]] = (77, 88)
            return True
        if code == op.change_screen_return:
            self.w.returns += 1
            return None
        if code == op.call_script:
            target = args[0]
            ok = self.call(target, *(v(a) for a in args[1:]))
            return ok if target.startswith("script_cf_") else None
        if code == op.eq:
            return v(args[0]) == v(args[1])
        if code == op.neq:
            return v(args[0]) != v(args[1])
        if code == op.gt:
            return v(args[0]) > v(args[1])
        if code == op.ge:
            return v(args[0]) >= v(args[1])
        if code == op.lt:
            return v(args[0]) < v(args[1])
        if code == op.le:
            return v(args[0]) <= v(args[1])
        raise NotImplementedError(f"Unsupported opcode {code} with args {args!r}")


def test_buy_vehicle_stores_on_foot_deducts_gold_and_caps_at_7():
    w = Phase3World()
    w.gold = 40000
    w.g["$g_player_icon_state"] = mc.pis_normal
    vm = Phase3VM(w)

    # Buy Stock Sedan (5,000 yen) -> slot 1, remains on foot (pis_normal)
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == 1
    assert w.gold == 35000
    assert w.g["$g_player_icon_state"] == mc.pis_normal
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_cond) == 100

    # Buy Used Coupe (70% of 7,000 = 4,900 yen, cond=75) -> slot 2
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_COUPE, sc.VEH_SPEC_USED)
    assert w.regs[hc.reg0] == 1
    assert w.gold == 30100
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_cond) == 75
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_spec) == sc.VEH_SPEC_USED

    # Fill slots 3..7 with Sedans (5 * 5000 = 25000 -> 5100 left)
    for _ in range(5):
        vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
        assert w.regs[hc.reg0] == 1
    assert w.gold == 5100

    # 8th vehicle rejected with -1 and gold untouched
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)
    assert w.regs[hc.reg0] == -1
    assert w.gold == 5100


def test_flagship_swap_repair_tune_and_sell_lifecycle():
    w = Phase3World()
    w.gold = 30000
    vm = Phase3VM(w)

    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_SEDAN, sc.VEH_SPEC_STOCK)  # slot 1, 5000
    vm.call("osaka_garage_buy_vehicle", sc.VEH_TYPE_COUPE, sc.VEH_SPEC_USED)   # slot 2, 4900, cond=75
    assert w.gold == 20100

    # Promote slot 2 (Coupe) to Flagship (slot 1)
    vm.call("osaka_garage_set_flagship", 2)
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == sc.VEH_TYPE_COUPE

    # Repair slot 1 (missing 25 * 25 = 625 yen)
    vm.call("osaka_garage_repair_vehicle", 1)
    assert w.regs[hc.reg0] == 1
    assert w.gold == 20100 - 625
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_cond) == 100

    # Second repair skipped (already 100%)
    vm.call("osaka_garage_repair_vehicle", 1)
    assert w.regs[hc.reg0] == 0

    # Tune slot 1: Used -> Stock (25% of 7000 = 1750), then Stock -> Tuned (40% of 7000 = 2800)
    vm.call("osaka_garage_tune_vehicle", 1)
    assert w.regs[hc.reg0] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_spec) == sc.VEH_SPEC_STOCK
    vm.call("osaka_garage_tune_vehicle", 1)
    assert w.regs[hc.reg0] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_spec) == sc.VEH_SPEC_TUNED
    assert w.gold == 20100 - 625 - 1750 - 2800

    # Further tune skipped
    vm.call("osaka_garage_tune_vehicle", 1)
    assert w.regs[hc.reg0] == 0

    # Sell slot 1 (Tuned Coupe at 100% -> 40 + 50 + 15 = 105% of 7000 = 7350)
    gold_before = w.gold
    vm.call("osaka_garage_sell_vehicle", 1)
    assert w.regs[hc.reg0] == 7350
    assert w.gold == gold_before + 7350
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    # Flagship cache automatically falls back to slot 2 (Sedan)
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == sc.VEH_TYPE_SEDAN


def test_convoy_speed_bonus_scales_with_driving_skill_spec_and_damage():
    w = Phase3World()
    vm = Phase3VM(w)

    # No vehicle -> 0
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg0] == 0

    # Stock Coupe (+25) + Driving Lv.4 (+12) = +37
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)
    w.driving_lv = 4
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg0] == 37

    # Tuned (+8) -> 45
    w.set_slot("p_main_party", sc.slot_party_veh_1_spec, sc.VEH_SPEC_TUNED)
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg0] == 45

    # Damaged cond=40 (<50 -> -10) -> 35
    w.set_slot("p_main_party", sc.slot_party_veh_1_cond, 40)
    vm.call("osaka_get_convoy_speed_bonus", "p_main_party")
    assert w.regs[hc.reg0] == 35


def test_garage_depart_enforces_capacity_gate():
    w = Phase3World()
    w.g["$g_player_icon_state"] = mc.pis_normal
    w.companions["p_main_party"] = 15
    vm = Phase3VM(w)

    # Sedan has 12 seats -> 15 crew blocked
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_garage_depart_expressway")
    assert w.g["$g_player_icon_state"] == mc.pis_normal
    assert w.returns == 0

    # Add a 2nd Sedan (total 24 seats) -> 15 crew succeeds!
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_garage_depart_expressway")
    assert w.g["$g_player_icon_state"] == mc.pis_ship
    assert w.returns == 1
    assert w.party_positions["p_main_party"] == (77, 88)
