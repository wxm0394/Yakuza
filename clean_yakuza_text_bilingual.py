#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yakuza (Gang of Nishinariku) — One-Shot Bilingual (English + Simplified Chinese)
De-Scottish & De-Calradia/Medieval Text Cleaner.

What this script does:
1. Installs a clean ModMerger layer (`yakuza_text_*`, registered at the end of
   `module_system/modmerger_options.py`) that cleans ALL English display text at
   compile time across:
   - factions, troops, strings, game_menus, dialogs, quests, info_pages, items
   while strictly preserving Warband format tokens ({s1}, {reg0}, {playername}, etc.)
   and internal IDs.
   Also fixes `trp_kingdom_6_pretender` ("Arwa the Pearled One" -> "Reiko Kanzaki")
   and leftover English faction names (`fac_khergits`, `fac_dark_knights`, etc.).
2. Syncs `languages/cns/parties.csv` with all 16 modernized towns, 9 modernized
   castles, 13 modernized villages, and 2 landmarks in 1993 Osaka/Kansai/Japan
   Chinese names (keeping the remaining 7 medieval towns / 61 castles / 99 villages
   with their original Native Chinese names).
3. Cleans all remaining `languages/cns/*.csv` files (removing Scottish/Braveheart
   memes, Calradia/Sarranid/Khergit leftovers, and feudal terms like 领主/国王/
   贵族/封地/城堡/村庄/酒馆/第纳尔).
4. Runs `module_system/compile.py` (PyPy 2.7 / Python 2.7) to rebuild all `*.txt`.

Usage:
  python3 clean_yakuza_text_bilingual.py --repo /path/to/Yakuza
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys


