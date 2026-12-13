from header_common import *
from header_operations import *
from header_triggers import *
from module_constants import *

triggers = [
  (1.0, 0, 0.0, [
      (faction_slot_eq, "$players_kingdom", 4, 6),
      (faction_slot_eq, "$players_kingdom", 5, "$g_encountered_party"),
      (check_quest_active, "qst_organize_feast"),
      (quest_slot_eq, "qst_organize_feast", 1, "$g_encountered_party"),
      (neg|map_free),
    ], [
      (call_script, "script_internal_politics_rate_feast_to_s9", "trp_household_possessions", 120, "$players_kingdom", 0),
      (assign, ":local_var_0", reg0),
      (try_begin),
      (ge, ":local_var_0", 20),
      (store_current_hours, "$g_current_hours"),
      (quest_get_slot, ":local_var_1", "qst_organize_feast", 1),
      (party_clear, "p_temp_party"),
      (call_script, "script_get_heroes_attached_to_center_aux", ":local_var_1", "p_temp_party"),
      (party_get_num_companion_stacks, ":local_var_2", "p_temp_party"),
      (try_for_range, ":local_var_3", 0, ":local_var_2"),
      (party_stack_get_troop_id, ":local_var_4", "p_temp_party", ":local_var_3"),
      (troop_get_slot, "$g_talk_troop_last_talk_time", ":local_var_4", 4),
      (store_sub, "$g_time_since_last_talk", "$g_current_hours", "$g_talk_troop_last_talk_time"),
      (ge, "$g_time_since_last_talk", 24),
      (troop_set_slot, ":local_var_4", 4, "$g_current_hours"),
      (call_script, "script_troop_change_relation_with_troop", ":local_var_4", "trp_player", 1),
      (try_end),
      (try_end),
    ]),
  (0.0, 0, -75.0, [], [
      (troop_set_slot, "trp_temp_array_d", 12, 0),
    ]),
  (0.0, 0, 100000000.0, [], []),
]

def modmerge(var_set):
    trigs = var_set["triggers"]
    for i, tr in enumerate(trigs):
        if abs(tr[0] - 5.7) < 0.01:
            del trigs[i]
            break
    trigs.extend(triggers)
