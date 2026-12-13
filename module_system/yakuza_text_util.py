# -*- coding: utf-8 -*-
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
