# -*- coding: utf-8 -*-
"""Yakuza Gore & Decapitation — Male & Female Neck Stump Head Armor Items.

Appended strictly AFTER `itm_items_end` to guarantee:
  1. Zero index shift for all existing save-game items (including `itm_untitled`).
  2. Never appears in merchant shop inventories (`try_for_range, ..., 0, itm_items_end`).
  3. Includes `itp_covers_head | itp_covers_beard | itp_covers_hair` so severed heads
     never leave floating hair/beards above the bloody anatomical neck stump.
"""
from header_items import *
from module_items import weight, abundance, head_armor, body_armor, leg_armor, imodbits_none

YAKUZA_GORE_ITEMS = [
    (
        "decap_neck_stump_male",
        "Severed Neck Stump",
        [("yakusa_neck_stump_m", 0)],
        itp_type_head_armor | itp_fit_to_head | itp_covers_head | itp_covers_beard | itp_covers_hair,
        0,
        0,
        weight(0.0) | abundance(0) | head_armor(0) | body_armor(0) | leg_armor(0),
        imodbits_none,
    ),
    (
        "decap_neck_stump_female",
        "Severed Neck Stump",
        [("yakusa_neck_stump_f", 0)],
        itp_type_head_armor | itp_fit_to_head | itp_covers_head | itp_covers_beard | itp_covers_hair,
        0,
        0,
        weight(0.0) | abundance(0) | head_armor(0) | body_armor(0) | leg_armor(0),
        imodbits_none,
    ),
]


def modmerge(var_set):
    orig = var_set.get("items")
    if orig is None:
        return
    existing = {it[0] for it in orig}
    for it in YAKUZA_GORE_ITEMS:
        if it[0] not in existing:
            orig.append(it)
            existing.add(it[0])
