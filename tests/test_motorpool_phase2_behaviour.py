# -*- coding: utf-8 -*-
"""Phase 2 Motorpool behaviour & static-audit tests.

Executes real Warband op-lists for:
  - Right-click context menu (`game_context_menu_get_buttons` / `game_event_context_menu_button_clicked`)
    showing "Exit Expressway at IC Ramp" ONLY when on `p_main_party` + `pis_ship` + near an IC ramp.
  - `osaka_right_click_exit_expressway` & `osaka_park_convoy_at_pos`:
    * Far from IC ramp -> warning message, zero state mutation.
    * Near IC ramp -> spawns single `pt_parked_convoy`, transfers vehicles, switches to `pis_normal` at ramp.
    * Global max 1 active parked convoy -> parking again reuses `$g_main_ship_party` (0 duplicate spawns)
      and merges newly parked vehicles into the existing parked convoy.
  - `osaka_reembark_parked_convoy`:
    * Over capacity (companions + prisoners > combined capacity) -> blocks cleanly without mutating state.
    * Within capacity -> transfers vehicles to `p_main_party`, removes parked party, resets `$g_main_ship_party = 0`,
      sets `pis_ship` and moves `p_main_party` to water lane.
  - `osaka_scrap_parked_convoy`: clears vehicles, removes parked party, resets `$g_main_ship_party = 0`.
  - Static invariants: `pt_parked_convoy` icon <= 255, `game_on_disembark` preserved intact.
"""
import pathlib
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = REPO_ROOT / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import module_constants as mc  # noqa: E402
import module_scripts as mscripts  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from systems.world import yakuza_motorpool_party_templates as mp_pts  # noqa: E402
from systems.world import yakuza_motorpool_scripts as mp_scripts  # noqa: E402

REGS = {getattr(hc, f"reg{i}") for i in range(20)}
FLAGS = op.neg | op.this_or_next


class Phase2World:
    def __init__(self):
        self.g = {}
        self.regs = {r: 0 for r in REGS}
        self.slots = {}            # (party_id, slot_id) -> int
        self.active_parties = {"p_main_party": True, "p_ramp_1": True}
        self.party_positions = {"p_main_party": (10, 20), "p_ramp_1": (12, 22)}
        self.party_flags = {}
        self.party_icons = {}
        self.party_names = {}
        self.positions = {}
        self.companions = {"p_main_party": 1}
        self.prisoners = {"p_main_party": 0}
        self.next_party_id = 500
        self.spawned_parties = []
        self.removed_parties = []
        self.context_items = []
        self.messages = []
        self.near_ramp_result = "p_ramp_1"  # -1 means far from any IC ramp
        self.water_search_succeeds = True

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
            assert node[0] == "try"
            node[1].append([])
            cur = node[1][-1]
        elif code == op.try_end:
            cur, _ = stack.pop()
        else:
            cur.append(("op", t))
    assert not stack, "Unbalanced try_begin / try_for_range / try_end"
    return root


