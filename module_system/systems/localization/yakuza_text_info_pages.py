# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Dickplomacy medieval English encyclopedia pages."""
from systems.localization.yakuza_text_util import clean_en_text

def modmerge(var_set):
    pages = var_set["info_pages"]
    for idx, p in enumerate(pages):
        pl = list(p)
        pl[1] = clean_en_text(pl[1])
        if len(pl) > 2:
            pl[2] = clean_en_text(pl[2])
        pages[idx] = tuple(pl)
