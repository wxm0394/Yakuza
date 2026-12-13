from header_common import *
from header_troops import *
from header_skills import *
from module_troops import wp, def_attrib, level

troops = [
  ["companions_overview", "{!}Hidden", "{!}Hidden",tf_hero,0,0,0,[],def_attrib|level(1),wp(100),knows_inventory_management_10,0],
  ["companions_discard", "{!}Hidden", "{!}Hidden",tf_hero,0,0,0,[],def_attrib|level(1),wp(100),knows_inventory_management_10,0],
]

def modmerge_troops(orig_troops):
    orig_troops.extend(troops)

def modmerge(var_set):
    try:
        var_name_1 = "troops"
        orig_troops = var_set[var_name_1]
        modmerge_troops(orig_troops)
    except KeyError:
        errstring = "Variable set does not contain expected variable: %s." % var_name_1
        raise ValueError(errstring)
