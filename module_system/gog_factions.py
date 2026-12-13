# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: 1993 Osaka/Kansai faction names (preserving all Dickplomacy diplomacy)."""

FACTION_RENAME = {'deserters': 'Bankrupt Enforcers',
 'forest_bandits': 'Back-Alley Chinpira',
 'kingdom_1': 'Osaka Prefectural Police (Marubo)',
 'kingdom_2': 'Naniwa-kai (Designated Yakuza)',
 'kingdom_3': 'Nishinari Kamagasaki Union',
 'kingdom_4': 'Osaka Bay Heisei Bosozoku',
 'kingdom_5': 'Kansai Urban Bank & Recovery',
 'kingdom_6': 'Kobe Port Syndicate',
 'manhunters': 'Neighborhood Patrols',
 'mountain_bandits': 'Jiageya Thugs'}

def modmerge(var_set):
    factions = var_set["factions"]
    for idx, fac in enumerate(factions):
        fid = fac[0]
        if fid in FACTION_RENAME:
            fl = list(fac)
            fl[1] = FACTION_RENAME[fid]
            factions[idx] = tuple(fl)
