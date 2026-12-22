# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean residual English faction names."""
from systems.localization.yakuza_text_util import clean_en_text

EXTRA_FACTION_RENAME = {
    'khergits': 'Naniwa Outskirts',
    'dark_knights': 'Night Syndicate',
    'robber_knights': 'Yakuza Enforcers',
    'peasant_rebels': 'Angry Residents',
    'undeads': 'Unregistered Outlaws',
    'culture_1': 'Osaka Police Style',
    'culture_2': 'Naniwa-kai Style',
    'culture_3': 'Kamagasaki Union Style',
    'culture_4': 'Osaka Bay Bosozoku Style',
    'culture_5': 'Kansai Urban Bank Style',
    'culture_6': 'Kobe Port Syndicate Style',
}

def modmerge(var_set):
    factions = var_set["factions"]
    for idx, f in enumerate(factions):
        fl = list(f)
        fid = fl[0]
        if fid in EXTRA_FACTION_RENAME:
            fl[1] = EXTRA_FACTION_RENAME[fid]
        else:
            fl[1] = clean_en_text(fl[1])
        factions[idx] = tuple(fl)
