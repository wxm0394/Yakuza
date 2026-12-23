"""Regression tests for 1993 Osaka Storyline state machine, ledger, victory/defeat hooks,
replacement hit-squad cap, and RGG systems."""
import pathlib
import re

MOD_ROOT = pathlib.Path(__file__).resolve().parent.parent
STORY_DIR = MOD_ROOT / "module_system" / "systems" / "story"


def _read(name: str) -> str:
    return (STORY_DIR / name).read_text(encoding="utf-8")


def _extract_block(src: str, var_name: str) -> str:
    m = re.search(rf"{var_name}\s*=\s*\[(.*?)\n\]", src, re.S)
    assert m, f"Block {var_name} not found"
    return m.group(1)


def test_story_stage3_reward_only_in_victory_hook_with_triple_check():
    """Stage 3 transition, ledger grant, and +2000 XP reward must live ONLY in STORY_VICTORY_HOOK
    (never in STORY_DEFEAT_HOOK), and both hooks must enforce the triple identity check."""
    src = _read("yakuza_story_game_menus.py")
    vic = _extract_block(src, "STORY_VICTORY_HOOK")
    defeat = _extract_block(src, "STORY_DEFEAT_HOOK")

    for label, blk in (("STORY_VICTORY_HOOK", vic), ("STORY_DEFEAT_HOOK", defeat)):
        assert '(eq, "$g_osaka_story_stage", 2)' in blk, f"{label} missing stage==2 guard"
        assert '(gt, "$g_osaka_hit_squad_party", 0)' in blk, f"{label} missing positive party guard"
        assert '(this_or_next|eq, "$g_enemy_party", "$g_osaka_hit_squad_party")' in blk, f"{label} missing enemy match"
        assert '(eq, "$g_encountered_party", "$g_osaka_hit_squad_party")' in blk, f"{label} missing encountered match"
        assert '(party_is_active, "$g_osaka_hit_squad_party")' in blk, f"{label} missing active guard"
        assert '(eq, ":hit_tpl", "pt_kurogane_hit_squad")' in blk, f"{label} missing template guard"

    assert '(assign, "$g_osaka_story_stage", 3)' in vic
    assert '(troop_add_item, "trp_player", "itm_kurogane_ledger", 0)' in vic
    assert '(add_xp_to_troop, 2000, "trp_player")' in vic
    assert '(complete_quest, "qst_osaka_hit_squad")' in vic

    assert '(assign, "$g_osaka_story_stage", 3)' not in defeat
    assert "itm_kurogane_ledger" not in defeat
    assert "add_xp_to_troop" not in defeat

    assert "STORY_VICTORY_HOOK + list(m[4])" in src
    assert "STORY_DEFEAT_HOOK + list(m[4])" in src


def test_story_hit_squad_respawn_cap_and_land_only_spawn():
    """Stage 1->2 hit squad must never spawn on expressway water (rt_water), and Stage 2
    replacement hit squads must be capped at 3 respawns with a Stage 3 ledger fallback."""
    src = _read("yakuza_story_simple_triggers.py")
    assert '(ge, ":num_men", 9)' in src
    assert src.count('(neq, ":cur_terrain", rt_water)') >= 2
    assert '(lt, "$g_osaka_hit_squad_respawns", 3)' in src
    assert '(ge, "$g_osaka_hit_squad_respawns", 3)' in src
    assert '(assign, "$g_osaka_story_stage", 3)' in src
    assert '(troop_add_item, "trp_player", "itm_kurogane_ledger", 0)' in src


def test_story_finale_ledger_requirement_recovery_and_debt_wipe():
    """All 4 finale paths must require Stage 3 + itm_kurogane_ledger, keep a duplicate-ledger
    recovery option, and script_osaka_finish_story must advance to Stage 4 and wipe yamikin debt."""
    menu_src = _read("yakuza_story_game_menus.py")
    for opt in (
        "osaka_finale_yakuza",
        "osaka_finale_syndicate",
        "osaka_finale_police",
        "osaka_finale_nishinari",
    ):
        assert re.search(
            rf'"{opt}".*?\$g_osaka_story_stage",\s*3\).*?player_has_item,\s*"itm_kurogane_ledger"',
            menu_src,
            re.S,
        ), f"Finale option {opt} missing Stage 3 + ledger condition"
    assert '"osaka_finale_recover_ledger"' in menu_src

    sc_src = _read("yakuza_story_scripts.py")
    assert '(assign, "$g_osaka_story_stage", 4)' in sc_src
    assert '(assign, "$g_yamikin_debt", 0)' in sc_src
    assert '(assign, "$g_yamikin_days_elapsed", 0)' in sc_src
    assert '(assign, "$g_yamikin_overdue", 0)' in sc_src
    assert '(troop_remove_item, "trp_player", "itm_kurogane_ledger")' in sc_src
    assert '(complete_quest, "qst_osaka_report_aniki")' in sc_src
    assert '(complete_quest, "qst_osaka_bubble_trouble")' in sc_src


def test_rgg_boss_caps_and_highway_water_guards():
    """RGG wandering bosses must enforce Mr. Shakedown cap (2), bank cap (80,000), Amon cap (1),
    and relocate off rt_water if spawned on an expressway cell."""
    src = _read("yakuza_rgg_simple_triggers.py")
    assert '(lt, ":num_shakedown", 2)' in src
    assert '(eq, ":num_amon", 0)' in src
    assert '(val_min, "$g_shakedown_bank", 80000)' in src
    assert src.count('(eq, ":ter", rt_water)') >= 2
