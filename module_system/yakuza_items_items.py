# -*- coding: utf-8 -*-
"""1993 Osaka Items ModMerger: delist medieval/black-powder gear, Japanize trade goods, and add storyline quest items."""
from header_items import *
from header_item_modifiers import *
import hotd_items, gf_items, rvr_items

# 1. Remaining medieval trade goods -> 1993 post-bubble Japanese commodities
GOODS_RENAME = {
    "raw_flax":       "Industrial Packaging Twine",
    "wool_cloth":     "Tailored Suit Wool",
    "raw_silk":       "Kyoto Nishijin Silk",
    "raw_dyes":       "Industrial Paint & Ink",
    "raw_leather":    "Imported Cowhide Leather",
    "leatherwork":    "Designer Leather Bags",
    "raw_date_fruit": "Imported Dried Fruit",
}

# 2. Explicit black-powder / antique firearms to delist from 1993 Osaka shops (item IDs kept for save compatibility)
BLACK_POWDER_DELIST = set([
    "flintlock_pistol", "flintlock_pistol_1", "flintlock_pisto2",
    "arquebus", "blunderbus", "matchlock_1", "matchlock_2",
    "flintlock_rifle", "jezail_rifle", "handgonne",
    "musket", "musket_small",
])

# 3. Core GoG modern weapons/clothing/ammo that MUST stay buyable in Osaka shops
GOG_KEEP_MERCH = set([
    "marubo_trench", "bubble_double_suit", "dokajan_jacket", "tokko_fuku",
    "armani_fixer_suit", "shikomizue", "koban_baton", "shoulder_phone",
    "riot_shield", "riot_helmet", "gang_shield", "police_hat", "balaclava",
    "workmanhelmet", "steel_bat", "mini_baseball_bat", "buckie_bottle",
    "ak47", "pistol", "walther", "sawshot", "sniperrifle", "cartridges",
    "strange_sword", "strange_short_sword", "strange_great_sword",
    "knife", "butchering_knife", "cleaver", "hammer", "brick", "plank",
    "iron_staff", "madhat", "bigsawblade",
])

# 4. Storyline quest items (non-merchandise, unique)
YAKUZA_QUEST_ITEMS = [
    ["kurogane_ledger", "Kurogane Finance Toichi Ledger", [("book_b", 0)],
     itp_type_goods|itp_unique, 0, 1, weight(1)|abundance(0), 0],
]


def _collect_pack_ids():
    keep = set(GOG_KEEP_MERCH)
    for mod in (hotd_items, gf_items, rvr_items):
        lst = []
        mod.modmerge({"items": lst})
        for it in lst:
            keep.add(it[0])
    return keep


def modmerge(var_set):
    items = var_set["items"]
    modern_ids = _collect_pack_ids()

    for idx, it in enumerate(items):
        iid = it[0]
        changed = False
        it_list = list(it)

        # Rename remaining medieval trade goods
        if iid in GOODS_RENAME:
            it_list[1] = GOODS_RENAME[iid]
            changed = True

        flags = it_list[3]
        itype = flags & 0xFF

        # Delist antique black-powder firearms
        if iid in BLACK_POWDER_DELIST and (flags & itp_merchandise):
            it_list[3] = flags & ~itp_merchandise
            changed = True
        # Delist Native medieval weapons/armor/horses/bows/crossbows/shields (preserve goods, books, bullets, and all modern packs)
        elif (flags & itp_merchandise) and (iid not in modern_ids) and (itype not in (itp_type_goods, itp_type_book, itp_type_bullets)):
            it_list[3] = flags & ~itp_merchandise
            changed = True

        if changed:
            items[idx] = tuple(it_list) if isinstance(it, tuple) else it_list

    # Append storyline quest items right before items_end
    existing_ids = set(it[0] for it in items)
    insert_idx = len(items)
    for idx, it in enumerate(items):
        if it[0] == "items_end":
            insert_idx = idx
            break
    to_add = [it for it in YAKUZA_QUEST_ITEMS if it[0] not in existing_ids]
    if to_add:
        items[insert_idx:insert_idx] = to_add
