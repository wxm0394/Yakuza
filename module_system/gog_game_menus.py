# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: clean Yami-kin loan shark menu (no menu hijacks)."""
from header_common import *
from header_game_menus import *
from header_operations import *
from module_constants import *

town_yamikin_option = (
    "town_yamikin",
    [
        (party_slot_eq, "$current_town", slot_party_type, spt_town),
        (eq, "$all_doors_locked", 0),
        (this_or_next|eq, "$entry_to_town_forbidden", 0),
        (eq, "$sneaked_into_town", 1),
    ],
    "Visit the back-alley Yami-kin (Loan Shark).",
    [
        (jump_to_menu, "mnu_yamikin_office"),
    ],
)

yamikin_office_menu = (
    "yamikin_office", 0,
    "A dim concrete office above a pachinko parlor. A neon sign hums outside while a lender in a wide-shouldered suit taps an abacus.^^Current Yami-kin Debt: {reg1} yen^Days until next Toichi (+10%) interest: {reg2}^Overdue cycles: {reg3}^^Rule of the street: Toichi adds 10% every 10 days. Miss a cycle and Yami-kin Debt Collectors will hunt you down across Osaka.",
    "none",
    [
        (assign, reg1, "$g_yamikin_debt"),
        (store_sub, reg2, 10, "$g_yamikin_days_elapsed"),
        (val_max, reg2, 0),
        (assign, reg3, "$g_yamikin_overdue"),
    ],
    [
        ("yamikin_borrow_1000", [
            (le, "$g_yamikin_debt", 19000),
        ], "Borrow 1,000 yen (Toichi: +10% every 10 days).", [
            (troop_add_gold, "trp_player", 1000),
            (val_add, "$g_yamikin_debt", 1000),
            (display_message, "@You signed a promissory note for 1,000 yen. Watch the 10-day Toichi clock.", 0xFFFFCC44),
            (jump_to_menu, "mnu_yamikin_office"),
        ]),
        ("yamikin_borrow_5000", [
            (le, "$g_yamikin_debt", 15000),
        ], "Borrow 5,000 yen (Toichi: +10% every 10 days).", [
            (troop_add_gold, "trp_player", 5000),
            (val_add, "$g_yamikin_debt", 5000),
            (display_message, "@You took 5,000 yen in Yami-kin cash. Miss a payment and collectors will come for you.", 0xFFFF8844),
            (jump_to_menu, "mnu_yamikin_office"),
        ]),
        ("yamikin_repay_1000", [
            (gt, "$g_yamikin_debt", 0),
            (store_troop_gold, ":gold", "trp_player"),
            (ge, ":gold", 1000),
        ], "Repay 1,000 yen toward your debt.", [
            (assign, ":pay", 1000),
            (val_min, ":pay", "$g_yamikin_debt"),
            (troop_remove_gold, "trp_player", ":pay"),
            (val_sub, "$g_yamikin_debt", ":pay"),
            (assign, "$g_yamikin_days_elapsed", 0),
            (try_begin),
                (gt, "$g_yamikin_overdue", 0),
                (val_sub, "$g_yamikin_overdue", 1),
            (try_end),
            (try_begin),
                (le, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_debt", 0),
                (assign, "$g_yamikin_overdue", 0),
                (try_begin),
                    (gt, "$g_yamikin_collector_party", 0),
                    (party_is_active, "$g_yamikin_collector_party"),
                    (remove_party, "$g_yamikin_collector_party"),
                    (assign, "$g_yamikin_collector_party", 0),
                (try_end),
                (display_message, "@Your Yami-kin debt is fully cleared. The lender tears up your promissory note.", 0xFF66FF66),
            (else_try),
                (display_message, "@You paid down your Yami-kin balance and reset the 10-day Toichi timer.", 0xFF88FF88),
            (try_end),
            (jump_to_menu, "mnu_yamikin_office"),
        ]),
        ("yamikin_repay_all", [
            (gt, "$g_yamikin_debt", 0),
            (store_troop_gold, ":gold", "trp_player"),
            (ge, ":gold", "$g_yamikin_debt"),
            (assign, reg4, "$g_yamikin_debt"),
        ], "Repay entire debt ({reg4} yen) and clear your name.", [
            (troop_remove_gold, "trp_player", "$g_yamikin_debt"),
            (assign, "$g_yamikin_debt", 0),
            (assign, "$g_yamikin_days_elapsed", 0),
            (assign, "$g_yamikin_overdue", 0),
            (try_begin),
                (gt, "$g_yamikin_collector_party", 0),
                (party_is_active, "$g_yamikin_collector_party"),
                (remove_party, "$g_yamikin_collector_party"),
                (assign, "$g_yamikin_collector_party", 0),
            (try_end),
            (display_message, "@Debt settled in full. Any Yami-kin collectors have been called off.", 0xFF66FF66),
            (jump_to_menu, "mnu_yamikin_office"),
        ]),
        ("yamikin_leave", [], "Leave the Yami-kin office.", [
            (jump_to_menu, "mnu_town"),
        ]),
    ],
)

def modmerge(var_set):
    menus = var_set["game_menus"]
    existing = set(m[0] for m in menus)
    # Inject town_yamikin into mnu_town right after town_tavern
    for idx, m in enumerate(menus):
        if m[0] == "town":
            ml = list(m)
            opts = list(ml[5])
            if not any(o[0] == "town_yamikin" for o in opts):
                insert_pos = len(opts)
                # CRITICAL: Insert after castle_inspect (index 8) to preserve scene passage indices 0..8
                for oi, o in enumerate(opts):
                    if o[0] == "castle_inspect":
                        insert_pos = oi + 1
                        break
                opts.insert(insert_pos, town_yamikin_option)
                ml[5] = opts
                menus[idx] = tuple(ml)
            break
    if "yamikin_office" not in existing:
        menus.append(yamikin_office_menu)
