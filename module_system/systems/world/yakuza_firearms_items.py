# -*- coding: utf-8 -*-
"""Yakuza Unified Firearms FX — Centralized Weapon Attack & Bullet Impact Rewriter.

Runs via ModMerger AFTER all item packs (Native, GoG, HOTD, GF, Yakuza Gear) and
replaces / populates `ti_on_weapon_attack` on EVERY firearm and `ti_on_missile_hit`
on EVERY bullet item without shifting a single item ID (100% save-game compatible).

Fixes & Upgrades:
  - Restores missing firing triggers on all 17 silent modern guns in `yakuza_gear_items.py`
    (Desert Eagle, UZI, AP-10, TEC-9, MP5A3, SPAS-12, MP5K, MP5SD2, Walther PPK Silenced, etc.).
  - Fixes mismatched sounds & particles across GoG (walther AK sound, pistol torch fire,
    shotgun dummy smoke) and GF (all rifles/SMGs sharing pistol sound & y=27 offset).
  - Applies dynamic class-accurate muzzle & ejection-port offsets, tiered muzzle flash,
    unburnt powder sparks, realistic light/heavy gun smoke trails, 3D tumbling shell ejection
    (omitted on revolvers, double-barrels, nail guns & black-powder weapons), recoil/autofire
    notification, and bullet-impact sparks + dust on all 4 ammunition types.
"""
from header_common import *
from header_items import *
from header_operations import *
from header_triggers import *
from core.shared_constants import (
    FIREARM_CLASS_BLACKPOWDER,
    FIREARM_CLASS_NAILGUN,
    FIREARM_CLASS_PISTOL,
    FIREARM_CLASS_REVOLVER,
    FIREARM_CLASS_RIFLE,
    FIREARM_CLASS_SHOTGUN_DB,
    FIREARM_CLASS_SHOTGUN_PUMP,
    FIREARM_CLASS_SMG,
    FIREARM_CLASS_SNIPER,
    FIREARM_CLASS_SUPPRESSED_PISTOL,
    FIREARM_CLASS_SUPPRESSED_SMG,
    FIREARM_MODE_BURST_3,
    FIREARM_MODE_FULL_AUTO,
    FIREARM_MODE_SINGLE,
)

