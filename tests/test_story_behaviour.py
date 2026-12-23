"""Behaviour tests for the 1993 Osaka storyline.

Unlike string matching on the source, these execute the real op lists in
tests/story_vm.py and assert on the resulting game state.
"""
import pytest

from story_vm import VM, World, hc, mc, tt

from systems.story import yakuza_story_game_menus as menus
from systems.story import yakuza_story_scripts as story_scripts
from systems.story import yakuza_story_simple_triggers as triggers

LEDGER = "itm_kurogane_ledger"
SQUAD = "pt_kurogane_hit_squad"
STAGE = "$g_osaka_story_stage"
SQUAD_ID = "$g_osaka_hit_squad_party"

MENUS = {m[0]: m for m in menus.yakuza_story_menus}
OPENING_TRIGGER, PROGRESS_TRIGGER = (t[1] for t in triggers.yakuza_story_simple_triggers)

# option id -> (faction, weapon, ammo or None, armour)
FINALES = {
    "osaka_finale_yakuza": ("fac_kingdom_2", "itm_yakuzakatana", None, "itm_bubble_double_suit"),
    "osaka_finale_syndicate": ("fac_kingdom_6", "itm_glock", "itm_cartridges_10", "itm_coat_gangster"),
    "osaka_finale_police": ("fac_kingdom_1", "itm_sigsauer", "itm_cartridges_10", "itm_marubo_trench"),
    "osaka_finale_nishinari": ("fac_kingdom_3", "itm_mossberg930", "itm_cartridges_10", "itm_dokajan_jacket"),
}


@pytest.fixture
def w():
    return World()


@pytest.fixture
def vm(w):
    return VM(w, scripts=story_scripts.yakuza_story_scripts)


def options(menu_id):
    return {o[0]: o for o in MENUS[menu_id][5]}


def visible(vm, menu_id):
    return {oid for oid, o in options(menu_id).items() if vm.run(o[1])}


def choose(vm, menu_id, option_id):
    assert option_id in visible(vm, menu_id), option_id + " is not offered"
    vm.run(options(menu_id)[option_id][3])


def hunting(vm, w, men=9):
    """Accept the story and recruit enough men for the hit squad to appear."""
    choose(vm, "osaka_1993_opening", "osaka_opening_accept")
    w.companions = men
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 2
    return w.g[SQUAD_ID]


def win_battle(vm, w, enemy, encountered=None):
    w.g["$g_enemy_party"] = enemy
    w.g["$g_encountered_party"] = enemy if encountered is None else encountered
    vm.run(menus.STORY_VICTORY_HOOK)


# --- opening ---------------------------------------------------------------

def test_opening_menu_is_triggered_only_at_stage_0(vm, w):
    vm.run(OPENING_TRIGGER)
    assert w.jumps == ["mnu_osaka_1993_opening"]
    for stage in (1, 2, 3, 4, 99):
        w.g[STAGE] = stage
        vm.run(OPENING_TRIGGER)
    assert len(w.jumps) == 1


def test_accepting_starts_stage_1(vm, w):
    choose(vm, "osaka_1993_opening", "osaka_opening_accept")
    assert w.g[STAGE] == 1
    assert w.g["$g_yamikin_debt"] == 3000
    assert w.gold == 500
    assert w.items == {"itm_coltpistol": 1, "itm_cartridges_10": 1, "itm_baseballbat": 1}
    assert w.started == ["qst_osaka_bubble_trouble", "qst_osaka_recruit_crew"]


def test_skipping_leaves_a_clean_sandbox(vm, w):
    choose(vm, "osaka_1993_opening", "osaka_opening_skip")
    w.companions = 50
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 99
    assert not w.parties and not w.started and not w.items


# --- stage 1 -> 2 ------------------------------------------------------------

def test_hit_squad_needs_8_recruits_besides_the_player(vm, w):
    choose(vm, "osaka_1993_opening", "osaka_opening_accept")
    w.companions = 8
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 1 and not w.parties

    w.companions = 9
    gold = w.gold
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 2
    assert w.parties[w.g[SQUAD_ID]] == {"active": True, "template": SQUAD}
    assert "qst_osaka_recruit_crew" in w.completed
    assert (w.xp, w.gold - gold) == (800, 1000)


@pytest.mark.parametrize("blocker", ["expressway", "spawn_failure"])
def test_stage_1_waits_until_a_squad_can_really_spawn(vm, w, blocker):
    choose(vm, "osaka_1993_opening", "osaka_opening_accept")
    w.companions = 9
    if blocker == "expressway":
        w.terrain = tt.rt_water
    else:
        w.spawn_fails = True
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 1
    assert "qst_osaka_recruit_crew" not in w.completed and w.xp == 0


# --- battle hooks ----------------------------------------------------------

@pytest.mark.parametrize("match", ["enemy_party", "encountered_party"])
def test_beating_the_squad_grants_the_ledger_exactly_once(vm, w, match):
    squad = hunting(vm, w)
    other = w.add_party("pt_looters")
    xp = w.xp
    if match == "enemy_party":
        win_battle(vm, w, enemy=squad, encountered=other)
    else:
        win_battle(vm, w, enemy=other, encountered=squad)
    vm.run(menus.STORY_VICTORY_HOOK)        # total_victory is re-entered
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 3 and w.g[SQUAD_ID] == 0
    assert w.items[LEDGER] == 1
    assert w.xp - xp == 2000
    assert w.completed.count("qst_osaka_hit_squad") == 1


def test_beating_someone_else_changes_nothing(vm, w):
    squad = hunting(vm, w)
    other = w.add_party("pt_looters")
    win_battle(vm, w, enemy=other)
    assert w.g[STAGE] == 2 and w.g[SQUAD_ID] == squad
    assert w.items[LEDGER] == 0


