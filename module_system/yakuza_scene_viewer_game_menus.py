# -*- coding: utf-8 -*-
# In-game Scene Viewer entry point in mnu_reports (ported/enhanced from Meio1493)
from header_operations import *
from header_game_menus import *

scene_viewer_report_option = (
    "scene_viewer",
    [],
    "Scene Viewer",
    [
        (assign, "$g_scene_viewer_in_game", 1),
        (jump_to_menu, "mnu_choose_scenes_0"),
    ]
)

camp_horse_track_option = (
    "choose_scene_camp_horse_track",
    [],
    "camp_scene_horse_track (Modern Urban)",
    [
        (set_jump_mission, "mt_scene_viewer"),
        (jump_to_scene, "scn_camp_scene_horse_track"),
        (change_screen_mission),
    ]
)

def modmerge(var_set):
    try:
        var_name_1 = "game_menus"
        orig_game_menus = var_set[var_name_1]
    except KeyError:
        errstring = "Variable set does not contain expected variable: \"%s\"." % var_name_1
        raise ValueError(errstring)

    for idx, menu in enumerate(orig_game_menus):
        if menu[0] == "reports":
            opts = list(menu[5])
            if not any(o[0] == "scene_viewer" for o in opts):
                insert_pos = 1
                for j, o in enumerate(opts):
                    if o[0] == "troop_tree_viewer":
                        insert_pos = j + 1
                        break
                opts.insert(insert_pos, scene_viewer_report_option)
                orig_game_menus[idx] = (menu[0], menu[1], menu[2], menu[3], menu[4], opts)
        elif menu[0] == "choose_scenes_0":
            opts = list(menu[5])
            if not any(o[0] == "choose_scene_camp_horse_track" for o in opts):
                opts.append(camp_horse_track_option)
                orig_game_menus[idx] = (menu[0], menu[1], menu[2], menu[3], menu[4], opts)
