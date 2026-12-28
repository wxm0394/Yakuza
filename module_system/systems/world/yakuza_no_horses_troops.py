# -*- coding: utf-8 -*-
"""1993 Osaka No-Horses & No-Cavalry Post-Merge Purge (Troops).

Strips `tf_mounted`, `tf_guarantee_horse`, and all non-vehicle horse items from
every troop in the mod (factions, mercenaries, outlaws, lords, caravans, patrols,
arena/tournament troops) while preserving:
  - Modern highway vehicle drivers (`kanjo_driver_s13`, `kanjo_driver_hiace`)
  - All horse/riding skeletons & animations for future bicycle support.
"""
from header_items import *
from header_troops import *

ALLOWED_VEHICLE_DRIVER_TROOPS = {
    "kanjo_driver_s13",
    "kanjo_driver_hiace",
}


def _collect_banned_horse_items(items=None):
    """Return (banned_indices, banned_names) for all non-`hw_car_` itp_type_horse items."""
    banned_indices = set()
    banned_names = set()

    if items is None:
        import module_items
        items = module_items.items

    for idx, it in enumerate(items):
        iid = it[0]
        if iid.startswith("hw_car_"):
            continue
        if (it[3] & 0xFF) == itp_type_horse:
            banned_indices.add(idx)
            banned_names.add(iid)
            banned_names.add("itm_" + iid)

    try:
        import ID_items
    except ImportError:
        ID_items = None

    if ID_items is not None:
        for name in list(banned_names):
            val = getattr(ID_items, name, None)
            if isinstance(val, int):
                banned_indices.add(val)

    return banned_indices, banned_names


def _is_banned_item_entry(entry, banned_indices, banned_names) -> bool:
    item_ref = entry[0] if isinstance(entry, tuple) else entry
    if isinstance(item_ref, int):
        return item_ref in banned_indices
    if isinstance(item_ref, str):
        return item_ref in banned_names
    # Handle W.R.E.C.K. item reference objects (e.g. itm.saddle_horse)
    ref_name = getattr(item_ref, "name", None)
    if ref_name and (ref_name in banned_names or ("itm_" + ref_name) in banned_names):
        return True
    try:
        return int(item_ref) in banned_indices
    except Exception:
        return False


def modmerge(var_set):
    troops = var_set.get("troops")
    if troops is None:
        return
    banned_indices, banned_names = _collect_banned_horse_items(var_set.get("items"))
    strip_mask = ~(tf_mounted | tf_guarantee_horse)
    for idx, trp in enumerate(troops):
        tid = trp[0]
        if tid in ALLOWED_VEHICLE_DRIVER_TROOPS:
            continue
        is_tuple = isinstance(trp, tuple)
        mutable = list(trp) if is_tuple else trp
        mutable[3] = mutable[3] & strip_mask
        if isinstance(mutable[7], list) and (banned_indices or banned_names):
            mutable[7] = [
                e for e in mutable[7]
                if not _is_banned_item_entry(e, banned_indices, banned_names)
            ]
        if is_tuple:
            troops[idx] = tuple(mutable)