# Profile format:
#   item_id -> (
#       cls, sound_id,
#       muzzle_x, muzzle_y, muzzle_z,
#       eject_x, eject_y, eject_z,
#       fire_mode, rpm_ms, recoil_pitch_x100, shake_amp, spread_x100
#   )
# Coordinates are in weapon-local cm (X=right, Y=forward along barrel, Z=up).
FIREARM_PROFILES = {
    # ---------------- GoG Modern Pack (fixed sounds, offsets & particles) ----------------
    "pistol":       (FIREARM_CLASS_REVOLVER,     "snd_gog_pistol",          18,  36, 5,   0,  0, 0, FIREARM_MODE_SINGLE,    0, 125,  42,  80),
    "walther":      (FIREARM_CLASS_PISTOL,       "snd_gog_pistol",          18,  38, 5,  20, 16, 7, FIREARM_MODE_SINGLE,    0,  95,  34,  80),
    "sniperrifle":  (FIREARM_CLASS_SHOTGUN_PUMP, "snd_gog_shotgun",          2,  92, 6,   8, 36, 8, FIREARM_MODE_SINGLE,    0, 260, 110, 150),
    "sawshot":      (FIREARM_CLASS_SHOTGUN_DB,   "snd_gog_shotgun",          4,  58, 5,   0,  0, 0, FIREARM_MODE_SINGLE,    0, 280, 120, 180),
    "rifle":        (FIREARM_CLASS_RIFLE,        "snd_gog_rifle",            0, 102, 6,   6, 38, 8, FIREARM_MODE_FULL_AUTO, 135, 145, 58, 120),
    "ak47":         (FIREARM_CLASS_RIFLE,        "snd_gog_ak47",             0, 100, 6,   6, 36, 8, FIREARM_MODE_FULL_AUTO, 145, 165, 68, 145),
    "nailgun":      (FIREARM_CLASS_NAILGUN,      "snd_gog_nailgun",         18,  34, 4,   0,  0, 0, FIREARM_MODE_SINGLE,    0,  35,  14,  60),

    # ---------------- HOTD Modern Pack (preserves unique sounds + adds smoke/shells/recoil/autofire) ----------------
    "ar10_rifle":                 (FIREARM_CLASS_RIFLE,        "snd_ar10sound",            0, 106, 6,  6, 38, 8, FIREARM_MODE_BURST_3,   155, 185,  76, 135),
    "ar10_rifle_sniper_scope":    (FIREARM_CLASS_SNIPER,       "snd_ar10sound",            0, 108, 6,  6, 38, 8, FIREARM_MODE_SINGLE,      0, 210,  86,  60),
    "ar10_rifle_sightless":       (FIREARM_CLASS_RIFLE,        "snd_ar10sound",            0, 104, 6,  6, 38, 8, FIREARM_MODE_BURST_3,   155, 185,  76, 145),
    "nail_gun_with_wooden_stock": (FIREARM_CLASS_NAILGUN,      "snd_nail_gun_sound",       0,  82, 5,  0,  0, 0, FIREARM_MODE_FULL_AUTO, 160,  40,  16,  90),
    "m16_rifle":                  (FIREARM_CLASS_RIFLE,        "snd_m16sound",             0, 106, 6,  6, 38, 8, FIREARM_MODE_FULL_AUTO, 125, 140,  56, 115),
    "m16_rifle_basic_scope":      (FIREARM_CLASS_RIFLE,        "snd_m16sound",             0, 106, 6,  6, 38, 8, FIREARM_MODE_BURST_3,   125, 140,  56,  95),
    "m16_rifle_rifle_scope":      (FIREARM_CLASS_RIFLE,        "snd_m16sound",             0, 108, 6,  6, 38, 8, FIREARM_MODE_BURST_3,   130, 145,  58,  85),
    "mp5":                        (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  76, 6,  8, 32, 8, FIREARM_MODE_FULL_AUTO, 110, 105,  42, 130),
    "mp5_cqc":                    (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  72, 6,  8, 30, 8, FIREARM_MODE_FULL_AUTO, 105, 100,  40, 135),
    "scopedshotgun":              (FIREARM_CLASS_SHOTGUN_PUMP, "snd_mossberg930sound",     0, 104, 6,  8, 36, 8, FIREARM_MODE_SINGLE,      0, 265, 112, 140),
    "browningcynergy":            (FIREARM_CLASS_SHOTGUN_PUMP, "snd_browningcynergysound", 0, 104, 6,  8, 36, 8, FIREARM_MODE_SINGLE,      0, 255, 108, 140),
    "mk12spr":                    (FIREARM_CLASS_SNIPER,       "snd_mk12sprsound",         0, 108, 6,  6, 38, 8, FIREARM_MODE_SINGLE,      0, 200,  84,  55),
    "mossberg930":                (FIREARM_CLASS_SHOTGUN_PUMP, "snd_mossberg930sound",     0, 102, 6,  8, 36, 8, FIREARM_MODE_SINGLE,      0, 265, 112, 150),
    "smithandwesson":             (FIREARM_CLASS_REVOLVER,     "snd_smithandwessonsound", 20,  40, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 145,  52,  80),
    "nail_gun":                   (FIREARM_CLASS_NAILGUN,      "snd_nail_gun_sound",      18,  34, 4,  0,  0, 0, FIREARM_MODE_SINGLE,      0,  32,  12,  65),
    "coltpistol":                 (FIREARM_CLASS_PISTOL,       "snd_clotpistolsound",     20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0, 110,  40,  80),
    "glock":                      (FIREARM_CLASS_PISTOL,       "snd_glocksound",          20,  36, 6, 22, 16, 8, FIREARM_MODE_SINGLE,      0,  90,  32,  80),
    "beretta":                    (FIREARM_CLASS_PISTOL,       "snd_berettasound",        20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0,  92,  34,  80),
    "sigsauer":                   (FIREARM_CLASS_PISTOL,       "snd_sigsauersound",       20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0,  95,  35,  80),
    "usp":                        (FIREARM_CLASS_PISTOL,       "snd_uspsound",            20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0, 105,  38,  80),
    "smithandwessonm500":         (FIREARM_CLASS_REVOLVER,     "snd_smithandwessonsound", 20,  44, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 220,  90,  90),
    "sawnoffshotgun":             (FIREARM_CLASS_SHOTGUN_DB,   "snd_mossberg930sound",    18,  46, 5,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 290, 125, 190),

    # ---------------- The Godfather Pack (fixed sounds, offsets, SMG autofire & shells) ----------------
    "flintlock_pisto2":           (FIREARM_CLASS_BLACKPOWDER,  "snd_pistol_shot",         18,  38, 5,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 165,  65, 120),
    "m1911":                      (FIREARM_CLASS_PISTOL,       "snd_clotpistolsound",     20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0, 110,  40,  80),
    "m1911a1":                    (FIREARM_CLASS_PISTOL,       "snd_clotpistolsound",     20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0, 110,  40,  80),
    "brownings":                  (FIREARM_CLASS_PISTOL,       "snd_berettasound",        20,  38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0,  95,  35,  80),
    "keerte1":                    (FIREARM_CLASS_REVOLVER,     "snd_smithandwessonsound", 20,  38, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 130,  48,  85),
    "kerte":                      (FIREARM_CLASS_REVOLVER,     "snd_smithandwessonsound", 20,  38, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 130,  48,  85),
    "weisen":                     (FIREARM_CLASS_REVOLVER,     "snd_smithandwessonsound", 20,  40, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 140,  50,  85),
    "tompson1928":                (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  82, 6,  8, 34, 8, FIREARM_MODE_FULL_AUTO, 115, 120,  48, 155),
    "tompson1928s":               (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  80, 6,  8, 34, 8, FIREARM_MODE_FULL_AUTO, 115, 120,  48, 155),
    "tompson1928b":               (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  82, 6,  8, 34, 8, FIREARM_MODE_FULL_AUTO, 115, 120,  48, 155),
    "tompson1928h":               (FIREARM_CLASS_SMG,          "snd_mp5sound",             2,  80, 6,  8, 34, 8, FIREARM_MODE_FULL_AUTO, 115, 120,  48, 155),
    "musket":                     (FIREARM_CLASS_BLACKPOWDER,  "snd_pistol_shot",          0, 108, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 220,  88, 130),
    "musket_small":               (FIREARM_CLASS_BLACKPOWDER,  "snd_pistol_shot",          0,  94, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 200,  80, 130),
    "xiandan":                    (FIREARM_CLASS_SHOTGUN_DB,   "snd_gog_shotgun",          2,  92, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 275, 118, 175),
    "m1903":                      (FIREARM_CLASS_SNIPER,       "snd_gog_rifle",            0, 108, 6,  6, 38, 8, FIREARM_MODE_SINGLE,      0, 220,  92,  65),
    "m1903_sniper":               (FIREARM_CLASS_SNIPER,       "snd_mk12sprsound",         0, 110, 6,  6, 38, 8, FIREARM_MODE_SINGLE,      0, 230,  95,  50),
    "browningb":                  (FIREARM_CLASS_RIFLE,        "snd_ar10sound",            0, 106, 6,  6, 38, 8, FIREARM_MODE_BURST_3,   150, 190,  78, 140),

    # ---------------- Yakuza Gear Pack (17 previously silent modern guns — FULL FX + AUTOFIRE!) ----------------
    "ykz_npc_coltnavy":                (FIREARM_CLASS_REVOLVER,          "snd_smithandwessonsound", 20, 42, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 145,  54,  90),
    "ykz_Beaumont_Adams_Revolver":     (FIREARM_CLASS_REVOLVER,          "snd_smithandwessonsound", 20, 40, 6,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 145,  54,  90),
    "ykz_molvat_pistol":               (FIREARM_CLASS_PISTOL,            "snd_glocksound",          20, 36, 6, 22, 16, 8, FIREARM_MODE_SINGLE,      0,  90,  34,  80),
    "ykz_itami_pistol":                (FIREARM_CLASS_PISTOL,            "snd_gog_pistol",          20, 36, 6, 22, 16, 8, FIREARM_MODE_SINGLE,      0,  92,  34,  80),
    "ykz_itami_pistol_2":              (FIREARM_CLASS_PISTOL,            "snd_sigsauersound",       20, 38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0,  96,  36,  80),
    "ykz_pistol_walther_ppk_sil":      (FIREARM_CLASS_SUPPRESSED_PISTOL, "snd_nail_gun_sound",      20, 46, 6, 22, 16, 8, FIREARM_MODE_SINGLE,      0,  55,  20,  65),
    "ykz_pistol_snubnosed_revolver":   (FIREARM_CLASS_REVOLVER,          "snd_gog_pistol",          18, 32, 5,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 135,  48,  95),
    "ykz_special_pistol_1":            (FIREARM_CLASS_PISTOL,            "snd_clotpistolsound",     20, 38, 6, 22, 18, 8, FIREARM_MODE_SINGLE,      0, 108,  38,  75),
    "ykz_pistol_desert_eagle":         (FIREARM_CLASS_RIFLE,             "snd_smithandwessonsound", 20, 44, 6, 22, 20, 8, FIREARM_MODE_SINGLE,      0, 210,  86,  90),
    "ykz_smg_uzi":                     (FIREARM_CLASS_SMG,               "snd_mp5sound",            18, 48, 6, 20, 24, 8, FIREARM_MODE_FULL_AUTO, 105, 110,  44, 165),
    "ykz_smg_ap10":                    (FIREARM_CLASS_SMG,               "snd_mp5sound",            18, 46, 6, 20, 22, 8, FIREARM_MODE_FULL_AUTO, 100, 112,  46, 175),
    "ykz_smg_tec9":                    (FIREARM_CLASS_SMG,               "snd_mp5sound",            18, 48, 6, 20, 24, 8, FIREARM_MODE_FULL_AUTO, 108, 110,  44, 170),
    "ykz_smg_mp5a3":                   (FIREARM_CLASS_SMG,               "snd_mp5sound",             2, 76, 6,  8, 32, 8, FIREARM_MODE_FULL_AUTO, 110, 105,  42, 125),
    "ykz_shotgun_maesen_spas12":       (FIREARM_CLASS_SHOTGUN_PUMP,      "snd_mossberg930sound",     2, 92, 6,  8, 36, 8, FIREARM_MODE_SINGLE,      0, 270, 115, 155),
    "ykz_double_barrel_shotgun_short": (FIREARM_CLASS_SHOTGUN_DB,        "snd_gog_shotgun",          4, 62, 5,  0,  0, 0, FIREARM_MODE_SINGLE,      0, 285, 122, 185),
    "ykz_smg_hk_mp5k":                 (FIREARM_CLASS_SMG,               "snd_mp5sound",             4, 62, 6,  8, 28, 8, FIREARM_MODE_FULL_AUTO, 100, 102,  42, 145),
    "ykz__ARMAS_SMG_MP5SD2":           (FIREARM_CLASS_SUPPRESSED_SMG,    "snd_nail_gun_sound",       2, 84, 6,  8, 32, 8, FIREARM_MODE_FULL_AUTO, 110,  72,  26, 110),

    # ---------------- Legacy Delisted Black-Powder Firearms ----------------
    "flintlock_pistol":   (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot", 18,  38, 5, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 165, 65, 120),
    "flintlock_pistol_1": (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot", 18,  38, 5, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 165, 65, 120),
    "arquebus":           (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0, 108, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 220, 88, 130),
    "blunderbus":         (FIREARM_CLASS_BLACKPOWDER, "snd_gog_shotgun",  0,  86, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 260, 110, 180),
    "matchlock_1":        (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0, 110, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 220, 88, 130),
    "matchlock_2":        (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0, 110, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 220, 88, 130),
    "flintlock_rifle":    (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0, 110, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 225, 90, 120),
    "jezail_rifle":       (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0, 116, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 230, 92, 110),
    "handgonne":          (FIREARM_CLASS_BLACKPOWDER, "snd_pistol_shot",  0,  92, 6, 0, 0, 0, FIREARM_MODE_SINGLE, 0, 240, 98, 150),
}


def _default_profile_for_type(itype):
    if itype == itp_type_pistol:
        return (FIREARM_CLASS_PISTOL, "snd_gog_pistol", 18, 38, 5, 20, 16, 7, FIREARM_MODE_SINGLE, 0, 95, 34, 80)
    return (FIREARM_CLASS_RIFLE, "snd_gog_rifle", 0, 102, 6, 6, 38, 8, FIREARM_MODE_SINGLE, 0, 160, 64, 110)


def _build_weapon_attack_trigger(item_id, prof):
    cls, sound_id, mx, my, mz, ex, ey, ez, _mode, _rpm, _pitch, _shake, _spread = prof
    ops = [
        (store_trigger_param_1, ":attacker"),
        (play_sound, sound_id),
        (copy_position, pos2, pos1),
    ]
    if mx:
        ops.append((position_move_x, pos1, mx))
    if my:
        ops.append((position_move_y, pos1, my))
    if mz:
        ops.append((position_move_z, pos1, mz))

    # Class-tiered muzzle flash, powder sparks & realistic smoke trail
    if cls in (FIREARM_CLASS_SUPPRESSED_PISTOL, FIREARM_CLASS_SUPPRESSED_SMG):
        ops.append((particle_system_burst, "psys_muzzle_flash_pistol", pos1, 4))
        ops.append((particle_system_burst, "psys_gun_smoke_light", pos1, 8))
    elif cls == FIREARM_CLASS_NAILGUN:
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 4))
        ops.append((particle_system_burst, "psys_gun_smoke_light", pos1, 5))
    elif cls in (FIREARM_CLASS_PISTOL, FIREARM_CLASS_REVOLVER):
        ops.append((particle_system_burst, "psys_muzzle_flash_pistol", pos1, 14))
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 8))
        ops.append((particle_system_burst, "psys_gun_smoke_light", pos1, 12))
    elif cls == FIREARM_CLASS_SMG:
        ops.append((particle_system_burst, "psys_muzzle_flash_rifle", pos1, 12))
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 10))
        ops.append((particle_system_burst, "psys_gun_smoke_light", pos1, 12))
    elif cls in (FIREARM_CLASS_RIFLE, FIREARM_CLASS_SNIPER):
        ops.append((particle_system_burst, "psys_muzzle_flash_rifle", pos1, 18))
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 14))
        ops.append((particle_system_burst, "psys_gun_smoke_heavy_trail", pos1, 14))
    elif cls in (FIREARM_CLASS_SHOTGUN_PUMP, FIREARM_CLASS_SHOTGUN_DB):
        ops.append((particle_system_burst, "psys_muzzle_flash_shotgun", pos1, 24))
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 24))
        ops.append((particle_system_burst, "psys_gun_smoke_heavy_trail", pos1, 20))
    else:  # Black powder
        ops.append((particle_system_burst, "psys_muzzle_flash_rifle", pos1, 18))
        ops.append((particle_system_burst, "psys_muzzle_sparks_cone", pos1, 20))
        ops.append((particle_system_burst, "psys_gun_smoke_heavy_trail", pos1, 26))

    # 3D tumbling shell casing ejection at receiver ejection port (non-revolver, non-DB, non-blackpowder)
    shell_psys = None
    if cls in (FIREARM_CLASS_PISTOL, FIREARM_CLASS_SUPPRESSED_PISTOL, FIREARM_CLASS_SMG, FIREARM_CLASS_SUPPRESSED_SMG):
        shell_psys = "psys_shell_eject_pistol"
    elif cls in (FIREARM_CLASS_RIFLE, FIREARM_CLASS_SNIPER):
        shell_psys = "psys_shell_eject_rifle"
    elif cls == FIREARM_CLASS_SHOTGUN_PUMP:
        shell_psys = "psys_shell_eject_shotgun"

    if shell_psys:
        if ex:
            ops.append((position_move_x, pos2, ex))
        if ey:
            ops.append((position_move_y, pos2, ey))
        if ez:
            ops.append((position_move_z, pos2, ez))
        ops.append((particle_system_burst, shell_psys, pos2, 100))

    # Notify unified recoil camera + autofire scheduler
    ops.append((call_script, "script_yakuza_firearm_on_shot_fired", ":attacker", "itm_" + item_id))
    return (ti_on_weapon_attack, ops)


