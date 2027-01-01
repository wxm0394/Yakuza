# -*- coding: utf-8 -*-
"""Yakuza Unified Firearms FX — Muzzle Flash, Heavy Smoke Trail, 3D Ejected Shell Casings & Impact Sparks.

Inspired by Ardennes Offensive (3D tumbling brass casings & bullet impact dust) and
Barbed Wire (smokeless powder lingering smoke trails & cone muzzle sparks).
Appended strictly at the tail of `particle_systems` (leaves all native/gore IDs untouched).
"""
from header_particle_systems import *

YAKUZA_FIREARM_PARTICLE_SYSTEMS = [
    # 1. Compact high-intensity pistol muzzle flash
    (
        "muzzle_flash_pistol",
        psf_billboard_3d | psf_randomize_rotation | psf_always_emit,
        "gunflash",
        75, 0.11, 0.5, 0.0, 10.0, 0.5,
        (0.0, 0.85), (1.0, 0.0),
        (0.0, 1.00), (1.0, 0.85),
        (0.0, 0.82), (1.0, 0.45),
        (0.0, 0.45), (1.0, 0.10),
        (0.0, 0.45), (0.6, 2.20),
        (0.03, 0.03, 0.03),
        (0.0, 1.2, 0.0),
        0.15,
        180.0, 0.2,
    ),
    # 2. Bright rifle / SMG directional muzzle flash
    (
        "muzzle_flash_rifle",
        psf_billboard_3d | psf_randomize_rotation | psf_always_emit,
        "gunflash",
        110, 0.14, 0.5, 0.0, 10.0, 0.5,
        (0.0, 0.90), (1.0, 0.0),
        (0.0, 1.00), (1.0, 0.90),
        (0.0, 0.78), (1.0, 0.40),
        (0.0, 0.35), (1.0, 0.05),
        (0.0, 0.85), (0.55, 4.20),
        (0.05, 0.05, 0.05),
        (0.0, 2.2, 0.0),
        0.12,
        220.0, 0.2,
    ),
    # 3. Heavy shotgun / high-caliber blast flash
    (
        "muzzle_flash_shotgun",
        psf_billboard_3d | psf_randomize_rotation | psf_always_emit,
        "gunflash",
        160, 0.17, 0.4, 0.0, 12.0, 0.8,
        (0.0, 0.95), (1.0, 0.0),
        (0.0, 1.00), (1.0, 0.85),
        (0.0, 0.70), (1.0, 0.30),
        (0.0, 0.25), (1.0, 0.02),
        (0.0, 1.40), (0.55, 6.80),
        (0.08, 0.08, 0.08),
        (0.0, 2.8, 0.0),
        0.20,
        240.0, 0.2,
    ),
    # 4. High-velocity unburnt powder muzzle sparks cone (Barbed Wire psys_rifle_sparks inspired)
    (
        "muzzle_sparks_cone",
        psf_billboard_3d | psf_randomize_size | psf_turn_to_velocity | psf_always_emit,
        "prt_sparks_mesh_1",
        240, 0.12, 1.8, 0.15, 0.0, 0.0,
        (0.0, 0.95), (1.0, 0.0),
        (0.0, 1.00), (1.0, 0.85),
        (0.0, 0.78), (1.0, 0.40),
        (0.0, 0.25), (1.0, 0.05),
        (0.0, 0.065), (1.0, 0.025),
        (0.04, 0.04, 0.04),
        (0.0, 14.0, 0.0),
        0.28,
        0.0, 0.0,
    ),
    # 5. Light modern smokeless gun smoke (pistols, SMGs, suppressed weapons)
    (
        "gun_smoke_light",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation,
        "prtcl_dust_a",
        55, 1.65, 2.2, -0.14, 35.0, 1.6,
        (0.0, 0.38), (0.75, 0.0),
        (0.0, 0.76), (1.0, 0.68),
        (0.0, 0.76), (1.0, 0.68),
        (0.0, 0.78), (1.0, 0.72),
        (0.0, 0.32), (0.85, 2.10),
        (0.04, 0.04, 0.04),
        (0.0, 1.8, 0.18),
        0.35,
        85.0, 0.25,
    ),
    # 6. Realistic heavy gun smoke & lingering barrel trail (Ardennes + Barbed Wire inspired)
    (
        "gun_smoke_heavy_trail",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation,
        "prtcl_dust_a",
        85, 4.40, 2.5, -0.09, 75.0, 2.8,
        (0.0, 0.46), (0.55, 0.18),
        (0.0, 0.84), (1.0, 0.74),
        (0.0, 0.83), (1.0, 0.74),
        (0.0, 0.82), (1.0, 0.75),
        (0.0, 0.60), (0.65, 4.80),
        (0.06, 0.06, 0.06),
        (0.0, 4.0, 0.28),
        0.55,
        95.0, 0.28,
    ),
    # 7. 3D tumbling brass pistol shell casing (Ardennes Offensive 45acp/9mm physics arc)
    (
        "shell_eject_pistol",
        psf_randomize_rotation,
        "ykz_shell_pistol",
        1, 1.25, 0.0, 1.15, 0.0, 0.0,
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.01, 0.01, 0.01),
        (2.4, -0.8, 2.1),
        0.18,
        480.0, 0.4,
    ),
    # 8. 3D tumbling bottleneck rifle brass casing (strong rightward + slightly rearward ejection)
    (
        "shell_eject_rifle",
        psf_randomize_rotation,
        "ykz_shell_rifle",
        1, 1.40, 0.0, 1.15, 0.0, 0.0,
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.01, 0.01, 0.01),
        (3.3, -1.1, 2.5),
        0.16,
        540.0, 0.4,
    ),
    # 9. 3D tumbling 12GA red+brass shotgun hull (Barbed Wire inspired)
    (
        "shell_eject_shotgun",
        psf_randomize_rotation,
        "ykz_shell_shotgun",
        1, 1.55, 0.0, 1.10, 0.0, 0.0,
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.0, 1.0), (1.0, 1.0),
        (0.01, 0.01, 0.01),
        (2.8, -0.9, 2.1),
        0.15,
        420.0, 0.5,
    ),
    # 10. Bullet impact sparks (hard surface / metal / concrete ricochet burst)
    (
        "bullet_impact_sparks",
        psf_billboard_3d | psf_randomize_size | psf_turn_to_velocity | psf_always_emit,
        "prt_sparks_mesh_1",
        180, 0.36, 1.2, 0.95, 4.0, 2.0,
        (0.0, 1.00), (0.95, 0.0),
        (0.0, 1.00), (1.0, 0.95),
        (0.0, 0.85), (1.0, 0.45),
        (0.0, 0.35), (1.0, 0.05),
        (0.0, 0.075), (1.0, 0.020),
        (0.04, 0.04, 0.04),
        (0.0, 0.0, 5.2),
        1.65,
        140.0, 0.2,
    ),
    # 11. Bullet impact dust puff (Ardennes Offensive psys_bullet_hit inspired)
    (
        "bullet_impact_dust",
        psf_billboard_3d | psf_randomize_size | psf_randomize_rotation,
        "prtcl_dust_a",
        260, 1.15, 6.5, 0.18, 3.0, 18.0,
        (0.0, 0.80), (1.0, 0.0),
        (0.0, 0.85), (1.0, 0.78),
        (0.0, 0.82), (1.0, 0.74),
        (0.0, 0.76), (1.0, 0.68),
        (0.0, 0.45), (0.45, 2.30),
        (0.05, 0.05, 0.05),
        (0.0, 0.0, 4.5),
        1.85,
        110.0, 0.2,
    ),
]


def modmerge(var_set):
    orig = var_set.get("particle_systems")
    if orig is None:
        return
    existing = {p[0] for p in orig}
    for p in YAKUZA_FIREARM_PARTICLE_SYSTEMS:
        if p[0] not in existing:
            orig.append(p)
            existing.add(p[0])
