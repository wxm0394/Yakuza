# -*- coding: utf-8 -*-
"""Minimal deterministic Warband mission-script VM for highway vehicle & physics tests.

Directly executes real operation lists from `systems.world.yakuza_highway_battle_scripts`
and `yakuza_highway_battle_mission_templates` against an in-memory scene world.
Any unimplemented opcode raises NotImplementedError so logic can never be silently skipped.
"""
import copy
import dataclasses
import math
import pathlib
import sys
from typing import Dict, List, Optional, Tuple

MS_DIR = pathlib.Path(__file__).resolve().parent.parent / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
from systems.world import yakuza_highway_battle_scene_props as hw_props_mod  # noqa: E402
from systems.world import yakuza_highway_battle_scripts as hw_scripts_mod  # noqa: E402

FLAGS = op.neg | op.this_or_next

REG_IDS = {getattr(hc, f"reg{i}"): i for i in range(64) if hasattr(hc, f"reg{i}")}
POS_IDS = {getattr(hc, f"pos{i}"): i for i in range(64) if hasattr(hc, f"pos{i}")}

# Contiguous prop-kind IDs matching exact compiled order in yakuza_highway_battle_scene_props.py
PROP_KIND_LIST = [f"spr_{row[0]}" for row in hw_props_mod.scene_props]
PROP_KIND_TO_ID = {name: idx for idx, name in enumerate(PROP_KIND_LIST)}


@dataclasses.dataclass
class Pos:
    """World pose in meters + Euler angles in degrees (Z-up right-handed)."""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    rx: float = 0.0
    ry: float = 0.0
    rz: float = 0.0

    def clone(self) -> "Pos":
        return Pos(self.x, self.y, self.z, self.rx, self.ry, self.rz)


@dataclasses.dataclass
class Agent:
    agent_id: int
    is_human: bool = True
    is_player: bool = False
    active: bool = True
    alive: bool = True
    team: int = 0
    pos: Pos = dataclasses.field(default_factory=Pos)
    speed: Tuple[float, float, float] = (0.0, 0.0, 0.0)  # m/s in (vx, vy, vz)
    rider: int = -1
    horse: int = -1
    anim: str = "anim_stand"
    speed_factor: int = 100
    slots: Dict[int, int] = dataclasses.field(default_factory=dict)
    damage_taken: List[Tuple[int, int]] = dataclasses.field(default_factory=list)


@dataclasses.dataclass
class PropInst:
    inst_id: int
    kind_id: int
    kind_name: str
    valid: bool = True
    pos: Pos = dataclasses.field(default_factory=Pos)
    hp: int = 1000
    slots: Dict[int, int] = dataclasses.field(default_factory=dict)
    damage_log: List[Tuple[int, int]] = dataclasses.field(default_factory=list)
    playing_sounds: List[str] = dataclasses.field(default_factory=list)


