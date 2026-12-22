# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean medieval English game menu text & options."""
from systems.localization.yakuza_text_util import clean_en_text

def modmerge(var_set):
    menus = var_set["game_menus"]
    for idx, m in enumerate(menus):
        ml = list(m)
        ml[2] = clean_en_text(ml[2])
        if len(ml) > 5 and isinstance(ml[5], list):
            new_opts = []
            for opt in ml[5]:
                ol = list(opt)
                if len(ol) > 2:
                    ol[2] = clean_en_text(ol[2])
                new_opts.append(tuple(ol))
            ml[5] = new_opts
        menus[idx] = tuple(ml)
