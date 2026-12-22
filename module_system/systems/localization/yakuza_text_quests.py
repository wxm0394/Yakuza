# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean medieval English quest titles & descriptions."""
from systems.localization.yakuza_text_util import clean_en_text

def modmerge(var_set):
    quests = var_set["quests"]
    for idx, q in enumerate(quests):
        ql = list(q)
        ql[1] = clean_en_text(ql[1])
        if len(ql) > 3:
            ql[3] = clean_en_text(ql[3])
        quests[idx] = tuple(ql)