class HighwayWorld:
    """In-memory Warband mission state for highway chase, collision & camera tests."""

    def __init__(self, ground_z: float = 1.8):
        self.ground_z = ground_z
        self.now_sec = 0
        self.now_ms = 0
        self.fp_mult = 100
        self.g: Dict[str, int] = {}
        self.regs: Dict[int, int] = {}
        self.pos_regs: Dict[int, Pos] = {}
        self.agents: Dict[int, Agent] = {}
        self.props: Dict[int, PropInst] = {}
        self.props_by_kind: Dict[int, List[int]] = {}
        self.player_agent: int = -1
        self._next_agent_id = 1
        self._next_prop_id = 1

        # Telemetry logs for strict runtime assertions
        self.cam_mode_calls: List[int] = []
        self.cam_positions: List[Pos] = []
        self.sounds: List[Tuple[str, Pos]] = []
        self.particles: List[Tuple[str, Pos, int]] = []
        self.messages: List[str] = []
        self.speed_factor_log: List[Tuple[int, int]] = []

    def set_time(self, sec: int, ms: Optional[int] = None) -> None:
        self.now_sec = int(sec)
        self.now_ms = int(sec * 1000) if ms is None else int(ms)

    def add_agent(
        self,
        *,
        is_human: bool = True,
        is_player: bool = False,
        team: int = 0,
        x: float = 0.0,
        y: float = 0.0,
        z: Optional[float] = None,
        speed: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        slots: Optional[Dict[int, int]] = None,
    ) -> Agent:
        aid = self._next_agent_id
        self._next_agent_id += 1
        ag = Agent(
            agent_id=aid,
            is_human=is_human,
            is_player=is_player,
            team=team,
            pos=Pos(x, y, self.ground_z if z is None else z),
            speed=speed,
            slots=dict(slots or {}),
        )
        self.agents[aid] = ag
        if is_player:
            self.player_agent = aid
        return ag

    def add_prop(
        self,
        kind_name: str,
        *,
        x: float = 0.0,
        y: float = 0.0,
        z: Optional[float] = None,
        hp: int = 1000,
        slots: Optional[Dict[int, int]] = None,
    ) -> PropInst:
        assert kind_name in PROP_KIND_TO_ID, f"Unknown prop kind {kind_name!r}"
        kid = PROP_KIND_TO_ID[kind_name]
        pid = self._next_prop_id
        self._next_prop_id += 1
        inst = PropInst(
            inst_id=pid,
            kind_id=kid,
            kind_name=kind_name,
            pos=Pos(x, y, self.ground_z if z is None else z),
            hp=hp,
            slots=dict(slots or {}),
        )
        self.props[pid] = inst
        self.props_by_kind.setdefault(kid, []).append(pid)
        return inst

    def get_pos_reg(self, pos_idx: int) -> Pos:
        p = self.pos_regs.get(pos_idx)
        if p is None:
            p = Pos()
            self.pos_regs[pos_idx] = p
        return p


def _parse(ops):
    """Parse flat Warband op list into nested try/else/loop AST."""
    root, stack = [], []
    cur = root
    for raw in ops:
        t = raw if isinstance(raw, (tuple, list)) else (raw,)
        code = t[0]
        if code == op.try_begin:
            node = ("try", [[]])
            cur.append(node)
            stack.append((cur, node))
            cur = node[1][0]
        elif code == op.else_try:
            assert stack and stack[-1][1][0] == "try", "else_try outside try_begin"
            branches = stack[-1][1][1]
            branches.append([])
            cur = branches[-1]
        elif code in (op.try_for_range, op.try_for_agents):
            node = ("loop", code, t[1:], [])
            cur.append(node)
            stack.append((cur, node))
            cur = node[3]
        elif code == op.try_end:
            assert stack, "unmatched try_end"
            cur = stack.pop()[0]
        else:
            cur.append(("op", tuple(t)))
    assert not stack, "unbalanced try_begin / try_for_* / try_end"
    return root


def _trunc_div(a: int, b: int) -> int:
    return int(a / b)


