# -*- coding: utf-8 -*-
"""1993 Osaka Nightlife ModMerger: 5-tier Weekly Empire Dividend Payout & Rival Club Raid Trigger."""
from header_common import *
from header_operations import *
from module_constants import *

from core.shared_constants import slot_town_mikajime_status, slot_town_club_trouble

yakuza_nightlife_simple_triggers = [
    # Every 168 hours (1 week), pay out 5-tier Mikajime-ryo & Real Estate/Cabaret dividends (skips raided districts)
    (168, [
        (assign, ":total_income", 0),
        (assign, ":num_districts", 0),
        (assign, ":num_frozen", 0),
        (try_for_range, ":t_no", towns_begin, towns_end),
            (party_get_slot, ":st", ":t_no", slot_town_mikajime_status),
            (gt, ":st", 0),
            (try_begin),
                (party_slot_eq, ":t_no", slot_town_club_trouble, 1),
                (val_add, ":num_frozen", 1),
            (else_try),
                (val_add, ":num_districts", 1),
                (try_begin),
                    (eq, ":st", 5),
                    (val_add, ":total_income", 7500),
                (else_try),
                    (eq, ":st", 4),
                    (val_add, ":total_income", 4200),
                (else_try),
                    (eq, ":st", 3),
                    (val_add, ":total_income", 2200),
                (else_try),
                    (eq, ":st", 2),
                    (val_add, ":total_income", 1100),
                (else_try),
                    (eq, ":st", 1),
                    (val_add, ":total_income", 800),
                (try_end),
            (try_end),
        (try_end),
        (try_begin),
            (gt, ":total_income", 0),
            (troop_add_gold, "trp_player", ":total_income"),
            (assign, reg1, ":total_income"),
            (assign, reg2, ":num_districts"),
            (display_message, "@WEEKLY OSAKA EMPIRE INCOME: +{reg1} yen collected from {reg2} active districts!", 0xFF66FF66),
        (try_end),
        (try_begin),
            (gt, ":num_frozen", 0),
            (assign, reg3, ":num_frozen"),
            (display_message, "@WARNING: {reg3} of your districts are under rival raid -- clear them out to resume weekly payouts!", 0xFFFF6644),
        (try_end),
    ]),

    # Every 48 hours: small chance (12%) that rival thugs raid one owned Lv.1+ business (max 1 active raid at a time)
    (48, [
        (assign, ":already_trouble", 0),
        (try_for_range, ":t_no", towns_begin, towns_end),
            (party_slot_eq, ":t_no", slot_town_club_trouble, 1),
            (assign, ":already_trouble", 1),
        (try_end),
        (eq, ":already_trouble", 0),
        (store_random_in_range, ":roll", 0, 100),
        (lt, ":roll", 12),
        (assign, ":picked", -1),
        (try_for_range, ":t_no", towns_begin, towns_end),
            (eq, ":picked", -1),
            (party_get_slot, ":st", ":t_no", slot_town_mikajime_status),
            (ge, ":st", 2),
            (store_random_in_range, ":r2", 0, 3),
            (eq, ":r2", 0),
            (assign, ":picked", ":t_no"),
        (try_end),
        (try_begin),
            (gt, ":picked", 0),
            (party_set_slot, ":picked", slot_town_club_trouble, 1),
            (str_store_party_name, s1, ":picked"),
            (display_message, "@TURF ALERT: Rival thugs are trashing your club in {s1}! Visit its Neon District to drive them out!", 0xFFFF5555),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_nightlife_simple_triggers)
