# -*- coding: utf-8 -*-
"""Phase 1 Motorpool Foundation behaviour & static-audit tests.

Runs the real Warband op-lists from `systems/world/yakuza_motorpool_scripts.py`
and `systems/world/yakuza_motorpool_simple_triggers.py` on a strict VM (unknown
opcodes raise NotImplementedError) plus static invariants for:
  - 0 direct `slot_party_ship_type` reads/writes outside yakuza_motorpool_scripts.py
  - Layer 3 duplicate-slot collision detection in `yakuza_motorpool_vc` (520..569)
  - `skl_driving` activated in-place at index 28 (`reserved_9`)
  - All vehicle map icons <= 255 (reusing existing 4 icons only)
  - `game_on_disembark` preserved intact pending manual in-game verification
"""
import pathlib
import re
import shutil
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
MS_DIR = REPO_ROOT / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import module_constants as mc  # noqa: E402
import module_skills as mskl  # noqa: E402
from core import shared_constants as sc  # noqa: E402
from core import validation as val  # noqa: E402
from systems.world import yakuza_motorpool_scripts as mp_scripts  # noqa: E402
from systems.world import yakuza_motorpool_simple_triggers as mp_triggers  # noqa: E402

REGS = {getattr(hc, f"reg{i}") for i in range(20)}
FLAGS = op.neg | op.this_or_next


class MotorpoolWorld:
    def __init__(self):
        self.g = {}
        self.regs = {r: 0 for r in REGS}
        self.slots = {}       # (party_id, slot_id) -> int
        self.companions = {}  # party_id -> int
        self.prisoners = {}   # party_id -> int

    def get_slot(self, party, slot):
        return self.slots.get((party, slot), 0)

    def set_slot(self, party, slot, value):
        self.slots[(party, slot)] = value


def _parse_ops(ops):
    """Parse flat Warband op list into nested try_begin / try_for_range AST."""
    root = []
    stack = []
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
            parent_cur, node = stack[-1]
            assert node[0] == "try", "else_try outside try_begin"
            node[1].append([])
            cur = node[1][-1]
        elif code == op.try_end:
            cur, _ = stack.pop()
        else:
            cur.append(("op", t))
    assert not stack, "Unbalanced try_begin / try_for_range / try_end"
    return root


class MotorpoolVM:
    def __init__(self, world: MotorpoolWorld):
        self.w = world
        self.scripts = {"script_" + name: _parse_ops(ops) for name, ops in mp_scripts.scripts}

    def call(self, script_name: str, *params):
        key = script_name if script_name.startswith("script_") else "script_" + script_name
        return self._exec_block(self.scripts[key], {}, params)

    def run_ops(self, ops, *params):
        return self._exec_block(_parse_ops(ops), {}, params)

    def _val(self, x, loc):
        if isinstance(x, str):
            if x.startswith("$"):
                return self.w.g.get(x, 0)
            if x.startswith(":"):
                return loc.get(x, 0)
            return x
        return self.w.regs.get(x, 0) if x in REGS else x

    def _set(self, target, value, loc):
        if isinstance(target, str) and target.startswith("$"):
            self.w.g[target] = value
        elif isinstance(target, str) and target.startswith(":"):
            loc[target] = value
        elif target in REGS:
            self.w.regs[target] = value
        else:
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
                lo = self._val(lo_expr, loc)
                hi = self._val(hi_expr, loc)
                for idx in range(lo, hi):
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
                assert not (code & FLAGS), f"neg/this_or_next on action {t!r}"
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
        if code == op.party_get_num_companions:
            self._set(args[0], self.w.companions.get(v(args[1]), 0), loc)
            return None
        if code == op.party_get_num_prisoners:
            self._set(args[0], self.w.prisoners.get(v(args[1]), 0), loc)
            return None
        if code == op.call_script:
            target = args[0]
            if target == "script_osaka_refresh_town_dealerships":
                return None
            call_params = tuple(v(a) for a in args[1:])
            ok = self.call(target, *call_params)
            if target.startswith("script_cf_"):
                return ok
            return None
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


# ---------------------------------------------------------------------------
# 1. Behaviour Tests (executing real Warband op-lists)
# ---------------------------------------------------------------------------

