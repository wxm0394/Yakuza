# -*- coding: utf-8 -*-
"""HOTD ModMerger: original sounds."""
from header_sounds import *

new_sounds = [
    ('ar10sound', 2720, ['new_ar10_sound.ogg']),
    ('glocksound', 2720, ['new_glock_sound.ogg']),
    ('m16sound', 2720, ['new_m16_sound.ogg']),
    ('mp5sound', 2720, ['new_mp5_sound.ogg']),
    ('mossberg930sound', 2720, ['new_shotgun_sound.ogg']),
    ('browningcynergysound', 2720, ['new_shotgun_sound.ogg']),
    ('mk12sprsound', 2720, ['new_sniper_sound.ogg']),
    ('smithandwessonsound', 2720, ['new_smith_and_wesson_sound.ogg']),
    ('clotpistolsound', 2720, ['new_colt_1911_sound.ogg']),
    ('berettasound', 2720, ['new_beretta_sound.ogg']),
    ('sigsauersound', 2720, ['new_sig_sauer_sound.ogg']),
    ('uspsound', 2720, ['new_usp_sound.ogg']),
    ('nail_gun_sound', 2720, ['nail_gun_shot.ogg']),
    ('thugsaudiosound', 2561, ['thugsaudiosound.ogg']),
    ('protesteraudiosound', 2561, ['protesteraudiosound.ogg']),
    ('fridge_humming', 2179, ['freezer-hum-1.ogg']),
    ('go_go_heaven', 2177, ['cityhunterGoGoHeaven.ogg']),
    ('zombie_sounds', 2560, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
    ('zombie_hit', 2672, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
    ('zombie_grunt', 1120, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
    ('zombie_grunt_long', 2128, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
    ('zombie_yell', 2144, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
    ('zombie_victory', 2640, ['zombie_breath.ogg', 'zombie_death_moan_adult.ogg', 'zombie_male_moan_school.ogg', 'zombie_moan_at_fast_food_place.ogg', 'zombie_moans.ogg', 'zombie_male_moan_yawn.ogg', 'zombie_moans_school.ogg', 'zombie_teacher_yawns.ogg', 'zombie_teacher_moans.ogg', 'zombies_moaning_at_gas_station.ogg']),
]

def modmerge(var_set):
    sounds = var_set["sounds"]
    existing = set(s[0] for s in sounds)
    for ns in new_sounds:
        if ns[0] not in existing:
            sounds.append(ns)
            existing.add(ns[0])
