"""Minimal interpreter for the Warband operations used by the 1993 Osaka storyline.

Tests run the real op lists (triggers, battle hooks, menu options, finish script)
against a fake world. An operation this file does not know raises
NotImplementedError, so new story logic can never be silently skipped.
"""
import pathlib
import sys
from collections import Counter

MS_DIR = pathlib.Path(__file__).resolve().parent.parent / "module_system"
if str(MS_DIR) not in sys.path:
    sys.path.insert(0, str(MS_DIR))

import header_common as hc  # noqa: E402
import header_operations as op  # noqa: E402
import header_terrain_types as tt  # noqa: E402
import module_constants as mc  # noqa: E402

REGISTERS = {hc.reg0, hc.reg1}
FLAGS = op.neg | op.this_or_next


class World:
    """Just enough game state for the storyline."""

    def __init__(self):
        self.g = {}                      # $globals, default 0
        self.regs = {}
        self.parties = {}                # id -> {"active": bool, "template": str}
        self.next_party = 100
        self.spawn_fails = False
        self.companions = 1              # includes the player
        self.terrain = None              # None = ordinary land
        self.items = Counter()
        self.gold = 0
        self.xp = 0
        self.started, self.completed = [], []
        self.messages, self.jumps, self.calls = [], [], []
        self.returns = 0
        self.town_type = mc.spt_town

    def add_party(self, template, active=True, party_id=None):
        if party_id is None:
            party_id, self.next_party = self.next_party, self.next_party + 1
        self.parties[party_id] = {"active": active, "template": template}
        return party_id

    def kill(self, party_id):
        self.parties[party_id]["active"] = False


def _parse(ops):
    """Turn a flat op list into a tree: tuples are ops, lists are try branches."""
    root, stack = [], []
    cur = root
    for raw in ops:
        t = raw if isinstance(raw, (tuple, list)) else (raw,)
        code = t[0]
        if code == op.try_begin:
            branches = [[]]
            cur.append(branches)
            stack.append((cur, branches))
            cur = branches[0]
        elif code == op.else_try:
            branches = stack[-1][1]
            branches.append([])
            cur = branches[-1]
        elif code == op.try_end:
            cur = stack.pop()[0]
        else:
            cur.append(tuple(t))
    assert not stack, "unbalanced try_begin / try_end"
    return root


class VM:
    def __init__(self, world, scripts=()):
        self.w = world
        self.scripts = {"script_" + name: ops for name, ops in scripts}

    def run(self, ops, params=()):
        """Run a block. Returns False if a top-level condition failed."""
        return self._block(_parse(ops), {}, params)

    def _block(self, nodes, loc, params):
        pending_or = None
        for node in nodes:
            if isinstance(node, list):                  # try / else_try
                for branch in node:
                    if self._block(branch, loc, params):
                        break
                continue
            code, args = node[0], node[1:]
            result = self._op(code & ~FLAGS, args, loc, params)
            if result is None:                          # an action
                assert not code & FLAGS, "neg/this_or_next on an action"
                continue
            if code & op.neg:
                result = not result
            if pending_or is not None:
                result = result or pending_or
                pending_or = None
            if code & op.this_or_next:
                pending_or = result
            elif not result:
                return False
        return True

    def _val(self, x, loc):
        if isinstance(x, str):
            if x.startswith("$"):
                return self.w.g.get(x, 0)
            if x.startswith(":"):
                return loc[x]
            return x                                    # itm_, fac_, pt_ ... ids
        return self.w.regs.get(x, 0) if x in REGISTERS else x

    def _set(self, target, value, loc):
        if isinstance(target, str) and target.startswith("$"):
            self.w.g[target] = value
        elif isinstance(target, str):
            loc[target] = value
        else:
            self.w.regs[target] = value

    def _op(self, code, a, loc, params):
        w = self.w
        v = lambda x: self._val(x, loc)
        # conditions: return a bool
        if code == op.eq:
            return v(a[0]) == v(a[1])
        # In game, ids such as "itm_glock" are positive integers.
        num = lambda x: 1 if isinstance(v(x), str) else v(x)
        if code == op.ge:
            return num(a[0]) >= num(a[1])
        if code == op.gt:
            return num(a[0]) > num(a[1])
        if code == op.party_is_active:
            return w.parties.get(v(a[0]), {}).get("active", False)
        if code == op.player_has_item:
            return w.items[v(a[0])] > 0
        if code == op.party_slot_eq:
            return w.town_type == v(a[2])

        # actions: return None
        if code == op.assign:
            self._set(a[0], v(a[1]), loc)
        elif code == op.val_add:
            self._set(a[0], v(a[0]) + v(a[1]), loc)
        elif code == op.party_get_num_companions:
            self._set(a[0], w.companions, loc)
        elif code == op.party_get_current_terrain:
            self._set(a[0], tt.rt_plain if w.terrain is None else w.terrain, loc)
        elif code == op.party_get_template_id:
            self._set(a[0], w.parties[v(a[1])]["template"], loc)
        elif code == op.spawn_around_party:
            w.regs[hc.reg0] = -1 if w.spawn_fails else w.add_party(v(a[1]))
        elif code == op.troop_add_item:
            w.items[v(a[1])] += 1
        elif code == op.troop_remove_item:
            w.items[v(a[1])] -= 1
        elif code == op.troop_add_gold:
            w.gold += v(a[1])
        elif code == op.add_xp_to_troop:
            w.xp += v(a[0])
        elif code == op.start_quest:
            w.started.append(a[0])
        elif code == op.complete_quest:
            w.completed.append(a[0])
        elif code == op.display_message:
            w.messages.append(a[0])
        elif code == op.jump_to_menu:
            w.jumps.append(a[0])
        elif code == op.change_screen_return:
            w.returns += 1
        elif code == op.store_script_param:
            self._set(a[0], params[a[1] - 1], loc)
        elif code == op.call_script:
            args = [v(x) for x in a[1:]]
            w.calls.append((a[0], args))
            if a[0] in self.scripts:
                self.run(self.scripts[a[0]], args)
        elif code in (op.set_spawn_radius, op.party_set_ai_behavior,
                      op.party_set_ai_object, op.setup_quest_text,
                      op.str_store_faction_name, op.str_store_item_name):
            pass                                        # no effect on story state
        else:
            raise NotImplementedError("story_vm: unsupported operation %d %r" % (code, a))
        return None
