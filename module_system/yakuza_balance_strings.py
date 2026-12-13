# -*- coding: utf-8 -*-
"""1993 Osaka Custom Battle strings: modern commander bios & Kansai battlefield names."""

QB_STRINGS = {
    "quick_battle_scene_1": "Nishinari Backstreet Yard",
    "quick_battle_scene_2": "Osaka Bay Pier Grounds",
    "quick_battle_scene_3": "Hanshin Highway Underpass",
    "quick_battle_scene_4": "Takagi Estate Compound",
    "quick_battle_scene_5": "Kobe Port Warehouse Fortress",
    "quick_battle_troop_1": "Aniki Kenji grew up in the back alleys of Nishinari. When the Heisei bubble burst and Kurogane Finance began stripping local workshops, Kenji armed himself with an M1911 and a katana to defend his neighborhood.",
    "quick_battle_troop_2": "Reiko Kanzaki rose through the Kobe docks as a sharp-eyed smuggler and fixer. Calm under fire and lethal with a Glock 22, she brokers arms shipments across Osaka Bay.",
    "quick_battle_troop_3": "Inspector Watanabe leads Osaka Prefectural Police's Marubo anti-boryokudan task force. Wearing his signature trenchcoat over Kevlar, he hunts designated syndicates from Umeda to Shinsekai.",
    "quick_battle_troop_4": "Wakagashira Taniguchi is the iron-fisted second-in-command of Naniwa-kai. Known for pairing an old-school yakuza katana with a Thompson submachine gun, he enforces syndicate law across Dotonbori.",
    "quick_battle_troop_5": "Socho Takahashi commands the Osaka Bay Heisei Bosozoku. Leading midnight runs along the Hanshin Loop Line in embroidered tokko-fuku, he thrives in chaotic close-quarters street brawls.",
    "quick_battle_troop_6": "Union Boss Nishimura organizes the day-laborers of Kamagasaki into a stubborn self-defense force. Armed with construction tools and Mossberg shotguns, his crew refuses to bow to land-sharks.",
    "quick_battle_troop_7": "Managing Director Fujimoto oversees Kansai Urban Bank's aggressive bad-loan recovery division. Backed by Armani-clad fixers and AR-10 marksmen, he treats defaulted debt like a battlefield.",
    "quick_battle_troop_8": "Boss Takeda runs the Kobe Port Syndicate's container yards. With deep ties to overseas arms dealers, his captains carry M16 rifles and heavy shotguns into every turf war.",
    "quick_battle_troop_9": "Captain Sato commands the Osaka Police Firearms Response Squad (SAT). Equipped with riot helmets, knife-proof vests, and Mk12 rifles, his unit deploys whenever syndicate gunfights spill onto public streets.",
    "quick_battle_troop_10": "Mama-san Yuriko presides over Kitashinchi's most exclusive hostess club. Politicians, detectives, and syndicate bosses trade secrets at her counter -- and she keeps a Beretta behind the bar.",
    "quick_battle_troop_11": "The Chief Collector of Kurogane Finance enforces Osaka's brutal Toichi (10% every 10 days) loan-sharking code, hunting down defaulters with an AK-47 and a shoulder phone.",
}


def modmerge(var_set):
    strings = var_set["strings"]
    for idx, st in enumerate(strings):
        if st[0] in QB_STRINGS:
            strings[idx] = (st[0], QB_STRINGS[st[0]])