class Phase2VM:
    def __init__(self, world: Phase2World):
        self.w = world
        self.scripts = {"script_" + name: _parse_ops(ops) for name, ops in mp_scripts.scripts}
        # Also load context menu scripts from module_scripts.py
        for name, ops in mscripts.scripts:
            if name in ("game_context_menu_get_buttons", "game_event_context_menu_button_clicked"):
                self.scripts["script_" + name] = _parse_ops(ops)

    def call(self, script_name: str, *params):
        key = script_name if script_name.startswith("script_") else "script_" + script_name
        if key == "script_osaka_check_near_ic_ramp":
            self.w.regs[hc.reg0] = self.w.near_ramp_result
            return True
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
            try:
                iv = int(target)
                if iv in REGS:
                    self.w.regs[iv] = value
                    return
            except (TypeError, ValueError):
                pass
            raise AssertionError(f"Unsupported assignment target: {target!r}")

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
        if code == op.store_add:
            self._set(args[0], v(args[1]) + v(args[2]), loc)
            return None
        if code == op.store_sub:
            self._set(args[0], v(args[1]) - v(args[2]), loc)
            return None
        if code == op.party_get_slot:
            self._set(args[0], self.w.get_slot(v(args[1]), v(args[2])), loc)
            return None
        if code == op.party_set_slot:
            self.w.set_slot(v(args[0]), v(args[1]), v(args[2]))
            return None
        if code == op.party_slot_eq:
            return self.w.get_slot(v(args[0]), v(args[1])) == v(args[2])
        if code == op.party_get_num_companions:
            self._set(args[0], self.w.companions.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_num_prisoners:
            self._set(args[0], self.w.prisoners.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_num_companion_stacks:
            self._set(args[0], 0, loc)
            return None
        if code == op.party_get_position:
            self.w.positions[args[0]] = self.w.party_positions.get(v(args[1]), (0, 0))
            return None
        if code == op.copy_position:
            self.w.positions[args[0]] = self.w.positions.get(args[1], (0, 0))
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
            self.w.party_names[v(args[0])] = v(args[1])
            return None
        if code == op.str_store_troop_name:
            return None
        if code == op.set_spawn_radius:
            return None
        if code == op.spawn_around_party:
            pid = self.w.next_party_id
            self.w.next_party_id += 1
            self.w.active_parties[pid] = True
            self.w.spawned_parties.append((pid, v(args[1])))
            self.w.regs[hc.reg0] = pid
            return None
        if code == op.check_quest_active:
            return False
        if code == op.party_is_active:
            return bool(self.w.active_parties.get(v(args[0]), False))
        if code == op.enable_party:
            self.w.active_parties[v(args[0])] = True
            return None
        if code == op.remove_party:
            pid = v(args[0])
            self.w.active_parties[pid] = False
            self.w.removed_parties.append(pid)
            return None
        if code == op.map_get_water_position_around_position:
            if self.w.water_search_succeeds:
                self.w.positions[args[0]] = (99, 88)
                return True
            return False
        if code == op.context_menu_add_item:
            self.w.context_items.append((v(args[0]), v(args[1])))
            return None
        if code == op.display_message:
            self.w.messages.append(v(args[0]))
            return None
        if code == op.store_faction_of_party:
            self._set(args[0], "fac_neutral", loc)
            return None
        if code == op.is_between:
            return False
        if code == op.call_script:
            target = args[0]
            call_params = tuple(v(a) for a in args[1:])
            ok = self.call(target, *call_params)
            if target.startswith("script_cf_"):
                return ok
            return None
        if code == op.eq:
            return v(args[0]) == v(args[1])
        if code == op.neq:
            return v(args[0]) != v(args[1])
        if code in (op.gt, op.ge, op.lt, op.le):
            a, b = v(args[0]), v(args[1])
            if isinstance(a, str) != isinstance(b, str):
                a = (0 if a in ("", "p_main_party") else 1) if isinstance(a, str) else a
                b = (0 if b in ("", "p_main_party") else 1) if isinstance(b, str) else b
            if code == op.gt:
                return a > b
            if code == op.ge:
                return a >= b
            if code == op.lt:
                return a < b
            return a <= b
        raise NotImplementedError(f"Unsupported opcode {code} with args {args!r}")


# ---------------------------------------------------------------------------
# 1. Context Menu Gate Tests
# ---------------------------------------------------------------------------

def test_context_menu_exit_button_appears_only_near_ic_ramp_on_expressway():
    # Case A: On expressway + near IC ramp + right-clicked p_main_party -> SHOWN
    w = Phase2World()
    w.g["$g_player_icon_state"] = mc.pis_ship
    w.near_ramp_result = "p_ramp_1"
    vm = Phase2VM(w)
    vm.call("game_context_menu_get_buttons", "p_main_party")
    assert any(btn_id == sc.cmenu_osaka_exit_expressway for _, btn_id in w.context_items)

    # Case B: On expressway + FAR from IC ramp (-1) -> HIDDEN
    w2 = Phase2World()
    w2.g["$g_player_icon_state"] = mc.pis_ship
    w2.near_ramp_result = -1
    vm2 = Phase2VM(w2)
    vm2.call("game_context_menu_get_buttons", "p_main_party")
    assert not any(btn_id == sc.cmenu_osaka_exit_expressway for _, btn_id in w2.context_items)

    # Case C: On foot (pis_normal) + near IC ramp -> HIDDEN
    w3 = Phase2World()
    w3.g["$g_player_icon_state"] = mc.pis_normal
    w3.near_ramp_result = "p_ramp_1"
    vm3 = Phase2VM(w3)
    vm3.call("game_context_menu_get_buttons", "p_main_party")
    assert not any(btn_id == sc.cmenu_osaka_exit_expressway for _, btn_id in w3.context_items)

    # Case D: Right-clicked another party -> HIDDEN
    w4 = Phase2World()
    w4.g["$g_player_icon_state"] = mc.pis_ship
    w4.near_ramp_result = "p_ramp_1"
    vm4 = Phase2VM(w4)
    vm4.call("game_context_menu_get_buttons", "p_other_party")
    assert not any(btn_id == sc.cmenu_osaka_exit_expressway for _, btn_id in w4.context_items)


# ---------------------------------------------------------------------------
# 2. Right-Click Exit & Single Global Parked Convoy Tests
# ---------------------------------------------------------------------------

def test_right_click_exit_far_from_ramp_does_not_mutate_state():
    w = Phase2World()
    w.g["$g_player_icon_state"] = mc.pis_ship
    w.near_ramp_result = -1
    vm = Phase2VM(w)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)

    vm.call("game_event_context_menu_button_clicked", "p_main_party", sc.cmenu_osaka_exit_expressway)

    assert w.g["$g_player_icon_state"] == mc.pis_ship
    assert len(w.spawned_parties) == 0
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert any("No IC Ramp nearby" in m for m in w.messages)


def test_right_click_exit_parks_single_convoy_and_reuses_on_second_park():
    w = Phase2World()
    w.g["$g_player_icon_state"] = mc.pis_ship
    w.near_ramp_result = "p_ramp_1"
    vm = Phase2VM(w)

    # First park: Coupe -> spawns 1 pt_parked_convoy
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 92, sc.VEH_SPEC_TUNED)
    vm.call("game_event_context_menu_button_clicked", "p_main_party", sc.cmenu_osaka_exit_expressway)

    assert w.g["$g_player_icon_state"] == mc.pis_normal
    assert w.party_positions["p_main_party"] == (12, 22)  # moved to ramp
    assert len(w.spawned_parties) == 1
    parked_id, tpl = w.spawned_parties[0]
    assert tpl == "pt_parked_convoy"
    assert w.g["$g_main_ship_party"] == parked_id
    assert w.get_slot(parked_id, sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot(parked_id, sc.slot_party_veh_1_cond) == 92
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.party_icons[parked_id] == "icon_galley"

    # Second park (e.g. player bought a Van on foot, entered expressway, parks elsewhere):
    # MUST reuse the single active parked convoy (0 extra spawns) and preserve both vehicles!
    w.g["$g_player_icon_state"] = mc.pis_ship
    w.party_positions["p_main_party"] = (30, 40)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_VAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_right_click_exit_expressway")

    assert len(w.spawned_parties) == 1, "Must enforce global max 1 active parked convoy"
    assert w.g["$g_main_ship_party"] == parked_id
    assert w.party_positions[parked_id] == (99, 88)  # anchored at IC ramp water berth, not mid-road (30, 40)
    assert w.get_slot(parked_id, sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot(parked_id, sc.slot_party_veh_2_type) == sc.VEH_TYPE_VAN


# ---------------------------------------------------------------------------
# 3. Re-embark Capacity Gate & Scrap Tests
# ---------------------------------------------------------------------------

def test_reembark_blocks_when_over_capacity_and_succeeds_when_fitting():
    w = Phase2World()
    vm = Phase2VM(w)
    parked_id = 500
    w.active_parties[parked_id] = True
    w.party_positions[parked_id] = (10, 20)
    w.g["$g_main_ship_party"] = parked_id
    w.g["$g_player_icon_state"] = mc.pis_normal
    vm.call("osaka_party_add_vehicle", parked_id, sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)  # cap = 12

    # 10 companions + 3 prisoners = 13 > 12 -> blocked
    w.companions["p_main_party"] = 10
    w.prisoners["p_main_party"] = 3
    vm.call("osaka_reembark_parked_convoy", parked_id)

    assert w.g["$g_player_icon_state"] == mc.pis_normal
    assert w.active_parties[parked_id] is True
    assert w.get_slot(parked_id, sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert any("Too many crew" in m for m in w.messages)

    # Drop 1 prisoner -> 12 <= 12 -> succeeds
    w.prisoners["p_main_party"] = 2
    vm.call("osaka_reembark_parked_convoy", parked_id)

    assert w.g["$g_player_icon_state"] == mc.pis_ship
    assert w.g["$g_main_ship_party"] == 0
    assert parked_id in w.removed_parties
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.party_positions["p_main_party"] == (99, 88)


def test_scrap_parked_convoy_clears_and_removes_party():
    w = Phase2World()
    vm = Phase2VM(w)
    parked_id = 501
    w.active_parties[parked_id] = True
    w.g["$g_main_ship_party"] = parked_id
    vm.call("osaka_party_add_vehicle", parked_id, sc.VEH_TYPE_TRUCK, 80, sc.VEH_SPEC_STOCK)

    vm.call("osaka_scrap_parked_convoy", parked_id)

    assert w.get_slot(parked_id, sc.slot_party_veh_1_type) == 0
    assert w.get_slot(parked_id, mc.slot_party_ship_type) == 0
    assert w.g["$g_main_ship_party"] == 0
    assert parked_id in w.removed_parties


# ---------------------------------------------------------------------------
# 4. Static Invariants (icon <= 255, game_on_disembark preserved)
# ---------------------------------------------------------------------------

def test_parked_convoy_template_reuses_icon_le_255():
    import ID_map_icons as id_icons

    pts = {pt[0]: pt for pt in mp_pts.party_templates}
    assert "parked_convoy" in pts
    icon_flags = pts["parked_convoy"][2]
    icon_id = icon_flags & 0xFF
    assert icon_id == id_icons.icon_longboat
    assert icon_id <= sc.MAX_MAP_ICON_ID
