# -*- coding: utf-8 -*-
"""
yakuza_faces_troops.py - ModMerger hook on module_troops.py
Clamps/remaps all troop face_code_1 and face_code_2 skin bits (bits 12..17 of
Block 0 = bits 204..209 of the 256-bit face code) into the valid East Asian
skin texture ranges defined in yakuza_faces_skins.py:
  - Male skins (tf_male / man_nude / undead): 0..13 (14 faces)
  - Female skins (tf_female / woman_nude / calfwoman): 0..8 (9 faces: face_01..09)
Also ensures skin1 <= skin2 when both face codes are non-zero so Warband's
random face range sampler never receives an inverted or out-of-range interval.
"""

SKIN_BIT_SHIFT = 192 + 12  # Block 0 bits 12..17
SKIN_BIT_MASK = 0x3F << SKIN_BIT_SHIFT

MALE_SKIN_COUNT = 14    # 0..13
FEMALE_SKIN_COUNT = 9   # 0..8 (face_01..face_09)


def _get_skin_idx(fc):
    return int((fc >> SKIN_BIT_SHIFT) & 0x3F)


def _set_skin_idx(fc, idx):
    return (fc & ~SKIN_BIT_MASK) | (long(idx & 0x3F) << SKIN_BIT_SHIFT)


def modmerge(var_set):
    try:
        troops = var_set["troops"]
    except KeyError:
        return

    for i, tr in enumerate(troops):
        if len(tr) <= 11:
            continue

        skin_type = int(tr[3]) & 0xF
        if skin_type in (1, 3, 5):
            pool_size = FEMALE_SKIN_COUNT
        else:
            pool_size = MALE_SKIN_COUNT

        fc1 = tr[11]
        fc2 = tr[12] if len(tr) > 12 else 0

        if not isinstance(fc1, (int, long)):
            continue
        if len(tr) > 12 and not isinstance(fc2, (int, long)):
            continue

        changed = False
        s1 = _get_skin_idx(fc1) if fc1 else 0
        s2 = _get_skin_idx(fc2) if fc2 else 0

        if fc1 and s1 >= pool_size:
            s1 = s1 % pool_size
            changed = True
        if fc2 and s2 >= pool_size:
            s2 = s2 % pool_size
            changed = True

        # Keep [s1, s2] ordered when both face codes are active
        if fc1 and fc2 and s1 > s2:
            s1, s2 = s2, s1
            changed = True

        if changed:
            new_tr = list(tr)
            if fc1:
                new_tr[11] = _set_skin_idx(fc1, s1)
            if len(new_tr) > 12 and fc2:
                new_tr[12] = _set_skin_idx(fc2, s2)
            troops[i] = tuple(new_tr)
