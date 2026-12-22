# -*- coding: utf-8 -*-
"""Shared menu-injection utilities for Yakuza ModMerger modules."""

TOWN_PASSAGE_GUARD_INDEX = 9  # mnu_town indices 0..8 are hardcoded scene passage targets


def inject_town_menu_option(game_menus, option_tuple, after_ids=("castle_inspect",), rename_options=None):
    """Safely inject an option into mnu_town strictly at index >= 9.

    Args:
        game_menus: ModMerger game_menus list.
        option_tuple: (option_id, conditions, text, consequences) tuple to insert.
        after_ids: Ordered tuple of anchor option IDs to insert immediately after.
        rename_options: Optional dict {option_id: new_text} for in-place label updates.
    """
    opt_id = option_tuple[0]
    for idx, m in enumerate(game_menus):
        if m[0] != "town":
            continue

        opts = list(m[5])
        if rename_options:
            for j, o in enumerate(opts):
                if o[0] in rename_options:
                    o_list = list(o)
                    o_list[2] = rename_options[o[0]]
                    opts[j] = tuple(o_list)

        if not any(o[0] == opt_id for o in opts):
            ins_pos = None
            for anchor in after_ids:
                for j, o in enumerate(opts):
                    if o[0] == anchor:
                        ins_pos = j + 1
                        break
                if ins_pos is not None:
                    break
            if ins_pos is None:
                raise RuntimeError(
                    "inject_town_menu_option: anchor(s) %r not found in mnu_town for %s"
                    % (after_ids, opt_id)
                )
            if ins_pos < TOWN_PASSAGE_GUARD_INDEX:
                raise RuntimeError(
                    "inject_town_menu_option: refused to insert %s at index %d (< %d)"
                    % (opt_id, ins_pos, TOWN_PASSAGE_GUARD_INDEX)
                )
            opts.insert(ins_pos, option_tuple)

        game_menus[idx] = (m[0], m[1], m[2], m[3], m[4], opts)
        return

    raise RuntimeError("inject_town_menu_option: menu 'town' not found in game_menus")
