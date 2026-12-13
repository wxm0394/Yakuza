# -*- coding: utf-8 -*-
"""1993 Osaka Nightlife ModMerger: Weekly Mikajime-ryo & Cabaret Club dividend payout."""
from header_common import *
from header_operations import *
from module_constants import *

slot_town_mikajime_status = 465

yakuza_nightlife_simple_triggers = [
    # Every 168 hours (1 week), pay out Mikajime-ryo protection fees & Cabaret Club dividends
    (168, [
        (assign, ":total_income", 0),
        (assign, ":num_districts", 0),
        (try_for_range, ":t_no", towns_begin, towns_end),
            (party_get_slot, ":st", ":t_no", slot_town_mikajime_status),
            (try_begin),
                (eq, ":st", 2),
                (val_add, ":total_income", 1100),
                (val_add, ":num_districts", 1),
            (else_try),
                (eq, ":st", 1),
                (val_add, ":total_income", 800),
                (val_add, ":num_districts", 1),
            (try_end),
        (try_end),
        (try_begin),
            (gt, ":total_income", 0),
            (troop_add_gold, "trp_player", ":total_income"),
            (assign, reg1, ":total_income"),
            (assign, reg2, ":num_districts"),
            (display_message, "@WEEKLY MIKAJIME-RYO & CABARET INCOME: +{reg1} yen collected from {reg2} Osaka districts!", 0xFF66FF66),
        (try_end),
    ]),
]


def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yakuza_nightlife_simple_triggers)