# ---------------------------------------------------------------------------
# 1. Python 2.7-compatible ModMerger text cleaning helper (written to module_system/)
# ---------------------------------------------------------------------------
YAKUZA_TEXT_UTIL_PY = r'''# -*- coding: utf-8 -*-
"""Shared safe English de-Scottish & de-Calradia text cleaner for Yakuza ModMerger."""
import re

TOKEN_SPLIT = re.compile(r'(\{[^}]+\})')

# Safe gender-switch token replacements inside {...}
GENDER_TOKEN_MAP = {
    '{lord/lady}': '{boss/madam}',
    '{Lord/Lady}': '{Boss/Madam}',
    '{king/queen}': '{chairman/chairwoman}',
    '{King/Queen}': '{Chairman/Chairwoman}',
    '{sire/madam}': '{boss/madam}',
    '{Sire/Madam}': '{Boss/Madam}',
    '{my lord/my lady}': '{boss/madam}',
    '{My lord/My lady}': '{Boss/Madam}',
    '{My Lord/My Lady}': '{Boss/Madam}',
    '{milord/milady}': '{boss/madam}',
    '{Milord/Milady}': '{Boss/Madam}',
    '{his lordship/her ladyship}': '{the boss/the madam}',
    '{knight/lady}': '{captain/madam}',
    '{vassal/vassal}': '{captain/captain}',
}

def _match_case(repl, word):
    if word.isupper() and len(word) > 1:
        return repl.upper()
    if word[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl

# Ordered (pattern, replacement) rules — case-preserving word-boundary replacements
EN_RULES = [
    # --- Scottish / GoG / Braveheart leftovers ---
    (re.compile(r'\bScotsmen\b', re.I), 'Osaka men'),
    (re.compile(r'\bScottish\b', re.I), 'Osaka'),
    (re.compile(r'\bScotland\b', re.I), 'Kansai'),
    (re.compile(r'\bGlasgow\b', re.I), 'Osaka'),
    (re.compile(r'\bGlaswegian\b', re.I), 'Osaka'),
    (re.compile(r'\baye\b', re.I), 'yeah'),
    (re.compile(r'\bwee\b', re.I), 'small'),
    (re.compile(r'\bdaft\b', re.I), 'crazy'),
    (re.compile(r'\bschemes\b', re.I), 'rackets'),
    (re.compile(r'\bscheme\b', re.I), 'racket'),

    # --- Calradia proper nouns & rulers ---
    (re.compile(r'\bCalradian\b', re.I), 'Kansai'),
    (re.compile(r'\bCalradia\b', re.I), 'Kansai'),
    (re.compile(r'\bSwadians\b', re.I), 'Marubo officers'),
    (re.compile(r'\bSwadian\b', re.I), 'Marubo'),
    (re.compile(r'\bSwadia\b', re.I), 'Otemae'),
    (re.compile(r'\bVaegirs\b', re.I), 'Naniwa-kai'),
    (re.compile(r'\bVaegir\b', re.I), 'Naniwa'),
    (re.compile(r'\bKhergits\b', re.I), 'Kamagasaki Union'),
    (re.compile(r'\bKhergit\b', re.I), 'Kamagasaki'),
    (re.compile(r'\bNords\b', re.I), 'Bosozoku'),
    (re.compile(r'\bNordic\b', re.I), 'Osaka Bay'),
    (re.compile(r'\bNord\b', re.I), 'Bosozoku'),
    (re.compile(r'\bRhodoks\b', re.I), 'Kansai Bank'),
    (re.compile(r'\bRhodok\b', re.I), 'Kansai Bank'),
    (re.compile(r'\bSarranids\b', re.I), 'Kobe Port'),
    (re.compile(r'\bSarranid\b', re.I), 'Kobe Port'),
    (re.compile(r'\bKing Harlaus\b', re.I), 'Superintendent Sato'),
    (re.compile(r'\bHarlaus\b', re.I), 'Sato'),
    (re.compile(r'\bKing Yaroglek\b', re.I), 'Kumicho Kuroda'),
    (re.compile(r'\bYaroglek\b', re.I), 'Kuroda'),
    (re.compile(r'\bSanjar Khan\b', re.I), 'Boss Nishimura'),
    (re.compile(r'\bSanjar\b', re.I), 'Nishimura'),
    (re.compile(r'\bKing Ragnar\b', re.I), 'Socho Takahashi'),
    (re.compile(r'\bRagnar\b', re.I), 'Takahashi'),
    (re.compile(r'\bKing Graveth\b', re.I), 'Director Fujimoto'),
    (re.compile(r'\bGraveth\b', re.I), 'Fujimoto'),
    (re.compile(r'\bSultan Hakim\b', re.I), 'Boss Takeda'),
    (re.compile(r'\bHakim\b', re.I), 'Takeda'),
    (re.compile(r'\bArwa the Pearled One\b', re.I), 'Reiko Kanzaki'),
    (re.compile(r'\bArwa\b', re.I), 'Reiko Kanzaki'),
    (re.compile(r'\bLady Isolla of Suno\b', re.I), 'Deputy Chief Watanabe'),
    (re.compile(r'\bIsolla\b', re.I), 'Watanabe'),
    (re.compile(r'\bPrince Valdym the Bastard\b', re.I), 'Wakagashira Taniguchi'),
    (re.compile(r'\bValdym\b', re.I), 'Taniguchi'),
    (re.compile(r'\bDustum Khan\b', re.I), 'Tatsuya Morimoto'),
    (re.compile(r'\bDustum\b', re.I), 'Morimoto'),
    (re.compile(r'\bLethwin Far-Seeker\b', re.I), 'Ryuji Yamashita'),
    (re.compile(r'\bLethwin\b', re.I), 'Yamashita'),
    (re.compile(r'\bLord Kastor of Veluca\b', re.I), 'Chief Auditor Kobayashi'),
    (re.compile(r'\bKastor\b', re.I), 'Kobayashi'),

    # --- Multi-word medieval titles & locations ---
    (re.compile(r'\bguild masters\b', re.I), 'district bosses'),
    (re.compile(r'\bguild master\b', re.I), 'district boss'),
    (re.compile(r'\btavern keepers\b', re.I), 'izakaya masters'),
    (re.compile(r'\btavern keeper\b', re.I), 'izakaya master'),
    (re.compile(r'\bvillage elders\b', re.I), 'block chiefs'),
    (re.compile(r'\bvillage elder\b', re.I), 'block chief'),
    (re.compile(r'\bcastle guards\b', re.I), 'HQ guards'),
    (re.compile(r'\bcastle guard\b', re.I), 'HQ guard'),
    (re.compile(r'\bprison guards\b', re.I), 'detention officers'),
    (re.compile(r'\bprison guard\b', re.I), 'detention officer'),
    (re.compile(r'\bmy lord\b', re.I), 'boss'),
    (re.compile(r'\bmy lady\b', re.I), 'madam'),
    (re.compile(r'\bmilord\b', re.I), 'boss'),
    (re.compile(r'\bmilady\b', re.I), 'madam'),
    (re.compile(r'\bplate armor\b', re.I), 'tactical vest'),
    (re.compile(r'\bchainmail\b', re.I), 'kevlar vest'),
    (re.compile(r'\bhauberk\b', re.I), 'armored jacket'),

    # --- Currency & feudal terminology ---
    (re.compile(r'\bdenars\b', re.I), 'yen'),
    (re.compile(r'\bdenar\b', re.I), 'yen'),
    (re.compile(r'\bfiefs\b', re.I), 'districts'),
    (re.compile(r'\bfief\b', re.I), 'district'),
    (re.compile(r'\bvassals\b', re.I), 'captains'),
    (re.compile(r'\bvassal\b', re.I), 'captain'),
    (re.compile(r'\bkingdoms\b', re.I), 'syndicates'),
    (re.compile(r'\bkingdom\b', re.I), 'syndicate'),
    (re.compile(r'\bqueens\b', re.I), 'chairwomen'),
    (re.compile(r'\bqueen\b', re.I), 'chairwoman'),
    (re.compile(r'\bkings\b', re.I), 'chairmen'),
    (re.compile(r'\bking\b', re.I), 'chairman'),
    (re.compile(r'\blords\b', re.I), 'executives'),
    (re.compile(r'\blord\b', re.I), 'boss'),
    (re.compile(r'\bladies\b', re.I), 'madams'),
    (re.compile(r'\blady\b', re.I), 'madam'),
    (re.compile(r'\bknights\b', re.I), 'enforcers'),
    (re.compile(r'\bknight\b', re.I), 'enforcer'),
    (re.compile(r'\bcastles\b', re.I), 'strongholds'),
    (re.compile(r'\bcastle\b', re.I), 'stronghold'),
    (re.compile(r'\bvillages\b', re.I), 'neighborhoods'),
    (re.compile(r'\bvillage\b', re.I), 'neighborhood'),
    (re.compile(r'\btaverns\b', re.I), 'izakayas'),
    (re.compile(r'\btavern\b', re.I), 'izakaya'),
    (re.compile(r'\btournaments\b', re.I), 'underground bouts'),
    (re.compile(r'\btournament\b', re.I), 'underground bout'),
    (re.compile(r'\bconstables\b', re.I), 'security chiefs'),
    (re.compile(r'\bconstable\b', re.I), 'security chief'),
    (re.compile(r'\bchancellors\b', re.I), 'operations chiefs'),
    (re.compile(r'\bchancellor\b', re.I), 'operations chief'),
    (re.compile(r'\bchamberlains\b', re.I), 'treasurers'),
    (re.compile(r'\bchamberlain\b', re.I), 'treasurer'),
    (re.compile(r'\bseneschals\b', re.I), 'office managers'),
    (re.compile(r'\bseneschal\b', re.I), 'office manager'),
    (re.compile(r'\bmarshals\b', re.I), 'enforcer chiefs'),
    (re.compile(r'\bmarshal\b', re.I), 'enforcer chief'),
    (re.compile(r'\bstewards\b', re.I), 'managers'),
    (re.compile(r'\bsteward\b', re.I), 'manager'),
    (re.compile(r'\bpeasants\b', re.I), 'residents'),
    (re.compile(r'\bpeasant\b', re.I), 'resident'),
    (re.compile(r'\bmanors\b', re.I), 'offices'),
    (re.compile(r'\bmanor\b', re.I), 'office'),
    (re.compile(r'\bbarons\b', re.I), 'executives'),
    (re.compile(r'\bbaron\b', re.I), 'executive'),
    (re.compile(r'\bcounts\b', re.I), 'captains'),
    (re.compile(r'\bjarls\b', re.I), 'captains'),
    (re.compile(r'\bjarl\b', re.I), 'captain'),
    (re.compile(r'\bboyars\b', re.I), 'executives'),
    (re.compile(r'\bboyar\b', re.I), 'executive'),
    (re.compile(r'\bnoyans\b', re.I), 'captains'),
    (re.compile(r'\bnoyan\b', re.I), 'captain'),
    (re.compile(r'\bemirs\b', re.I), 'captains'),
    (re.compile(r'\bemir\b', re.I), 'captain'),
    (re.compile(r'\bsultan\b', re.I), 'boss'),
    (re.compile(r'\bfeudal\b', re.I), 'syndicate'),
    (re.compile(r'\bchivalry\b', re.I), 'giri'),
    (re.compile(r'\bjousting\b', re.I), 'street fighting'),
    (re.compile(r'\bjoust\b', re.I), 'bout'),
    (re.compile(r'\bserfs\b', re.I), 'workers'),
    (re.compile(r'\bserf\b', re.I), 'worker'),
    (re.compile(r'\btrebuchet\b', re.I), 'ram'),
    (re.compile(r'\blongbow\b', re.I), 'rifle'),
    (re.compile(r'\bcrossbowmen\b', re.I), 'gunmen'),
    (re.compile(r'\bcrossbowman\b', re.I), 'gunman'),
    (re.compile(r'\bcrossbow\b', re.I), 'carbine'),
    (re.compile(r'\bspearmen\b', re.I), 'enforcers'),
    (re.compile(r'\bspearman\b', re.I), 'enforcer'),
    (re.compile(r'\barchers\b', re.I), 'shooters'),
    (re.compile(r'\barcher\b', re.I), 'shooter'),
    (re.compile(r'\bcavalry\b', re.I), 'bikers'),
    (re.compile(r'\bwarhorse\b', re.I), 'bike'),
]

def clean_en_text(text):
    if not isinstance(text, basestring) or not text:
        return text
    parts = TOKEN_SPLIT.split(text)
    out = []
    for part in parts:
        if not part:
            continue
        if part[0] == '{' and part[-1] == '}':
            out.append(GENDER_TOKEN_MAP.get(part, part))
        else:
            s = part
            for pat, repl in EN_RULES:
                s = pat.sub(lambda m, r=repl: _match_case(r, m.group(0)), s)
            out.append(s)
    return ''.join(out)
'''

