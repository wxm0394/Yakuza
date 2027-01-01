# -*- coding: utf-8 -*-
"""Yakuza Gore & Decapitation — Arterial Jet & Firearm Headshot Blood Mist Particles.

Appended strictly at the tail of `particle_systems` (leaves native `psys_game_blood`
and `psys_game_blood_2` untouched).
"""
from header_particle_systems import *

YAKUZA_GORE_PARTICLE_SYSTEMS = [
    # 1. Arterial neck blood fountain (adapted from China Seven Kingdoms psys_blood_decapitation)
    (
        "blood_decapitation",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation | psf_turn_to_velocity,
        "prt_mesh_blood_3",
        230, 1.8, 0.08, 1.0, 8.0, 10.0,     # num_particles, life, damping, gravity, turb_size, turb_strength
        (0.0, 0.65), (0.35, 0.55),          # alpha keys
        (0.1, 0.45), (1.0, 0.42),           # red keys
        (0.1, 0.35), (1.0, 0.35),           # green keys
        (0.1, 0.35), (1.0, 0.35),           # blue keys
        (0.1, 0.20), (1.0, 1.35),           # scale keys
        (0.04, 0.04, 0.01),                 # emit box size
        (0.0, 0.0, 3.0),                    # upward arterial jet velocity
        0.25,                               # emit dir randomness
        300.0,                              # rotation speed
        0.5,                                # rotation damping
    ),
    # 2. Firearm headshot expanding crimson blood mist cloud
    (
        "blood_headshot_mist",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation,
        "prt_mesh_blood_3",
        900, 0.78, 3.8, 0.25, 4.0, 3.5,     # dense suspended mist cloud with high drag
        (0.0, 0.58), (0.85, 0.0),           # alpha keys
        (0.0, 0.58), (1.0, 0.42),           # red keys
        (0.0, 0.32), (1.0, 0.28),           # green keys
        (0.0, 0.32), (1.0, 0.28),           # blue keys
        (0.0, 0.18), (1.0, 0.85),           # rapidly expanding mist cloud
        (0.06, 0.06, 0.06),                 # emit box size
        (0.15, 0.65, 0.25),                 # emit velocity
        0.85,                               # wide dispersion randomness
        160.0,                              # rotation speed
        0.4,                                # rotation damping
    ),
    # 3. Firearm headshot high-velocity directional blood droplets / exit spray
    (
        "blood_headshot_spray",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation,
        "prt_mesh_blood_1",
        1200, 0.85, 1.8, 1.2, 6.0, 4.0,     # fast ballistic exit spray droplets
        (0.0, 0.85), (0.85, 0.15),          # alpha keys
        (0.0, 0.68), (1.0, 0.55),           # red keys
        (0.0, 0.45), (1.0, 0.40),           # green keys
        (0.0, 0.45), (1.0, 0.40),           # blue keys
        (0.0, 0.020), (1.0, 0.048),         # fine high-velocity droplets
        (0.03, 0.03, 0.03),                 # emit box size
        (0.35, 1.85, 0.75),                 # high-speed spray jet
        0.75,                               # spray cone randomness
        120.0,                              # rotation speed
        0.2,                                # rotation damping
    ),
]


def modmerge(var_set):
    orig = var_set.get("particle_systems")
    if orig is None:
        return
    existing = {p[0] for p in orig}
    for p in YAKUZA_GORE_PARTICLE_SYSTEMS:
        if p[0] not in existing:
            orig.append(p)
            existing.add(p[0])
