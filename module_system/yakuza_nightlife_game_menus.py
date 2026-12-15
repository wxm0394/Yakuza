# -*- coding: utf-8 -*-
"""1993 Osaka Nightlife ModMerger: Kitashinchi Cabaret / Tobita Shinchi Intel & Mikajime-ryo Protection Racket."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *

# Unused party slot (460..464 are rent/upkeep/assets/debt/deadline; 465 is free)
slot_town_mikajime_status = 465  # 0 = none, 1 = mikajime-ryo (800 yen/wk), 2 = club silent partner (1100 yen/wk)

town_osaka_nightlife_option = (
    "town_osaka_nightlife",
    [
        (party_slot_eq, "$current_town", slot_party_type, spt_town),
        (eq, "$all_doors_locked", 0),
        (this_or_next|eq, "$entry_to_town_forbidden", 0),
        (eq, "$sneaked_into_town", 1),
    ],
    "Visit the Kitashinchi Cabaret & Tobita Shinchi District (Intel & Mikajime-ryo).",
    [
        (jump_to_menu, "mnu_osaka_nightlife_hub"),
    ],
)

osaka_nightlife_menus = [
    (
        "osaka_nightlife_hub", 0,
        "1993 OSAKA NIGHTLIFE -- {s1} NEON DISTRICT^^Pink neon reflects off wet asphalt as a velvet-curtained lounge hums with bubble-era jazz. Behind the mahogany counter, the Club Mama-san pours Suntory whisky and trades whispers with detectives, bankers, and syndicate lieutenants alike.^^District Control ({s1}): {s2}^Total Weekly Nightlife & Mikajime-ryo Income: {reg1} yen/week^Current Yami-kin Toichi Debt: {reg2} yen",
        "none",
        [
            (str_store_party_name, s1, "$current_town"),
            (party_get_slot, ":status", "$current_town", slot_town_mikajime_status),
            (try_begin),
                (eq, ":status", 2),
                (str_store_string, s2, "@Silent Partner Club Stake (1,100 yen/week)"),
            (else_try),
                (eq, ":status", 1),
                (str_store_string, s2, "@Mikajime-ryo Protection Racket (800 yen/week)"),
            (else_try),
                (str_store_string, s2, "@Unclaimed District"),
            (try_end),
            # Compute total weekly nightlife income across all towns
            (assign, ":total_wk", 0),
            (try_for_range, ":t_no", towns_begin, towns_end),
                (party_get_slot, ":st", ":t_no", slot_town_mikajime_status),
                (try_begin),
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
            # 1. Buy Underworld Intel from Mama-san (300 yen)
            ("nightlife_buy_intel", [
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 300),
            ], "Buy underworld intel from the Mama-san (300 yen).", [
                (troop_remove_gold, "trp_player", 300),
                (add_xp_to_troop, 120, "trp_player"),
                (assign, ":reported_threat", 0),
                # Check Kurogane Hit Squad first
                (try_begin),
                    (gt, "$g_osaka_hit_squad_party", 0),
                    (party_is_active, "$g_osaka_hit_squad_party"),
                    (store_distance_to_party_from_party, reg3, "$g_osaka_hit_squad_party", "$current_town"),
                    (party_get_num_companions, reg4, "$g_osaka_hit_squad_party"),
                    (display_message, "@MAMA-SAN INTEL: Kurogane Finance Hit Squad ({reg4} armed men) was just spotted {reg3} km from here!", 0xFFFF6666),
                    (assign, ":reported_threat", 1),
                (try_end),
                # Check Yami-kin Debt Collectors
                (try_begin),
                    (gt, "$g_yamikin_collector_party", 0),
                    (party_is_active, "$g_yamikin_collector_party"),
                    (store_distance_to_party_from_party, reg3, "$g_yamikin_collector_party", "$current_town"),
                    (party_get_num_companions, reg4, "$g_yamikin_collector_party"),
                    (display_message, "@MAMA-SAN INTEL: Yami-kin Debt Collectors ({reg4} enforcers) are prowling {reg3} km from here!", 0xFFFF8844),
                    (assign, ":reported_threat", 1),
                (try_end),
                # Report nearest active syndicate boss / faction lord party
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

            # 2. Buy Bottle Service for Your Crew (+15 Morale, Full HP)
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

            # 3. Demand Mikajime-ryo Protection Money (800 yen/week)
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

            # 4. Invest as Silent Partner in the Cabaret Club (2,000 yen -> 1,100 yen/week clean)
            ("nightlife_invest_club", [
                (neg|party_slot_eq, "$current_town", slot_town_mikajime_status, 2),
                (store_troop_gold, ":gold", "trp_player"),
                (ge, ":gold", 2000),
            ], "Buy a silent-partner stake in the Cabaret Club (2,000 yen -> +1,100 yen/week clean income, +3 town relation).", [
                (troop_remove_gold, "trp_player", 2000),
                (party_set_slot, "$current_town", slot_town_mikajime_status, 2),
                (call_script, "script_change_player_relation_with_center", "$current_town", 3),
                (call_script, "script_change_troop_renown", "trp_player", 5),
                (display_message, "@CABARET STAKE: You became silent partner of this district's premier club! +1,100 yen/week clean income, +5 Renown.", 0xFF66FF66),
                (jump_to_menu, "mnu_osaka_nightlife_hub"),
            ]),

            # 5. Shortcut to Yami-kin Office when in debt
            ("nightlife_goto_yamikin", [
                (gt, "$g_yamikin_debt", 0),
            ], "Step upstairs to settle your Yami-kin Toichi debt.", [
                (jump_to_menu, "mnu_yamikin_office"),
            ]),

            # 6. Leave back to town menu
            ("nightlife_leave", [], "Step back out onto the neon street.", [
                (jump_to_menu, "mnu_town"),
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
