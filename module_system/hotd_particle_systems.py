# -*- coding: utf-8 -*-
"""HOTD ModMerger: restore psys_gun_flash muzzle-flash particle system (uses gunflash mesh in H.O.T.D.Effects.brf)."""
from header_particle_systems import *

hotd_particle_systems = [
    ("gun_flash", psf_billboard_3d, "gunflash",
     90, 0.3, 0.6, -0.2, 60.0, 1.5,     # num_particles, life, damping, gravity_strength, turbulance_size, turbulance_strength
     (0.0, 0.75), (1, 0),               # alpha keys
     (0.0, 0.7), (1, 0.4),              # red keys
     (0.0, 0.7), (1, 0.4),              # green keys
     (0.0, 0.7), (1, 0.4),              # blue keys
     (0, 1.5), (0.5, 11.0),             # scale keys
     (0.1, 0.1, 0.1),                   # emit box size
     (0, 0, 0),                         # emit velocity
     0.0                                # emit dir randomness
    ),
]

def modmerge(var_set):
    orig = var_set["particle_systems"]
    existing = set(p[0] for p in orig)
    for p in hotd_particle_systems:
        if p[0] not in existing:
            orig.append(p)
