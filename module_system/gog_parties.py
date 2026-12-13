# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: 1993 Osaka/Kansai/Japan names for 16 towns / 9 castles / 13 villages
(preserving all Dickplomacy map coords and keeping remaining medieval settlements with Native names)."""

PARTY_RENAME = {'castle_1': 'Nishinomiya',
 'castle_12': 'Kyobashi',
 'castle_18': 'Osaka Port (Tempozan)',
 'castle_2': 'Sakai Docks',
 'castle_20': 'Shin-Osaka Station',
 'castle_3': 'Kishiwada Honke',
 'castle_35': 'Kitashinchi',
 'castle_4': 'Yodogawa Bridge',
 'castle_5': 'Juso',
 'salt_mine': 'Maishima Abandoned Plant',
 'town_1': 'Umeda',
 'town_10': 'Nagai (Sumiyoshi)',
 'town_11': 'Amagasaki',
 'town_12': 'Higashiosaka (Fuse)',
 'town_13': 'Kyoto (Gion)',
 'town_14': 'Wakayama (Port)',
 'town_15': 'Yokohama (Kannai)',
 'town_19': 'Tennoji (Shinsekai)',
 'town_2': 'Kobe (Sannomiya)',
 'town_3': 'Suita (Senri)',
 'town_4': 'Namba (Dotonbori)',
 'town_5': 'Ashiya (Rokurokuso)',
 'town_6': 'Otemae (Police HQ)',
 'town_7': 'Honmachi (Midosuji)',
 'town_8': 'Nishinari',
 'town_9': 'Sakai (Higashi)',
 'training_ground_1': 'Naniwa Dojo',
 'village_1': 'Hozenji Yokocho',
 'village_16': 'Janjan Yokocho',
 'village_2': 'Kuromon Market',
 'village_22': 'Nakazakicho',
 'village_3': 'Amerikamura',
 'village_4': 'Tsuruhashi',
 'village_5': 'Kujo Shotengai',
 'village_6': 'Moriguchi IC',
 'village_66': 'Tenjinbashisuji',
 'village_7': 'Tengachaya',
 'village_8': 'Daito Danchi',
 'village_85': 'Shinsaibashi',
 'village_9': 'Yao Suburb'}

def modmerge(var_set):
    parties = var_set["parties"]
    for idx, p in enumerate(parties):
        pid = p[0]
        if pid in PARTY_RENAME:
            pl = list(p)
            pl[1] = PARTY_RENAME[pid]
            parties[idx] = tuple(pl)
