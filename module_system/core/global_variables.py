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
    ),
    "story_and_rgg": (
        "$g_yakuza_story_stage",
        "$g_yakuza_heat_level",
    ),
}