def test_legacy_migration_promotes_once_and_sets_cond_100():
    w = MotorpoolWorld()
    w.set_slot("p_main_party", mc.slot_party_ship_type, sc.VEH_TYPE_TRUCK)
    vm = MotorpoolVM(w)

    # Trigger executes migration
    _, trig_ops = mp_triggers.simple_triggers[0]
    assert vm.run_ops(trig_ops) is True

    assert w.g["$g_osaka_motorpool_migrated"] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_TRUCK
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_cond) == 100
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_spec) == sc.VEH_SPEC_STOCK

    # Must run only once: clearing veh_1 and restoring legacy slot must NOT re-migrate
    w.set_slot("p_main_party", sc.slot_party_veh_1_type, 0)
    w.set_slot("p_main_party", mc.slot_party_ship_type, sc.VEH_TYPE_COUPE)
    vm.call("osaka_migrate_legacy_vehicle")
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0


def test_legacy_migration_does_not_overwrite_non_empty_motorpool():
    w = MotorpoolWorld()
    w.set_slot("p_main_party", sc.slot_party_veh_2_type, sc.VEH_TYPE_VAN)
    w.set_slot("p_main_party", mc.slot_party_ship_type, sc.VEH_TYPE_SEDAN)
    vm = MotorpoolVM(w)

    vm.call("osaka_migrate_legacy_vehicle")
    assert w.g["$g_osaka_motorpool_migrated"] == 1
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == sc.VEH_TYPE_VAN


def test_add_vehicle_fills_slots_1_to_7_and_rejects_8th():
    w = MotorpoolWorld()
    vm = MotorpoolVM(w)

    for idx in range(1, 8):
        vtype = ((idx - 1) % 4) + 1
        vm.call("osaka_party_add_vehicle", "p_main_party", vtype, 95, sc.VEH_SPEC_STOCK)
        assert w.regs[hc.reg0] == idx

    # Flagship cache synced to slot 1 (Sedan = 1)
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == 1

    # 8th vehicle rejected with -1 without corrupting slot 7
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_BUS, 100, sc.VEH_SPEC_TUNED)
    assert w.regs[hc.reg0] == -1
    assert w.get_slot("p_main_party", sc.slot_party_veh_7_type) == 3


def test_clear_and_set_single_vehicle_sync_flagship_cache():
    w = MotorpoolWorld()
    vm = MotorpoolVM(w)

    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 80, sc.VEH_SPEC_TUNED)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_TRUCK, 90, sc.VEH_SPEC_STOCK)
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == sc.VEH_TYPE_COUPE

    vm.call("osaka_party_clear_vehicles", "p_main_party")
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.get_slot("p_main_party", sc.slot_party_veh_2_type) == 0
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == 0

    vm.call("osaka_party_set_single_vehicle", "p_npc_convoy", sc.VEH_TYPE_VAN, 100, sc.VEH_SPEC_STOCK)
    assert w.get_slot("p_npc_convoy", sc.slot_party_veh_1_type) == sc.VEH_TYPE_VAN
    assert w.get_slot("p_npc_convoy", sc.slot_party_veh_1_cond) == 100
    assert w.get_slot("p_npc_convoy", mc.slot_party_ship_type) == sc.VEH_TYPE_VAN


def test_copy_and_transfer_vehicles_preserve_metadata_and_sync_cache():
    w = MotorpoolWorld()
    vm = MotorpoolVM(w)

    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 77, sc.VEH_SPEC_TUNED)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_TRUCK, 88, sc.VEH_SPEC_USED)

    # Copy preserves source and populates destination
    vm.call("osaka_party_copy_vehicles", "p_main_party", "p_parked_copy")
    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_parked_copy", sc.slot_party_veh_1_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_parked_copy", sc.slot_party_veh_1_cond) == 77
    assert w.get_slot("p_parked_copy", sc.slot_party_veh_2_type) == sc.VEH_TYPE_TRUCK
    assert w.get_slot("p_parked_copy", mc.slot_party_ship_type) == sc.VEH_TYPE_COUPE

    # Transfer moves into empty slots of dst (without overwriting dst's existing veh_1) and clears src
    vm.call("osaka_party_set_single_vehicle", "p_garage", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_transfer_vehicles", "p_main_party", "p_garage")

    assert w.get_slot("p_main_party", sc.slot_party_veh_1_type) == 0
    assert w.get_slot("p_main_party", mc.slot_party_ship_type) == 0
    assert w.get_slot("p_garage", sc.slot_party_veh_1_type) == sc.VEH_TYPE_SEDAN
    assert w.get_slot("p_garage", sc.slot_party_veh_2_type) == sc.VEH_TYPE_COUPE
    assert w.get_slot("p_garage", sc.slot_party_veh_2_cond) == 77
    assert w.get_slot("p_garage", sc.slot_party_veh_3_type) == sc.VEH_TYPE_TRUCK
    assert w.get_slot("p_garage", mc.slot_party_ship_type) == sc.VEH_TYPE_SEDAN


def test_crew_capacity_check_uses_sum_of_all_vehicles():
    w = MotorpoolWorld()
    vm = MotorpoolVM(w)

    # Empty motorpool cannot fit any crew
    w.companions["p_main_party"] = 1
    assert vm.call("cf_osaka_crew_fit_in_vehicles", "p_main_party") is False

    # Sedan (12) + Coupe (20) = 32 capacity
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_SEDAN, 100, sc.VEH_SPEC_STOCK)
    vm.call("osaka_party_add_vehicle", "p_main_party", sc.VEH_TYPE_COUPE, 100, sc.VEH_SPEC_STOCK)
    w.companions["p_main_party"] = 28
    w.prisoners["p_main_party"] = 4
    assert vm.call("cf_osaka_crew_fit_in_vehicles", "p_main_party") is True

    w.prisoners["p_main_party"] = 5  # 33 > 32
    assert vm.call("cf_osaka_crew_fit_in_vehicles", "p_main_party") is False


