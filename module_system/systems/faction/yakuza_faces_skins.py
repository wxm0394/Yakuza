# -*- coding: utf-8 -*-
"""
yakuza_faces_skins.py - ModMerger hook on module_skins.py
Replaces all 6 skins (man, woman, man_nude, woman_nude, undead, calfwoman)
with 100% East Asian / Japanese head meshes, face textures, and black hair:
- Male skins (man, man_nude, undead): East Asian head mesh `east_head`
  (with 28 morph frames + lod1..lod3 in Resource/yakuza_heads.brf) + 14 East
  Asian male face materials (H.O.T.D.Faces_New.brf + Native manface_asian1..3).
- Female skins (woman, woman_nude, calfwoman): Meio1493 high-detail East Asian
  head mesh `female_head_diaochan` + calibrated 28 face morph keys + 9 East
  Asian female face materials `face_01..face_09` (Resource/yakuza_heads.brf).
- Locks all hair color palettes to East Asian black / dark brown (Meio1493 S4 policy).
"""

EAST_ASIAN_MALE_HAIR = [0xff171313, 0xff0c0d19, 0xff19100c]
EAST_ASIAN_MALE_OLD_HAIR = [0xff171313, 0xff0c0d19, 0xff2f180e]
EAST_ASIAN_FEMALE_HAIR = [0xff171313, 0xff0c0d19, 0xff19100c, 0xff2f180e]

# 14 East Asian / Japanese male faces (indices 0..13)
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

# Calibrated 28 face morph keys for Meio1493 `female_head_diaochan`
DIAOCHAN_WOMAN_FACE_KEYS = [
    (10,  0, -1.0,  1.0, "Chin_Forward"),
    (20,  0, -0.6,  0.6, "Jaw_Width"),
    (30,  0, -0.5,  0.5, "Mouth_Width"),
    (40,  0, -0.7,  0.7, "Jaw_Position"),
    (50,  0, -0.5,  0.5, "Cheeks"),
    (60,  0, -1.5,  1.5, "Nose_Height"),
    (70,  0, -0.5,  0.5, "Nose_Width"),
    (80,  0,  1.5, -1.5, "Nose_Size"),
    (90,  0, -0.5,  0.5, "Nose_Bridge"),
    (100, 0, -0.5,  0.5, "Cheek_Bones"),
    (110, 0,  1.0, -1.0, "Eye_to_Eye_Dist"),
    (120, 0, -1.3,  1.3, "Eye_Shape"),
    (130, 0, -1.5,  1.5, "Eye_Depth"),
    (140, 0, -1.2,  1.2, "Eyelids"),
    (150, 0, -1.4,  1.4, "Eye_Width"),
    (160, 0, -1.2,  1.2, "Eyebrow_Position"),
    (170, 0, -1.2,  1.2, "Eyebrow_Height"),
    (180, 0, -1.5,  1.5, "Eyebrow_Shape"),
    (190, 0, -0.4,  0.4, "Face_Width"),
    (200, 0, -0.5,  0.5, "Face_Depth"),
    (210, 0, -0.5,  0.8, "Face_Ratio"),
    (220, 0, -1.0,  1.0, "Chin_Shape"),
    (230, 0,  0.8, -0.8, "Chin_Size"),
    (240, 0, -1.0,  1.0, "Nose_Shape"),
    (250, 0, -1.4,  1.4, "Eyebrow_Depth"),
    (260, 0,  0.5, -0.5, "Temple_Width"),
    (270, 0,  0.9, -0.9, "Mouth-Nose_Distance"),
    (280, 0, -1.0,  1.0, "Post-Edit"),
]

# 9 East Asian / Japanese female faces (indices 0..8) from Resource/yakuza_heads.brf
EAST_ASIAN_FEMALE_FACES = [
    ("face_01", 0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_02", 0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_03", 0xffe8dfe5, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_04", 0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_05", 0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_06", 0xffe8dfe5, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_07", 0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_08", 0xffe3e8ef, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
    ("face_09", 0xffe3e8e1, ["hair_blonde"], EAST_ASIAN_FEMALE_HAIR),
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
            # Keep Dickplomacy nude body mesh (malebody/malefoot_l/m_handL) for man_nude bed scenes
            if skin_name != "man_nude":
                new_skin[2] = "yakuza_native_man_body"
                new_skin[3] = "yakuza_native_man_calf_l"
                new_skin[4] = "yakuza_native_m_handL"
            new_skin[5] = "east_head"
            new_skin[11] = list(EAST_ASIAN_MALE_FACES)
            new_skin[14] = 0.96
            skins[idx] = tuple(new_skin)
        elif skin_name in FEMALE_SKIN_NAMES:
            new_skin = list(skin)
            # Keep Dickplomacy nude body mesh (femalebody/femalefoot_l/f_handL) for woman_nude bed scenes
            if skin_name != "woman_nude":
                new_skin[2] = "yakuza_native_woman_body"
                new_skin[3] = "yakuza_native_woman_calf_l"
                new_skin[4] = "yakuza_native_f_handL"
            new_skin[5] = "female_head_diaochan"
            new_skin[6] = list(DIAOCHAN_WOMAN_FACE_KEYS)
            new_skin[11] = list(EAST_ASIAN_FEMALE_FACES)
            new_skin[14] = 0.94
            skins[idx] = tuple(new_skin)
