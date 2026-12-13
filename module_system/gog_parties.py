# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: 1993 Osaka settlement names (preserving all Dickplomacy map coords)."""

PARTY_RENAME = {'castle_12': 'Kyobashi',
 'castle_18': 'Osaka Port (Tempozan)',
 'castle_35': 'Kitashinchi',
 'castle_5': 'Juso',
 'salt_mine': 'Maishima Abandoned Plant',
 'town_1': 'Umeda',
 'town_19': 'Tennoji (Shinsekai)',
 'town_4': 'Namba (Dotonbori)',
 'town_6': 'Otemae (Police HQ)',
 'town_8': 'Nishinari',
 'training_ground_1': 'Naniwa Dojo',
 'village_1': 'Hozenji Yokocho',
 'village_16': 'Janjan Yokocho',
 'village_2': 'Kuromon Market',
 'village_22': 'Nakazakicho',
 'village_3': 'Amerikamura',
 'village_4': 'Tsuruhashi',
 'village_66': 'Tenjinbashisuji',
 'village_85': 'Shinsaibashi'}

def modmerge(var_set):
    parties = var_set["parties"]
    for idx, p in enumerate(parties):
        pid = p[0]
        if pid in PARTY_RENAME:
            pl = list(p)
            pl[1] = PARTY_RENAME[pid]
            parties[idx] = tuple(pl)