def test_all_vehicle_properties_reuse_existing_icons_le_255():
    import ID_map_icons as id_icons

    w = MotorpoolWorld()
    vm = MotorpoolVM(w)
    allowed = {"icon_longboat", "icon_galley", "icon_carrack", "icon_dhow"}

    for vtype in range(1, 7):
        vm.call("osaka_get_vehicle_properties", vtype)
        icon_name = w.regs[hc.reg3]
        assert icon_name in allowed, f"Vehicle type {vtype} used disallowed icon {icon_name}"
        icon_id = getattr(id_icons, icon_name)
        assert icon_id <= sc.MAX_MAP_ICON_ID, f"{icon_name}={icon_id} exceeds {sc.MAX_MAP_ICON_ID}"


# ---------------------------------------------------------------------------
# 2. Static Audits (routing, Layer 3 collision gate, skill table, disembark)
# ---------------------------------------------------------------------------

def test_zero_direct_ship_type_reads_or_writes_outside_motorpool_scripts():
    direct_op_re = re.compile(
        r"\((?:party_get_slot|party_set_slot|party_slot_eq|party_slot_ge)\b[^)]*\bslot_party_ship_type\b"
    )
    allowed_file = MS_DIR / "systems" / "world" / "yakuza_motorpool_scripts.py"
    offenders = []
    for py_file in sorted(MS_DIR.rglob("*.py")):
        if py_file.resolve() == allowed_file.resolve():
            continue
        text = py_file.read_text(encoding="utf-8", errors="replace")
        for m in direct_op_re.finditer(text):
            lineno = text[: m.start()].count("\n") + 1
            offenders.append(f"{py_file.relative_to(MS_DIR)}:{lineno}: {m.group(0)}")
    assert offenders == [], f"Unrouted slot_party_ship_type accesses found:\n" + "\n".join(offenders)


def test_skl_driving_activated_in_place_at_reserved_9():
    names = [entry[0] for entry in mskl.skills]
    assert names[28] == "driving", f"Expected skills[28] == 'driving', got {names[28]!r}"
    assert "reserved_9" not in names
    flags = mskl.skills[28][2]
    assert not (flags & mskl.sf_inactive), "skl_driving must not have sf_inactive set"


def test_layer3_detects_duplicate_slot_in_yakuza_motorpool_vc(tmp_path):
    fake_ms = tmp_path / "module_system"
    (fake_ms / "core").mkdir(parents=True)
    (fake_ms / "systems" / "world").mkdir(parents=True)
    shutil.copy2(MS_DIR / "module_constants.py", fake_ms / "module_constants.py")
    shutil.copy2(MS_DIR / "core" / "shared_constants.py", fake_ms / "core" / "shared_constants.py")

    # Inject a colliding slot name at slot 520 inside yakuza_motorpool_vc (520..569)
    (fake_ms / "systems" / "world" / "bad_collision.py").write_text(
        "slot_party_veh_collision_test = 520\n",
        encoding="utf-8",
    )
    res = val._layer3_slot_isolation(fake_ms)
    assert res["status"] == "FAIL", "Layer 3 must fail on duplicate slot inside 520..569"
    assert any("520" in e and "yakuza_motorpool_vc" in e for e in res["errors"]), res["errors"]


def test_game_on_disembark_preserved_pending_manual_verification():
    scripts_src = (MS_DIR / "module_scripts.py").read_text(encoding="utf-8", errors="replace")
    assert '("game_on_disembark",' in scripts_src or "('game_on_disembark'," in scripts_src