class HighwayVM:
    def __init__(self, world: HighwayWorld, scripts=None):
        self.w = world
        src_scripts = hw_scripts_mod.scripts if scripts is None else scripts
        self.scripts = {f"script_{name}": _parse(ops) for name, ops in src_scripts}

    def call(self, script_name: str, *params) -> bool:
        key = script_name if script_name.startswith("script_") else f"script_{script_name}"
        assert key in self.scripts, f"Unknown script {key!r}"
        return self._block(self.scripts[key], {}, params)

    def run_ops(self, ops, params=()) -> bool:
        return self._block(_parse(ops), {}, params)

    def _val(self, x, loc):
        if isinstance(x, str):
            if x.startswith("$"):
                return self.w.g.get(x, 0)
            if x.startswith(":"):
                return loc.get(x, 0)
            if x in PROP_KIND_TO_ID:
                return PROP_KIND_TO_ID[x]
            return x
        if x in REG_IDS:
            return self.w.regs.get(REG_IDS[x], 0)
        if x in POS_IDS:
            return POS_IDS[x]
        return x

    def _set(self, target, value, loc):
        if isinstance(target, str):
            if target.startswith("$"):
                self.w.g[target] = int(value) if isinstance(value, bool) else value
                return
            if target.startswith(":"):
                loc[target] = int(value) if isinstance(value, bool) else value
                return
        if target in REG_IDS:
            self.w.regs[REG_IDS[target]] = int(value) if isinstance(value, bool) else value
            return
        raise AssertionError(f"Unsupported assignment target: {target!r}")

    def _block(self, nodes, loc, params) -> bool:
        pending_or = None
        for node in nodes:
            kind = node[0]
            if kind == "try":
                assert pending_or is None, "dangling this_or_next before try_begin"
                for branch in node[1]:
                    if self._block(branch, loc, params):
                        break
                continue
            if kind == "loop":
                assert pending_or is None, "dangling this_or_next before loop"
                _, lcode, largs, body = node
                if lcode == op.try_for_range:
                    var, lo, hi = largs
                    lo_v = int(self._val(lo, loc))
                    hi_v = int(self._val(hi, loc))
                    for iv in range(lo_v, hi_v):
                        self._set(var, iv, loc)
                        self._block(body, loc, params)
                elif lcode == op.try_for_agents:
                    (var,) = largs
                    for aid in sorted(self.w.agents.keys()):
                        self._set(var, aid, loc)
                        self._block(body, loc, params)
                else:
                    raise NotImplementedError(f"Unsupported loop opcode {lcode}")
                continue

            raw_op = node[1]
            code, args = raw_op[0], raw_op[1:]
            res = self._exec_op(code & ~FLAGS, args, loc, params)
            if res is None:
                assert not (code & FLAGS), f"neg/this_or_next used on action {code & ~FLAGS}"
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

    def _exec_op(self, code: int, args, loc, params):
        w = self.w
        val = lambda x: self._val(x, loc)

        # --- Script invocation & params ---
        if code == op.store_script_param:
            dst, idx = args
            self._set(dst, params[int(idx) - 1], loc)
            return None
        if code == op.call_script:
            sname = args[0]
            cparams = tuple(val(a) for a in args[1:])
            self.call(sname, *cparams)
            return None

        # --- Comparisons ---
        if code == op.eq:
            return val(args[0]) == val(args[1])
        if code == op.neq:
            return val(args[0]) != val(args[1])
        if code == op.gt:
            return val(args[0]) > val(args[1])
        if code == op.ge:
            return val(args[0]) >= val(args[1])
        if code == op.lt:
            return val(args[0]) < val(args[1])
        if code == op.le:
            return val(args[0]) <= val(args[1])
        if code == op.is_between:
            v, lo, hi = val(args[0]), val(args[1]), val(args[2])
            return lo <= v < hi

        # --- Arithmetic & assignments ---
        if code == op.assign:
            self._set(args[0], val(args[1]), loc)
            return None
        if code == op.store_add:
            self._set(args[0], val(args[1]) + val(args[2]), loc)
            return None
        if code == op.store_sub:
            self._set(args[0], val(args[1]) - val(args[2]), loc)
            return None
        if code == op.store_mul:
            self._set(args[0], val(args[1]) * val(args[2]), loc)
            return None
        if code == op.store_div:
            self._set(args[0], _trunc_div(val(args[1]), val(args[2])), loc)
            return None
        if code == op.val_add:
            self._set(args[0], val(args[0]) + val(args[1]), loc)
            return None
        if code == op.val_sub:
            self._set(args[0], val(args[0]) - val(args[1]), loc)
            return None
        if code == op.val_mul:
            self._set(args[0], val(args[0]) * val(args[1]), loc)
            return None
        if code == op.val_div:
            self._set(args[0], _trunc_div(val(args[0]), val(args[1])), loc)
            return None
        if code == op.val_abs:
            self._set(args[0], abs(val(args[0])), loc)
            return None
        if code == op.val_max:
            self._set(args[0], max(val(args[0]), val(args[1])), loc)
            return None
        if code == op.val_clamp:
            # Warband val_clamp(var, lo, hi) clamps into [lo, hi - 1]
            v, lo, hi = val(args[0]), val(args[1]), val(args[2])
            self._set(args[0], max(lo, min(hi - 1, v)), loc)
            return None

        # --- Timers & fixed-point ---
        if code == op.set_fixed_point_multiplier:
            w.fp_mult = int(val(args[0]))
            return None
        if code == op.store_mission_timer_a:
            self._set(args[0], w.now_sec, loc)
            return None
        if code == op.store_mission_timer_a_msec:
            self._set(args[0], w.now_ms, loc)
            return None

        # --- Position math ---
        if code == op.init_position:
            w.pos_regs[val(args[0])] = Pos()
            return None
        if code == op.copy_position:
            w.pos_regs[val(args[0])] = w.get_pos_reg(val(args[1])).clone()
            return None
        if code == op.position_get_x:
            p = w.get_pos_reg(val(args[1]))
            self._set(args[0], int(round(p.x * w.fp_mult)), loc)
            return None
        if code == op.position_get_y:
            p = w.get_pos_reg(val(args[1]))
            self._set(args[0], int(round(p.y * w.fp_mult)), loc)
            return None
        if code == op.position_get_z:
            p = w.get_pos_reg(val(args[1]))
            self._set(args[0], int(round(p.z * w.fp_mult)), loc)
            return None
        if code == op.position_set_x:
            w.get_pos_reg(val(args[0])).x = val(args[1]) / float(w.fp_mult)
            return None
        if code == op.position_set_y:
            w.get_pos_reg(val(args[0])).y = val(args[1]) / float(w.fp_mult)
            return None
        if code == op.position_set_z:
            w.get_pos_reg(val(args[0])).z = val(args[1]) / float(w.fp_mult)
            return None
        if code == op.position_move_x:
            w.get_pos_reg(val(args[0])).x += val(args[1]) / 100.0
            return None
        if code == op.position_move_y:
            w.get_pos_reg(val(args[0])).y += val(args[1]) / 100.0
            return None
        if code == op.position_move_z:
            w.get_pos_reg(val(args[0])).z += val(args[1]) / 100.0
            return None
        if code == op.position_rotate_x:
            w.get_pos_reg(val(args[0])).rx += val(args[1])
            return None
        if code == op.position_set_z_to_ground_level:
            w.get_pos_reg(val(args[0])).z = w.ground_z
            return None
        if code == op.get_distance_between_positions:
            p1 = w.get_pos_reg(val(args[1]))
            p2 = w.get_pos_reg(val(args[2]))
            d_m = math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2 + (p1.z - p2.z) ** 2)
            self._set(args[0], int(round(d_m * 100.0)), loc)
            return None
        if code == op.position_transform_position_to_local:
            parent = w.get_pos_reg(val(args[1]))
            child = w.get_pos_reg(val(args[2]))
            w.pos_regs[val(args[0])] = Pos(child.x - parent.x, child.y - parent.y, child.z - parent.z)
            return None

        # --- Agent ops ---
        if code == op.get_player_agent_no:
            self._set(args[0], w.player_agent, loc)
            return None
        if code == op.agent_is_active:
            ag = w.agents.get(val(args[0]))
            return bool(ag and ag.active)
        if code == op.agent_is_alive:
            ag = w.agents.get(val(args[0]))
            return bool(ag and ag.alive)
        if code == op.agent_is_human:
            ag = w.agents.get(val(args[0]))
            return bool(ag and ag.is_human)
        if code == op.agent_is_non_player:
            ag = w.agents.get(val(args[0]))
            return bool(ag and not ag.is_player)
        if code == op.agent_get_slot:
            ag = w.agents[val(args[1])]
            self._set(args[0], ag.slots.get(val(args[2]), 0), loc)
            return None
        if code == op.agent_set_slot:
            w.agents[val(args[0])].slots[val(args[1])] = val(args[2])
            return None
        if code == op.agent_slot_eq:
            ag = w.agents[val(args[0])]
            return ag.slots.get(val(args[1]), 0) == val(args[2])
        if code == op.agent_slot_ge:
            ag = w.agents[val(args[0])]
            return ag.slots.get(val(args[1]), 0) >= val(args[2])
        if code == op.agent_get_rider:
            self._set(args[0], w.agents[val(args[1])].rider, loc)
            return None
        if code == op.agent_get_horse:
            self._set(args[0], w.agents[val(args[1])].horse, loc)
            return None
        if code == op.agent_get_team:
            self._set(args[0], w.agents[val(args[1])].team, loc)
            return None
        if code == op.agent_get_position:
            w.pos_regs[val(args[0])] = w.agents[val(args[1])].pos.clone()
            return None
        if code == op.agent_set_position:
            w.agents[val(args[0])].pos = w.get_pos_reg(val(args[1])).clone()
            return None
        if code == op.agent_get_speed:
            vx, vy, vz = w.agents[val(args[1])].speed
            w.pos_regs[val(args[0])] = Pos(vx, vy, vz)
            return None
        if code == op.agent_get_animation:
            self._set(args[0], w.agents[val(args[1])].anim, loc)
            return None
        if code == op.agent_set_animation:
            w.agents[val(args[0])].anim = val(args[1])
            return None
        if code == op.agent_set_horse_speed_factor:
            aid, fac = val(args[0]), int(val(args[1]))
            w.agents[aid].speed_factor = fac
            w.speed_factor_log.append((aid, fac))
            return None
        if code == op.agent_deliver_damage_to_agent:
            atk, tgt, dmg = val(args[0]), val(args[1]), int(val(args[2]))
            w.agents[tgt].damage_taken.append((atk, dmg))
            return None

        # --- Scene prop ops ---
        if code == op.scene_prop_get_num_instances:
            self._set(args[0], len(w.props_by_kind.get(val(args[1]), ())), loc)
            return None
        if code == op.scene_prop_get_instance:
            inst_id = w.props_by_kind[val(args[1])][val(args[2])]
            self._set(args[0], inst_id, loc)
            return None
        if code == op.prop_instance_is_valid:
            p = w.props.get(val(args[0]))
            return bool(p and p.valid)
        if code == op.prop_instance_get_position:
            w.pos_regs[val(args[0])] = w.props[val(args[1])].pos.clone()
            return None
        if code == op.prop_instance_set_position:
            w.props[val(args[0])].pos = w.get_pos_reg(val(args[1])).clone()
            return None
        if code == op.scene_prop_get_slot:
            p = w.props[val(args[1])]
            self._set(args[0], p.slots.get(val(args[2]), 0), loc)
            return None
        if code == op.scene_prop_set_slot:
            w.props[val(args[0])].slots[val(args[1])] = val(args[2])
            return None
        if code == op.scene_prop_slot_eq:
            p = w.props[val(args[0])]
            return p.slots.get(val(args[1]), 0) == val(args[2])
        if code == op.prop_instance_receive_damage:
            pid, atk, dmg = val(args[0]), val(args[1]), int(val(args[2]))
            p = w.props[pid]
            p.hp -= dmg
            p.damage_log.append((atk, dmg))
            return None
        if code == op.prop_instance_play_sound:
            pid, snd = val(args[0]), val(args[1])
            w.props[pid].playing_sounds.append(snd)
            return None
        if code == op.prop_instance_stop_sound:
            w.props[val(args[0])].playing_sounds.clear()
            return None

        # --- Camera, FX, audio & messages ---
        if code == op.mission_cam_set_mode:
            w.cam_mode_calls.append(int(val(args[0])))
            return None
        if code == op.mission_cam_set_position:
            w.cam_positions.append(w.get_pos_reg(val(args[0])).clone())
            return None
        if code == op.particle_system_burst:
            w.particles.append((val(args[0]), w.get_pos_reg(val(args[1])).clone(), int(val(args[2]))))
            return None
        if code == op.play_sound_at_position:
            w.sounds.append((val(args[0]), w.get_pos_reg(val(args[1])).clone()))
            return None
        if code == op.display_message:
            w.messages.append(str(val(args[0])))
            return None

        raise NotImplementedError(f"Unimplemented Warband opcode {code} with args {args!r}")
