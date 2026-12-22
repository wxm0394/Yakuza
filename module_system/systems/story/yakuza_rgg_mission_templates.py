# -*- coding: utf-8 -*-
"""RGG-inspired mission templates: Underground Cold-Weapon Arena & Nightlife Club Turf Defense."""
from header_common import *
from header_operations import *
from header_mission_templates import *
from header_triggers import *
from module_constants import *

from core.shared_constants import slot_town_club_trouble

yakuza_rgg_mission_templates = [
  # 1. Underground Arena (Strictly NO GUNS: melee/cold weapons only)
  (
    "osaka_underground_arena", mtf_arena_fight, -1,
    "Osaka Underground Arena",
    [
      (0, mtef_visitor_source|mtef_team_0, af_override_horse|af_override_weapons, aif_start_alarmed, 1, [itm_yakuzakatana, itm_ironpipe]),
      (1, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (2, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (3, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (4, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (5, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
    ],
    [
      (ti_after_mission_start, 0, 0, [],
       [
         (display_message, "@UNDERGROUND ARENA: No firearms allowed! Defeat all opponents with cold steel (Tab to forfeit).", 0xFFFFDD66),
       ]),

      (ti_tab_pressed, 0, 0, [],
       [
         (assign, "$g_arena_match_tier", 0),
         (display_message, "@UNDERGROUND ARENA: You forfeited the bout.", 0xFFFF8844),
         (finish_mission, 0),
       ]),

      # Victory check
      (1, 3, ti_once,
       [
         (num_active_teams_le, 1),
         (neg|main_hero_fallen),
       ],
       [
         (try_begin),
           (eq, "$g_arena_match_tier", 1),
           (troop_add_gold, "trp_player", 2500),
           (call_script, "script_change_troop_renown", "trp_player", 8),
           (add_xp_to_troop, 600, "trp_player"),
           (display_message, "@ARENA VICTORY (Lightweight)! Won 2,500 yen, +8 Renown, +600 XP!", 0xFF66FF66),
         (else_try),
           (eq, "$g_arena_match_tier", 2),
           (troop_add_gold, "trp_player", 7500),
           (call_script, "script_change_troop_renown", "trp_player", 18),
           (add_xp_to_troop, 1500, "trp_player"),
           (display_message, "@ARENA VICTORY (Yakuza Deathmatch)! Won 7,500 yen, +18 Renown, +1,500 XP!", 0xFF66FF66),
         (else_try),
           (eq, "$g_arena_match_tier", 3),
           (troop_add_gold, "trp_player", 18000),
           (call_script, "script_change_troop_renown", "trp_player", 35),
           (add_xp_to_troop, 3000, "trp_player"),
           (assign, "$g_arena_champion_unlocked", 1),
           (display_message, "@ARENA CHAMPION! You defeated Kijima the Pit Tiger! Won 18,000 yen, +35 Renown, +3,000 XP, and unlocked Pit Champion Bodyguard recruitment!", 0xFFFFDD44),
         (try_end),
         (assign, "$g_arena_match_tier", 0),
         (finish_mission, 0),
       ]),

      # Defeat check (safe KO, no captivity/item loss)
      (1, 2, ti_once,
       [
         (main_hero_fallen),
       ],
       [
         (assign, "$g_arena_match_tier", 0),
         (display_message, "@ARENA DEFEAT: You were knocked out in the pit. Patch up and try again.", 0xFFFF5555),
         (finish_mission, 0),
       ]),
    ]
  ),

  # 2. Nightlife Club Turf Defense (Alley Brawl vs Rival Raiders)
  (
    "osaka_club_defense", mtf_battle_mode, -1,
    "Osaka Club Turf Defense",
    [
      (0, mtef_visitor_source|mtef_team_0, af_override_horse, aif_start_alarmed, 1, []),
      (1, mtef_visitor_source|mtef_team_0, af_override_horse, aif_start_alarmed, 1, []),
      (2, mtef_visitor_source|mtef_team_0, af_override_horse, aif_start_alarmed, 1, []),
      (3, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (4, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (5, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (6, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (7, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
      (8, mtef_visitor_source|mtef_team_1, af_override_horse, aif_start_alarmed, 1, []),
    ],
    [
      (ti_after_mission_start, 0, 0, [],
       [
         (display_message, "@TURF DEFENSE: Rival thugs are trashing your club! Clear them all out to restore district income!", 0xFFFF7744),
       ]),

      (ti_tab_pressed, 0, 0, [],
       [
         (display_message, "@TURF DEFENSE: You backed off -- rival thugs still control the block.", 0xFFFF8844),
         (finish_mission, 0),
       ]),

      # Victory check
      (1, 3, ti_once,
       [
         (num_active_teams_le, 1),
         (neg|main_hero_fallen),
       ],
       [
         (party_set_slot, "$current_town", slot_town_club_trouble, 0),
         (troop_add_gold, "trp_player", 1500),
         (call_script, "script_change_troop_renown", "trp_player", 10),
         (add_xp_to_troop, 800, "trp_player"),
         (display_message, "@TURF SECURED! Rival raiders driven out! Weekly income restored + 1,500 yen compensation, +10 Renown, +800 XP!", 0xFF66FF66),
         (finish_mission, 0),
       ]),

      # Defeat check
      (1, 2, ti_once,
       [
         (main_hero_fallen),
       ],
       [
         (display_message, "@TURF DEFENSE FAILED: You were forced out of the alley. Regroup and reclaim your club!", 0xFFFF5555),
         (finish_mission, 0),
       ]),
    ]
  ),
]


def modmerge(var_set):
    orig = var_set["mission_templates"]
    existing = set(m[0] for m in orig)
    for m in yakuza_rgg_mission_templates:
        if m[0] not in existing:
            orig.append(m)
