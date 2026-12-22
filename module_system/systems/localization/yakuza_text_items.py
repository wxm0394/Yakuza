# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Calradian faction prefixes & tournament tags from English item names."""
from systems.localization.yakuza_text_util import clean_en_text

def modmerge(var_set):
    items = var_set["items"]
    for idx, it in enumerate(items):
        il = list(it)
        il[1] = clean_en_text(il[1])
        items[idx] = tuple(il)
