# -*- coding: utf-8 -*-
# Dedicated clean Scene Viewer mission template (ported/enhanced from Meio1493)
from header_common import *
from header_operations import *
from header_mission_templates import *
from header_triggers import *

scene_viewer_mission_templates = [
  (
    "scene_viewer", 0, -1,
    "Scene Viewer",
    [
      (0, mtef_scene_source|mtef_team_0, af_override_horse, 0, 1, []),
    ],
    [
      (ti_after_mission_start, 0, 0, [],
       [
         (display_message, "@Scene Viewer: Press Tab to return to the scene list (Ctrl+E for Edit Mode).", 0xFFDDAA),
       ]),
      (ti_tab_pressed, 0, 0, [],
       [
         (set_trigger_result, 1),
       ]),
      (ti_inventory_key_pressed, 0, 0, [],
       [
         (set_trigger_result, 1),
       ]),
    ]
  ),
]

def modmerge(var_set):
    try:
        var_name_1 = "mission_templates"
        orig = var_set[var_name_1]
        existing = set(m[0] for m in orig)
        for m in scene_viewer_mission_templates:
            if m[0] not in existing:
                orig.append(m)
    except KeyError:
        errstring = "Variable set does not contain expected variable: \"%s\"." % var_name_1
        raise ValueError(errstring)
