from header_common import *
from header_dialogs import *
from header_operations import *
from module_constants import *
from ID_troops import *
from ID_party_templates import *

dialogs = [
  [plyr|party_tpl|pt_manhunters, "manhunter_talk_b", [
      (party_get_num_prisoner_stacks, ":local_var_0", "$g_encountered_party"),
      (gt, ":local_var_0", 0),
      (call_script, "script_mnh_get_manhunter_prisoner_price", "$g_encountered_party"),
      (assign, "$temp", reg0),
      (store_troop_gold, ":local_var_1", "trp_player"),
      (ge, ":local_var_1", reg0),
    ], "I'd like to buy some of your prisoners.", "manhunter_talk_buy_prisoners", [
    ]],
  [party_tpl|pt_manhunters, "manhunter_talk_buy_prisoners", [
      (assign, reg1, "$temp"),
      (str_store_string, 1, "@DEBUG_(GPU):_Label_'{s31}'_stored_in_slot_{reg32},_value_{reg31}."),
    ], "They're worth {s1} denars. You want them?", "manhunter_talk_buy_prisoners_2", [
    ]],
  [plyr|party_tpl|pt_manhunters, "manhunter_talk_buy_prisoners_2", [
    ], "Deal.", "manhunter_talk_buy_prisoners_done", [
      (call_script, "script_mnh_buy_manhunter_prisoners", "$g_encountered_party", "$temp"),
      (call_script, "script_objectionable_action", 3, "str_sell_slavery"),
    ]],
  [party_tpl|pt_manhunters, "manhunter_talk_buy_prisoners_done", [
    ], "Pleasure doing business. Good luck with those outlaws.", "close_window", [
      (assign, "$g_leave_encounter", 1),
    ]],
  [plyr|party_tpl|pt_manhunters, "manhunter_talk_buy_prisoners_2", [
    ], "On second thought, no thanks.", "manhunter_talk_b", [
    ]],
  [plyr|anyone, "dplmc_constable_talk", [
    ], "Sell all prisoners held in this dungeon.", "dplmc_constable_garrison_prisoner_sell_all", [
    ]],
  [plyr|anyone, "dplmc_constable_talk", [
    ], "Recruit all willing prisoners into this garrison.", "dplmc_constable_garrison_prisoner_recruit_all", [
    ]],
  [anyone, "dplmc_constable_prisoner_sell_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "p_main_party", 0, 0),
      (assign, reg2, reg1),
      (gt, reg1, 0),
    ], "I can sell {reg2} prisoners from your party for {reg0} denars. Shall I arrange it, {s0}?", "dplmc_constable_prisoner_sell_all_confirm", [
    ]],
  [anyone, "dplmc_constable_prisoner_sell_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "p_main_party", 0, 0),
      (neg|gt, reg1, 0),
    ], "You have no prisoners to sell, {s0}.", "dplmc_constable_pretalk", [
    ]],
  [plyr|anyone, "dplmc_constable_prisoner_sell_all_confirm", [
    ], "Yes, sell them.", "dplmc_constable_pretalk", [
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "p_main_party", 1, 0),
      (call_script, "script_objectionable_action", 3, "str_sell_slavery"),
    ]],
  [plyr|anyone, "dplmc_constable_prisoner_sell_all_confirm", [
    ], "No, leave them with me.", "dplmc_constable_pretalk", [
    ]],
  [anyone, "dplmc_constable_garrison_prisoner_sell_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "$current_town", 0, 0),
      (assign, reg2, reg1),
      (gt, reg1, 0),
    ], "I can sell {reg2} prisoners from this dungeon for {reg0} denars. Shall I arrange it, {s0}?", "dplmc_constable_garrison_prisoner_sell_all_confirm", [
    ]],
  [anyone, "dplmc_constable_garrison_prisoner_sell_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "$current_town", 0, 0),
      (neg|gt, reg1, 0),
    ], "There are no prisoners here that can be sold, {s0}.", "dplmc_constable_pretalk", [
    ]],
  [plyr|anyone, "dplmc_constable_garrison_prisoner_sell_all_confirm", [
    ], "Yes, sell them.", "dplmc_constable_pretalk", [
      (call_script, "script_dplmc_sell_all_prisoners_from_party", "$current_town", 1, 0),
      (call_script, "script_objectionable_action", 3, "str_sell_slavery"),
    ]],
  [plyr|anyone, "dplmc_constable_garrison_prisoner_sell_all_confirm", [
    ], "No, keep them in the dungeon.", "dplmc_constable_pretalk", [
    ]],
  [anyone, "dplmc_constable_garrison_prisoner_recruit_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_recruit_all_prisoners_to_garrison", "$current_town", 0),
      (assign, reg2, reg0),
      (gt, reg0, 0),
    ], "I can recruit {reg2} prisoners into this garrison. Shall I arrange it, {s0}?", "dplmc_constable_garrison_prisoner_recruit_all_confirm", [
    ]],
  [anyone, "dplmc_constable_garrison_prisoner_recruit_all", [
      (call_script, "script_dplmc_print_subordinate_says_sir_madame_to_s0"),
      (call_script, "script_dplmc_recruit_all_prisoners_to_garrison", "$current_town", 0),
      (neg|gt, reg0, 0),
    ], "There are no prisoners here willing to join the garrison, {s0}.", "dplmc_constable_pretalk", [
    ]],
  [plyr|anyone, "dplmc_constable_garrison_prisoner_recruit_all_confirm", [
    ], "Yes, recruit them.", "dplmc_constable_pretalk", [
      (call_script, "script_dplmc_recruit_all_prisoners_to_garrison", "$current_town", 1),
      (display_message, "@{!}{reg2}"),
    ]],
  [plyr|anyone, "dplmc_constable_garrison_prisoner_recruit_all_confirm", [
    ], "No, keep them as prisoners.", "dplmc_constable_pretalk", [
    ]],
  [plyr|anyone, "minister_talk", [
      (faction_slot_eq, "$players_kingdom", 21, 0),
      (this_or_next|eq, "$players_kingdom", "fac_player_supporters_faction"),
      (faction_slot_eq, "$players_kingdom", 11, "trp_player"),
      (assign, ":local_var_0", 0),
      (try_for_range, ":local_var_1", "trp_npc1", "trp_knight_1_1_wife"),
      (this_or_next|is_between, ":local_var_1", "trp_kingdom_1_lord", "trp_knight_1_1"),
      (is_between, ":local_var_1", "trp_kingdom_1_pretender", "trp_knight_1_1_wife"),
      (store_troop_faction, ":local_var_2", ":local_var_1"),
      (troop_get_slot, ":local_var_3", ":local_var_1", 14),
      (is_between, ":local_var_3", "fac_kingdom_1", "fac_kingdoms_end"),
      (assign, ":local_var_4", 0),
      (try_begin),
      (eq, ":local_var_2", "fac_commoners"),
      (assign, ":local_var_4", 1),
      (else_try),
      (eq, ":local_var_2", ":local_var_3"),
      (faction_slot_eq, ":local_var_3", 21, 1),
      (assign, ":local_var_4", 1),
      (try_end),
      (eq, ":local_var_4", 1),
      (faction_get_slot, ":local_var_5", ":local_var_3", 11),
      (neg|this_or_next|eq, ":local_var_5", ":local_var_1"),
      (faction_slot_eq, ":local_var_3", 21, 1),
      (neg|troop_slot_ge, ":local_var_1", 8, 0),
      (assign, ":local_var_0", 1),
      (try_end),
      (eq, ":local_var_0", 1),
    ], "I want to recruit a defeated ruler into our realm.", "dplmc_minister_defeated_king_ask", [
    ]],
  [anyone, "dplmc_minister_defeated_king_ask", [
    ], "Which fallen monarch do you wish to approach?", "dplmc_minister_defeated_king_select", [
    ]],
  [plyr|repeat_for_troops|anyone, "dplmc_minister_defeated_king_select", [
      (store_repeat_object, ":local_var_0"),
      (this_or_next|is_between, ":local_var_0", "trp_kingdom_1_lord", "trp_knight_1_1"),
      (is_between, ":local_var_0", "trp_kingdom_1_pretender", "trp_knight_1_1_wife"),
      (store_troop_faction, ":local_var_1", ":local_var_0"),
      (troop_get_slot, ":local_var_2", ":local_var_0", 14),
      (is_between, ":local_var_2", "fac_kingdom_1", "fac_kingdoms_end"),
      (assign, ":local_var_3", 0),
      (try_begin),
      (eq, ":local_var_1", "fac_commoners"),
      (assign, ":local_var_3", 1),
      (else_try),
      (eq, ":local_var_1", ":local_var_2"),
      (faction_slot_eq, ":local_var_2", 21, 1),
      (assign, ":local_var_3", 1),
      (try_end),
      (eq, ":local_var_3", 1),
      (faction_get_slot, ":local_var_4", ":local_var_2", 11),
      (neg|this_or_next|eq, ":local_var_4", ":local_var_0"),
      (faction_slot_eq, ":local_var_2", 21, 1),
      (neg|troop_slot_ge, ":local_var_0", 8, 0),
      (str_store_troop_name, 11, ":local_var_0"),
      (str_store_faction_name, 12, ":local_var_2"),
    ], "{s11} of {s12}", "dplmc_minister_defeated_king_confirm", [
      (store_repeat_object, "$diplomacy_var"),
    ]],
  [plyr|anyone, "dplmc_minister_defeated_king_select", [
    ], "Never mind.", "minister_pretalk", [
    ]],
  [anyone, "dplmc_minister_defeated_king_confirm", [
      (str_store_troop_name, 11, "$diplomacy_var"),
    ], "I can send word to {s11}. A fallen ruler has little reason to refuse a secure place in your realm.", "dplmc_minister_defeated_king_accept", [
    ]],
  [plyr|anyone, "dplmc_minister_defeated_king_accept", [
    ], "Do it. Offer my protection and a place among my vassals.", "minister_pretalk", [
      (store_troop_faction, "$g_notification_menu_var2", "$diplomacy_var"),
      (call_script, "script_change_troop_faction", "$diplomacy_var", "$players_kingdom"),
      (call_script, "script_change_player_right_to_rule", 3),
      (troop_set_slot, "$diplomacy_var", 2, 2),
      (call_script, "script_add_notification_menu", "mnu_notification_troop_joined_players_faction", "$diplomacy_var", "$g_notification_menu_var2"),
      (assign, "$g_recalculate_ais", 1),
    ]],
  [plyr|anyone, "dplmc_minister_defeated_king_accept", [
    ], "Not now.", "minister_pretalk", [
    ]],
  [plyr|anyone, "lord_talk", [
      (this_or_next|is_between, "$g_talk_troop", "trp_kingdom_1_lord", "trp_knight_1_1"),
      (is_between, "$g_talk_troop", "trp_kingdom_1_pretender", "trp_knight_1_1_wife"),
      (store_troop_faction, ":local_var_0", "$g_talk_troop"),
      (troop_get_slot, ":local_var_1", "$g_talk_troop", 14),
      (is_between, ":local_var_1", "fac_kingdom_1", "fac_kingdoms_end"),
      (assign, ":local_var_2", 0),
      (try_begin),
      (eq, ":local_var_0", "fac_commoners"),
      (assign, ":local_var_2", 1),
      (else_try),
      (eq, ":local_var_0", ":local_var_1"),
      (faction_slot_eq, ":local_var_1", 21, 1),
      (assign, ":local_var_2", 1),
      (try_end),
      (eq, ":local_var_2", 1),
      (faction_get_slot, ":local_var_3", ":local_var_1", 11),
      (neg|this_or_next|eq, ":local_var_3", "$g_talk_troop"),
      (faction_slot_eq, ":local_var_1", 21, 1),
      (faction_slot_eq, "$players_kingdom", 21, 0),
      (this_or_next|eq, "$players_kingdom", "fac_player_supporters_faction"),
      (faction_slot_eq, "$players_kingdom", 11, "trp_player"),
      (neg|troop_slot_ge, "$g_talk_troop", 8, 0),
    ], "Your kingdom has fallen, but your experience need not be wasted. Serve me as a vassal, and you will have a place in my realm.", "defeated_king_join_player_faction", [
    ]],
  [anyone, "defeated_king_join_player_faction", [
    ], "So be it. My crown is gone, but my sword and counsel remain. I will serve your realm as your vassal.", "close_window", [
      (store_troop_faction, "$g_notification_menu_var2", "$g_talk_troop"),
      (call_script, "script_change_troop_faction", "$g_talk_troop", "$players_kingdom"),
      (troop_set_slot, "$g_talk_troop", 2, 2),
      (call_script, "script_add_notification_menu", "mnu_notification_troop_joined_players_faction", "$g_talk_troop", "$g_notification_menu_var2"),
      (assign, "$g_leave_encounter", 1),
      (assign, "$g_recalculate_ais", 1),
    ]],
  [plyr|anyone, "lord_suggest_action", [
      (faction_get_slot, ":local_var_0", "$players_kingdom", 11),
      (eq, ":local_var_0", "trp_player"),
    ], "{!}CHEAT: I ask for your support for the throne of Calradia", "lord_recruit_7_decision", [
      (troop_set_slot, "$g_talk_troop", 54, "trp_player"),
      (troop_set_slot, "$g_talk_troop", 53, 1),
      (assign, "$lord_expects_fief", 0),
      (assign, "$pledge_chance", 100),
    ]],
  [plyr|anyone, "deserter_talk", [
      (party_can_join),
      (troop_get_slot, ":local_var_0", "trp_player", 7),
      (ge, ":local_var_0", 500),
      (gt, "$g_strength_ratio", 100),
    ], "You're outmatched here. Lay down your arms and join my banner -- no coin, no questions.", "deserter_recruit_free", [
    ]],
  [anyone, "deserter_recruit_free", [
    ], "A winning cause beats starving in the hills. We're with you.", "close_window", [
      (call_script, "script_party_add_party", "p_main_party", "$g_encountered_party"),
      (party_detach, "$g_encountered_party"),
      (remove_party, "$g_encountered_party"),
      (assign, "$g_leave_encounter", 1),
    ]],
  [plyr|anyone, "mayor_investment_confirm", [
    ], "No -- that's not economical for me at the moment.", "mayor_investment_advice", [
    ]],
  [plyr|anyone, "soldiers_interrogation", [
      (check_quest_active, "qst_track_down_bandits"),
      (neg|check_quest_succeeded, "qst_track_down_bandits"),
    ], "I am hunting a group of bandits with the following description... Have you seen them?", "soldier_bandit_information", [
    ]],
  [anyone, "soldier_bandit_information", [
      (call_script, "script_get_manhunt_information_to_s15", "qst_track_down_bandits"),
    ], "{s15}", "soldiers_interrogation", [
    ]],
]

def modmerge(var_set):
    dialogs_list = var_set["dialogs"]
    to_remove = []
    for i, d in enumerate(dialogs_list):
        if len(d) > 4:
            if d[1] == "dplmc_constable_talk" and d[4] in ["dplmc_constable_prisoner", "dplmc_constable_garrison_prisoner_manage"]:
                to_remove.append(i)
            elif d[1] == "mayor_investment_confirm" and d[4] == "mayor_pretalk":
                to_remove.append(i)
    for i in reversed(to_remove):
        del dialogs_list[i]
    dialogs_list.extend(dialogs)
