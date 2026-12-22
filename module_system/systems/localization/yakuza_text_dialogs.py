# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Scottish & Calradian/Medieval English dialogs."""
from systems.localization.yakuza_text_util import clean_en_text

def modmerge(var_set):
    dialogs = var_set["dialogs"]
    for idx, d in enumerate(dialogs):
        dl = list(d)
        if len(dl) > 3:
            dl[3] = clean_en_text(dl[3])
        dialogs[idx] = dl if isinstance(d, list) else tuple(dl)
