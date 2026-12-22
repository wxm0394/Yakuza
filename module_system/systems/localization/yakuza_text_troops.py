# -*- coding: utf-8 -*-
"""Yakuza ModMerger: fix Arwa pretender & clean medieval English troop titles."""
from systems.localization.yakuza_text_util import clean_en_text

EXACT_TROOP_RENAME = {
    'kingdom_6_pretender': ('Reiko Kanzaki', 'Reiko Kanzaki'),
    'black_khergit_horseman': ('Black Bosozoku Rider', 'Black Bosozoku Riders'),
    'khergit_tribesman': ('Kamagasaki Day-Laborer', 'Kamagasaki Day-Laborers'),
    'khergit_skirmisher': ('Kamagasaki Picket', 'Kamagasaki Pickets'),
    'khergit_horseman': ('Kamagasaki Biker', 'Kamagasaki Bikers'),
    'khergit_horse_archer': ('Kamagasaki Drive-By', 'Kamagasaki Drive-Bys'),
    'khergit_veteran_horse_archer': ('Kamagasaki Veteran Gunner', 'Kamagasaki Veteran Gunners'),
    'khergit_lancer': ('Kamagasaki Shock Enforcer', 'Kamagasaki Shock Enforcers'),
}

def modmerge(var_set):
    troops = var_set["troops"]
    for idx, t in enumerate(troops):
        tl = list(t)
        tid = tl[0]
        if tid in EXACT_TROOP_RENAME:
            tl[1], tl[2] = EXACT_TROOP_RENAME[tid]
        else:
            tl[1] = clean_en_text(tl[1])
            tl[2] = clean_en_text(tl[2])
        troops[idx] = tuple(tl)
