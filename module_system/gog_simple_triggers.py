# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: Yami-kin Toichi (+10%/10d) interest & debt collector pursuit."""
from header_common import *
from header_operations import *
from header_parties import *
from module_constants import *

yamikin_simple_triggers = [
    (24, [
        (try_begin),
            (gt, "$g_yamikin_debt", 0),
            (val_add, "$g_yamikin_days_elapsed", 1),
            (try_begin),
                (ge, "$g_yamikin_days_elapsed", 10),
                (assign, "$g_yamikin_days_elapsed", 0),
                (store_div, ":interest", "$g_yamikin_debt", 10),
                (val_max, ":interest", 100),
                (val_add, "$g_yamikin_debt", ":interest"),
                (val_add, "$g_yamikin_overdue", 1),
                (assign, reg1, ":interest"),
                (assign, reg2, "$g_yamikin_debt"),
                (assign, reg3, "$g_yamikin_overdue"),
                (display_message, "@YAMI-KIN TOICHI NOTICE: +{reg1} yen interest added! Total debt: {reg2} yen (Overdue cycles: {reg3}).", 0xFFFF5555),
            (try_end),
            (try_begin),
                (ge, "$g_yamikin_overdue", 1),
                (assign, ":need_spawn", 1),
                (try_begin),
                    (gt, "$g_yamikin_collector_party", 0),
                    (party_is_active, "$g_yamikin_collector_party"),
                    (assign, ":need_spawn", 0),
                    (party_set_ai_behavior, "$g_yamikin_collector_party", ai_bhvr_attack_party),
                    (party_set_ai_object, "$g_yamikin_collector_party", "p_main_party"),
                (try_end),
                (try_begin),
                    (eq, ":need_spawn", 1),
                    (set_spawn_radius, 4),
                    (spawn_around_party, "p_main_party", "pt_yamikin_collectors"),
                    (assign, "$g_yamikin_collector_party", reg0),
                    (try_begin),
                        (ge, "$g_yamikin_overdue", 2),
                        (store_mul, ":extra", "$g_yamikin_overdue", 2),
                        (val_min, ":extra", 12),
                        (party_add_members, "$g_yamikin_collector_party", "trp_rhodok_sergeant", ":extra"),
                    (try_end),
                    (party_set_ai_behavior, "$g_yamikin_collector_party", ai_bhvr_attack_party),
                    (party_set_ai_object, "$g_yamikin_collector_party", "p_main_party"),
                    (display_message, "@WARNING: Yami-kin Debt Collectors have traced your pager and are hunting you down!", 0xFFFF3333),
                (try_end),
            (try_end),
        (try_end),
    ]),
]

def modmerge(var_set):
    orig = var_set["simple_triggers"]
    orig.extend(yamikin_simple_triggers)