MODMERGER_MODULES = {
    "yakuza_text_factions.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean residual English faction names."""
from yakuza_text_util import clean_en_text

EXTRA_FACTION_RENAME = {
    'khergits': 'Naniwa Outskirts',
    'dark_knights': 'Night Syndicate',
    'robber_knights': 'Yakuza Enforcers',
    'peasant_rebels': 'Angry Residents',
    'undeads': 'Unregistered Outlaws',
    'culture_1': 'Osaka Police Style',
    'culture_2': 'Naniwa-kai Style',
    'culture_3': 'Kamagasaki Union Style',
    'culture_4': 'Osaka Bay Bosozoku Style',
    'culture_5': 'Kansai Urban Bank Style',
    'culture_6': 'Kobe Port Syndicate Style',
}

def modmerge(var_set):
    factions = var_set["factions"]
    for idx, f in enumerate(factions):
        fl = list(f)
        fid = fl[0]
        if fid in EXTRA_FACTION_RENAME:
            fl[1] = EXTRA_FACTION_RENAME[fid]
        else:
            fl[1] = clean_en_text(fl[1])
        factions[idx] = tuple(fl)
''',
    "yakuza_text_troops.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: fix Arwa pretender & clean medieval English troop titles."""
from yakuza_text_util import clean_en_text

EXACT_TROOP_RENAME = {
    'kingdom_6_pretender': ('Reiko Kanzaki', 'Reiko Kanzaki'),
    'black_khergit_horseman': ('Black Bosozoku Rider', 'Black Bosozoku Riders'),
    'khergit_tribesman': ('Kamagasaki Day-Laborer', 'Kamagasaki Day-Laborers'),
    'khergit_skirmisher': ('Kamagasaki Picket', 'Kamagasaki Pickets'),
    'khergit_horseman': ('Kamagasaki Biker', 'Kamagasaki Bikers'),
    'khergit_horse_archer': ('Kamagasaki Drive-By', 'Kamagasaki Drive-Bys'),
    'khergit_veteran_horse_archer': ('Kamagasaki Veteran Gunner', 'Kamagasaki Veteran Gunners'),
    'khergit_lancer': ('Kamagasaki Shock Enforcer', 'Kamagasaki Shock Enforcers'),
}

def modmerge(var_set):
    troops = var_set["troops"]
    for idx, t in enumerate(troops):
        tl = list(t)
        tid = tl[0]
        if tid in EXACT_TROOP_RENAME:
            tl[1], tl[2] = EXACT_TROOP_RENAME[tid]
        else:
            tl[1] = clean_en_text(tl[1])
            tl[2] = clean_en_text(tl[2])
        troops[idx] = tuple(tl)
''',
    "yakuza_text_strings.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Scottish & Calradian/Medieval English strings."""
from yakuza_text_util import clean_en_text

EXACT_STRING_OVERRIDES = {
    'order_attack_success': 'Your men fought like true sons of Osaka -- and won the street!',
}

def modmerge(var_set):
    strings = var_set["strings"]
    for idx, s in enumerate(strings):
        sl = list(s)
        if sl[0] in EXACT_STRING_OVERRIDES:
            sl[1] = EXACT_STRING_OVERRIDES[sl[0]]
        else:
            sl[1] = clean_en_text(sl[1])
        strings[idx] = tuple(sl)
''',
    "yakuza_text_game_menus.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean medieval English game menu text & options."""
from yakuza_text_util import clean_en_text

def modmerge(var_set):
    menus = var_set["game_menus"]
    for idx, m in enumerate(menus):
        ml = list(m)
        ml[2] = clean_en_text(ml[2])
        if len(ml) > 5 and isinstance(ml[5], list):
            new_opts = []
            for opt in ml[5]:
                ol = list(opt)
                if len(ol) > 2:
                    ol[2] = clean_en_text(ol[2])
                new_opts.append(tuple(ol))
            ml[5] = new_opts
        menus[idx] = tuple(ml)
''',
    "yakuza_text_dialogs.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Scottish & Calradian/Medieval English dialogs."""
from yakuza_text_util import clean_en_text

def modmerge(var_set):
    dialogs = var_set["dialogs"]
    for idx, d in enumerate(dialogs):
        dl = list(d)
        if len(dl) > 3:
            dl[3] = clean_en_text(dl[3])
        dialogs[idx] = dl if isinstance(d, list) else tuple(dl)
''',
    "yakuza_text_quests.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean medieval English quest titles & descriptions."""
from yakuza_text_util import clean_en_text

def modmerge(var_set):
    quests = var_set["quests"]
    for idx, q in enumerate(quests):
        ql = list(q)
        ql[1] = clean_en_text(ql[1])
        if len(ql) > 3:
            ql[3] = clean_en_text(ql[3])
        quests[idx] = tuple(ql)
''',
    "yakuza_text_info_pages.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Dickplomacy medieval English encyclopedia pages."""
from yakuza_text_util import clean_en_text

def modmerge(var_set):
    pages = var_set["info_pages"]
    for idx, p in enumerate(pages):
        pl = list(p)
        pl[1] = clean_en_text(pl[1])
        if len(pl) > 2:
            pl[2] = clean_en_text(pl[2])
        pages[idx] = tuple(pl)
''',
    "yakuza_text_items.py": r'''# -*- coding: utf-8 -*-
"""Yakuza ModMerger: clean Calradian faction prefixes & tournament tags from English item names."""
from yakuza_text_util import clean_en_text

def modmerge(var_set):
    items = var_set["items"]
    for idx, it in enumerate(items):
        il = list(it)
        il[1] = clean_en_text(il[1])
        items[idx] = tuple(il)
''',
}


# ---------------------------------------------------------------------------
# 2. Simplified Chinese (languages/cns/) Rules & 16/9/13 Party Sync
# ---------------------------------------------------------------------------
CNS_PARTIES_SYNC = {
    # 16 Modernized Towns (1993 Osaka / Kansai / Japan)
    "p_town_1": "梅田",
    "p_town_2": "神户·三宫",
    "p_town_3": "吹田·千里",
    "p_town_4": "难波·道顿堀",
    "p_town_5": "芦屋·六麓庄",
    "p_town_6": "大手前·府警本部",
    "p_town_7": "本町·御堂筋",
    "p_town_8": "西成",
    "p_town_9": "堺市·堺东",
    "p_town_10": "长居·住吉",
    "p_town_11": "尼崎",
    "p_town_12": "东大阪·布施",
    "p_town_13": "京都·祇园",
    "p_town_14": "和歌山·和歌浦",
    "p_town_15": "横浜·关内",
    "p_town_19": "天王寺·新世界",
    # 9 Modernized Castles
    "p_castle_1": "西宫据点",
    "p_castle_2": "堺临海仓库",
    "p_castle_3": "岸和田本家",
    "p_castle_4": "淀川大桥",
    "p_castle_5": "十三",
    "p_castle_12": "京桥",
    "p_castle_18": "大阪港·天保山",
    "p_castle_20": "新大阪站",
    "p_castle_35": "北新地",
    # 13 Modernized Villages
    "p_village_1": "法善寺横丁",
    "p_village_2": "黑门市场",
    "p_village_3": "美国村",
    "p_village_4": "鹤桥",
    "p_village_5": "九条商店街",
    "p_village_6": "守口交流道",
    "p_village_7": "天下茶屋",
    "p_village_8": "大东团地",
    "p_village_9": "八尾城郊",
    "p_village_16": "锵锵横丁",
    "p_village_22": "中崎町",
    "p_village_66": "天神桥筋",
    "p_village_85": "心斋桥",
    # Landmarks
    "p_salt_mine": "舞洲废弃工厂",
    "p_training_ground_1": "浪速道场",
}

CNS_EXACT_OVERRIDES = {
    "str_order_attack_success": "你的兄弟们像真正的浪速男儿一样死战到底……赢下了这一仗！",
    "trp_kingdom_6_pretender": "神崎丽子",
    "trp_kingdom_6_pretender_pl": "神崎丽子",
    "trp_black_khergit_horseman": "暴走族黑衣突击手",
    "trp_black_khergit_horseman_pl": "暴走族黑衣突击队",
}

CNS_RULES = [
    # Scottish / Glasgow leftovers
    ("像战士诗人一样战斗……像苏格兰人……并赢得自由", "像真正的浪速男儿一样死战到底……赢下了这一仗"),
    ("苏格兰人", "浪速男儿"),
    ("苏格兰", "关西"),
    ("格拉斯哥", "大阪"),
    # Calradia proper nouns
    ("卡拉迪亚", "关西"),
    ("斯瓦迪亚", "大阪府警"),
    ("维吉亚", "浪速会"),
    ("库吉特", "西成釜崎"),
    ("诺德", "大阪湾暴走族"),
    ("罗多克", "关西都市银行"),
    ("萨兰德", "神户港集团"),
    ("哈劳斯", "佐藤"),
    ("亚罗格尔克", "黑田"),
    ("桑加汗", "西村"),
    ("拉格纳", "高桥"),
    ("格拉维斯", "藤本"),
    ("哈基姆", "武田"),
    ("阿瓦", "神崎丽子"),
    # Currency & feudal terms (longer phrases first)
    ("第纳尔", "日元"),
    ("城堡驻军", "据点驻守人员"),
    ("城堡大厅", "总部大厅"),
    ("城堡守卫", "据点守卫"),
    ("城堡", "据点"),
    ("小酒馆", "居酒屋"),
    ("酒馆老板", "居酒屋老板"),
    ("酒馆", "居酒屋"),
    ("村庄长老", "街区代表"),
    ("村庄", "街区"),
    ("村子", "街区"),
    ("领主大厅", "总部办公室"),
    ("领主们", "干部们"),
    ("领主", "干部"),
    ("国王", "会长"),
    ("王后", "会长夫人"),
    ("君主", "总长"),
    ("贵族们", "高层们"),
    ("贵族", "高层"),
    ("封臣", "直参干部"),
    ("封地", "地盘"),
    ("王国", "组织"),
    ("骑士团", "突击队"),
    ("骑士", "精英打手"),
    ("盾牌", "防暴盾"),
    ("盔甲", "防弹衣"),
    ("狼牙棒", "铁管或警棍"),
    ("弓箭手", "枪手"),
    ("弓箭", "远程武器"),
    ("长矛", "长棍"),
    ("战马", "机车"),
    ("竞技大会", "地下拳赛"),
    ("比武大会", "地下拳赛"),
]

TOKEN_SPLIT_CN = re.compile(r"(\{[^}]+\})")


def clean_cn_text(text):
    parts = TOKEN_SPLIT_CN.split(text)
    out = []
    for part in parts:
        if not part:
            continue
        if part.startswith("{") and part.endswith("}"):
            out.append(part)
        else:
            s = part
            for old, new in CNS_RULES:
                if old in s:
                    s = s.replace(old, new)
            out.append(s)
    return "".join(out)


def install_english_modmerger(repo_dir):
    ms_dir = os.path.join(repo_dir, "module_system")
    with open(os.path.join(ms_dir, "yakuza_text_util.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(YAKUZA_TEXT_UTIL_PY)
    for fname, body in MODMERGER_MODULES.items():
        with open(os.path.join(ms_dir, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(body)

    opt_path = os.path.join(ms_dir, "modmerger_options.py")
    txt = open(opt_path, "r", encoding="utf-8").read()
    if '"yakuza_text"' not in txt and "'yakuza_text'" not in txt:
        # Insert after "rvr" if present, else after "gf"
        if '"rvr"' in txt:
            txt = re.sub(r'("rvr"\s*\n)', r'"rvr",\n\t"yakuza_text"\n', txt, count=1)
        else:
            txt = re.sub(r'("gf"\s*\n)', r'"gf",\n\t"yakuza_text"\n', txt, count=1)
        with open(opt_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
    return len(MODMERGER_MODULES)


def clean_cns_csvs(repo_dir):
    cns_dir = os.path.join(repo_dir, "languages", "cns")
    if not os.path.isdir(cns_dir):
        print("[WARN] languages/cns not found; skipping Chinese layer.")
        return 0, 0

    total_files = 0
    total_changed_lines = 0

    for path in sorted(glob.glob(os.path.join(cns_dir, "*.csv"))):
        bn = os.path.basename(path)
        lines = open(path, "r", encoding="utf-8", errors="replace").read().splitlines()
        new_lines = []
        changed = 0

        if bn == "parties.csv":
            # Only sync the 16/9/13 modernized settlements + landmarks; keep remaining Native settlements' original names!
            seen_keys = set()
            for line in lines:
                if "|" not in line:
                    new_lines.append(line)
                    continue
                key, val = line.split("|", 1)
                seen_keys.add(key)
                if key in CNS_PARTIES_SYNC:
                    new_val = CNS_PARTIES_SYNC[key]
                    if new_val != val:
                        changed += 1
                    new_lines.append(f"{key}|{new_val}")
                else:
                    new_lines.append(line)
            # Append any missing modernized keys
            for k, v in sorted(CNS_PARTIES_SYNC.items()):
                if k not in seen_keys:
                    new_lines.append(f"{k}|{v}")
                    changed += 1
        else:
            for line in lines:
                if "|" not in line:
                    new_lines.append(line)
                    continue
                key, val = line.split("|", 1)
                if key in CNS_EXACT_OVERRIDES:
                    new_val = CNS_EXACT_OVERRIDES[key]
                else:
                    new_val = clean_cn_text(val)
                if new_val != val:
                    changed += 1
                new_lines.append(f"{key}|{new_val}")

        if changed > 0:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(new_lines) + "\n")
            total_files += 1
            total_changed_lines += changed
            print(f"  [CNS] {bn:22s}: {changed:4d} lines cleaned")

    return total_files, total_changed_lines


def main():
    ap = argparse.ArgumentParser(description="Bilingual de-Scottish & de-Calradia text cleaner for Yakuza.")
    ap.add_argument("--repo", default=".", help="Path to Yakuza repo root")
    ap.add_argument("--pypy", default=None, help="Path to pypy/python2 binary (optional)")
    ap.add_argument("--no-compile", action="store_true", help="Skip compile.py")
    args = ap.parse_args()

    repo_dir = os.path.abspath(args.repo)
    ms_dir = os.path.join(repo_dir, "module_system")

    n_mod = install_english_modmerger(repo_dir)
    print(f"[OK] Installed {n_mod} English ModMerger text-cleaning modules (yakuza_text_*) + registered in modmerger_options.py.")

    n_cf, n_cl = clean_cns_csvs(repo_dir)
    print(f"[OK] Cleaned {n_cl} Chinese lines across {n_cf} files in languages/cns/.")

    if not args.no_compile:
        py2 = args.pypy
        if not py2:
            for cand in ["/tmp/pypy2/bin/pypy", shutil.which("pypy"), shutil.which("pypy2"), shutil.which("python2")]:
                if cand and os.path.exists(cand):
                    py2 = cand
                    break
        if not py2:
            print("[WARN] No pypy/python2 found; run compile.py manually.")
        else:
            print(f"[INFO] Compiling module_system with {py2} ...")
            res = subprocess.run([py2, "compile.py"], cwd=ms_dir)
            if res.returncode != 0:
                sys.exit(f"[ERROR] compile.py failed with exit code {res.returncode}")
            print("[OK] compile.py completed cleanly!")


if __name__ == "__main__":
    main()