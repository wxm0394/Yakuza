from header_common import *
from header_parties import *
from module_constants import *

party_templates = [
  ("cstm_kingdom_player_4_0_reinforcements_a", "{!}cstm_kingdom_player_4_0_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_0_0_0", 5, 10, 0), ("trp_cstm_custom_troop_4_0_1_0", 1, 2, 0), ("trp_cstm_custom_troop_4_0_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_4_0_reinforcements_b", "{!}cstm_kingdom_player_4_0_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_0_3_0", 2, 3, 0), ("trp_cstm_custom_troop_4_0_4_0", 2, 3, 0), ("trp_cstm_custom_troop_4_0_5_0", 2, 3, 0), ("trp_cstm_custom_troop_4_0_6_0", 2, 3, 0)]),
  ("cstm_kingdom_player_4_0_reinforcements_c", "{!}cstm_kingdom_player_4_0_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_0_7_0", 1, 1, 0), ("trp_cstm_custom_troop_4_0_8_0", 1, 1, 0), ("trp_cstm_custom_troop_4_0_9_0", 1, 1, 0), ("trp_cstm_custom_troop_4_0_10_0", 1, 1, 0), ("trp_cstm_custom_troop_4_0_11_0", 1, 1, 0), ("trp_cstm_custom_troop_4_0_12_0", 1, 1, 0)]),
  ("cstm_kingdom_player_4_1_reinforcements_a", "{!}cstm_kingdom_player_4_1_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_1_0_0", 5, 10, 0), ("trp_cstm_custom_troop_4_1_1_0", 1, 2, 0), ("trp_cstm_custom_troop_4_1_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_4_1_reinforcements_b", "{!}cstm_kingdom_player_4_1_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_1_3_0", 2, 3, 0), ("trp_cstm_custom_troop_4_1_4_0", 2, 3, 0), ("trp_cstm_custom_troop_4_1_5_0", 2, 3, 0), ("trp_cstm_custom_troop_4_1_6_0", 2, 3, 0)]),
  ("cstm_kingdom_player_4_1_reinforcements_c", "{!}cstm_kingdom_player_4_1_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_4_1_7_0", 1, 1, 0), ("trp_cstm_custom_troop_4_1_8_0", 1, 1, 0), ("trp_cstm_custom_troop_4_1_9_0", 1, 1, 0), ("trp_cstm_custom_troop_4_1_10_0", 1, 1, 0), ("trp_cstm_custom_troop_4_1_11_0", 1, 1, 0), ("trp_cstm_custom_troop_4_1_12_0", 1, 1, 0)]),
  ("cstm_kingdom_player_5_0_reinforcements_a", "{!}cstm_kingdom_player_5_0_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_0_0_0", 5, 10, 0), ("trp_cstm_custom_troop_5_0_1_0", 2, 4, 0)]),
  ("cstm_kingdom_player_5_0_reinforcements_b", "{!}cstm_kingdom_player_5_0_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_0_2_0", 3, 5, 0), ("trp_cstm_custom_troop_5_0_3_0", 3, 5, 0)]),
  ("cstm_kingdom_player_5_0_reinforcements_c", "{!}cstm_kingdom_player_5_0_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_0_4_0", 1, 2, 0), ("trp_cstm_custom_troop_5_0_5_0", 1, 2, 0), ("trp_cstm_custom_troop_5_0_6_0", 1, 2, 0)]),
  ("cstm_kingdom_player_5_1_reinforcements_a", "{!}cstm_kingdom_player_5_1_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_1_0_0", 5, 10, 0), ("trp_cstm_custom_troop_5_1_1_0", 2, 4, 0)]),
  ("cstm_kingdom_player_5_1_reinforcements_b", "{!}cstm_kingdom_player_5_1_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_1_2_0", 3, 5, 0), ("trp_cstm_custom_troop_5_1_3_0", 3, 5, 0)]),
  ("cstm_kingdom_player_5_1_reinforcements_c", "{!}cstm_kingdom_player_5_1_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_5_1_4_0", 1, 2, 0), ("trp_cstm_custom_troop_5_1_5_0", 1, 2, 0), ("trp_cstm_custom_troop_5_1_6_0", 1, 2, 0)]),
  ("cstm_kingdom_player_6_0_reinforcements_a", "{!}cstm_kingdom_player_6_0_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_0_0_0", 5, 10, 0), ("trp_cstm_custom_troop_6_0_1_0", 2, 4, 0)]),
  ("cstm_kingdom_player_6_0_reinforcements_b", "{!}cstm_kingdom_player_6_0_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_0_2_0", 3, 5, 0), ("trp_cstm_custom_troop_6_0_3_0", 3, 5, 0)]),
  ("cstm_kingdom_player_6_0_reinforcements_c", "{!}cstm_kingdom_player_6_0_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_0_4_0", 2, 3, 0), ("trp_cstm_custom_troop_6_0_5_0", 2, 3, 0)]),
  ("cstm_kingdom_player_6_1_reinforcements_a", "{!}cstm_kingdom_player_6_1_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_1_0_0", 5, 10, 0), ("trp_cstm_custom_troop_6_1_1_0", 2, 4, 0)]),
  ("cstm_kingdom_player_6_1_reinforcements_b", "{!}cstm_kingdom_player_6_1_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_1_2_0", 3, 5, 0), ("trp_cstm_custom_troop_6_1_3_0", 3, 5, 0)]),
  ("cstm_kingdom_player_6_1_reinforcements_c", "{!}cstm_kingdom_player_6_1_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_6_1_4_0", 2, 3, 0), ("trp_cstm_custom_troop_6_1_5_0", 2, 3, 0)]),
  ("cstm_kingdom_player_7_0_reinforcements_a", "{!}cstm_kingdom_player_7_0_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_0_0_0", 5, 10, 0), ("trp_cstm_custom_troop_7_0_1_0", 1, 2, 0), ("trp_cstm_custom_troop_7_0_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_7_0_reinforcements_b", "{!}cstm_kingdom_player_7_0_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_0_3_0", 3, 5, 0), ("trp_cstm_custom_troop_7_0_4_0", 3, 5, 0)]),
  ("cstm_kingdom_player_7_0_reinforcements_c", "{!}cstm_kingdom_player_7_0_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_0_5_0", 2, 3, 0), ("trp_cstm_custom_troop_7_0_6_0", 2, 3, 0)]),
  ("cstm_kingdom_player_7_1_reinforcements_a", "{!}cstm_kingdom_player_7_1_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_1_0_0", 5, 10, 0), ("trp_cstm_custom_troop_7_1_1_0", 1, 2, 0), ("trp_cstm_custom_troop_7_1_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_7_1_reinforcements_b", "{!}cstm_kingdom_player_7_1_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_1_3_0", 3, 5, 0), ("trp_cstm_custom_troop_7_1_4_0", 3, 5, 0)]),
  ("cstm_kingdom_player_7_1_reinforcements_c", "{!}cstm_kingdom_player_7_1_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_7_1_5_0", 2, 3, 0), ("trp_cstm_custom_troop_7_1_6_0", 2, 3, 0)]),
  ("cstm_kingdom_player_8_0_reinforcements_a", "{!}cstm_kingdom_player_8_0_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_0_0_0", 5, 10, 0), ("trp_cstm_custom_troop_8_0_1_0", 1, 2, 0), ("trp_cstm_custom_troop_8_0_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_8_0_reinforcements_b", "{!}cstm_kingdom_player_8_0_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_0_3_0", 3, 5, 0), ("trp_cstm_custom_troop_8_0_4_0", 3, 5, 0)]),
  ("cstm_kingdom_player_8_0_reinforcements_c", "{!}cstm_kingdom_player_8_0_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_0_5_0", 2, 3, 0), ("trp_cstm_custom_troop_8_0_6_0", 2, 3, 0)]),
  ("cstm_kingdom_player_8_1_reinforcements_a", "{!}cstm_kingdom_player_8_1_reinforcements_a", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_1_0_0", 5, 10, 0), ("trp_cstm_custom_troop_8_1_1_0", 1, 2, 0), ("trp_cstm_custom_troop_8_1_2_0", 1, 2, 0)]),
  ("cstm_kingdom_player_8_1_reinforcements_b", "{!}cstm_kingdom_player_8_1_reinforcements_b", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_1_3_0", 3, 5, 0), ("trp_cstm_custom_troop_8_1_4_0", 3, 5, 0)]),
  ("cstm_kingdom_player_8_1_reinforcements_c", "{!}cstm_kingdom_player_8_1_reinforcements_c", 0, 0, "fac_commoners", 0, [("trp_cstm_custom_troop_8_1_5_0", 2, 3, 0), ("trp_cstm_custom_troop_8_1_6_0", 2, 3, 0)]),
]

def modmerge(var_set):
    var_set["party_templates"].extend(party_templates)
