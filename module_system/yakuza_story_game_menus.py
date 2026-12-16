# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: opening, battle settlement hooks, and finale game menus."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *
from yakuza_menu_util import inject_town_menu_option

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

# Prepended to total_victory before script_clear_party_group runs.
# Matches $g_enemy_party / $g_encountered_party directly against $g_osaka_hit_squad_party
# (works even if player bypassed dialog via encounter_attack, and stays idempotent on re-entry via stage == 2).
STORY_VICTORY_HOOK = [
    (try_begin),
        (eq, "$g_osaka_story_stage", 2),
        (gt, "$g_osaka_hit_squad_party", 0),
        (this_or_next|eq, "$g_enemy_party", "$g_osaka_hit_squad_party"),
        (eq, "$g_encountered_party", "$g_osaka_hit_squad_party"),
        (party_is_active, "$g_osaka_hit_squad_party"),
        (party_get_template_id, ":hit_tpl", "$g_osaka_hit_squad_party"),
        (eq, ":hit_tpl", "pt_kurogane_hit_squad"),
        (assign, "$g_osaka_story_stage", 3),
        (assign, "$g_osaka_hit_squad_party", 0),
        (try_begin),
            (neg|player_has_item, "itm_kurogane_ledger"),
            (troop_add_item, "trp_player", "itm_kurogane_ledger", 0),
        (try_end),
        (complete_quest, "qst_osaka_hit_squad"),
        (add_xp_to_troop, 2000, "trp_player"),
        (setup_quest_text, "qst_osaka_report_aniki"),
        (start_quest, "qst_osaka_report_aniki"),
        (display_message, "@OSAKA 1993: Kurogane Hit Squad eliminated! (+2,000 XP). You seized the Kurogane Toichi Ledger -- enter any town to meet Aniki Kenji!", 0xFF66FF66),
    (try_end),
]

STORY_DEFEAT_HOOK = [
    (try_begin),
        (eq, "$g_osaka_story_stage", 2),
        (gt, "$g_osaka_hit_squad_party", 0),
        (this_or_next|eq, "$g_enemy_party", "$g_osaka_hit_squad_party"),
        (eq, "$g_encountered_party", "$g_osaka_hit_squad_party"),
        (party_is_active, "$g_osaka_hit_squad_party"),
        (party_get_template_id, ":hit_tpl", "$g_osaka_hit_squad_party"),
        (eq, ":hit_tpl", "pt_kurogane_hit_squad"),
        (display_message, "@OSAKA 1993: Kurogane's Hit Squad beat you back. Regroup and finish them to seize the Toichi Ledger!", 0xFFFF6666),
    (try_end),
]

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
            (str_store_faction_name, s11, "fac_kingdom_2"),
            (str_store_faction_name, s12, "fac_kingdom_6"),
            (str_store_faction_name, s13, "fac_kingdom_1"),
            (str_store_faction_name, s14, "fac_kingdom_3"),
        ],
        [
            ("osaka_finale_yakuza", [(eq, "$g_osaka_story_stage", 3), (player_has_item, "itm_kurogane_ledger")], "Old-School Gokudo Path: Take a Yakuza Katana & build ties with {s11} (+10 relation).", [
                (call_script, "script_osaka_finish_story", "fac_kingdom_2", "itm_yakuzakatana", 0, "itm_bubble_double_suit"),
                (change_screen_return),
            ]),
            ("osaka_finale_syndicate", [(eq, "$g_osaka_story_stage", 3), (player_has_item, "itm_kurogane_ledger")], "Port Smuggler Path: Take a Glock 22 & build ties with {s12} (+10 relation).", [
                (call_script, "script_osaka_finish_story", "fac_kingdom_6", "itm_glock", "itm_cartridges_10", "itm_coat_gangster"),
                (change_screen_return),
            ]),
            ("osaka_finale_police", [(eq, "$g_osaka_story_stage", 3), (player_has_item, "itm_kurogane_ledger")], "Marubo Informant Path: Take a SIG P229 & build ties with {s13} (+10 relation).", [
                (call_script, "script_osaka_finish_story", "fac_kingdom_1", "itm_sigsauer", "itm_cartridges_10", "itm_marubo_trench"),
                (change_screen_return),
            ]),
            ("osaka_finale_nishinari", [(eq, "$g_osaka_story_stage", 3), (player_has_item, "itm_kurogane_ledger")], "Kamagasaki Street Path: Take a Mossberg 930 & build ties with {s14} (+10 relation).", [
                (call_script, "script_osaka_finish_story", "fac_kingdom_3", "itm_mossberg930", "itm_cartridges_10", "itm_dokajan_jacket"),
                (change_screen_return),
            ]),
            # Recovery fallback if player lost/sold/dropped the ledger in Stage 3
            ("osaka_finale_recover_ledger", [(eq, "$g_osaka_story_stage", 3), (neg|player_has_item, "itm_kurogane_ledger")], "Tell Aniki Kenji the ledger went missing -- have his informant pull a duplicate copy.", [
                (troop_add_item, "trp_player", "itm_kurogane_ledger", 0),
                (display_message, "@ANIKI KENJI: No sweat -- my guy at the pawnshop pulled a backup copy of the Kurogane Toichi Ledger.", 0xFF88DDFF),
                (jump_to_menu, "mnu_osaka_1993_finale"),
            ]),
            ("osaka_finale_leave", [(eq, "$g_osaka_story_stage", 3), (neg|player_has_item, "itm_kurogane_ledger")], "Step back out onto the street.", [
                (jump_to_menu, "mnu_town"),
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

    # Inject report-back option into mnu_town using shared passage-safe helper
    inject_town_menu_option(game_menus, town_osaka_report_option, after_ids=("castle_inspect",))

    # Prepend victory/defeat hooks before native party cleanup
    for idx, m in enumerate(game_menus):
        if m[0] == "total_victory":
            ops = STORY_VICTORY_HOOK + list(m[4])
            game_menus[idx] = (m[0], m[1], m[2], m[3], ops, m[5])
        elif m[0] == "total_defeat":
            ops = STORY_DEFEAT_HOOK + list(m[4])
            game_menus[idx] = (m[0], m[1], m[2], m[3], ops, m[5])
