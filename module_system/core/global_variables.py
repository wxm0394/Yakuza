# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) Global Variables Registry
======================================================
Documents and tracks Yakuza-owned `$g_*` global variables used across
Nightlife, Expressway IC Ramps, RGG, Story, and Scene Viewer domains.
"""

YAKUZA_GLOBAL_VARIABLES = {
    "nightlife_and_economy": (
        "$g_yamikin_debt",
        "$g_yamikin_due_day",
        "$g_osaka_arena_round",
    ),
    "hanshin_expressway": (
        "$g_player_on_expressway",
        "$g_expressway_orig_icon",
        "$g_osaka_motorpool_migrated",
        "$g_osaka_selected_veh_slot",
        "$g_osaka_build_model",
        "$g_osaka_build_spec",
        "$g_osaka_build_pkg",
        "$g_osaka_build_paint",
        "$g_osaka_split_ramp",
        "$g_osaka_cap_checked",
        "$g_osaka_cap_enemy_vtype",
        "$g_osaka_cap_vtype",
        "$g_osaka_cap_vcond",
        "$g_osaka_cap_vspec",
        "$g_osaka_cap_vname",
        "$g_osaka_hw_player_horse",
        "$g_osaka_hw_player_veh_inst",
        "$g_osaka_hw_total_collisions",
        "$g_osaka_hw_last_impact_dmg",
        "$g_osaka_hw_enemy_wave_cnt",
        "$g_osaka_hw_is_kanjo_loop",
        "$g_osaka_hw_player_lap",
        "$g_osaka_hw_player_sector",
        "$g_osaka_hw_lap_half_done",
        "$g_osaka_ui_return_menu",
    ),
    "story_and_rgg": (
        "$g_yakuza_story_stage",
        "$g_yakuza_heat_level",
    ),
}