BULLET_IMPACT_TRIGGER = (
    ti_on_missile_hit,
    [
        (store_trigger_param_1, ":shooter"),
        (call_script, "script_yakuza_firearm_on_missile_hit", ":shooter"),
    ],
)


def _extract_item_type(flags_val):
    try:
        return int(flags_val) & 0xFF
    except Exception:
        # WRECK AGGREGATE or expression fallback: bitmask via bitwise &
        try:
            return int(flags_val & 0xFF)
        except Exception:
            return 0


def modmerge(var_set):
    orig_items = var_set.get("items")
    if orig_items is None:
        return
    for idx, entry in enumerate(orig_items):
        item_id = entry[0]
        flags_val = entry[3]
        itype = _extract_item_type(flags_val)
        is_gun = (item_id in FIREARM_PROFILES) or (itype in (itp_type_pistol, itp_type_musket))
        is_bullet = (itype == itp_type_bullets)

        if not is_gun and not is_bullet:
            continue

        item_list = list(entry)
        # Ensure 9-element tuple structure: [id, name, meshes, flags, caps, value, stats, imods, triggers, (factions)]
        while len(item_list) < 9:
            item_list.append([])

        existing_trigs = list(item_list[8]) if item_list[8] else []

        if is_gun:
            prof = FIREARM_PROFILES.get(item_id) or _default_profile_for_type(itype)
            # Strip old ti_on_weapon_attack triggers (replace cleanly with unified trigger)
            kept = [t for t in existing_trigs if not (isinstance(t, (tuple, list)) and len(t) >= 2 and t[0] == ti_on_weapon_attack)]
            kept.append(_build_weapon_attack_trigger(item_id, prof))
            item_list[8] = kept
            orig_items[idx] = tuple(item_list)
        elif is_bullet:
            kept = [t for t in existing_trigs if not (isinstance(t, (tuple, list)) and len(t) >= 2 and t[0] == ti_on_missile_hit)]
            kept.append(BULLET_IMPACT_TRIGGER)
            item_list[8] = kept
            orig_items[idx] = tuple(item_list)
