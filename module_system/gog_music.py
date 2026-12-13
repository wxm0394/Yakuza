# -*- coding: utf-8 -*-
"""Gang of Nishinariku ModMerger: flag all 32 GoG Music/*.ogg tracks with mtf_module_track."""
from header_music import *

GOG_MUSIC_FILES = set(['armorer.ogg',
 'calm_night_2.ogg',
 'capture.ogg',
 'empty_village.ogg',
 'escape.ogg',
 'fight_1.ogg',
 'fight_2.ogg',
 'fight_3.ogg',
 'fight_as_nord.ogg',
 'fight_as_swadian.ogg',
 'fight_as_vaegir.ogg',
 'killed_by_swadian.ogg',
 'killed_by_vaegir.ogg',
 'lords_hall_swadian.ogg',
 'lords_hall_vaegir.ogg',
 'mount_and_blade_title_screen.ogg',
 'neutral_infiltration.ogg',
 'outdoor_beautiful_land.ogg',
 'retreat.ogg',
 'tavern_1.ogg',
 'tavern_2.ogg',
 'town_swadian.ogg',
 'town_vaegir.ogg',
 'travel_neutral.ogg',
 'travel_swadian.ogg',
 'travel_vaegir.ogg',
 'victorious_neutral_1.ogg',
 'victorious_neutral_2.ogg',
 'victorious_neutral_3.ogg',
 'victorious_swadian.ogg',
 'victorious_vaegir.ogg',
 'victorious_vaegir_2.ogg'])

EXTRA_GOG_TRACKS = [
    ("gog_fight_as_swadian", "fight_as_swadian.ogg", 268440577, 268440639),
    ("gog_killed_by_vaegir", "killed_by_vaegir.ogg", 268468482, 268468482),
]

def modmerge(var_set):
    tracks = var_set["tracks"]
    seen_files = set()
    for idx, tr in enumerate(tracks):
        seen_files.add(tr[1])
        if tr[1] in GOG_MUSIC_FILES:
            tr_list = list(tr)
            tr_list[2] = tr_list[2] | mtf_module_track
            tr_list[3] = tr_list[3] | mtf_module_track
            tracks[idx] = tuple(tr_list)
    for et in EXTRA_GOG_TRACKS:
        if et[1] not in seen_files:
            tracks.append(et)
