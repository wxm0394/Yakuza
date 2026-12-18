# -*- coding: utf-8 -*-
"""Yakuza Gear Pack (Phase 3): 87 modern/Japanese apparel & weapon items from review/yakuza-gear-pack."""
from header_items import *
from header_item_modifiers import *

yakuza_gear_items = [
    ['ykz_gekokujo_haori_1', 'Samurai Outfit', [('gekokujo_hakama_2_1', 0)], 553713677, 0, 148, weight(2)|abundance(100)|body_armor(12)|leg_armor(6), 123731968],
    ['ykz_gekokujo_haori_2', 'Samurai Outfit', [('gekokujo_hakama_2_2', 0)], 553713677, 0, 148, weight(2)|abundance(100)|body_armor(12)|leg_armor(6), 123731968],
    ['ykz_gekokujo_haori_3', 'Samurai Outfit', [('gekokujo_hakama_2_3', 0)], 553713677, 0, 148, weight(3)|abundance(100)|body_armor(12)|leg_armor(6), 123731968],
    ['ykz_gekokujo_haori_4', 'Samurai Outfit', [('gekokujo_hakama_2_4', 0)], 553713677, 0, 148, weight(2)|abundance(100)|body_armor(12)|leg_armor(6), 123731968],
    ['ykz_daimyo_hakama_new', 'Samurai Outfit', [('daimyo_hakama_new', 0)], 553713677, 0, 91, weight(1.5)|abundance(100)|body_armor(10)|leg_armor(6), 123731968],
    ['ykz_daimyo_hakama_mori', 'Mori Samurai Outfit', [('daimyo_hakama_mori', 0)], 553713677, 0, 91, weight(1.5)|abundance(100)|body_armor(10)|leg_armor(6), 123731968],
    ['ykz_daimyo_hakama_oto', 'Otomo Samurai Outfit', [('daimyo_hakama_oto', 0)], 553713677, 0, 91, weight(1.5)|abundance(100)|body_armor(10)|leg_armor(6), 123731968],
    ['ykz_daimyo_hakama_hojo', 'Hojo Samurai Outfit', [('daimyo_hakama_hojo', 0)], 553713677, 0, 91, weight(1.5)|abundance(100)|body_armor(10)|leg_armor(6), 123731968],
    ['ykz_sugu_kimo_white', 'Field Clothes', [('sugu_kimo_white', 0)], 553713677, 0, 20, weight(1)|abundance(100)|body_armor(10)|leg_armor(2), 123731968],
    ['ykz_sugu_kimo_red', 'Field Clothes', [('sugu_kimo_red', 0)], 553713677, 0, 20, weight(1)|abundance(100)|body_armor(10)|leg_armor(2), 123731968],
    ['ykz_sugu_kimo_blue', 'Field Clothes', [('sugu_kimo_blue', 0)], 553713677, 0, 20, weight(1)|abundance(100)|body_armor(10)|leg_armor(2), 123731968],
    ['ykz_gekokujo_kimono_3_1', "Women's Clothes", [('gekokujo_kimono_3_1', 0)], 553713677, 0, 49, weight(1)|abundance(100)|body_armor(8)|leg_armor(4), 123731968],
    ['ykz_gekokujo_kimono_3_2', "Women's Clothes", [('gekokujo_kimono_3_2', 0)], 553713677, 0, 49, weight(1)|abundance(100)|body_armor(8)|leg_armor(4), 123731968],
    ['ykz_gekokujo_hakama_1_miko', "Miko's Clothes", [('gekokujo_hakama_1_miko', 0)], 553713677, 0, 91, weight(2)|abundance(100)|body_armor(10)|leg_armor(6), 123731968],
    ['ykz_sugo_monkish', "Monk's Clothes", [('sugo_monkish', 0)], 553713677, 0, 20, weight(1)|abundance(100)|body_armor(24)|leg_armor(2), 123731968],
    ['ykz_gekokujo_jinbaori_1', "General's Shino Sune-Ate", [('gekokujo_jinbaori_1', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_gekokujo_jinbaori_2', "General's Shino Sune-Ate", [('gekokujo_jinbaori_2', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_gekokujo_jinbaori_3', "General's Shino Sune-Ate", [('gekokujo_jinbaori_3', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_gekokujo_jinbaori_4', "General's Shino Sune-Ate", [('gekokujo_jinbaori_4', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_very_long_jinbaori_4', "General's Shino Sune-Ate", [('very_long_jinbaori_4', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_very_long_jinbaori_5', "General's Shino Sune-Ate", [('very_long_jinbaori_5', 0)], 16846605, 0, 925, weight(4)|abundance(50)|body_armor(3)|leg_armor(20), 704643236],
    ['ykz_suguroku_geta', 'Geta', [('suguroku_geta', 0)], 69390, 0, 6, weight(1)|abundance(100)|leg_armor(4), 123731968],
    ['ykz_suguroku_geta1', 'Geta', [('suguroku_geta1', 0)], 69390, 0, 6, weight(1)|abundance(100)|leg_armor(4), 123731968],
    ['ykz_gekokujo_sandal_1', 'Straw Sandals', [('gekokujo_sandal_1', 0)], 69390, 0, 6, weight(1)|abundance(100)|leg_armor(4), 123731968],
    ['ykz_sam_ronin_gasa', 'Ronin Sugegasa', [('sam_ronin_gasa', 0)], 65548, 0, 9, weight(1)|abundance(100)|head_armor(3), 123731968],
    ['ykz_flat_kasa', 'Sugegasa', [('flat_kasa', 0)], 65548, 0, 9, weight(1)|abundance(100)|head_armor(3), 123731968],
    ['ykz_wide_kasa', 'Sugegasa', [('wide_kasa', 0)], 65548, 0, 9, weight(1)|abundance(100)|head_armor(3), 123731968],
    ['ykz_villager_headwrap2', 'White Headwrap', [('butaow.1', 0)], 65548, 0, 22, weight(1)|abundance(100)|head_armor(6), 123731968],
    ['ykz_villager_headwrap3', 'Black Headwrap', [('butaob', 0)], 65548, 0, 22, weight(1)|abundance(100)|head_armor(6), 123731968],
    ['ykz_jap_sity_lady_dress_ruby', 'Lady Dress', [('sam_kimono_wom_city1', 0)], 553713677, 0, 519, weight(3)|abundance(100)|body_armor(10)|leg_armor(10), 123731968],
    ['ykz_jitte', 'jitte', [('jitte', 0)], 4259842, 9223388530628100110, 10000, weight(1)|abundance(100)|hit_points(20480)|spd_rtng(90)|weapon_length(59)|thrust_damage(0, 1)|swing_damage(20, 2), 0],
    ['ykz_tessen', 'tessen', [('tessen', 0)], 4259842, 9223388529554358286, 15000, weight(3)|abundance(100)|difficulty(12)|hit_points(19456)|spd_rtng(111)|weapon_length(50)|thrust_damage(0, 1)|swing_damage(19, 2), 270356],
    ['ykz_bokken', 'Bokken', [('bokken', 0)], 6356995, 9223635924301119728, 70, weight(2.75)|abundance(100)|hit_points(30720)|spd_rtng(93)|weapon_length(110)|thrust_damage(24, 2)|swing_damage(30, 2), 155668],
    ['ykz_gekokujo_tanto_2', 'Tanto', [('gekokujo_tanto_2', 0), ('gekokujo_tanto_2_scabbard', 3458764513820540928)], 12664834, 9223372072044986383, 116, weight(0.5)|abundance(100)|hit_points(17408)|spd_rtng(115)|weapon_length(37)|thrust_damage(17, 1)|swing_damage(17, 0), 155668],
    ['ykz_gekokujo_tanto_3', 'Tanto', [('gekokujo_tanto_3', 0), ('gekokujo_tanto_3_scabbard', 3458764513820540928)], 12664834, 9223372072044986383, 116, weight(0.5)|abundance(100)|hit_points(17408)|spd_rtng(115)|weapon_length(37)|thrust_damage(19, 1)|swing_damage(17, 0), 155668],
    ['ykz_gekokujo_tanto_4', 'Soshu Tanto', [('gekokujo_tanto_4', 0), ('gekokujo_tanto_4_scabbard', 3458764513820540928)], 12664834, 9223372072044986383, 174, weight(0.5)|abundance(100)|hit_points(21504)|spd_rtng(120)|weapon_length(37)|thrust_damage(17, 1)|swing_damage(21, 0), 155668],
    ['ykz_new_katana_1', 'Katana', [('new_katana_1', 0), ('new_katana_1_scabbard', 3458764513820540928)], 12648450, 9223635962888716543, 679, weight(2)|abundance(100)|difficulty(9)|hit_points(32768)|spd_rtng(103)|weapon_length(78)|thrust_damage(18, 1)|swing_damage(32, 0), 155668],
    ['ykz_new_katana_2', 'Katana', [('new_katana_2', 0), ('new_katana_2_scabbard', 3458764513820540928)], 12648450, 9223635962888716543, 679, weight(2)|abundance(100)|difficulty(9)|hit_points(32768)|spd_rtng(103)|weapon_length(78)|thrust_damage(18, 1)|swing_damage(32, 0), 155668],
    ['ykz_new_wakizashi_1', 'Wakizashi', [('new_wakizashi_1', 0), ('new_wakizashi_1_scabbard', 3458764513820540928)], 12648450, 9223388573040902159, 321, weight(1.25)|abundance(105)|hit_points(25600)|spd_rtng(115)|weapon_length(59)|thrust_damage(19, 1)|swing_damage(25, 0), 155668],
    ['ykz_cheap_katana', 'Poor Katana', [('cheap_katana', 0)], 12648450, 9223635928528978175, 300, weight(1.5)|abundance(20)|difficulty(6)|hit_points(32783)|spd_rtng(100)|weapon_length(75)|thrust_damage(16, 0)|swing_damage(30, 0), 20],
    ['ykz_sasumata_yari', 'Sasumata Yari', [('sasumata', 0)], 2251803173650436, 17732929933279488, 350, weight(2.5)|abundance(40)|hit_points(20480)|spd_rtng(85)|weapon_length(129)|thrust_damage(25, 2)|swing_damage(22, 2), 155658],
    ['ykz_uniform_custom1', 'Military Outfit', [('costum_officer_uniform1.1', 0)], 553648141, 0, 51, weight(1)|abundance(100)|body_armor(10), 123731968],
    ['ykz_uniform_custom2', 'Military Outfit', [('costum_officer_uniform2.1', 0)], 553648141, 0, 51, weight(1)|abundance(100)|body_armor(10), 123731968],
    ['ykz_uniform_custom3', 'Military Outfit', [('costum_officer_uniform3.1', 0)], 553648141, 0, 51, weight(1)|abundance(100)|body_armor(10), 123731968],
    ['ykz_uniform_custom4', 'Military Outfit', [('costum_officer_uniform4.1', 0)], 553648141, 0, 51, weight(1)|abundance(100)|body_armor(10), 123731968],
    ['ykz_frock1red', 'Frock Coat', [('frock1', 0)], 553713677, 0, 67, weight(1.2)|abundance(100)|body_armor(12), 123731968],
    ['ykz_frock2black', 'Frock Coat', [('frock2', 0)], 553713677, 0, 67, weight(1.2)|abundance(100)|body_armor(12), 123731968],
    ['ykz_frock4grey', 'Frock Coat', [('frock4', 0)], 553713677, 0, 67, weight(1.2)|abundance(100)|body_armor(12), 123731968],
    ['ykz_shinsengumi_hakama2', 'Shinsengumi Outfit', [('gekokujo_kimono_shinsengumi2', 0)], 553713677, 0, 191, weight(2.5)|abundance(80)|body_armor(22)|leg_armor(8), 123731968],
    ['ykz_shinsengumi_hakama4', 'Shinsengumi Outfit', [('gekokujo_kimono_shinsengumi4', 0)], 553713677, 0, 191, weight(2.5)|abundance(80)|body_armor(22)|leg_armor(8), 123731968],
    ['ykz_bowler1', 'Bowler Hat', [('bowler1', 0)], 65548, 0, 95, weight(0.5)|abundance(100)|head_armor(4), 123731968],
    ['ykz_npc_coltnavy', 'Colt Navy', [('coltnavy', 0)], 4259856, 483721150464, 897, weight(1.2)|abundance(160)|leg_armor(72)|spd_rtng(32)|shoot_speed(140)|max_ammo(6)|thrust_damage(41, 1), 131072],
    ['ykz_Beaumont_Adams_Revolver', 'Beaumont Adams Revolver', [('adamsrevolver', 0)], 2251800354816016, 483721150464, 890, weight(1.3)|abundance(160)|leg_armor(79)|spd_rtng(40)|shoot_speed(140)|max_ammo(6)|thrust_damage(55, 1), 131072],
    ['ykz_Officer_s_Sword', "Officer's Sword", [('officer_saber', 0), ('officer_saber_scabbard', 3458764513820540928)], 4194306, 9223388564182532111, 2410, weight(2)|abundance(100)|hit_points(33792)|spd_rtng(99)|weapon_length(102)|thrust_damage(30, 1)|swing_damage(33, 0), 155668],
    ['ykz_rs_inf_sats_1', 'Military Outfit', [('rs_inf_sats_1', 0)], 553713677, 0, 67, weight(1.2)|abundance(100)|body_armor(12), 123731968],
    ['ykz_rs_hakama_1_1', 'Military Outfit', [('rs_hakama_1_1', 0)], 553713677, 0, 51, weight(1)|abundance(100)|body_armor(10), 123731968],
    ['ykz_rs_hakama_2_1', 'Military Outfit', [('rs_hakama_2_1', 0)], 553713677, 0, 51, weight(1.5)|abundance(100)|body_armor(12), 123731968],
    ['ykz_molvat_pistol', 'Molvat Pistol', [('pm', 0)], 4259856, 483452256256, 650, weight(1)|abundance(100)|head_armor(204)|body_armor(4)|leg_armor(88)|hit_points(500)|spd_rtng(70)|shoot_speed(160)|weapon_length(25)|max_ammo(8)|thrust_damage(24, 1), 139270],
    ['ykz_itami_pistol', 'Itami Pistol', [('nambu94', 0)], 4259856, 517811994624, 500, weight(1)|abundance(100)|head_armor(197)|body_armor(4)|leg_armor(70)|hit_points(500)|spd_rtng(65)|shoot_speed(160)|weapon_length(35)|max_ammo(6)|thrust_damage(25, 1), 139270],
    ['ykz_itami_pistol_2', 'Itami Officer Pistol', [('nambu_type_141', 0)], 4259856, 517811994624, 500, weight(1)|abundance(100)|head_armor(197)|body_armor(4)|leg_armor(72)|hit_points(500)|spd_rtng(66)|shoot_speed(160)|weapon_length(35)|max_ammo(8)|thrust_damage(27, 1), 139270],
    ['ykz_pistol_walther_ppk_sil', 'Assassin Pistol', [('pistol_walther_ppk_sil', 0)], 4259856, 483452256256, 700, weight(1)|abundance(100)|head_armor(224)|body_armor(4)|leg_armor(85)|hit_points(500)|spd_rtng(65)|shoot_speed(160)|weapon_length(26)|max_ammo(8)|thrust_damage(25, 1), 139270],
    ['ykz_pistol_snubnosed_revolver', 'Stubb Revolver', [('pistol_snubnosed_revolver', 0)], 4259856, 483452256256, 200, weight(1)|abundance(100)|head_armor(204)|body_armor(6)|leg_armor(65)|hit_points(500)|spd_rtng(65)|shoot_speed(120)|weapon_length(12)|max_ammo(6)|thrust_damage(29, 1), 139270],
    ['ykz_special_pistol_1', 'Gilded Heirloom Pistol', [('1911_heirloom', 0)], 4194320, 483452256256, 850, weight(1)|abundance(100)|head_armor(191)|body_armor(4)|leg_armor(75)|hit_points(450)|spd_rtng(60)|shoot_speed(160)|weapon_length(35)|max_ammo(7)|thrust_damage(32, 1), 139270],
    ['ykz_pistol_desert_eagle', 'XPistolX', [('pistol_desert_eagle', 0)], 4194320, 483452256256, 350, weight(2.25)|abundance(100)|head_armor(185)|body_armor(12)|leg_armor(75)|hit_points(500)|spd_rtng(50)|shoot_speed(160)|weapon_length(35)|max_ammo(8)|thrust_damage(46, 1), 139270],
    ['ykz_smg_uzi', 'XMachine PistolX', [('smg_uzi', 0)], 35184376283152, 483452256256, 400, weight(1.5)|abundance(100)|head_armor(204)|body_armor(10)|leg_armor(75)|hit_points(65)|spd_rtng(65)|shoot_speed(160)|weapon_length(35)|max_ammo(20)|thrust_damage(31, 1), 139270],
    ['ykz_smg_ap10', 'XMachine PistolX', [('smg_ap-10', 0)], 35184376283152, 483452256256, 450, weight(1.5)|abundance(100)|head_armor(189)|body_armor(10)|leg_armor(75)|hit_points(100)|spd_rtng(65)|shoot_speed(160)|weapon_length(26)|max_ammo(20)|thrust_damage(36, 1), 139270],
    ['ykz_smg_tec9', 'XMachine PistolX', [('smg_tec-9', 0)], 35184376283152, 483452256256, 500, weight(1.5)|abundance(100)|head_armor(189)|body_armor(10)|leg_armor(75)|hit_points(80)|spd_rtng(65)|shoot_speed(160)|weapon_length(35)|max_ammo(20)|thrust_damage(31, 1), 139270],
    ['ykz_smg_mp5a3', 'XSubmachine GunX', [('smg_mp5a3', 0)], 35184378380305, 549755813888, 750, weight(3)|abundance(100)|head_armor(192)|body_armor(8)|leg_armor(75)|hit_points(85)|spd_rtng(60)|shoot_speed(160)|weapon_length(50)|max_ammo(30)|thrust_damage(37, 1), 139270],
    ['ykz_shotgun_maesen_spas12', 'XTrench Gun', [('shotgun_maesen_spas12', 0)], 6291473, 549755813888, 750, weight(5)|abundance(100)|head_armor(223)|body_armor(25)|leg_armor(50)|hit_points(776)|spd_rtng(70)|shoot_speed(160)|weapon_length(85)|max_ammo(8)|thrust_damage(15, 1)|swing_damage(1, 0), 139270],
    ['ykz_double_barrel_shotgun_short', 'Short Double Barrel Shotgun', [('shotgun_doublebarrel_short', 0)], 6357009, 483452256256, 410, weight(2.5)|abundance(100)|head_armor(222)|body_armor(25)|leg_armor(40)|hit_points(776)|spd_rtng(75)|shoot_speed(160)|weapon_length(65)|max_ammo(2)|thrust_damage(22, 1)|swing_damage(1, 0), 139270],
    ['ykz_smg_hk_mp5k', 'HK MP5', [('smg_hk_mp5k', 0)], 137982181393, 549756338176, 430, weight(1.5)|abundance(100)|leg_armor(55)|spd_rtng(60)|shoot_speed(160)|max_ammo(30)|thrust_damage(27, 1), 0],
    ['ykz__ARMAS_SMG_MP5SD2', 'SMG MP5SD2', [('+ARMAS_SMG_MP5SD2', 0)], 422212472471569, 8725726451207680, 4000, weight(15)|abundance(100)|leg_armor(100)|spd_rtng(60)|shoot_speed(160)|max_ammo(60)|thrust_damage(90, 1), 131082],
    ['ykz_suit_jacket_new', 'Suit Jacket', [('suit_jacket_new', 0)], 553713677, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_suit_jacket1', 'Suede Jacket', [('suit_jacket1', 0)], 553648141, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_suit_waistcoat1', 'Suede Waistcoat', [('suit_waistcoat1', 0)], 553713677, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_suit_waistcoat2', 'Cheap Suit Waistcoat', [('suit_waistcoat2', 0)], 553713677, 0, 348, weight(4)|abundance(75)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_jacket_open_3a', 'Leather Jacket', [('jacket_open_3a', 0)], 553713677, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_jacket_open_3b', 'Leather Jacket', [('jacket_open_3b', 0)], 553713677, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_kevlar_vest_1a', 'Kevlar Vest', [('kevlar_vest_1a', 0)], 553713677, 0, 348, weight(4)|abundance(75)|body_armor(14)|leg_armor(10), 123731968],
    ['ykz_biker_boots', 'Biker Boots', [('biker_boots', 0)], 536940302, 0, 850, weight(1.25)|abundance(65)|leg_armor(16), 123731968],
    ['ykz_baseball_cap_b', 'Baseball Cap (Black) & Cigarette', [('baseball_cap_b', 0)], 65548, 0, 650, weight(0.25)|abundance(85)|head_armor(6), 123731968],
    ['ykz_aviator', 'Aviator Sunglasses', [('aviator.1', 0)], 553713676, 0, 80, weight(0.5)|abundance(100)|head_armor(15), 123731968],
    ['ykz_formal', 'Business Suit', [('formal', 0)], 16842765, 0, 350, weight(2)|abundance(100)|body_armor(28)|leg_armor(20), 704643236],
    ['ykz_trench', 'Trench Knife', [('trench', 0)], 12664834, 9223372037685248015, 2800, weight(1.25)|abundance(100)|hit_points(53248)|spd_rtng(100)|weapon_length(57)|thrust_damage(85, 1)|swing_damage(90, 0), 155668],
    ['ykz_zombie_dagger1', 'Bloody Dagger', [('headhunters_zombie_weapon1', 0)], 137451618306, 9223372036879941647, 1, weight(1.25)|abundance(100)|hit_points(31744)|spd_rtng(105)|weapon_length(35)|thrust_damage(25, 1)|swing_damage(31, 0), 155668],
    ['ykz_felt_hat', 'Fedora Hat', [('hat_1', 0)], 536936460, 0, 100, weight(0.3)|abundance(100)|head_armor(1), 123731968],
    ['ykz_jacket_open_1a', 'Brown Coat', [('jacket_open_1a', 0)], 553713677, 0, 348, weight(4)|abundance(100)|body_armor(14)|leg_armor(10), 123731968],
]

def modmerge_items(orig_items):
    existing = set(x[0] for x in orig_items)
    end_idx = len(orig_items)
    for idx, x in enumerate(orig_items):
        if x[0] == "items_end":
            end_idx = idx
            break
    to_add = [x for x in yakuza_gear_items if x[0] not in existing]
    orig_items[end_idx:end_idx] = to_add

def modmerge(var_set):
    try:
        var_name_1 = "items"
        orig_items = var_set[var_name_1]
        modmerge_items(orig_items)
    except KeyError:
        pass
