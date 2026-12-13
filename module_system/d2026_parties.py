from header_common import *
from header_parties import *
from module_constants import *

parties = [
  ("town_23", "Zendar", 4219938, 0, 0, "fac_neutral", 0, 0, 0, (18.000000, 60.000000), [], 0.000000),
  ("castle_49", "Deglan_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-140.300000, 12.100000), [], 1.745330),
  ("castle_50", "Tredian_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-77.300000, 47.900000), [], 1.919863),
  ("castle_51", "Saren_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-18.130000, -42.650000), [], 1.396264),
  ("castle_52", "Ryis_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-83.150000, -2.860000), [], 1.658064),
  ("castle_53", "Stamar_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (40.800000, -10.000000), [], 2.007130),
  ("castle_54", "Doru_Castle", 4215843, 0, 0, "fac_neutral", 0, 0, 0, (88.300000, 84.100000), [], 1.570797),
  ("castle_55", "Gastya_Castle", 4215843, 0, 0, "fac_neutral", 0, 0, 0, (119.600000, 67.900000), [], 4.101526),
  ("castle_56", "Sebula_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (168.800000, 21.700000), [], 4.537858),
  ("castle_57", "Turegor_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (2.650000, 88.260000), [], 4.537858),
  ("castle_58", "Rayeck_Castle", 4215840, 0, 0, "fac_neutral", 0, 0, 0, (-119.400000, 100.400000), [], 4.537858),
  ("castle_59", "Reland_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-134.700000, -0.600000), [], 4.886924),
  ("castle_60", "Falsevor_Castle", 4215840, 0, 0, "fac_neutral", 0, 0, 0, (-35.400000, -77.400000), [], 4.537858),
  ("castle_61", "Reichsin_Castle", 4215840, 0, 0, "fac_neutral", 0, 0, 0, (-78.300000, -44.000000), [], 1.396264),
  ("castle_62", "Ghulassen_Castle", 4215841, 0, 0, "fac_neutral", 0, 0, 0, (51.300000, -98.900000), [], 4.537858),
  ("castle_63", "Muhnir_Castle", 4215841, 0, 0, "fac_neutral", 0, 0, 0, (59.400000, -110.000000), [], 4.537858),
  ("castle_64", "Biliya_Castle", 4215841, 0, 0, "fac_neutral", 0, 0, 0, (116.680000, -103.910000), [], 4.537858),
  ("castle_65", "Tshibtin_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-22.250000, -4.370000), [], 0.523599),
  ("castle_66", "Yalibe_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (2.940000, -27.910000), [], 4.537858),
  ("castle_67", "Uslum_Castle", 4215843, 0, 0, "fac_neutral", 0, 0, 0, (102.160000, 78.770000), [], 4.886924),
  ("castle_68", "Rduna_Castle", 4215841, 0, 0, "fac_neutral", 0, 0, 0, (84.840000, 10.560000), [], 4.537858),
  ("castle_69", "Aldelen_Castle", 4215838, 0, 0, "fac_neutral", 0, 0, 0, (-98.070000, 75.470000), [], 4.537858),
  ("castle_70", "Sekhtem_Castle", 4215841, 0, 0, "fac_neutral", 0, 0, 0, (83.500000, -76.880000), [], 4.537858),
  ("village_111", "Hrafnvik", 2114575, 0, 0, "fac_neutral", 0, 0, 0, (15.500000, 50.500000), [], 0.000000),
  ("village_112", "Vargdal", 2114584, 0, 0, "fac_neutral", 0, 0, 0, (24.500000, 64.000000), [], 0.000000),
  ("main_party_heros", "{!}main_party_heros", 256, 0, 0, "fac_neutral", 0, 0, 0, (1.000000, 1.000000), [], 0.000000),
]

def modmerge(var_set):
    var_set["parties"].extend(parties)
