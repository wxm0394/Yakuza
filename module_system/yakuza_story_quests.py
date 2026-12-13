# -*- coding: utf-8 -*-
"""1993 Post-Bubble Osaka Opening Storyline: 4-step quest chain adapted from The Godfather."""
from header_quests import *

yakuza_story_quests = [
    ("osaka_bubble_trouble", "Osaka 1993: The Kurogane Debt Crisis", qf_random_quest,
     "Heisei 5 (1993). The Nikkei bubble has burst and your family's Nishinari workshop collapsed under a 3,000-yen Toichi debt to Kurogane Finance. Aniki Kenji called your pager: gather a crew, crush Kurogane's hit squad, and seize their debt ledger to clear your name in Osaka."
    ),
    ("osaka_recruit_crew", "Gather Eight Street Hands", qf_random_quest,
     "Aniki Kenji warned you not to face Kurogane Finance alone. Recruit at least 8 street hands or companions into your crew from Osaka's districts and villages so you can survive the coming ambush."
    ),
    ("osaka_hit_squad", "Eliminate the Kurogane Hit Squad", qf_random_quest,
     "Kurogane Finance traced your pager and dispatched a heavily armed hit squad onto the Hanshin roads. Track them down or stand your ground, wipe them out, and seize the Kurogane Debt Ledger."
    ),
    ("osaka_report_aniki", "Bring the Ledger to Aniki Kenji", qf_random_quest,
     "You crushed the Kurogane Hit Squad and seized their Toichi ledger. Head into any town and meet Aniki Kenji at the back-alley izakaya to burn your promissory note, collect your startup capital, and choose your path in Osaka."
    ),
]


def modmerge(var_set):
    quests = var_set["quests"]
    existing = set(q[0] for q in quests)
    # Insert right before quests_end so Warband quest iteration includes them cleanly
    insert_idx = len(quests)
    for idx, q in enumerate(quests):
        if q[0] == "quests_end":
            insert_idx = idx
            break
    to_add = [q for q in yakuza_story_quests if q[0] not in existing]
    quests[insert_idx:insert_idx] = to_add
