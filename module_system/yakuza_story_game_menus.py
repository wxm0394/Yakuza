# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: opening & finale game menus."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *

town_osaka_report_option = (
    "town_osaka_report_aniki",
    [
        (eq, "$g_osaka_story_stage", 3),
        (party_slot_eq, "$current_town", slot_party_type, spt_town),
    ],
    "Meet Aniki Kenji at the back-alley izakaya (Deliver the Kurogane Ledger).",
    [
        (jump_to_menu, "mnu_osaka_1993_finale"),
    ],
)

yakuza_story_menus = [
    (
        "osaka_1993_opening", 0,
        "HEISEI 5 (1993) -- POST-BUBBLE OSAKA^^The Nikkei bubble has imploded. Neon signs still buzz over Dotonbori and Nishinari, but bad loans and land-sharking (Jiageya) have turned the Kansai streets into a powder keg. Your family's small metalworks just went under, leaving a 3,000-yen Toichi (10% every 10 days) debt with Kurogane Finance -- and their collectors have already put a bounty on your head.^^Your pager beeps at a rainy payphone. It is Aniki Kenji, an old friend from Nishinari:^'Listen up, {playername}. Kurogane Finance is sending a hit squad after you. I stashed an M1911 pistol, a box of rounds, a baseball bat, and 500 yen in Locker #19 at Shin-Imamiya Station. Grab at least 8 street hands fast, crush their hit squad, and bring me their Toichi ledger!'",
        "none",
        [],
        [
            ("osaka_opening_accept", [], "Grab the stash from Locker #19 and take on Kurogane Finance (Start 1993 Opening Storyline).", [
                (assign, "$g_osaka_story_stage", 1),
                (troop_add_item, "trp_player", "itm_coltpistol", 0),
                (troop_add_item, "trp_player", "itm_cartridges_10", 0),
                (troop_add_item, "trp_player", "itm_baseballbat", 0),
                (troop_add_gold, "trp_player", 500),
                (val_add, "$g_yamikin_debt", 3000),
                (assign, "$g_yamikin_days_elapsed", 0),
                (setup_quest_text, "qst_osaka_bubble_trouble"),
                (start_quest, "qst_osaka_bubble_trouble"),
                (setup_quest_text, "qst_osaka_recruit_crew"),
                (start_quest, "qst_osaka_recruit_crew"),
                (display_message, "@OSAKA 1993: Received M1911 Colt, ammo, baseball bat, and 500 yen. Kurogane Toichi debt: 3,000 yen.", 0xFFFFCC44),
                (display_message, "@OBJECTIVE: Recruit at least 8 street hands into your crew before Kurogane's hit squad arrives!", 0xFF88DDFF),
                (change_screen_return),
            ]),
            ("osaka_opening_skip", [], "Walk away from the payphone and carve your own path (Pure Sandbox Mode).", [
                (assign, "$g_osaka_story_stage", 99),
                (display_message, "@You pocket your pager and step into the Osaka rain. Pure Sandbox mode active.", 0xFFCCCCCC),
                (change_screen_return),
            ]),
        ]
    ),
    (
        "osaka_1993_finale", 0,
        "NISHINARI BACK-ALLEY IZAKAYA -- LATE NIGHT^^Steam rises from a pot of oden as Aniki Kenji flips through the bloodstained Kurogane Finance Toichi ledger you seized from the hit squad. He tears out your family's promissory note and drops it into an ashtray, lighting it with a Zippo.^^'Clean work, {playername}. With Kurogane's ledger in our hands, your Yami-kin debt is wiped clean, and I liquidated their cash stash -- 5,000 yen is yours to start your own crew. Word is already spreading across Osaka. Before you walk out that door, tell me whose banner you want to build ties with first, and take one piece from my private locker.'",
        "none",
        [
            (try_begin),
                (neq, "$g_osaka_story_stage", 3),
                (change_screen_return),
            (try_end),
        ],
        [
            ("osaka_finale_yakuza", [(eq, "$g_osaka_story_stage", 3)], "Old-School Gokudo Path: Take a Yakuza Katana & build ties with Naniwa-kai (+10 relation).", [
                (assign, "$g_osaka_story_stage", 4),
                (assign, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_days_elapsed", 0),
                (assign, "$g_yamikin_overdue", 0),
                (troop_add_gold, "trp_player", 5000),
                (troop_add_item, "trp_player", "itm_yakuzakatana", 0),
                (troop_add_item, "trp_player", "itm_bubble_double_suit", 0),
                (call_script, "script_change_player_relation_with_faction", "fac_kingdom_2", 10),
                (call_script, "script_change_troop_renown", "trp_player", 15),
                (complete_quest, "qst_osaka_report_aniki"),
                (complete_quest, "qst_osaka_bubble_trouble"),
                (display_message, "@STORYLINE COMPLETE: Yami-kin debt cleared! +5,000 yen, +15 Renown, Yakuza Katana, Bubble Double-Breasted Suit, +10 Naniwa-kai relation.", 0xFF66FF66),
                (change_screen_return),
            ]),
            ("osaka_finale_syndicate", [(eq, "$g_osaka_story_stage", 3)], "Port Smuggler Path: Take a Glock 22 & build ties with Kobe Port Syndicate (+10 relation).", [
                (assign, "$g_osaka_story_stage", 4),
                (assign, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_days_elapsed", 0),
                (assign, "$g_yamikin_overdue", 0),
                (troop_add_gold, "trp_player", 5000),
                (troop_add_item, "trp_player", "itm_glock", 0),
                (troop_add_item, "trp_player", "itm_cartridges_10", 0),
                (troop_add_item, "trp_player", "itm_coat_gangster", 0),
                (call_script, "script_change_player_relation_with_faction", "fac_kingdom_6", 10),
                (call_script, "script_change_troop_renown", "trp_player", 15),
                (complete_quest, "qst_osaka_report_aniki"),
                (complete_quest, "qst_osaka_bubble_trouble"),
                (display_message, "@STORYLINE COMPLETE: Yami-kin debt cleared! +5,000 yen, +15 Renown, Glock 22 + ammo, Gangster Coat, +10 Kobe Port Syndicate relation.", 0xFF66FF66),
                (change_screen_return),
            ]),
            ("osaka_finale_police", [(eq, "$g_osaka_story_stage", 3)], "Marubo Informant Path: Take a SIG P229 & build ties with Osaka Prefectural Police (+10 relation).", [
                (assign, "$g_osaka_story_stage", 4),
                (assign, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_days_elapsed", 0),
                (assign, "$g_yamikin_overdue", 0),
                (troop_add_gold, "trp_player", 5000),
                (troop_add_item, "trp_player", "itm_sigsauer", 0),
                (troop_add_item, "trp_player", "itm_cartridges_10", 0),
                (troop_add_item, "trp_player", "itm_marubo_trench", 0),
                (call_script, "script_change_player_relation_with_faction", "fac_kingdom_1", 10),
                (call_script, "script_change_troop_renown", "trp_player", 15),
                (complete_quest, "qst_osaka_report_aniki"),
                (complete_quest, "qst_osaka_bubble_trouble"),
                (display_message, "@STORYLINE COMPLETE: Yami-kin debt cleared! +5,000 yen, +15 Renown, SIG P229 + ammo, Marubo Trenchcoat, +10 Osaka Police relation.", 0xFF66FF66),
                (change_screen_return),
            ]),
            ("osaka_finale_nishinari", [(eq, "$g_osaka_story_stage", 3)], "Kamagasaki Street Path: Take a Mossberg 930 & build ties with Nishinari Union (+10 relation).", [
                (assign, "$g_osaka_story_stage", 4),
                (assign, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_days_elapsed", 0),
                (assign, "$g_yamikin_overdue", 0),
                (troop_add_gold, "trp_player", 5000),
                (troop_add_item, "trp_player", "itm_mossberg930", 0),
                (troop_add_item, "trp_player", "itm_cartridges_10", 0),
                (troop_add_item, "trp_player", "itm_dokajan_jacket", 0),
                (call_script, "script_change_player_relation_with_faction", "fac_kingdom_3", 10),
                (call_script, "script_change_troop_renown", "trp_player", 15),
                (complete_quest, "qst_osaka_report_aniki"),
                (complete_quest, "qst_osaka_bubble_trouble"),
                (display_message, "@STORYLINE COMPLETE: Yami-kin debt cleared! +5,000 yen, +15 Renown, Mossberg 930 + ammo, Dokajan Jacket, +10 Nishinari Union relation.", 0xFF66FF66),
                (change_screen_return),
            ]),
        ]
    ),
]


def modmerge(var_set):
    game_menus = var_set["game_menus"]
    existing_menus = set(m[0] for m in game_menus)
    for m in yakuza_story_menus:
        if m[0] not in existing_menus:
            game_menus.append(m)
    # Inject report-back option into the main town menu
    for idx, m in enumerate(game_menus):
        if m[0] == "town":
            opts = list(m[5])
            if not any(o[0] == "town_osaka_report_aniki" for o in opts):
                # CRITICAL: Never insert before index 9 (0..8 are hardcoded scene passage door targets!)
                ins_pos = len(opts)
                for oi, o in enumerate(opts):
                    if o[0] == "castle_inspect":
                        ins_pos = oi + 1
                        break
                opts.insert(ins_pos, town_osaka_report_option)
                game_menus[idx] = (m[0], m[1], m[2], m[3], m[4], opts)
            break
