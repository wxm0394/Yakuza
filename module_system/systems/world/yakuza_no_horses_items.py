# -*- coding: utf-8 -*-
"""1993 Osaka No-Horses Post-Merge Purge (Items).

Removes `itp_merchandise` from all medieval/legacy `itp_type_horse` items so horses
never appear in town shops, stables, or loot tables, while preserving:
  - All 12 modern driveable vehicles (`hw_car_*`)
  - All item IDs (zero save/compile breakage)
  - All horse skeletons & riding animations (`skel_horse`, `anim_horse`, `ride_*`)
    for future bicycle integration.
"""
from header_items import *


def modmerge(var_set):
    items = var_set.get("items")
    if items is None:
        return
    for idx, it in enumerate(items):
        item_id = it[0]
        if item_id.startswith("hw_car_"):
            continue
        flags = it[3]
        if (flags & 0xFF) == itp_type_horse and (flags & itp_merchandise):
            if isinstance(it, tuple):
                mutable = list(it)
                mutable[3] = flags & ~itp_merchandise
                items[idx] = tuple(mutable)
            else:
                it[3] = flags & ~itp_merchandise
