# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Scottish & Calradian/Medieval English strings."""
from systems.localization.yakuza_text_util import clean_en_text

EXACT_STRING_OVERRIDES = {
    'order_attack_success': 'Your men fought like true sons of Osaka -- and won the street!',
}

def modmerge(var_set):
    strings = var_set["strings"]
    for idx, s in enumerate(strings):
        sl = list(s)
        if sl[0] in EXACT_STRING_OVERRIDES:
            sl[1] = EXACT_STRING_OVERRIDES[sl[0]]
        else:
            sl[1] = clean_en_text(sl[1])
        strings[idx] = tuple(sl)
