# -*- coding: utf-8 -*-
"""
yakuza_faces_skins.py - ModMerger hook on module_skins.py
Replaces all 6 skins (man, woman, man_nude, woman_nude, undead, calfwoman)
with 100% East Asian / Japanese face material pools already loaded in
Resource/H.O.T.D.Faces_New.brf (+ Native manface_asian1..3) and locks hair
color palettes to East Asian black / dark brown (following Meio1493 S4 policy).
"""

EAST_ASIAN_MALE_HAIR = [0xff171313, 0xff0c0d19, 0xff19100c]
EAST_ASIAN_MALE_OLD_HAIR = [0xff171313, 0xff0c0d19, 0xff2f180e]
EAST_ASIAN_FEMALE_HAIR = [0xff171313, 0xff0c0d19, 0xff19100c, 0xff2f180e]
EAST_ASIAN_FEMALE_OLD_HAIR = [0xff171313, 0xff0c0d19, 0xff19100c]

# 14 East Asian / Japanese male faces (indices 0..13)
# - Indices 0..7: young/mid-age modern Japanese/East Asian faces so all random
#   soldiers with fc1..fc2 skin spans in 0..7 naturally vary across 8 Asian faces.
# - Indices 8..10: preserve Native manface_asian1..3 at their original indices.
# - Indices 11..13: additional Japanese young/older/senior faces.
EAST_ASIAN_MALE_FACES = [
    ("HOTD_Face_Japanese_Guy_1",      0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Japanese_Guy_2",      0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Japanese_Guy_3",      0xffe0e8e8, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Japanese_Guy_4",      0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Asian_guy",           0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Korean_Criminal_1",   0xffdceded, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Korean_Criminal_2",   0xffdceded, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_School_Boys_1",       0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("manface_asian1",                0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("manface_asian2",                0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("manface_asian3",                0xffd5d0c8, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_School_Boys_2",       0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
    ("HOTD_Face_Old_Japanese_man",    0xffd8dcd6, ["hair_blonde"], EAST_ASIAN_MALE_OLD_HAIR),
    ("HOTD_Face_Shinzo_Abe",          0xffe0e4de, ["hair_blonde"], EAST_ASIAN_MALE_HAIR),
]

# 5 East Asian / Japanese female faces (indices 0..4)
EAST_ASIAN_FEMALE_FACES = [
    ("HOTD_Face_Japanese_Woman_1",       0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("HOTD_Face_Japanese_Woman_2",       0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("HOTD_Face_Japanese_School_Girl_1", 0xffe8dfe5, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("HOTD_Face_Korean_Woman",           0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("HOTD_Face_Older_Japanese_Woman",   0xffdfdfdf, ["hair_blonde"], EAST_ASIAN_FEMALE_OLD_HAIR),
]

MALE_SKIN_NAMES = set(["man", "man_nude", "undead"])
FEMALE_SKIN_NAMES = set(["woman", "woman_nude", "calfwoman"])


def modmerge(var_set):
    try:
        skins = var_set["skins"]
    except KeyError:
        return

    for idx, skin in enumerate(skins):
        skin_name = skin[0]
        if skin_name in MALE_SKIN_NAMES:
            new_skin = list(skin)
            new_skin[11] = list(EAST_ASIAN_MALE_FACES)
            skins[idx] = tuple(new_skin)
        elif skin_name in FEMALE_SKIN_NAMES:
            new_skin = list(skin)
            new_skin[11] = list(EAST_ASIAN_FEMALE_FACES)
            skins[idx] = tuple(new_skin)