def test_recycled_party_id_is_not_mistaken_for_the_squad(vm, w):
    squad = hunting(vm, w)
    w.add_party("pt_looters", party_id=squad)   # engine reuses the id
    win_battle(vm, w, enemy=squad)
    assert w.g[STAGE] == 2 and w.items[LEDGER] == 0

    vm.run(PROGRESS_TRIGGER)                    # a real replacement appears
    assert w.g[SQUAD_ID] != squad
    assert w.parties[w.g[SQUAD_ID]]["template"] == SQUAD


def test_losing_to_the_squad_rewards_nothing(vm, w):
    squad = hunting(vm, w)
    before = (dict(w.items), w.xp, w.gold, list(w.completed))
    w.g["$g_enemy_party"] = w.g["$g_encountered_party"] = squad
    vm.run(menus.STORY_DEFEAT_HOOK)
    assert w.g[STAGE] == 2 and w.g[SQUAD_ID] == squad
    assert (dict(w.items), w.xp, w.gold, list(w.completed)) == before


# --- replacements ----------------------------------------------------------

def test_three_replacements_then_the_story_advances_by_itself(vm, w):
    seen = [hunting(vm, w)]
    for number in (1, 2, 3):
        w.kill(w.g[SQUAD_ID])
        vm.run(PROGRESS_TRIGGER)
        assert w.g[STAGE] == 2
        assert w.g["$g_osaka_hit_squad_respawns"] == number
        assert w.g[SQUAD_ID] not in seen
        seen.append(w.g[SQUAD_ID])

    w.kill(w.g[SQUAD_ID])
    for _ in range(3):
        vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 3 and w.g[SQUAD_ID] == 0
    assert w.items[LEDGER] == 1
    assert len(w.parties) == 4
    assert w.completed.count("qst_osaka_hit_squad") == 1


def test_no_replacement_and_no_free_ledger_on_the_expressway(vm, w):
    hunting(vm, w)
    w.kill(w.g[SQUAD_ID])
    w.terrain = tt.rt_water
    vm.run(PROGRESS_TRIGGER)
    assert w.g[STAGE] == 2 and len(w.parties) == 1 and w.items[LEDGER] == 0


# --- report and finale -----------------------------------------------------

def at_finale(w):
    w.g.update({STAGE: 3, "$g_yamikin_debt": 9000, "$g_yamikin_days_elapsed": 30,
                "$g_yamikin_overdue": 1})
    w.items[LEDGER] = 1


def test_report_option_only_at_stage_3_and_only_in_a_town(vm, w):
    condition = menus.town_osaka_report_option[1]
    for stage in (0, 1, 2, 3, 4, 99):
        w.g[STAGE] = stage
        assert vm.run(condition) == (stage == 3), stage
    w.g[STAGE] = 3
    w.town_type = mc.spt_village
    assert not vm.run(condition)


@pytest.mark.parametrize("option_id", sorted(FINALES))
def test_each_finale_path_pays_its_own_reward_once(vm, w, option_id):
    faction, weapon, ammo, armour = FINALES[option_id]
    at_finale(w)
    choose(vm, "osaka_1993_finale", option_id)

    expected = {weapon: 1, armour: 1}
    if ammo:
        expected[ammo] = 1
    assert {k: n for k, n in w.items.items() if n} == expected   # ledger consumed
    assert w.gold == 5000
    assert (w.g[STAGE], w.g["$g_yamikin_debt"], w.g["$g_yamikin_days_elapsed"],
            w.g["$g_yamikin_overdue"]) == (4, 0, 0, 0)
    assert ("script_change_player_relation_with_faction", [faction, 10]) in w.calls
    assert ("script_change_troop_renown", ["trp_player", 15]) in w.calls
    assert w.completed == ["qst_osaka_report_aniki", "qst_osaka_bubble_trouble"]
    assert visible(vm, "osaka_1993_finale") == set()             # cannot repeat


def test_lost_ledger_can_be_recovered(vm, w):
    at_finale(w)
    w.items[LEDGER] = 0
    assert visible(vm, "osaka_1993_finale") == {"osaka_finale_recover_ledger",
                                                "osaka_finale_leave"}
    choose(vm, "osaka_1993_finale", "osaka_finale_recover_ledger")
    assert w.items[LEDGER] == 1
    assert visible(vm, "osaka_1993_finale") == set(FINALES)


@pytest.mark.parametrize("stage", [0, 1, 2, 4, 99])
def test_finale_menu_closes_itself_outside_stage_3(vm, w, stage):
    w.g[STAGE] = stage
    vm.run(MENUS["osaka_1993_finale"][4])
    assert w.returns == 1


# --- wiring ----------------------------------------------------------------

def test_modmerge_prepends_hooks_and_keeps_town_passages():
    native = [(hc.reg0,)]   # marker: must stay after the prepended hook
    town = [("passage_%d" % i, [], "", []) for i in range(8)]
    town.append(("castle_inspect", [], "", []))
    game_menus = [
        ("town", 0, "", "none", [], list(town)),
        ("total_victory", 0, "", "none", list(native), []),
        ("total_defeat", 0, "", "none", list(native), []),
    ]
    menus.modmerge({"game_menus": game_menus})
    merged = {m[0]: m for m in game_menus}
    assert merged["total_victory"][4] == menus.STORY_VICTORY_HOOK + native
    assert merged["total_defeat"][4] == menus.STORY_DEFEAT_HOOK + native
    assert merged["town"][5][:9] == town
    assert merged["town"][5][9][0] == "town_osaka_report_aniki"
