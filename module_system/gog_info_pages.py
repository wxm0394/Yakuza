# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: 1993 Osaka encyclopedia info pages."""

INFO_PAGE_MAP = {'character_backgrounds': ('1993 Crash Origins',
                           'Your chosen background before and during the 1991-1992 Bubble collapse shapes your '
                           'starting skills, contacts, and initial debt. Origins caught directly in the crash — such '
                           'as a laid-off Shosha salaryman or bankrupt snack-bar owner — begin with 1,500 yen in '
                           'Yami-kin debt, forcing you to hustle immediately before the 10-day Toichi timer expires.'),
 'courtship': ('Connections & Alliances',
               "Building personal ties with Osaka's syndicate executives, precinct chiefs, union organizers, and "
               'corporate fixers unlocks high-stakes contracts and backing when you move to claim districts of your '
               'own.'),
 'economy': ('Post-Bubble Economy & Yami-kin',
             "Since the Bubble burst in 1991, Osaka's economy runs on distressed assets, cash trades, and underground "
             'credit. District markets fluctuate sharply as transport convoys get hit by Jiageya thugs and Bosozoku '
             'crews.^^Back-Alley Yami-kin (Toichi Loans): Every major Osaka district hosts an unlicensed Yami-kin '
             'office accessible from the district menu. You can borrow fast cash (up to 20,000 yen), but Toichi '
             'compounds +10% interest every 10 days. If you miss a 10-day cycle without paying down your balance, '
             'armed Yami-kin Debt Collectors will trace your pager and hunt your crew across the map.'),
 'military_campaigns': ('Turf Wars & Raids',
                        'Control of Osaka rests on holding key districts, industrial yards, and entertainment '
                        'quarters. Faction bosses rally allied crews for coordinated sweeps — join their operations, '
                        'raid rival supply routes, or break away to carve out your own syndicate in the wreckage of '
                        'the Bubble.'),
 'morale': ('Crew Morale',
            "Morale reflects your crew's nerve and loyalty on the streets of 1993 Osaka. Winning turf fights, keeping "
            'varied food and drinks in stock, and paying wages on time keeps your people steady when Tokarev rounds '
            'start flying. Running dry on cash or food causes desertions fast.^^Check the Reports menu anytime to '
            'review your morale, crew cap, and outstanding Yami-kin debt.'),
 'politics': ('1993 Osaka Power Struggle',
              'Five powers divide post-bubble Osaka:^^1. Osaka Prefectural Police (Marubo) — enforcing the 1992 '
              'Anti-Boryokudan Law with riot squads and detectives.^^2. Naniwa-kai (Designated Yakuza) — old-guard '
              'yakuza hiding behind front companies while drowning in bubble-era real estate debt.^^3. Nishinari '
              'Kamagasaki Union — day laborers and bankrupt shopkeepers defending southern Osaka against forced '
              'evictions.^^4. Osaka Bay Heisei Bosozoku — disillusioned youth ruling the Hanshin Expressway loop and '
              'port piers.^^5. Kansai Urban Bank & Recovery — urban banks, bad-loan liquidators, and Sokaiya fixers '
              'foreclosing on the city.')}

def modmerge(var_set):
    info_pages = var_set["info_pages"]
    for idx, ip in enumerate(info_pages):
        if ip[0] in INFO_PAGE_MAP:
            title, body = INFO_PAGE_MAP[ip[0]]
            info_pages[idx] = (ip[0], title, body)
