# -*- coding: utf-8 -*-
"""1993 Osaka Nightlife & Underground Arena ModMerger: 5-tier Real Estate/Cabaret Empire, Rival Turf Defense, and Cold-Weapon Underground Arena."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *

# Party slots 465 & 466 (free slots above 460..464)
# slot_town_mikajime_status:
#   0 = Unclaimed
#   1 = Mikajime-ryo Protection Racket (800 yen/wk)
#   2 = Lv.1 Izakaya & Ramen Alley Stake (1,100 yen/wk)
#   3 = Lv.2 Bubble Pachinko Parlor (2,200 yen/wk)
#   4 = Lv.3 Sotenbori Grand Cabaret Club (4,200 yen/wk)
#   5 = Lv.4 Neon Commercial Tower (7,500 yen/wk)
slot_town_mikajime_status = 465
slot_town_club_trouble    = 466  # 0 = peaceful, 1 = under rival raid (payout frozen until defended)

town_osaka_nightlife_option = (
    "town_osaka_nightlife",
    [
        (party_slot_eq, "$current_town", slot_party_type, spt_town),
        (eq, "$all_doors_locked", 0),
        (this_or_next|eq, "$entry_to_town_forbidden", 0),
        (eq, "$sneaked_into_town", 1),
    ],
    "Visit the Kitashinchi Cabaret, Real Estate & Underground Arena.",
    [
        (jump_to_menu, "mnu_osaka_nightlife_hub"),
    ],
)

osaka_nightlife_menus = [
    (
        "osaka_nightlife_hub", 0,
        "1993 OSAKA NIGHTLIFE & REAL ESTATE -- {s1} NEON DISTRICT^^Pink neon reflects off wet asphalt as bubble-era jazz drifts from the velvet lounge. Behind the counter, the Mama-san tracks district real estate, underworld intel, and the hidden elevator down to the Underground Arena.^^District Asset ({s1}): {s2}{s3}^Total Weekly District Empire Income: {reg1} yen/week^Current Yami-kin Toichi Debt: {reg2} yen",
        "none",
        [
            (str_store_party_name, s1, "$current_town"),
            (party_get_slot, ":status", "$current_town", slot_town_mikajime_status),
            (try_begin),
                (eq, ":status", 5),
                (str_store_string, s2, "@Lv.4 Neon Commercial Tower (7,500 yen/week)"),
            (else_try),
                (eq, ":status", 4),
                (str_store_string, s2, "@Lv.3 Grand Cabaret Club (4,200 yen/week)"),
            (else_try),
                (eq, ":status", 3),
                (str_store_string, s2, "@Lv.2 Bubble Pachinko Parlor (2,200 yen/week)"),
            (else_try),
                (eq, ":status", 2),
                (str_store_string, s2, "@Lv.1 Izakaya & Club Stake (1,100 yen/week)"),
            (else_try),
                (eq, ":status", 1),
                (str_store_string, s2, "@Mikajime-ryo Protection Racket (800 yen/week)"),
            (else_try),
                (str_store_string, s2, "@Unclaimed District"),
            (try_end),
            (try_begin),
                (party_slot_eq, "$current_town", slot_town_club_trouble, 1),
                (str_store_string, s3, "@ [UNDER RIVAL RAID - INCOME FROZEN!]"),
            (else_try),
                (str_store_string, s3, "@"),
            (try_end),
            # Compute total active weekly income across all towns
            (assign, ":total_wk", 0),
            (try_for_range, ":t_no", towns_begin, towns_end),
                (neg|party_slot_eq, ":t_no", slot_town_club_trouble, 1),
                (party_get_slot, ":st", ":t_no", slot_town_mikajime_status),
                (try_begin),
                    (eq, ":st", 5),
                    (val_add, ":total_wk", 7500),
                (else_try),
                    (eq, ":st", 4),
                    (val_add, ":total_wk", 4200),
                (else_try),
                    (eq, ":st", 3),
                    (val_add, ":total_wk", 2200),
                (else_try),
                    (eq, ":st", 2),
                    (val_add, ":total_wk", 1100),
                (else_try),
                    (eq, ":st", 1),
                    (val_add, ":total_wk", 800),
                (try_end),
            (try_end),
            (assign, reg1, ":total_wk"),
            (assign, reg2, "$g_yamikin_debt"),
        ],
        [
            # 0. URGENT: Defend club from rival raiders
            ("nightlife_defend_club", [
                (party_slot_eq, "$current_town", slot_town_club_trouble, 1),
            ], "URGENT: Rival thugs are trashing your club! Fight them in the alley (+1,500 yen & restore income).", [
                (party_get_slot, ":alley_scene", "$current_town", slot_town_alley),
                (modify_visitors_at_site, ":alley_scene"),
                (reset_visitors),
                (set_visitor, 0, "trp_player"),
                (set_visitor, 1, "trp_vaegir_footman"),
                (set_visitor, 2, "trp_vaegir_footman"),
                (set_visitor, 3, "trp_vaegir_skirmisher"),
                (set_visitor, 4, "trp_vaegir_skirmisher"),
                (set_visitor, 5, "trp_rhodok_tribesman"),
                (set_visitor, 6, "trp_vaegir_veteran"),
                (set_visitor, 7, "trp_vaegir_archer"),
                (set_visitor, 8, "trp_rhodok_spearman"),
                (set_jump_mission, "mt_osaka_club_defense"),
                (jump_to_scene, ":alley_scene"),
                (change_screen_mission),
            ]),

            # 1. Enter Underground Arena (Sotenbori / Purgatory)
            ("nightlife_goto_arena", [], "Take the hidden elevator to the Underground Arena (No-Guns Cold Steel Bouts).", [
                (jump_to_menu, "mnu_osaka_underground_arena"),
            ]),

            # 2. Buy Underworld Intel from Mama-san (300 yen)
            ("nightlife_buy_intel", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 300),
            ], "Buy underworld intel from the Mama-san (300 yen).", [
                (troop_remove_gold, "trp_player", 300),
                (add_xp_to_troop, 120, "trp_player"),
                (assign, ":reported_threat", 0),
                (try_begin),
                    (gt, "$g_osaka_hit_squad_party", 0),
                    (party_is_active, "$g_osaka_hit_squad_party"),
                    (store_distance_to_party_from_party, reg3, "$g_osaka_hit_squad_party", "$current_town"),
                    (party_get_num_companions, reg4, "$g_osaka_hit_squad_party"),
                    (display_message, "@MAMA-SAN INTEL: Kurogane Finance Hit Squad ({reg4} armed men) was just spotted {reg3} km from here!", 0xFFFF6666),
                    (assign, ":reported_threat", 1),
                (try_end),
                (try_begin),
                    (gt, "$g_yamikin_collector_party", 0),
                    (party_is_active, "$g_yamikin_collector_party"),
                    (store_distance_to_party_from_party, reg3, "$g_yamikin_collector_party", "$current_town"),
                    (party_get_num_companions, reg4, "$g_yamikin_collector_party"),
                    (display_message, "@MAMA-SAN INTEL: Yami-kin Debt Collectors ({reg4} enforcers) are prowling {reg3} km from here!", 0xFFFF8844),
                    (assign, ":reported_threat", 1),
                (try_end),
                (assign, ":best_party", -1),
                (assign, ":best_dist", 99999),
                (try_for_parties, ":p_no"),
                    (party_is_active, ":p_no"),
                    (party_slot_eq, ":p_no", slot_party_type, spt_kingdom_hero_party),
                    (neq, ":p_no", "p_main_party"),
                    (store_distance_to_party_from_party, ":d", ":p_no", "$current_town"),
                    (lt, ":d", ":best_dist"),
                    (assign, ":best_dist", ":d"),
                    (assign, ":best_party", ":p_no"),
                (try_end),
                (try_begin),
                    (gt, ":best_party", 0),
                    (str_store_party_name, s5, ":best_party"),
                    (party_get_num_companions, reg5, ":best_party"),
                    (assign, reg6, ":best_dist"),
                    (display_message, "@MAMA-SAN INTEL: {s5} ({reg5} crew) was last seen moving {reg6} km outside this district. (+120 XP)", 0xFF88DDFF),
                (else_try),
                    (eq, ":reported_threat", 0),
                    (display_message, "@MAMA-SAN INTEL: The streets around here are quiet tonight -- no major syndicate patrols nearby. (+120 XP)", 0xFF88DDFF),
                (try_end),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 3. Buy Bottle Service (+15 Morale, Full HP)
            ("nightlife_bottle_service", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 400),
            ], "Order Suntory whisky & bottle service for your crew (400 yen: +15 Morale, full health).", [
                (troop_remove_gold, "trp_player", 400),
                (call_script, "script_change_player_party_morale", 15),
                (troop_set_health, "trp_player", 100),
                (display_message, "@NIGHTLIFE: Your crew unwinds in the VIP booth. Party morale +15 and your health is restored!", 0xFF66FF66),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 4. Demand Mikajime-ryo Protection Money (Tier 1: 800 yen/week)
            ("nightlife_demand_mikajime", [
                (party_slot_eq, "$current_town", slot_town_mikajime_status, 0),
                (this_or_next|party_slot_eq, "$current_town", slot_town_lord, "trp_player"),
                (ge, "$g_player_renown", 25),
                (party_get_num_companions, ":cnt", "p_main_party"),
                (this_or_next|party_slot_eq, "$current_town", slot_town_lord, "trp_player"),
                (ge, ":cnt", 12),
            ], "Establish a Mikajime-ryo protection racket here (+500 yen now, +800 yen/week; draws police heat).", [
                (party_set_slot, "$current_town", slot_town_mikajime_status, 1),
                (troop_add_gold, "trp_player", 500),
                (call_script, "script_change_troop_renown", "trp_player", 2),
                (try_begin),
                    (neg|party_slot_eq, "$current_town", slot_town_lord, "trp_player"),
                    (call_script, "script_change_player_relation_with_faction", "fac_kingdom_1", -2),
                    (call_script, "script_change_player_relation_with_center", "$current_town", -2),
                    (display_message, "@MIKAJIME-RYO: You leaned on the district clubs. Collected 500 yen upfront (+800 yen/week). Osaka Police relation -2.", 0xFFFFAA44),
                (else_try),
                    (display_message, "@MIKAJIME-RYO: As boss of this turf, you secured 500 yen upfront and 800 yen/week in protection fees.", 0xFF66FF66),
                (try_end),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 5. Tier 2: Buy Lv.1 Izakaya & Club Stake (2,000 yen -> 1,100 yen/week)
            ("nightlife_invest_club", [
                (party_get_slot, ":st", "$current_town", slot_town_mikajime_status),
                (lt, ":st", 2),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 2000),
            ], "Acquire Lv.1 Izakaya & Club Stake (2,000 yen -> +1,100 yen/week, +3 town relation).", [
                (troop_remove_gold, "trp_player", 2000),
                (party_set_slot, "$current_town", slot_town_mikajime_status, 2),
                (call_script, "script_change_player_relation_with_center", "$current_town", 3),
                (call_script, "script_change_troop_renown", "trp_player", 5),
                (display_message, "@REAL ESTATE LV.1: Acquired Izakaya & Club Stake! +1,100 yen/week clean income, +5 Renown.", 0xFF66FF66),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 6. Tier 3: Upgrade to Lv.2 Bubble Pachinko Parlor (5,000 yen -> 2,200 yen/week)
            ("nightlife_upgrade_pachinko", [
                (party_slot_eq, "$current_town", slot_town_mikajime_status, 2),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 5000),
            ], "Upgrade to Lv.2 Bubble Pachinko Parlor (5,000 yen -> +2,200 yen/week, +3 town relation, +8 Renown).", [
                (troop_remove_gold, "trp_player", 5000),
                (party_set_slot, "$current_town", slot_town_mikajime_status, 3),
                (call_script, "script_change_player_relation_with_center", "$current_town", 3),
                (call_script, "script_change_troop_renown", "trp_player", 8),
                (display_message, "@REAL ESTATE LV.2: Opened a Bubble Pachinko Parlor! +2,200 yen/week income, +8 Renown.", 0xFF66FF66),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 7. Tier 4: Upgrade to Lv.3 Sotenbori Grand Cabaret Club (12,000 yen -> 4,200 yen/week)
            ("nightlife_upgrade_cabaret", [
                (party_slot_eq, "$current_town", slot_town_mikajime_status, 3),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 12000),
            ], "Upgrade to Lv.3 Grand Cabaret Club (12,000 yen -> +4,200 yen/week, +5 town relation, +15 Renown).", [
                (troop_remove_gold, "trp_player", 12000),
                (party_set_slot, "$current_town", slot_town_mikajime_status, 4),
                (call_script, "script_change_player_relation_with_center", "$current_town", 5),
                (call_script, "script_change_troop_renown", "trp_player", 15),
                (display_message, "@REAL ESTATE LV.3: Grand Cabaret Club opened! +4,200 yen/week income, +15 Renown.", 0xFFFFDD66),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 8. Tier 5: Upgrade to Lv.4 Neon Commercial Tower (25,000 yen -> 7,500 yen/week)
            ("nightlife_upgrade_tower", [
                (party_slot_eq, "$current_town", slot_town_mikajime_status, 4),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 25000),
            ], "Acquire Lv.4 Neon Commercial Tower (25,000 yen -> +7,500 yen/week, +8 town relation, +25 Renown).", [
                (troop_remove_gold, "trp_player", 25000),
                (party_set_slot, "$current_town", slot_town_mikajime_status, 5),
                (call_script, "script_change_player_relation_with_center", "$current_town", 8),
                (call_script, "script_change_troop_renown", "trp_player", 25),
                (display_message, "@REAL ESTATE LV.4: You now own the district's Neon Commercial Tower! +7,500 yen/week income, +25 Renown!", 0xFFFFDD44),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 9. Shortcut to Yami-kin Office when in debt
            ("nightlife_goto_yamikin", [
                (gt, "$g_yamikin_debt", 0),
            ], "Step upstairs to settle your Yami-kin Toichi debt.", [
                (jump_to_menu, "mnu_yamikin_office"),
            ]),

            # 10. Leave back to town menu
            ("nightlife_leave", [], "Step back out onto the neon street.", [
                (jump_to_menu, "mnu_town"),
            ]),
        ]
    ),

    # -----------------------------------------------------------------------
    # Underground Arena Menu (赛之河原 / 苍天堀地下斗技场)
    # -----------------------------------------------------------------------
    (
        "osaka_underground_arena", 0,
        "1993 OSAKA UNDERGROUND ARENA -- {s1} PIT^^Deep beneath the neon district, high-rollers pack the steel cage. One iron rule governs the pit: NO FIREARMS -- only cold steel and bare grit.^^Champion Status: {s2}",
        "none",
        [
            (str_store_party_name, s1, "$current_town"),
            (try_begin),
                (ge, "$g_arena_champion_unlocked", 1),
                (str_store_string, s2, "@Pit Champion (Pit Champion Bodyguard recruitment unlocked!)"),
            (else_try),
                (str_store_string, s2, "@Challenger (Defeat Kijima the Pit Tiger in Championship Bout to unlock Bodyguards)"),
            (try_end),
        ],
        [
            # Tier 1: Street Lightweight Bout
            ("arena_bout_tier1", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 500),
            ], "Enter Lightweight Street Bout (500 yen entry -> 2,500 yen prize, +8 Renown; vs 3 Brawlers).", [
                (troop_remove_gold, "trp_player", 500),
                (assign, "$g_arena_match_tier", 1),
                (party_get_slot, ":arena_scene", "$current_town", slot_town_arena),
                (modify_visitors_at_site, ":arena_scene"),
                (reset_visitors),
                (set_visitor, 0, "trp_player"),
                (set_visitor, 1, "trp_arena_brawler"),
                (set_visitor, 2, "trp_arena_brawler"),
                (set_visitor, 3, "trp_arena_brawler"),
                (set_jump_mission, "mt_osaka_underground_arena"),
                (jump_to_scene, ":arena_scene"),
                (change_screen_mission),
            ]),

            # Tier 2: Yakuza Deathmatch
            ("arena_bout_tier2", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 1500),
            ], "Enter Yakuza Blade Deathmatch (1,500 yen entry -> 7,500 yen prize, +18 Renown; vs 4 Blade Enforcers).", [
                (troop_remove_gold, "trp_player", 1500),
                (assign, "$g_arena_match_tier", 2),
                (party_get_slot, ":arena_scene", "$current_town", slot_town_arena),
                (modify_visitors_at_site, ":arena_scene"),
                (reset_visitors),
                (set_visitor, 0, "trp_player"),
                (set_visitor, 1, "trp_arena_enforcer"),
                (set_visitor, 2, "trp_arena_enforcer"),
                (set_visitor, 3, "trp_arena_enforcer"),
                (set_visitor, 4, "trp_arena_enforcer"),
                (set_jump_mission, "mt_osaka_underground_arena"),
                (jump_to_scene, ":arena_scene"),
                (change_screen_mission),
            ]),

            # Tier 3: Pit Championship Bout
            ("arena_bout_tier3", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 3000),
            ], "Challenge Pit Champion Kijima (3,000 yen entry -> 18,000 yen prize, +35 Renown, unlocks Bodyguards).", [
                (troop_remove_gold, "trp_player", 3000),
                (assign, "$g_arena_match_tier", 3),
                (party_get_slot, ":arena_scene", "$current_town", slot_town_arena),
                (modify_visitors_at_site, ":arena_scene"),
                (reset_visitors),
                (set_visitor, 0, "trp_player"),
                (set_visitor, 1, "trp_arena_champion"),
                (set_visitor, 2, "trp_arena_enforcer"),
                (set_visitor, 3, "trp_arena_enforcer"),
                (set_jump_mission, "mt_osaka_underground_arena"),
                (jump_to_scene, ":arena_scene"),
                (change_screen_mission),
            ]),

            # Recruit Pit Champion Bodyguard (unlocked after beating Tier 3)
            ("arena_hire_bodyguard", [
                (ge, "$g_arena_champion_unlocked", 1),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 3000),
                (party_get_free_companions_capacity, ":cap", "p_main_party"),
                (ge, ":cap", 1),
            ], "Hire a Pit Champion Bodyguard (3,000 yen, Lv32 elite fighter joins your crew).", [
                (troop_remove_gold, "trp_player", 3000),
                (party_add_members, "p_main_party", "trp_arena_bodyguard", 1),
                (display_message, "@UNDERGROUND ARENA: A Pit Champion Bodyguard (Lv32) has joined your crew!", 0xFF66FF66),
                (jump_to_menu, "mnu_osaka_underground_arena"),
            ]),

            # Back to Nightlife Hub
            ("arena_back_nightlife", [], "Take the elevator back up to the Neon District.", [
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),
        ]
    ),
]


def modmerge(var_set):
    game_menus = var_set["game_menus"]
    existing = set(m[0] for m in game_menus)
    for m in osaka_nightlife_menus:
        if m[0] not in existing:
            game_menus.append(m)

    # Inject town_osaka_nightlife and modernize town_brothel label in mnu_town
    for idx, m in enumerate(game_menus):
        if m[0] == "town":
            opts = list(m[5])
            new_opts = []
            for o in opts:
                if o[0] == "town_brothel":
                    o_list = list(o)
                    o_list[2] = "Enter your Private Cabaret & Tobita Ryotei Room."
                    new_opts.append(tuple(o_list))
                else:
                    new_opts.append(o)
            if not any(o[0] == "town_osaka_nightlife" for o in new_opts):
                # CRITICAL: Insert after town_yamikin or castle_inspect (preserve scene passage indices 0..8)
                ins_pos = len(new_opts)
                for j, o in enumerate(new_opts):
                    if o[0] == "town_yamikin":
                        ins_pos = j + 1
                        break
                if ins_pos == len(new_opts):
                    for j, o in enumerate(new_opts):
                        if o[0] == "castle_inspect":
                            ins_pos = j + 1
                            break
                new_opts.insert(ins_pos, town_osaka_nightlife_option)
            game_menus[idx] = (m[0], m[1], m[2], m[3], m[4], new_opts)
            break
