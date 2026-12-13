# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: dedicated 3D gunshot sounds + GoG prop SFX."""
from header_sounds import *

new_sounds = [
    ("gog_pistol", sf_priority_10|sf_vol_10, ["gog_pistol.ogg"]),
    ("gog_ak47", sf_priority_10|sf_vol_10, ["gog_ak47.ogg"]),
    ("gog_shotgun", sf_priority_10|sf_vol_10, ["gog_shotgun.ogg"]),
    ("gog_rifle", sf_priority_10|sf_vol_10, ["gog_rifle.ogg"]),
    ("gog_nailgun", sf_priority_10|sf_vol_10, ["gog_nailgun.ogg"]),
]

def modmerge(var_set):
    sounds = var_set["sounds"]
    existing = set(s[0] for s in sounds)
    for idx, s in enumerate(sounds):
        if s[0] == "dummy_hit":
            sounds[idx] = ("dummy_hit", s[1], ["getitupye.ogg", "getitupye.ogg"])
        elif s[0] == "dummy_destroyed":
            sounds[idx] = ("dummy_destroyed", s[1], ["machinescreech.ogg"])
    for ns in new_sounds:
        if ns[0] not in existing:
            sounds.append(ns)
