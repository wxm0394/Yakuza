# -*- coding: utf-8 -*-
# In-game Scene Viewer entry point in mnu_reports + Phase 4 / Batch 1 / Batch 2 Preview Scenes submenu
from header_operations import *
from header_game_menus import *

try:
    from systems.world.yakuza_preview_scenes import PREVIEW_SCENE_META
except ImportError:
    PREVIEW_SCENE_META = []

try:
    from systems.world.yakuza_batch1_scenes import BATCH1_SCENE_META
except ImportError:
    BATCH1_SCENE_META = []

try:
    from systems.world.yakuza_batch2_scenes import BATCH2_SCENE_META
except ImportError:
    BATCH2_SCENE_META = []

ALL_PREVIEW_SCENE_META = list(PREVIEW_SCENE_META) + list(BATCH1_SCENE_META) + list(BATCH2_SCENE_META)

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

preview_imported_open_option = (
    "prv_imported_open",
    [],
    ">> [NEW] Imported Preview Scenes (Kyoto/Onsen/Subway/Batch1/Osaka90s) <<",
    [
        (jump_to_menu, "mnu_preview_imported_0"),
    ]
)


def _build_preview_menus():
    menus = []
    if not ALL_PREVIEW_SCENE_META:
        return menus
    per_page = 12
    total = len(ALL_PREVIEW_SCENE_META)
    num_pages = (total + per_page - 1) // per_page
    for p in range(num_pages):
        chunk = ALL_PREVIEW_SCENE_META[p * per_page : (p + 1) * per_page]
        opts = [
            (
                "prv_back",
                [],
                "Back to Scene Viewer",
                [(jump_to_menu, "mnu_choose_scenes_0")],
            )
        ]
        if p > 0:
            opts.append(
                (
                    "prv_prev",
                    [],
                    "Previous Page...",
                    [(jump_to_menu, "mnu_preview_imported_%d" % (p - 1))],
                )
            )
        if p + 1 < num_pages:
            opts.append(
                (
                    "prv_next",
                    [],
                    "Next Page...",
                    [(jump_to_menu, "mnu_preview_imported_%d" % (p + 1))],
                )
            )
        for idx_in_page, (scn_id, label) in enumerate(chunk):
            opts.append(
                (
                    "prv_scn_%d_%d" % (p, idx_in_page),
                    [],
                    label,
                    [
                        (set_jump_mission, "mt_scene_viewer"),
                        (jump_to_scene, "scn_%s" % scn_id),
                        (change_screen_mission),
                    ],
                )
            )
        menus.append(
            (
                "preview_imported_%d" % p,
                0,
                "Imported Preview Scenes (Page %d of %d) -- Press Tab in scene to return." % (p + 1, num_pages),
                "none",
                [],
                opts,
            )
        )
    return menus


def modmerge(var_set):
    try:
        var_name_1 = "game_menus"
        orig_game_menus = var_set[var_name_1]
    except KeyError:
        errstring = "Variable set does not contain expected variable: \"%s\"." % var_name_1
        raise ValueError(errstring)

    has_preview = bool(ALL_PREVIEW_SCENE_META)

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
            if has_preview:
                opts = [o for o in opts if o[0] not in ("choose_scene_camp_horse_track", "prv_imported_open")]
                opts.insert(0, preview_imported_open_option)
            else:
                if not any(o[0] == "choose_scene_camp_horse_track" for o in opts):
                    opts.append(camp_horse_track_option)
            orig_game_menus[idx] = (menu[0], menu[1], menu[2], menu[3], menu[4], opts)
        elif menu[0] == "choose_scenes_52" and has_preview:
            opts = list(menu[5])
            if not any(o[0] == "choose_scene_camp_horse_track" for o in opts):
                opts.append(camp_horse_track_option)
                orig_game_menus[idx] = (menu[0], menu[1], menu[2], menu[3], menu[4], opts)

    existing_menu_ids = set(m[0] for m in orig_game_menus)
    for pm in _build_preview_menus():
        if pm[0] not in existing_menu_ids:
            orig_game_menus.append(pm)
            existing_menu_ids.add(pm[0])
